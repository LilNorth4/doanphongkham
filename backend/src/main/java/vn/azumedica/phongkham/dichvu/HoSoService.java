package vn.azumedica.phongkham.dichvu;

import java.time.LocalDate;
import java.util.Map;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import vn.azumedica.phongkham.chung.ChuanHoa;
import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.LuuAnh;
import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.kho.BenhNhanRepository;
import vn.azumedica.phongkham.kho.NhanVienRepository;
import vn.azumedica.phongkham.kho.TaiKhoanRepository;
import vn.azumedica.phongkham.thucthe.TaiKhoan;
import vn.azumedica.phongkham.thucthe.BenhNhan;
import vn.azumedica.phongkham.thucthe.NhanVien;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/**
 * Hồ sơ cá nhân của người đang đăng nhập (mọi vai trò): xem chi tiết, tự sửa thông tin cơ bản, đổi ảnh đại diện.
 * Bệnh nhân tự sửa được cả SĐT (kiểm tra trùng tài khoản khác), CCCD, dị ứng và thẻ BHYT; email là định danh
 * đăng nhập (gắn tài khoản Google) nên không sửa ở đây.
 */
@Service
public class HoSoService {

    private static final String THU_MUC_ANH = "anh-dai-dien";

    private final TruyVan tv;
    private final DongHo dongHo;
    private final LuuAnh luuAnh;
    private final BenhNhanRepository benhNhanRepo;
    private final NhanVienRepository nhanVienRepo;
    private final NhatKyService nhatKy;
    private final TiepDonService tiepDon;
    private final TaiKhoanRepository taiKhoanRepo;

    public HoSoService(TruyVan tv, DongHo dongHo, LuuAnh luuAnh, BenhNhanRepository benhNhanRepo, NhanVienRepository nhanVienRepo, NhatKyService nhatKy, TiepDonService tiepDon, TaiKhoanRepository taiKhoanRepo) {
        this.taiKhoanRepo = taiKhoanRepo;
        this.tv = tv;
        this.dongHo = dongHo;
        this.luuAnh = luuAnh;
        this.benhNhanRepo = benhNhanRepo;
        this.nhanVienRepo = nhanVienRepo;
        this.nhatKy = nhatKy;
        this.tiepDon = tiepDon;
    }

    /** Thông tin sửa được; trường không thuộc vai trò (VD GioiThieu với bệnh nhân) bị bỏ qua. */
    public record CapNhat(String hoTen, LocalDate ngaySinh, String gioiTinh, String diaChi, String cccd,
                          String nguoiLienHe, String sdtNguoiLienHe, String gioiThieu, String sdt, String diUng) {
    }

    @Transactional(readOnly = true)
    public Map<String, Object> xem(NguoiDung nd) {
        if (nd.maBN() != null) {
            Map<String, Object> bn = tv.mot("""
                    SELECT bn.MaBN, bn.HoTen, bn.NgaySinh, bn.GioiTinh, bn.CCCD, bn.DiaChi, bn.AnhDaiDien,
                           bn.NguoiLienHe, bn.SDTNguoiLienHe, bn.DiUng, bn.NgayTao,
                           tk.Email, tk.SDT, tk.LanDangNhapCuoi, vt.TenVaiTro
                    FROM BenhNhan bn JOIN TaiKhoan tk ON tk.MaTK = bn.MaTK JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro
                    WHERE bn.MaBN = ?""", nd.maBN());
            // Thẻ BHYT: lễ tân nhập lúc đăng ký hoặc bệnh nhân tự nhập ở trang hồ sơ
            bn.put("TheBHYT", tiepDon.theBhyt(nd.maBN()));
            return bn;
        }
        if (nd.maNV() != null) {
            return tv.mot("""
                    SELECT nv.MaNV, nv.HoTen, nv.NgaySinh, nv.GioiTinh, nv.DiaChi, nv.AnhDaiDien, nv.LoaiNhanVien, nv.Khoa,
                           nv.HocHamHocVi, nv.SoNamKinhNghiem, nv.GioiThieu, nv.DiemDanhGiaTB, nv.SoLuotDanhGia,
                           ck.TenCK, p.MaSoPhong, p.TenPhong,
                           tk.Email, tk.SDT, tk.NgayTao, tk.LanDangNhapCuoi, vt.TenVaiTro
                    FROM NhanVien nv JOIN TaiKhoan tk ON tk.MaTK = nv.MaTK JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro
                    LEFT JOIN ChuyenKhoa ck ON ck.MaCK = nv.MaCK LEFT JOIN Phong p ON p.MaPhong = nv.MaPhongPhuTrach
                    WHERE nv.MaNV = ?""", nd.maNV());
        }
        throw new KhongTimThay("Tài khoản chưa có hồ sơ");
    }

    @Transactional
    public Map<String, Object> capNhat(NguoiDung nd, CapNhat b) {
        String hoTen = ChuanHoa.hoTen(b.hoTen());
        if (hoTen.isEmpty() || hoTen.length() > 100) {
            throw new LoiNghiepVu("ho_ten", "Họ tên không được để trống, tối đa 100 ký tự");
        }
        if (b.ngaySinh() != null && (b.ngaySinh().isAfter(dongHo.homNay()) || b.ngaySinh().getYear() < 1900)) {
            throw new LoiNghiepVu("ngay_sinh", "Ngày sinh không hợp lệ");
        }
        if (b.gioiTinh() != null && !"NAM".equals(b.gioiTinh()) && !"NU".equals(b.gioiTinh())) {
            throw new LoiNghiepVu("Giới tính không hợp lệ");
        }
        String diaChi = gioiHan(b.diaChi(), 255, "Địa chỉ");

        if (nd.maBN() != null) {
            BenhNhan bn = benhNhanRepo.findById(nd.maBN()).orElseThrow();
            // Tài khoản tạo nhanh bằng Google chưa có ngày sinh, giới tính: cho lưu từng phần, bệnh nhân bổ sung dần
            String cccd = ChuanHoa.rongLaNull(b.cccd());
            if (cccd != null && !cccd.equals(bn.getCccd())) {
                ChuanHoa.cccd(cccd);
                benhNhanRepo.findFirstByCccd(cccd).filter(khac -> !khac.getMaBN().equals(bn.getMaBN())).ifPresent(khac -> {
                    throw new LoiNghiepVu("cccd", "Số CCCD đã thuộc hồ sơ khác, vui lòng liên hệ lễ tân");
                });
            }
            bn.setCccd(cccd);
            capNhatSdt(nd.maTK(), bn, ChuanHoa.rongLaNull(b.sdt()));
            bn.setDiUng(gioiHan(b.diUng(), 2000, "Dị ứng"));
            String sdtLienHe = ChuanHoa.rongLaNull(b.sdtNguoiLienHe());
            bn.setHoTen(hoTen);
            bn.setNgaySinh(b.ngaySinh());
            bn.setGioiTinh(b.gioiTinh());
            bn.setDiaChi(diaChi);
            bn.setNguoiLienHe(gioiHan(b.nguoiLienHe(), 100, "Tên người liên hệ"));
            bn.setSdtNguoiLienHe(sdtLienHe == null ? null : ChuanHoa.sdt(sdtLienHe));
        } else if (nd.maNV() != null) {
            NhanVien nv = nhanVienRepo.findById(nd.maNV()).orElseThrow();
            nv.setHoTen(hoTen);
            nv.setNgaySinh(b.ngaySinh());
            nv.setGioiTinh(b.gioiTinh());
            nv.setDiaChi(diaChi);
            if ("BAC_SI".equals(nv.getLoaiNhanVien())) {
                nv.setGioiThieu(gioiHan(b.gioiThieu(), 2000, "Giới thiệu"));
            }
        } else {
            throw new KhongTimThay("Tài khoản chưa có hồ sơ");
        }
        nhatKy.taiKhoan(nd.maTK(), "CAP_NHAT_HO_SO", nd.maTK(), "Tự cập nhật thông tin cá nhân");
        return xem(nd);
    }

    /** SĐT là định danh đăng nhập: đổi ở cả tài khoản và hồ sơ, không trùng tài khoản khác; tài khoản phải còn email. */
    private void capNhatSdt(Integer maTK, BenhNhan bn, String sdtNhap) {
        TaiKhoan tk = taiKhoanRepo.findById(maTK).orElseThrow();
        String sdt = sdtNhap == null ? null : ChuanHoa.sdt(sdtNhap);
        if (sdt == null && tk.getEmail() == null) {
            throw new LoiNghiepVu("sdt", "Tài khoản không có email, không được bỏ trống số điện thoại");
        }
        if (sdt != null && taiKhoanRepo.findBySdtAndMaTKNot(sdt, maTK).isPresent()) {
            throw new LoiNghiepVu("sdt", "Số điện thoại đã được dùng cho tài khoản khác");
        }
        tk.setSdt(sdt);
        bn.setSdt(sdt);
    }

    /** Thay ảnh đại diện; ảnh cũ bị xóa khỏi đĩa sau khi lưu ảnh mới. */
    @Transactional
    public Map<String, Object> doiAnh(NguoiDung nd, MultipartFile tep) {
        String moi = luuAnh.luu(tep, THU_MUC_ANH, "tk" + nd.maTK());
        luuAnh.xoa(ganAnh(nd, moi));
        return Map.of("AnhDaiDien", moi);
    }

    @Transactional
    public void xoaAnh(NguoiDung nd) {
        luuAnh.xoa(ganAnh(nd, null));
    }

    /** Ghi đường dẫn ảnh mới vào hồ sơ, trả về đường dẫn ảnh cũ. */
    private String ganAnh(NguoiDung nd, String duongDan) {
        String cu;
        if (nd.maBN() != null) {
            BenhNhan bn = benhNhanRepo.findById(nd.maBN()).orElseThrow();
            cu = bn.getAnhDaiDien();
            bn.setAnhDaiDien(duongDan);
        } else if (nd.maNV() != null) {
            NhanVien nv = nhanVienRepo.findById(nd.maNV()).orElseThrow();
            cu = nv.getAnhDaiDien();
            nv.setAnhDaiDien(duongDan);
        } else {
            luuAnh.xoa(duongDan);
            throw new KhongTimThay("Tài khoản chưa có hồ sơ");
        }
        return cu;
    }

    private static String gioiHan(String s, int toiDa, String ten) {
        String v = ChuanHoa.rongLaNull(s);
        if (v != null && v.length() > toiDa) {
            throw new LoiNghiepVu(ten + " tối đa " + toiDa + " ký tự");
        }
        return v;
    }
}
