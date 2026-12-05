package vn.azumedica.phongkham.dichvu;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * UC13.2 xem chi tiết: bấm một dòng / một ô của bảng thống kê thì liệt kê các lượt khám (hoặc khoản thu, hoàn tiền)
 * tạo nên con số đó, và xem chi tiết từng lượt. Điều kiện nhóm trạng thái khớp cách đếm của ThongKeService.
 */
@Service
public class ThongKeChiTietService {

    /** Nhóm trạng thái theo cột của bảng thống kê -> điều kiện SQL (khớp ThongKeService). */
    private static final Map<String, String> NHOM_TRANG_THAI = Map.of(
            "HOAN_THANH", "lk.TrangThai = 'HOAN_THANH'",
            "DANG_XU_LY", "lk.TrangThai IN ('DA_CHECK_IN','DANG_KHAM','CHO_CLS','DA_CO_KET_QUA')",
            "CHUA_DEN", "lk.TrangThai IN ('CHO_XAC_NHAN','DA_XAC_NHAN')",
            "DA_HUY", "lk.TrangThai = 'DA_HUY'",
            "VANG_MAT", "lk.TrangThai = 'VANG_MAT'",
            "CO_BHYT", "lk.TrangThaiBHYT = 'HOP_LE'",
            "DA_DEN", "lk.TrangThai IN ('DA_CHECK_IN','DANG_KHAM','CHO_CLS','DA_CO_KET_QUA','HOAN_THANH','KHONG_HOAN_TAT')",
            "CO_THOI_GIAN_CHO", "lk.ThoiDiemCheckIn IS NOT NULL AND lk.ThoiDiemBatDauKham IS NOT NULL");
    private static final int TOI_DA = 500;
    private static final int SO_NGAY_TOI_DA = 366;

    private final TruyVan tv;

    public ThongKeChiTietService(TruyVan tv) {
        this.tv = tv;
    }

    /**
     * Bộ lọc của một dòng / ô thống kê: khoảng ngày khám, bộ lọc chung (chuyên khoa, bác sĩ, kênh), nhóm của dòng
     * (tên chuyên khoa, "—" là không có), nhóm trạng thái theo cột, giờ và thứ (giờ đông khách, thứ 0 = thứ Hai).
     */
    public record LocLuot(LocalDate tu, LocalDate den, Integer maCK, Integer maBS, String kenh, String tenCK,
                          String nhom, Integer gio, Integer thu) {
    }

    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsLuotKham(LocLuot loc) {
        kiemTraKhoang(loc.tu(), loc.den());
        List<String> dk = new ArrayList<>(List.of("lk.NgayKham BETWEEN ? AND ?"));
        List<Object> ts = new ArrayList<>(List.of(loc.tu(), loc.den()));
        if (loc.maCK() != null) {
            dk.add("bs.MaCK = ?");
            ts.add(loc.maCK());
        }
        if (loc.maBS() != null) {
            dk.add("lk.MaBS = ?");
            ts.add(loc.maBS());
        }
        if (loc.kenh() != null) {
            dk.add("lk.KenhDat = ?");
            ts.add(loc.kenh());
        }
        if (loc.tenCK() != null) {
            if ("—".equals(loc.tenCK())) {
                dk.add("ck.TenCK IS NULL");
            } else {
                dk.add("ck.TenCK = ?");
                ts.add(loc.tenCK());
            }
        }
        if (loc.nhom() != null) {
            String d = NHOM_TRANG_THAI.get(loc.nhom());
            if (d == null) {
                throw new LoiNghiepVu("Nhóm trạng thái không hợp lệ");
            }
            dk.add(d);
        }
        if (loc.gio() != null) {
            dk.add("COALESCE(HOUR(lk.ThoiDiemCheckIn), HOUR(kg.GioBatDau)) = ?");
            ts.add(loc.gio());
        }
        if (loc.thu() != null) {
            dk.add("WEEKDAY(lk.NgayKham) = ?");
            ts.add(loc.thu());
        }
        return tv.ds("""
                SELECT lk.MaLK, lk.MaLichHen, lk.NgayKham, kg.GioBatDau, lk.TrangThai, lk.KenhDat, lk.TrangThaiBHYT,
                       lk.LyDoKham, lk.LyDoHuy, lk.SoThuTu,
                       bn.MaBN, bn.HoTen AS BenhNhan, bn.SDT, bs.MaNV AS MaBS, bs.HoTen AS BacSi, ck.TenCK,
                       TIMESTAMPDIFF(MINUTE, lk.ThoiDiemCheckIn, lk.ThoiDiemBatDauKham) AS PhutCho,
                       TIMESTAMPDIFF(MINUTE, lk.ThoiDiemBatDauKham, lk.ThoiDiemKetThucKham) AS PhutKham,
                       hs.MaICD, hs.ChanDoan
                FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK LEFT JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                LEFT JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK
                WHERE %s
                ORDER BY lk.NgayKham DESC, kg.GioBatDau, lk.MaLK
                LIMIT %d""".formatted(String.join(" AND ", dk), TOI_DA), ts.toArray());
    }

    /** Chi tiết một lượt khám cho người xem thống kê: lịch, người xử lý, hồ sơ, đơn thuốc, CLS, hóa đơn, đánh giá. */
    @Transactional(readOnly = true)
    public Map<String, Object> chiTietLuot(Integer maLK) {
        Map<String, Object> lk = tv.mot("""
                SELECT lk.MaLK, lk.MaLichHen, lk.NgayKham, kg.GioBatDau, kg.GioKetThuc, lk.TrangThai, lk.KenhDat,
                       lk.LyDoKham, lk.TrieuChungSoBo, lk.LyDoHuy, lk.ThoiDiemHuy, lk.SoThuTu, lk.SoLanDoi, lk.NgayTao,
                       lk.ThoiDiemDuyet, lk.ThoiDiemCheckIn, lk.ThoiDiemBatDauKham, lk.ThoiDiemKetThucKham,
                       lk.TrangThaiBHYT, lk.MucHuong, lk.MaThe,
                       bn.MaBN, bn.HoTen AS BenhNhan, bn.SDT, bn.NgaySinh, bn.GioiTinh,
                       bs.MaNV AS MaBS, bs.HoTen AS BacSi, ck.TenCK, p.MaSoPhong, p.TenPhong,
                       COALESCE(nt.HoTen, tkt.Email) AS NguoiTao, COALESCE(nd.HoTen, tkd.Email) AS NguoiDuyet,
                       COALESCE(nh.HoTen, tkh.Email) AS NguoiHuy,
                       hs.MaICD, hs.ChanDoan, hs.LoiDan, hs.NgayTaiKham
                FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK LEFT JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                LEFT JOIN CaLamViec ca ON ca.MaCa = kg.MaCa LEFT JOIN Phong p ON p.MaPhong = ca.MaPhong
                LEFT JOIN TaiKhoan tkt ON tkt.MaTK = lk.MaNguoiTao LEFT JOIN NhanVien nt ON nt.MaTK = tkt.MaTK
                LEFT JOIN TaiKhoan tkd ON tkd.MaTK = lk.MaNguoiDuyet LEFT JOIN NhanVien nd ON nd.MaTK = tkd.MaTK
                LEFT JOIN TaiKhoan tkh ON tkh.MaTK = lk.MaNguoiHuy LEFT JOIN NhanVien nh ON nh.MaTK = tkh.MaTK
                LEFT JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK
                WHERE lk.MaLK = ?""", maLK);
        if (lk == null) {
            throw new KhongTimThay("Không tìm thấy lượt khám");
        }
        lk.put("DonThuoc", tv.ds("""
                SELECT t.TenThuoc, t.HamLuong, ct.SoLuong, t.DonViTinh, ct.LieuDung, ct.CachDung
                FROM HoSoBenhAn hs JOIN DonThuoc d ON d.MaHSBA = hs.MaHSBA JOIN ChiTietDonThuoc ct ON ct.MaDon = d.MaDon
                JOIN Thuoc t ON t.MaThuoc = ct.MaThuoc WHERE hs.MaLK = ?""", maLK));
        lk.put("ChiDinh", tv.ds("""
                SELECT p.MaPCD, dv.TenDV, dv.LoaiDV, p.TrangThai, p.GiaDichVu, kq.KetLuan
                FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV LEFT JOIN KetQuaCLS kq ON kq.MaPCD = p.MaPCD
                WHERE p.MaLK = ? ORDER BY p.MaPCD""", maLK));
        lk.put("HoaDon", tv.ds("""
                SELECT MaHD, MaSoHoaDon, TongTien, BHYTChiTra, BenhNhanTra, TrangThai, HinhThuc, NgayThanhToan
                FROM HoaDon WHERE MaLK = ? ORDER BY MaHD""", maLK));
        lk.put("DanhGia", tv.mot("""
                SELECT DiemBacSi, NhanXetBacSi, NhanXetDichVu, CamXuc, ThoiGian FROM DanhGia
                WHERE MaLK = ? ORDER BY MaDG DESC LIMIT 1""", maLK));
        return lk;
    }

    /**
     * Các khoản thu (tạm thu CLS, hóa đơn) và hoàn tiền trong khoảng ngày, khớp nguồn của thống kê doanh thu;
     * lọc theo chuyên khoa, bác sĩ, kênh của lượt khám và hình thức thanh toán.
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsThuChi(LocalDate tu, LocalDate den, Integer maCK, Integer maBS, String kenh,
                                              String hinhThuc) {
        kiemTraKhoang(tu, den);
        LocalDateTime a = tu.atStartOfDay();
        LocalDateTime b = den.plusDays(1).atStartOfDay();
        List<Object> ts = new ArrayList<>(List.of(a, b, a, b, a, b));
        StringBuilder dk = new StringBuilder();
        if (maCK != null) {
            dk.append(" AND x.MaCK = ?");
            ts.add(maCK);
        }
        if (maBS != null) {
            dk.append(" AND x.MaBS = ?");
            ts.add(maBS);
        }
        if (kenh != null) {
            dk.append(" AND x.KenhDat = ?");
            ts.add(kenh);
        }
        if (hinhThuc != null) {
            dk.append(" AND x.HinhThuc = ?");
            ts.add(hinhThuc);
        }
        return tv.ds("""
                SELECT x.* FROM (
                  SELECT 'TAM_THU' AS Loai, bl.MaSoBienLai AS MaSo, bl.ThoiDiemThu AS ThoiDiem, bl.TongTien AS SoTien,
                         bl.HinhThuc, lk.MaLK, lk.MaLichHen, bn.HoTen AS BenhNhan, bs.HoTen AS BacSi, lk.MaBS, bs.MaCK,
                         lk.KenhDat, NULL AS MaHD
                  FROM BienLaiTamThu bl JOIN LuotKham lk ON lk.MaLK = bl.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                  JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                  WHERE bl.TrangThai = 'DA_THU' AND bl.ThoiDiemThu >= ? AND bl.ThoiDiemThu < ?
                  UNION ALL
                  SELECT 'HOA_DON', hd.MaSoHoaDon, hd.NgayThanhToan, GREATEST(hd.ConPhaiThu, 0), hd.HinhThuc, lk.MaLK,
                         lk.MaLichHen, bn.HoTen, bs.HoTen, lk.MaBS, bs.MaCK, lk.KenhDat, hd.MaHD
                  FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                  JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                  WHERE hd.TrangThai = 'DA_THANH_TOAN' AND hd.NgayThanhToan >= ? AND hd.NgayThanhToan < ?
                  UNION ALL
                  SELECT 'HOAN_TIEN', p.MaSoPhieu, p.ThoiDiemHoan, p.SoTien, p.HinhThuc, lk.MaLK, lk.MaLichHen, bn.HoTen,
                         bs.HoTen, lk.MaBS, bs.MaCK, lk.KenhDat, p.MaHD
                  FROM PhieuHoanTien p LEFT JOIN BienLaiTamThu bl ON bl.MaBL = p.MaBL LEFT JOIN HoaDon h ON h.MaHD = p.MaHD
                  JOIN LuotKham lk ON lk.MaLK = COALESCE(bl.MaLK, h.MaLK) JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                  JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                  WHERE p.TrangThai = 'DA_HOAN' AND p.ThoiDiemHoan >= ? AND p.ThoiDiemHoan < ?) x
                WHERE 1 = 1%s
                ORDER BY x.ThoiDiem DESC LIMIT %d""".formatted(dk, TOI_DA), ts.toArray());
    }

    private static void kiemTraKhoang(LocalDate tu, LocalDate den) {
        if (tu == null || den == null || tu.isAfter(den)) {
            throw new LoiNghiepVu("Khoảng thời gian không hợp lệ");
        }
        if (ChronoUnit.DAYS.between(tu, den) > SO_NGAY_TOI_DA) {
            throw new LoiNghiepVu("Chỉ xem tối đa 1 năm mỗi lần");
        }
    }
}
