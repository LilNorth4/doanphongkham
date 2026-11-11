package vn.vietbac.phongkham.dichvu;

import java.sql.SQLIntegrityConstraintViolationException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.vietbac.phongkham.chung.ChuanHoa;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.KhoaBacSi;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.MatKhau;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.kho.NhanVienRepository;
import vn.vietbac.phongkham.kho.QuyenRepository;
import vn.vietbac.phongkham.kho.TaiKhoanRepository;
import vn.vietbac.phongkham.kho.VaiTroRepository;
import vn.vietbac.phongkham.thucthe.NhanVien;
import vn.vietbac.phongkham.thucthe.TaiKhoan;
import vn.vietbac.phongkham.thucthe.VaiTro;

/**
 * Gói 2 – quản lý tài khoản, phân quyền, nhật ký. Các hàm nhận maTKQuanTri là người thực hiện để ghi nhật ký;
 * quyền gọi (TAI_KHOAN.QUAN_LY, VAI_TRO.QUAN_LY, NHAT_KY.XEM) do controller kiểm tra bằng @CanQuyen.
 */
@Service
public class QuanLyTaiKhoanService {

    /** Bỏ các quyền này khỏi quản trị viên sẽ khóa luôn màn hình quản trị. */
    static final Set<String> QUYEN_GIU_CHO_QUAN_TRI = Set.of("TAI_KHOAN.QUAN_LY", "VAI_TRO.QUAN_LY");
    static final String TEN_NGUOI = "COALESCE(nv.HoTen, bn.HoTen, tk.Email, tk.SDT)";

    private final TaiKhoanRepository taiKhoanRepo;
    private final NhanVienRepository nhanVienRepo;
    private final VaiTroRepository vaiTroRepo;
    private final QuyenRepository quyenRepo;
    private final XacThucService xacThuc;
    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final TraCuuNhatKyService traCuuNhatKy;

    public QuanLyTaiKhoanService(TaiKhoanRepository taiKhoanRepo, NhanVienRepository nhanVienRepo, VaiTroRepository vaiTroRepo, QuyenRepository quyenRepo, XacThucService xacThuc, ThongBaoService thongBao, NhatKyService nhatKy, TruyVan tv, DongHo dongHo,
                                 TraCuuNhatKyService traCuuNhatKy) {
        this.taiKhoanRepo = taiKhoanRepo;
        this.nhanVienRepo = nhanVienRepo;
        this.vaiTroRepo = vaiTroRepo;
        this.quyenRepo = quyenRepo;
        this.xacThuc = xacThuc;
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.tv = tv;
        this.dongHo = dongHo;
        this.traCuuNhatKy = traCuuNhatKy;
    }

    public record NhanVienMoi(String hoTen, String email, String sdt, String loaiNhanVien, LocalDate ngaySinh,
                              String gioiTinh, Integer maCK, String hocHamHocVi, Integer soNamKinhNghiem,
                              String gioiThieu, Integer maPhongPhuTrach, String khoa) {
    }

    /** Chuyên môn đã kiểm tra: khoa (bác sĩ), chuyên khoa (khoa Khám bệnh), phòng phụ trách (khoa cận lâm sàng). */
    record ChuyenMon(String khoa, Integer maCK, Integer maPhong) {
    }

    // ================= Hàm dùng chung =================

    private TaiKhoan taiKhoan(Integer maTK) {
        return taiKhoanRepo.khoa(maTK).orElseThrow(() -> new LoiNghiepVu("Không tìm thấy tài khoản"));
    }

    private NhanVien nhanVienCua(Integer maTK) {
        return nhanVienRepo.findByMaTK(maTK).orElse(null);
    }

    private boolean conQuanTriKhac(Integer maTK) {
        return taiKhoanRepo.demQuanTriKhac(maTK) > 0;
    }

    private String tenVaiTro(String maCode) {
        return vaiTroRepo.findByMaCode(maCode).map(VaiTro::getTenVaiTro).orElse(maCode);
    }

    /**
     * Bác sĩ chọn khoa (mặc định Khám bệnh): khoa Khám bệnh cần chuyên khoa; khoa cận lâm sàng cần phòng phụ trách
     * đúng loại (BR11). Vai trò khác không có khoa, chuyên khoa, phòng phụ trách.
     */
    private ChuyenMon kiemTraChuyenMon(String loai, String khoa, Integer maCK, Integer maPhong) {
        if (!XacThucService.VAI_TRO_NHAN_VIEN.contains(loai)) {
            throw new LoiNghiepVu("Vai trò nhân viên không hợp lệ");
        }
        if (!loai.equals("BAC_SI")) {
            return new ChuyenMon(null, null, null);
        }
        String k = khoa == null || khoa.isBlank() ? KhoaBacSi.KHAM_BENH : khoa;
        if (!KhoaBacSi.hopLe(k)) {
            throw new LoiNghiepVu("Khoa của bác sĩ không hợp lệ");
        }
        if (!KhoaBacSi.laCanLamSang(k)) {
            if (maCK == null || tv.dem("SELECT COUNT(*) FROM ChuyenKhoa WHERE MaCK = ? AND TrangThai = 'HOAT_DONG'",
                    maCK) == 0) {
                throw new LoiNghiepVu("Bác sĩ khoa Khám bệnh phải thuộc một chuyên khoa đang hoạt động");
            }
            return new ChuyenMon(k, maCK, null);
        }
        String lp = maPhong == null ? null
                : tv.giaTri("SELECT LoaiPhong FROM Phong WHERE MaPhong = ? AND TrangThai = 'HOAT_DONG'", maPhong);
        if (lp == null || !KhoaBacSi.LOAI_PHONG.get(k).contains(lp)) {
            throw new LoiNghiepVu("Phòng phụ trách không thuộc khoa " + KhoaBacSi.TEN.get(k));
        }
        return new ChuyenMon(k, null, maPhong);
    }

    // ================= Danh sách, tạo, khóa, xóa tài khoản =================

    @Transactional(readOnly = true)
    public List<Map<String, Object>> danhSach(String vaiTro, String trangThai, String tuKhoa) {
        List<String> dk = new ArrayList<>(List.of("1 = 1"));
        List<Object> ts = new ArrayList<>();
        if (vaiTro != null && !vaiTro.isBlank()) {
            dk.add("vt.MaCode = ?");
            ts.add(vaiTro);
        }
        if (trangThai != null && !trangThai.isBlank()) {
            dk.add("tk.TrangThai = ?");
            ts.add(trangThai);
        }
        if (tuKhoa != null && !tuKhoa.isBlank()) {
            dk.add("(COALESCE(nv.HoTen, bn.HoTen) LIKE ? OR tk.Email LIKE ? OR tk.SDT LIKE ?)");
            for (int i = 0; i < 3; i++) ts.add("%" + tuKhoa + "%");
        }
        return tv.ds("""
                SELECT tk.MaTK, tk.Email, tk.SDT, vt.MaCode AS VaiTro, vt.TenVaiTro, tk.TrangThai, tk.LyDoKhoa,
                       tk.KhoaDen, tk.LanDangNhapCuoi, tk.NgayTao, nv.MaNV, bn.MaBN,
                       COALESCE(nv.HoTen, bn.HoTen) AS HoTen, nv.Khoa
                FROM TaiKhoan tk JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro
                LEFT JOIN NhanVien nv ON nv.MaTK = tk.MaTK LEFT JOIN BenhNhan bn ON bn.MaTK = tk.MaTK
                WHERE %s ORDER BY tk.MaTK""".formatted(String.join(" AND ", dk)), ts.toArray());
    }

    /**
     * UC2.2: tạo hồ sơ nhân viên + tài khoản Hoạt động với mật khẩu tạm (gửi email, phải đổi khi đăng nhập
     * lần đầu). Trả về mã nhân viên và mật khẩu tạm để quản trị viên có thể báo trực tiếp.
     */
    @Transactional
    public Map<String, Object> taoNhanVien(Integer maTKQuanTri, NhanVienMoi b) {
        String hoTen = ChuanHoa.hoTen(b.hoTen());
        if (hoTen.isEmpty()) {
            throw new LoiNghiepVu("Vui lòng nhập họ tên");
        }
        String email = ChuanHoa.email(b.email());
        String sdt = ChuanHoa.sdt(b.sdt());
        String matKhau = MatKhau.matKhauTam();
        ChuyenMon cm = kiemTraChuyenMon(b.loaiNhanVien(), b.khoa(), b.maCK(), b.maPhongPhuTrach());
        xacThuc.kiemTraTrungTaiKhoan(email, sdt, null);

        TaiKhoan tk = new TaiKhoan();
        tk.setEmail(email);
        tk.setSdt(sdt);
        tk.setMatKhauHash(MatKhau.bam(matKhau));
        tk.setVaiTro(xacThuc.vaiTro(b.loaiNhanVien()));
        tk.setTrangThai("HOAT_DONG");
        tk.setPhaiDoiMatKhau(true);
        tk.setNgayTao(dongHo.bayGio());
        taiKhoanRepo.save(tk);

        NhanVien nv = new NhanVien();
        nv.setMaTK(tk.getMaTK());
        nv.setHoTen(hoTen);
        nv.setNgaySinh(b.ngaySinh());
        nv.setGioiTinh(b.gioiTinh());
        nv.setSdt(sdt);
        nv.setEmail(email);
        nv.setLoaiNhanVien(b.loaiNhanVien());
        nv.setKhoa(cm.khoa());
        nv.setMaCK(cm.maCK());
        nv.setHocHamHocVi(ChuanHoa.rongLaNull(b.hocHamHocVi()));
        nv.setSoNamKinhNghiem(b.soNamKinhNghiem());
        nv.setGioiThieu(ChuanHoa.rongLaNull(b.gioiThieu()));
        nv.setMaPhongPhuTrach(cm.maPhong());
        nhanVienRepo.save(nv);

        nhatKy.taiKhoan(maTKQuanTri, "TAO_TAI_KHOAN", tk.getMaTK(), "Tạo tài khoản nhân viên " + hoTen);
        nhatKy.taiKhoan(maTKQuanTri, "GAN_VAI_TRO", tk.getMaTK(), "Gán vai trò " + tk.getVaiTro().getTenVaiTro());
        thongBao.email(tk.getMaTK(), "TAI_KHOAN", "Tài khoản Phòng khám Việt Bắc",
                "Tài khoản của bạn đã được tạo. Tên đăng nhập: " + email + " hoặc " + sdt + ". Mật khẩu tạm thời: "
                        + matKhau + ". Vui lòng đổi mật khẩu ở lần đăng nhập đầu tiên.");
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("ma_nv", nv.getMaNV());
        kq.put("mat_khau_tam", matKhau);
        return kq;
    }

    /** Khóa tài khoản và đăng xuất khỏi mọi thiết bị. */
    @Transactional
    public void khoa(Integer maTK, String lyDo, Integer maTKQuanTri) {
        String ld = ChuanHoa.rongLaNull(lyDo);
        if (ld == null) {
            throw new LoiNghiepVu("Vui lòng nhập lý do khóa");
        }
        if (maTK.equals(maTKQuanTri)) {
            throw new LoiNghiepVu("Không thể tự khóa tài khoản của mình");
        }
        TaiKhoan tk = taiKhoan(maTK);
        if ("BI_KHOA".equals(tk.getTrangThai())) {
            throw new LoiNghiepVu("Tài khoản đã bị khóa");
        }
        if ("QUAN_TRI".equals(tk.getVaiTro().getMaCode()) && !conQuanTriKhac(maTK)) {
            throw new LoiNghiepVu("Phải còn ít nhất một quản trị viên hoạt động");
        }
        tk.setTrangThai("BI_KHOA");
        tk.setLyDoKhoa(ld);
        xacThuc.thuHoiPhien(maTK, null);
        nhatKy.taiKhoan(maTKQuanTri, "KHOA_TAI_KHOAN", maTK, ld);
    }

    /** Mở khóa tài khoản bị khóa, đồng thời gỡ khóa tạm do sai mật khẩu (BR15). */
    @Transactional
    public void moKhoa(Integer maTK, Integer maTKQuanTri) {
        TaiKhoan tk = taiKhoan(maTK);
        boolean tamKhoa = tk.getKhoaDen() != null && tk.getKhoaDen().isAfter(dongHo.bayGio());
        if (!"BI_KHOA".equals(tk.getTrangThai()) && !tamKhoa) {
            throw new LoiNghiepVu("Tài khoản không bị khóa");
        }
        if ("BI_KHOA".equals(tk.getTrangThai())) {
            tk.setTrangThai("HOAT_DONG");
        }
        tk.setLyDoKhoa(null);
        tk.setSoLanSai(0);
        tk.setKhoaDen(null);
        nhatKy.taiKhoan(maTKQuanTri, "MO_KHOA_TAI_KHOAN", maTK, null);
        thongBao.taiKhoan(maTK, "TAI_KHOAN", "Tài khoản đã được mở khóa",
                "Tài khoản của bạn đã được mở khóa, bạn có thể đăng nhập lại.");
    }

    /**
     * Xóa hẳn tài khoản kèm hồ sơ nhân viên/bệnh nhân, chỉ khi chưa phát sinh dữ liệu nghiệp vụ. Lịch hẹn, hồ sơ
     * bệnh án, ca làm việc... phải được giữ lại, nên khóa ngoại chặn lệnh DELETE thì chỉ có thể khóa tài khoản.
     */
    @Transactional
    public void xoa(Integer maTK, Integer maTKQuanTri) {
        if (maTK.equals(maTKQuanTri)) {
            throw new LoiNghiepVu("Không thể tự xóa tài khoản của mình");
        }
        TaiKhoan tk = taiKhoan(maTK);
        if ("QUAN_TRI".equals(tk.getVaiTro().getMaCode()) && !conQuanTriKhac(maTK)) {
            throw new LoiNghiepVu("Phải còn ít nhất một quản trị viên hoạt động");
        }
        Map<String, Object> bn = tv.mot("SELECT MaBN, HoTen FROM BenhNhan WHERE MaTK = ?", maTK);
        String hoTenNv = tv.giaTri("SELECT HoTen FROM NhanVien WHERE MaTK = ?", maTK);
        String hoTen = hoTenNv != null ? hoTenNv : bn != null ? (String) bn.get("HoTen") : "";
        String chiTiet = hoTen + " (" + (tk.getEmail() != null ? tk.getEmail() : tk.getSdt()) + ", "
                + tk.getVaiTro().getMaCode() + ")";
        try {
            // Dữ liệu thuần cá nhân; OTP và phiên đăng nhập tự xóa theo (ON DELETE CASCADE)
            if (bn != null) {
                tv.capNhat("DELETE FROM ThongBao WHERE MaTKNhan = ? OR MaBN = ?", maTK, bn.get("MaBN"));
                tv.capNhat("DELETE FROM TheBHYT WHERE MaBN = ?", bn.get("MaBN"));
                tv.capNhat("DELETE FROM BenhNhan WHERE MaBN = ?", bn.get("MaBN"));
            } else {
                tv.capNhat("DELETE FROM ThongBao WHERE MaTKNhan = ?", maTK);
            }
            tv.capNhat("DELETE FROM NhanVien WHERE MaTK = ?", maTK);
            tv.capNhat("DELETE FROM TaiKhoan WHERE MaTK = ?", maTK);
        } catch (RuntimeException e) {
            if (viPhamKhoaNgoai(e)) {
                throw new LoiNghiepVu("Tài khoản đã phát sinh dữ liệu (lịch hẹn, hồ sơ, ca làm việc...) "
                        + "nên không thể xóa. Hãy khóa tài khoản để giữ lịch sử");
            }
            throw e;
        }
        nhatKy.taiKhoan(maTKQuanTri, "XOA_TAI_KHOAN", maTK, chiTiet);
    }

    static boolean viPhamKhoaNgoai(Throwable e) {
        for (Throwable t = e; t != null; t = t.getCause()) {
            if (t instanceof SQLIntegrityConstraintViolationException) {
                return true;
            }
        }
        return false;
    }

    /** UC2.5: cấp mật khẩu tạm mới qua email, bắt đổi ở lần đăng nhập sau, đăng xuất mọi thiết bị. */
    @Transactional
    public String capLaiMatKhau(Integer maTK, Integer maTKQuanTri) {
        String matKhau = MatKhau.matKhauTam();
        TaiKhoan tk = taiKhoan(maTK);
        if ("BI_KHOA".equals(tk.getTrangThai())) {
            throw new LoiNghiepVu("Tài khoản đang bị khóa, hãy mở khóa trước");
        }
        if (tk.getEmail() == null) {
            throw new LoiNghiepVu("Tài khoản chưa có email để nhận mật khẩu tạm");
        }
        tk.setMatKhauHash(MatKhau.bam(matKhau));
        tk.setPhaiDoiMatKhau(true);
        tk.setSoLanSai(0);
        tk.setKhoaDen(null);
        xacThuc.thuHoiPhien(maTK, null);
        nhatKy.taiKhoan(maTKQuanTri, "CAP_LAI_MAT_KHAU", maTK, null);
        thongBao.email(maTK, "TAI_KHOAN", "Mật khẩu tạm thời mới", "Quản trị viên đã cấp lại mật khẩu cho bạn. "
                + "Mật khẩu tạm thời: " + matKhau + ". Vui lòng đổi mật khẩu sau khi đăng nhập.");
        return matKhau;
    }

    /**
     * UC2.6: đổi vai trò nhân viên (bệnh nhân không đổi sang vai trò nhân viên), hoặc đổi khoa, chuyên khoa, phòng
     * phụ trách của bác sĩ; có ghi nhật ký.
     */
    @Transactional
    public void ganVaiTro(Integer maTK, String vaiTroMoi, Integer maTKQuanTri, Integer maCK, Integer maPhong,
                          String khoa) {
        if (maTK.equals(maTKQuanTri)) {
            throw new LoiNghiepVu("Không thể tự đổi vai trò của mình");
        }
        TaiKhoan tk = taiKhoan(maTK);
        NhanVien nv = nhanVienCua(maTK);
        if (nv == null) {
            throw new LoiNghiepVu("Chỉ đổi được vai trò của tài khoản nhân viên");
        }
        ChuyenMon cm = kiemTraChuyenMon(vaiTroMoi, khoa, maCK, maPhong);
        String cu = tk.getVaiTro().getMaCode();
        boolean dangKham = KhoaBacSi.KHAM_BENH.equals(nv.getKhoa());
        if (cu.equals("QUAN_TRI") && !vaiTroMoi.equals("QUAN_TRI") && !conQuanTriKhac(maTK)) {
            throw new LoiNghiepVu("Phải còn ít nhất một quản trị viên hoạt động");
        }
        if (dangKham && !KhoaBacSi.KHAM_BENH.equals(cm.khoa()) && tv.dem(
                "SELECT COUNT(*) FROM CaLamViec WHERE MaBS = ? AND NgayLam >= ?", nv.getMaNV(), dongHo.homNay()) > 0) {
            throw new LoiNghiepVu("Bác sĩ còn ca làm việc sắp tới, hãy xử lý lịch trước khi đổi vai trò hoặc khoa");
        }
        String truoc = tenVaiTro(cu) + (nv.getKhoa() != null ? " (" + KhoaBacSi.TEN.get(nv.getKhoa()) + ")" : "");
        tk.setVaiTro(xacThuc.vaiTro(vaiTroMoi));
        if (!cu.equals(vaiTroMoi)) {
            tv.capNhat("DELETE FROM TaiKhoanBoQuyen WHERE MaTK = ?", maTK); // vai trò mới: nhận đủ quyền của vai trò
        }
        nv.setLoaiNhanVien(vaiTroMoi);
        nv.setKhoa(cm.khoa());
        nv.setMaCK(cm.maCK());
        nv.setMaPhongPhuTrach(cm.maPhong());
        String sau = tenVaiTro(vaiTroMoi) + (cm.khoa() != null ? " (" + KhoaBacSi.TEN.get(cm.khoa()) + ")" : "");
        nhatKy.taiKhoan(maTKQuanTri, "GAN_VAI_TRO", maTK, truoc + " -> " + sau);
        thongBao.taiKhoan(maTK, "TAI_KHOAN", "Vai trò đã thay đổi",
                "Vai trò tài khoản của bạn đã được cập nhật, vui lòng đăng nhập lại để dùng chức năng mới.");
    }

    // ================= Hồ sơ nhân viên, chi tiết tài khoản =================

    /** Các trường sửa được và cách đọc/ghi trên entity NhanVien. */
    static final Map<String, Function<NhanVien, Object>> DOC = Map.of(
            "HoTen", NhanVien::getHoTen, "NgaySinh", NhanVien::getNgaySinh, "GioiTinh", NhanVien::getGioiTinh,
            "SDT", NhanVien::getSdt, "Email", NhanVien::getEmail, "DiaChi", NhanVien::getDiaChi,
            "HocHamHocVi", NhanVien::getHocHamHocVi, "SoNamKinhNghiem", NhanVien::getSoNamKinhNghiem,
            "GioiThieu", NhanVien::getGioiThieu);

    /**
     * Cập nhật hồ sơ nhân viên; email/SĐT đồng bộ sang tài khoản đăng nhập (UC1.3). Chuyên khoa và phòng
     * phụ trách đổi qua ganVaiTro để giữ ràng buộc BR11. truong: tên cột -> giá trị mới (chỉ các trường gửi lên).
     */
    @Transactional
    public void capNhatNhanVien(Integer maTK, Integer maTKQuanTri, Map<String, Object> truong) {
        Map<String, Object> t = new LinkedHashMap<>(truong);
        if (t.containsKey("HoTen")) {
            String ht = ChuanHoa.hoTen((String) t.get("HoTen"));
            if (ht.isEmpty()) {
                throw new LoiNghiepVu("Vui lòng nhập họ tên");
            }
            t.put("HoTen", ht);
        }
        if (t.containsKey("Email")) {
            t.put("Email", ChuanHoa.email((String) t.get("Email")));
        }
        if (t.containsKey("SDT")) {
            t.put("SDT", ChuanHoa.sdt((String) t.get("SDT")));
        }
        TaiKhoan tk = taiKhoan(maTK);
        NhanVien nv = nhanVienCua(maTK);
        if (nv == null) {
            throw new LoiNghiepVu("Chỉ cập nhật được hồ sơ nhân viên");
        }
        xacThuc.kiemTraTrungTaiKhoan((String) t.get("Email"), (String) t.get("SDT"), maTK);

        Map<String, Object[]> doi = new LinkedHashMap<>();
        t.forEach((k, v) -> {
            Object cu = DOC.get(k).apply(nv);
            if (!Objects.equals(cu == null ? "" : String.valueOf(cu), v == null ? "" : String.valueOf(v))) {
                doi.put(k, new Object[] {cu, v});
            }
        });
        if (doi.isEmpty()) {
            return;
        }
        doi.forEach((k, cuMoi) -> ghi(nv, k, cuMoi[1]));
        List<String> dangNhap = new ArrayList<>();
        if (doi.containsKey("Email")) {
            tk.setEmail(nv.getEmail());
            dangNhap.add("email");
        }
        if (doi.containsKey("SDT")) {
            tk.setSdt(nv.getSdt());
            dangNhap.add("số điện thoại");
        }
        if (!dangNhap.isEmpty()) {
            thongBao.taiKhoan(maTK, "TAI_KHOAN", "Thông tin đăng nhập đã thay đổi",
                    "Quản trị viên đã cập nhật " + String.join(" và ", dangNhap) + " đăng nhập của bạn.");
        }
        nhatKy.taiKhoan(maTKQuanTri, "CAP_NHAT_NHAN_VIEN", maTK, doi.entrySet().stream()
                .map(e -> e.getKey() + ": " + hien(e.getValue()[0]) + " -> " + hien(e.getValue()[1]))
                .collect(Collectors.joining("; ")));
    }

    static String hien(Object v) {
        return v == null ? "—" : String.valueOf(v);
    }

    static void ghi(NhanVien nv, String truong, Object v) {
        switch (truong) {
            case "HoTen" -> nv.setHoTen((String) v);
            case "NgaySinh" -> nv.setNgaySinh(v == null ? null : LocalDate.parse(String.valueOf(v)));
            case "GioiTinh" -> nv.setGioiTinh((String) v);
            case "SDT" -> nv.setSdt((String) v);
            case "Email" -> nv.setEmail((String) v);
            case "DiaChi" -> nv.setDiaChi((String) v);
            case "HocHamHocVi" -> nv.setHocHamHocVi((String) v);
            case "SoNamKinhNghiem" -> nv.setSoNamKinhNghiem(v == null ? null : ((Number) v).intValue());
            case "GioiThieu" -> nv.setGioiThieu((String) v);
            default -> throw new IllegalArgumentException("Trường không hợp lệ: " + truong);
        }
    }

    /** Chi tiết tài khoản cho quản trị viên: hồ sơ, phiên đăng nhập còn hiệu lực, nhật ký liên quan. */
    @Transactional(readOnly = true)
    public Map<String, Object> chiTiet(Integer maTK) {
        Map<String, Object> tk = tv.mot("""
                SELECT tk.MaTK, tk.Email, tk.SDT, tk.TrangThai, tk.LyDoKhoa, tk.KhoaDen, tk.SoLanSai, tk.PhaiDoiMatKhau,
                       tk.LanDangNhapCuoi, tk.NgayTao, vt.MaCode AS VaiTro, vt.TenVaiTro
                FROM TaiKhoan tk JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro WHERE tk.MaTK = ?""", maTK);
        if (tk == null) {
            throw new LoiNghiepVu("Không tìm thấy tài khoản");
        }
        tk.put("NhanVien", tv.mot("""
                SELECT nv.*, ck.TenCK, p.MaSoPhong, p.TenPhong FROM NhanVien nv
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = nv.MaCK LEFT JOIN Phong p ON p.MaPhong = nv.MaPhongPhuTrach
                WHERE nv.MaTK = ?""", maTK));
        tk.put("BenhNhan", tv.mot("""
                SELECT bn.*, (SELECT COUNT(*) FROM LuotKham lk WHERE lk.MaBN = bn.MaBN) AS SoLuotKham
                FROM BenhNhan bn WHERE bn.MaTK = ?""", maTK));
        // Các lượt khám trước của bệnh nhân (mới nhất trước): bác sĩ, chẩn đoán, chỉ định, đơn thuốc, hóa đơn
        tk.put("LuotKham", tv.ds("""
                SELECT lk.MaLK, lk.MaLichHen, lk.NgayKham, kg.GioBatDau, lk.TrangThai, lk.LyDoKham, lk.KenhDat,
                       nv.HoTen AS BacSi, ck.TenCK, hs.MaICD, hs.ChanDoan, hs.TrangThai AS TrangThaiHoSo,
                       (SELECT COUNT(*) FROM PhieuChiDinh p WHERE p.MaLK = lk.MaLK) AS SoChiDinh,
                       (SELECT COUNT(*) FROM DonThuoc d JOIN ChiTietDonThuoc c ON c.MaDon = d.MaDon
                        WHERE d.MaHSBA = hs.MaHSBA) AS SoThuoc,
                       hd.BenhNhanTra AS TienHoaDon, hd.TrangThai AS TrangThaiHoaDon
                FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                LEFT JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                LEFT JOIN NhanVien nv ON nv.MaNV = lk.MaBS LEFT JOIN ChuyenKhoa ck ON ck.MaCK = nv.MaCK
                LEFT JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK
                LEFT JOIN HoaDon hd ON hd.MaLK = lk.MaLK AND hd.TrangThai <> 'DA_HUY'
                WHERE bn.MaTK = ? ORDER BY lk.NgayKham DESC, kg.GioBatDau DESC LIMIT 200""", maTK));
        tk.put("Phien", tv.ds("""
                SELECT MaPhien, ThietBi, NgayTao, HetHan FROM PhienDangNhap
                WHERE MaTK = ? AND DaThuHoi = FALSE AND HetHan > ? ORDER BY NgayTao DESC""", maTK, dongHo.bayGio()));
        tk.put("NhatKy", traCuuNhatKy.nhatKyThaoTac(null, null, null, null, maTK, null, 50));
        return tk;
    }

    /** Đăng xuất tài khoản khỏi mọi thiết bị (VD: nghi lộ mật khẩu). */
    @Transactional
    public int thuHoiPhien(Integer maTK, Integer maTKQuanTri) {
        taiKhoan(maTK);
        int so = xacThuc.thuHoiPhien(maTK, null);
        nhatKy.taiKhoan(maTKQuanTri, "THU_HOI_PHIEN", maTK, "Thu hồi " + so + " phiên đăng nhập");
        return so;
    }

}
