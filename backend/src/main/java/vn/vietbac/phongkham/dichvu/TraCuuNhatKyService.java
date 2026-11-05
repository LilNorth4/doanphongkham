package vn.vietbac.phongkham.dichvu;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.thucthe.NhanVien;
import vn.vietbac.phongkham.thucthe.TaiKhoan;
import vn.vietbac.phongkham.thucthe.VaiTro;
import static vn.vietbac.phongkham.dichvu.QuanLyTaiKhoanService.*;

/**
 * UC2.8: tra cứu nhật ký thao tác và nhật ký truy cập hồ sơ bệnh án (ghi nhật ký ở NhatKyService).
 */
@Service
public class TraCuuNhatKyService {

    private final TruyVan tv;
    private final DongHo dongHo;

    public TraCuuNhatKyService(TruyVan tv, DongHo dongHo) {
        this.tv = tv;
        this.dongHo = dongHo;
    }

    /**
     * Nhật ký thao tác quản trị. maTK: người thực hiện; maTKLienQuan: tài khoản là người thực hiện
     * hoặc đối tượng bị tác động.
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> nhatKyThaoTac(LocalDate tuNgay, LocalDate denNgay, String hanhDong, Integer maTK,
                                                   Integer maTKLienQuan, String tuKhoa, int gioiHan) {
        List<String> dk = new ArrayList<>(List.of("1 = 1"));
        List<Object> ts = new ArrayList<>();
        if (tuNgay != null) {
            dk.add("nk.ThoiGian >= ?");
            ts.add(tuNgay);
        }
        if (denNgay != null) {
            dk.add("nk.ThoiGian < ?");
            ts.add(denNgay.plusDays(1));
        }
        if (hanhDong != null && !hanhDong.isBlank()) {
            dk.add("nk.HanhDong = ?");
            ts.add(hanhDong);
        }
        if (maTK != null) {
            dk.add("nk.MaTK = ?");
            ts.add(maTK);
        }
        if (maTKLienQuan != null) {
            dk.add("(nk.MaTK = ? OR (nk.DoiTuong = 'TaiKhoan' AND nk.MaDoiTuong = ?))");
            ts.add(maTKLienQuan);
            ts.add(String.valueOf(maTKLienQuan));
        }
        if (tuKhoa != null && !tuKhoa.isBlank()) {
            dk.add("(nk.ChiTiet LIKE ? OR nk.MaDoiTuong LIKE ? OR " + TEN_NGUOI
                    + " LIKE ? OR COALESCE(nv2.HoTen, bn2.HoTen, tk2.Email) LIKE ?)");
            for (int i = 0; i < 4; i++) ts.add("%" + tuKhoa + "%");
        }
        ts.add(gioiHan);
        return tv.ds("""
                SELECT nk.MaNK, nk.ThoiGian, nk.HanhDong, nk.DoiTuong, nk.MaDoiTuong, nk.ChiTiet, nk.MaTK,
                       %s AS NguoiThucHien, vt.MaCode AS VaiTroNguoiThucHien,
                       COALESCE(nv2.HoTen, bn2.HoTen, tk2.Email, tk2.SDT, CONCAT('Vai trò ', vt2.TenVaiTro)) AS TenDoiTuong
                FROM NhatKyThaoTac nk
                LEFT JOIN TaiKhoan tk ON tk.MaTK = nk.MaTK LEFT JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro
                LEFT JOIN NhanVien nv ON nv.MaTK = tk.MaTK LEFT JOIN BenhNhan bn ON bn.MaTK = tk.MaTK
                LEFT JOIN TaiKhoan tk2 ON nk.DoiTuong = 'TaiKhoan' AND tk2.MaTK = nk.MaDoiTuong
                LEFT JOIN NhanVien nv2 ON nv2.MaTK = tk2.MaTK LEFT JOIN BenhNhan bn2 ON bn2.MaTK = tk2.MaTK
                LEFT JOIN VaiTro vt2 ON nk.DoiTuong = 'VaiTro' AND vt2.MaVaiTro = nk.MaDoiTuong
                WHERE %s ORDER BY nk.ThoiGian DESC, nk.MaNK DESC LIMIT ?""".formatted(TEN_NGUOI, String.join(" AND ", dk)),
                ts.toArray());
    }

    /**
     * Ai đã truy cập hồ sơ bệnh án của ai, khi nào. ngoaiDieuTri=true: chỉ các lần người truy cập không phải
     * bác sĩ điều trị và cũng không phải chính bệnh nhân (dấu hiệu cần rà soát).
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> nhatKyTruyCap(LocalDate tuNgay, LocalDate denNgay, String thaoTac, String tuKhoa,
                                                   boolean ngoaiDieuTri) {
        List<String> dk = new ArrayList<>(List.of("1 = 1"));
        List<Object> ts = new ArrayList<>();
        if (tuNgay != null) {
            dk.add("nk.ThoiGian >= ?");
            ts.add(tuNgay);
        }
        if (denNgay != null) {
            dk.add("nk.ThoiGian < ?");
            ts.add(denNgay.plusDays(1));
        }
        if (thaoTac != null && !thaoTac.isBlank()) {
            dk.add("nk.ThaoTac = ?");
            ts.add(thaoTac);
        }
        if (tuKhoa != null && !tuKhoa.isBlank()) {
            dk.add("(" + TEN_NGUOI + " LIKE ? OR bnhs.HoTen LIKE ? OR lk.MaLichHen LIKE ?)");
            for (int i = 0; i < 3; i++) ts.add("%" + tuKhoa + "%");
        }
        if (ngoaiDieuTri) {
            dk.add("nk.MaTK <> bsdt.MaTK AND (bnhs.MaTK IS NULL OR nk.MaTK <> bnhs.MaTK)");
        }
        return tv.ds("""
                SELECT nk.MaNK, nk.ThoiGian, nk.ThaoTac, nk.MaTK, %s AS NguoiTruyCap,
                       vt.MaCode AS VaiTro, hs.MaHSBA, lk.MaLK, lk.MaLichHen, lk.NgayKham,
                       bnhs.MaBN, bnhs.HoTen AS BenhNhan, bsdt.HoTen AS BacSiDieuTri,
                       (nk.MaTK = bsdt.MaTK) AS LaBacSiDieuTri, (nk.MaTK = bnhs.MaTK) AS LaChinhBenhNhan
                FROM NhatKyTruyCapHoSo nk
                JOIN HoSoBenhAn hs ON hs.MaHSBA = nk.MaHSBA JOIN LuotKham lk ON lk.MaLK = hs.MaLK
                JOIN BenhNhan bnhs ON bnhs.MaBN = lk.MaBN JOIN NhanVien bsdt ON bsdt.MaNV = lk.MaBS
                JOIN TaiKhoan tk ON tk.MaTK = nk.MaTK JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro
                LEFT JOIN NhanVien nv ON nv.MaTK = tk.MaTK LEFT JOIN BenhNhan bn ON bn.MaTK = tk.MaTK
                WHERE %s ORDER BY nk.ThoiGian DESC, nk.MaNK DESC LIMIT 500""".formatted(TEN_NGUOI, String.join(" AND ", dk)),
                ts.toArray());
    }
}
