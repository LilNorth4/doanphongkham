package vn.vietbac.phongkham.dichvu;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.function.Function;
import java.util.stream.Collectors;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.kho.QuyenRepository;
import vn.vietbac.phongkham.kho.TaiKhoanRepository;
import vn.vietbac.phongkham.kho.VaiTroRepository;
import vn.vietbac.phongkham.thucthe.Quyen;
import vn.vietbac.phongkham.thucthe.TaiKhoan;
import vn.vietbac.phongkham.thucthe.VaiTro;
import static vn.vietbac.phongkham.dichvu.QuanLyTaiKhoanService.*;

/**
 * UC2.7: bảng phân quyền theo vai trò và quyền riêng của từng tài khoản (thêm, bỏ quyền so với vai trò).
 * Tách khỏi QuanLyTaiKhoanService (tạo, khóa, xóa tài khoản, hồ sơ nhân viên).
 */
@Service
public class PhanQuyenService {

    private final TaiKhoanRepository taiKhoanRepo;
    private final VaiTroRepository vaiTroRepo;
    private final QuyenRepository quyenRepo;
    private final XacThucService xacThuc;
    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final TruyVan tv;
    private final DongHo dongHo;

    private TaiKhoan taiKhoan(Integer maTK) {
        return taiKhoanRepo.khoa(maTK).orElseThrow(() -> new LoiNghiepVu("Không tìm thấy tài khoản"));
    }

    public PhanQuyenService(TaiKhoanRepository taiKhoanRepo, VaiTroRepository vaiTroRepo, QuyenRepository quyenRepo, XacThucService xacThuc, ThongBaoService thongBao, NhatKyService nhatKy, TruyVan tv, DongHo dongHo) {
        this.taiKhoanRepo = taiKhoanRepo;
        this.vaiTroRepo = vaiTroRepo;
        this.quyenRepo = quyenRepo;
        this.xacThuc = xacThuc;
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    /** Vai trò (kèm số tài khoản), danh mục quyền theo nhóm chức năng và quyền đang gán. */
    @Transactional(readOnly = true)
    public Map<String, Object> bangPhanQuyen() {
        List<Map<String, Object>> vaiTro = tv.ds("""
                SELECT vt.MaVaiTro, vt.MaCode, vt.TenVaiTro, vt.MoTa, COUNT(tk.MaTK) AS SoTaiKhoan
                FROM VaiTro vt LEFT JOIN TaiKhoan tk ON tk.MaVaiTro = vt.MaVaiTro
                GROUP BY vt.MaVaiTro ORDER BY vt.MaVaiTro""");
        List<Map<String, Object>> quyen = tv.ds("SELECT MaQuyen, MaCode, TenQuyen, NhomChucNang FROM Quyen ORDER BY MaQuyen");
        Map<String, List<String>> gan = new LinkedHashMap<>();
        vaiTro.forEach(v -> gan.put((String) v.get("MaCode"), new ArrayList<>()));
        for (Map<String, Object> r : tv.ds("""
                SELECT vt.MaCode AS VaiTro, q.MaCode AS Quyen FROM VaiTroQuyen vq
                JOIN VaiTro vt ON vt.MaVaiTro = vq.MaVaiTro JOIN Quyen q ON q.MaQuyen = vq.MaQuyen""")) {
            gan.get((String) r.get("VaiTro")).add((String) r.get("Quyen"));
        }
        Map<String, List<String>> nhomVaiTro = new LinkedHashMap<>();
        vaiTro.forEach(v -> nhomVaiTro.put((String) v.get("MaCode"), new ArrayList<>()));
        for (Map<String, Object> r : tv.ds("""
                SELECT vt.MaCode AS VaiTro, n.NhomChucNang FROM VaiTroNhomChucNang n
                JOIN VaiTro vt ON vt.MaVaiTro = n.MaVaiTro""")) {
            nhomVaiTro.get((String) r.get("VaiTro")).add((String) r.get("NhomChucNang"));
        }
        Map<Integer, List<String>> boRieng = new LinkedHashMap<>();
        for (Map<String, Object> r : tv.ds("""
                SELECT b.MaTK, q.MaCode FROM TaiKhoanBoQuyen b JOIN Quyen q ON q.MaQuyen = b.MaQuyen
                ORDER BY b.MaTK, q.MaQuyen""")) {
            boRieng.computeIfAbsent((Integer) r.get("MaTK"), k -> new ArrayList<>()).add((String) r.get("MaCode"));
        }
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("vai_tro", vaiTro);
        kq.put("quyen", quyen);
        kq.put("gan", gan);
        kq.put("nhom_vai_tro", nhomVaiTro);
        kq.put("bo_rieng", boRieng);
        return kq;
    }

    /** Thay toàn bộ quyền của một vai trò; nhật ký ghi phần thêm/bỏ bằng tên quyền. */
    @Transactional
    public void capNhatQuyenVaiTro(String maVaiTro, List<String> dsQuyen, Integer maTKQuanTri) {
        Set<String> moi = new HashSet<>(dsQuyen);
        if (maVaiTro.equals("QUAN_TRI") && !moi.containsAll(QUYEN_GIU_CHO_QUAN_TRI)) {
            throw new LoiNghiepVu("Không thể bỏ quyền quản lý tài khoản, vai trò của quản trị viên");
        }
        VaiTro vt = xacThuc.vaiTro(maVaiTro);
        List<Quyen> timThay = moi.isEmpty() ? List.of() : quyenRepo.findByMaCodeIn(moi);
        Set<String> thieu = new TreeSet<>(moi);
        timThay.forEach(q -> thieu.remove(q.getMaCode()));
        if (!thieu.isEmpty()) {
            throw new LoiNghiepVu("Không có quyền: " + String.join(", ", thieu));
        }
        // Chỉ gán được quyền thuộc nhóm chức năng của vai trò (VaiTroNhomChucNang)
        Set<String> nhomDuocPhep = tv.ds("SELECT NhomChucNang FROM VaiTroNhomChucNang WHERE MaVaiTro = ?", vt.getMaVaiTro())
                .stream().map(r -> (String) r.get("NhomChucNang")).collect(Collectors.toSet());
        List<String> ngoaiNhom = timThay.stream().filter(q -> !nhomDuocPhep.contains(q.getNhomChucNang()))
                .map(Quyen::getTenQuyen).sorted().toList();
        if (!ngoaiNhom.isEmpty()) {
            throw new LoiNghiepVu("Vai trò " + vt.getTenVaiTro() + " không có nhóm chức năng của quyền: "
                    + String.join(", ", ngoaiNhom));
        }
        Set<String> cu = vt.getQuyen().stream().map(Quyen::getMaCode).collect(Collectors.toSet());
        vt.getQuyen().clear();
        vt.getQuyen().addAll(timThay);
        // Quyền đã bỏ khỏi vai trò thì dòng bỏ riêng của quyền đó không còn ý nghĩa
        List<Object> thamSo = new ArrayList<>(List.of(vt.getMaVaiTro()));
        thamSo.addAll(moi);
        tv.capNhat("""
                DELETE b FROM TaiKhoanBoQuyen b JOIN TaiKhoan tk ON tk.MaTK = b.MaTK JOIN Quyen q ON q.MaQuyen = b.MaQuyen
                WHERE tk.MaVaiTro = ?""" + (moi.isEmpty() ? "" : " AND q.MaCode NOT IN ("
                        + String.join(",", Collections.nCopies(moi.size(), "?")) + ")"), thamSo.toArray());

        Map<String, String> ten = quyenRepo.findAll().stream()
                .collect(Collectors.toMap(Quyen::getMaCode, Quyen::getTenQuyen));
        List<String> them = new TreeSet<>(moi).stream().filter(q -> !cu.contains(q)).map(ten::get).toList();
        List<String> bo = new TreeSet<>(cu).stream().filter(q -> !moi.contains(q)).map(ten::get).toList();
        List<String> phan = new ArrayList<>();
        if (!them.isEmpty()) phan.add("Thêm: " + String.join(", ", them));
        if (!bo.isEmpty()) phan.add("Bỏ: " + String.join(", ", bo));
        nhatKy.ghi(maTKQuanTri, "CAP_NHAT_QUYEN", "VaiTro", vt.getMaVaiTro(),
                phan.isEmpty() ? "Không thay đổi" : String.join("; ", phan));
    }

    /**
     * Phân quyền riêng một tài khoản: chỉ chọn trong các quyền của vai trò, quyền không chọn bị bỏ riêng
     * với tài khoản này. Có hiệu lực ngay ở yêu cầu kế tiếp của tài khoản đó.
     */
    @Transactional
    public void capNhatQuyenTaiKhoan(Integer maTK, List<String> dsQuyen, Integer maTKQuanTri) {
        TaiKhoan tk = taiKhoan(maTK);
        VaiTro vt = tk.getVaiTro();
        Set<String> moi = new HashSet<>(dsQuyen);
        Map<String, Quyen> cuaVaiTro = vt.getQuyen().stream()
                .collect(Collectors.toMap(Quyen::getMaCode, Function.identity()));
        Set<String> ngoai = new TreeSet<>(moi);
        ngoai.removeAll(cuaVaiTro.keySet());
        if (!ngoai.isEmpty()) {
            throw new LoiNghiepVu("Chỉ chọn được quyền thuộc vai trò " + vt.getTenVaiTro() + ": " + String.join(", ", ngoai));
        }
        if (vt.getMaCode().equals("QUAN_TRI") && !moi.containsAll(QUYEN_GIU_CHO_QUAN_TRI)) {
            throw new LoiNghiepVu("Không thể bỏ quyền quản lý tài khoản, vai trò của quản trị viên");
        }
        Set<String> cu = new HashSet<>(cuaVaiTro.keySet());
        tv.ds("""
                SELECT q.MaCode FROM TaiKhoanBoQuyen b JOIN Quyen q ON q.MaQuyen = b.MaQuyen WHERE b.MaTK = ?""", maTK)
                .forEach(r -> cu.remove((String) r.get("MaCode")));

        tv.capNhat("DELETE FROM TaiKhoanBoQuyen WHERE MaTK = ?", maTK);
        for (Quyen q : cuaVaiTro.values()) {
            if (!moi.contains(q.getMaCode())) {
                tv.capNhat("INSERT INTO TaiKhoanBoQuyen (MaTK, MaQuyen) VALUES (?, ?)", maTK, q.getMaQuyen());
            }
        }

        List<String> them = new TreeSet<>(moi).stream().filter(q -> !cu.contains(q))
                .map(q -> cuaVaiTro.get(q).getTenQuyen()).toList();
        List<String> bo = new TreeSet<>(cu).stream().filter(q -> !moi.contains(q))
                .map(q -> cuaVaiTro.get(q).getTenQuyen()).toList();
        List<String> phan = new ArrayList<>();
        if (!them.isEmpty()) phan.add("Thêm: " + String.join(", ", them));
        if (!bo.isEmpty()) phan.add("Bỏ: " + String.join(", ", bo));
        nhatKy.taiKhoan(maTKQuanTri, "CAP_NHAT_QUYEN", maTK, phan.isEmpty() ? "Không thay đổi" : String.join("; ", phan));
    }
}
