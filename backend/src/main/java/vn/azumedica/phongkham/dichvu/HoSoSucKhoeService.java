package vn.azumedica.phongkham.dichvu;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * Gói 9, UC11.3: bệnh nhân xem hồ sơ sức khỏe (các lần khám đã hoàn tất, chi tiết một lần khám) và chỉ số
 * xét nghiệm, sinh hiệu qua các lần khám. Tách khỏi KhamBenhService (bác sĩ khám, kê đơn, chỉ định).
 */
@Service
public class HoSoSucKhoeService {

    private final TruyVan tv;
    private final KhamBenhService khamBenh;

    public HoSoSucKhoeService(TruyVan tv, KhamBenhService khamBenh) {
        this.tv = tv;
        this.khamBenh = khamBenh;
    }

    /** Các lượt khám đã hoàn tất của bệnh nhân, mới nhất trước. */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> hoSoCuaBenhNhan(Integer maBN) {
        if (maBN == null) {
            throw new KhongTimThay("Tài khoản chưa có hồ sơ");
        }
        return tv.ds("""
                SELECT lk.MaLK, lk.MaLichHen, lk.NgayKham, bs.HoTen AS BacSi, bs.HocHamHocVi, ck.TenCK, hs.MaICD,
                       icd.TenBenh, hs.ChanDoan, hs.NgayTaiKham,
                       (SELECT COUNT(*) FROM PhieuChiDinh p WHERE p.MaLK = lk.MaLK AND p.TrangThai = 'CO_KET_QUA') AS SoKetQua,
                       EXISTS (SELECT 1 FROM DonThuoc d WHERE d.MaHSBA = hs.MaHSBA) AS CoDonThuoc
                FROM LuotKham lk JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK AND hs.TrangThai = 'HOAN_TAT'
                JOIN NhanVien bs ON bs.MaNV = lk.MaBS LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
                LEFT JOIN BenhICD icd ON icd.MaICD = hs.MaICD
                WHERE lk.MaBN = ? AND lk.TrangThai = 'HOAN_THANH'
                ORDER BY lk.NgayKham DESC, lk.MaLK DESC""", maBN);
    }

    /** Bệnh nhân của lượt khám (để kiểm tra tài khoản có quản lý hồ sơ đó, UC1.7). */
    @Transactional(readOnly = true)
    public Integer chuLuotKham(Integer maLK) {
        return tv.giaTri("SELECT MaBN FROM LuotKham WHERE MaLK = ?", maLK);
    }

    /** Bệnh nhân xem chi tiết một lần khám của chính mình hoặc người thân (chỉ hồ sơ đã hoàn tất). */
    @Transactional
    public Map<String, Object> hoSoChiTietCuaBenhNhan(Integer maLK, Integer maBN, Integer maTK) {
        Integer chuSoHuu = tv.giaTri("SELECT MaBN FROM LuotKham WHERE MaLK = ? AND TrangThai = 'HOAN_THANH'", maLK);
        if (chuSoHuu == null || !chuSoHuu.equals(maBN)) {
            throw new KhongTimThay("Không tìm thấy hồ sơ khám");
        }
        Map<String, Object> kq = khamBenh.hoSoDayDu(maLK, maTK);
        // Lý do bỏ qua cảnh báo dị ứng (BR35) là ghi chú chuyên môn của bác sĩ, không hiện cho bệnh nhân
        if (kq.get("HoSo") instanceof Map<?, ?> hs && hs.get("DonThuoc") instanceof List<?> don) {
            don.forEach(t -> ((Map<?, ?>) t).remove("LyDoBoQuaCanhBao"));
        }
        return kq;
    }

    /**
     * Các dãy chỉ số của bệnh nhân theo lần khám đã hoàn tất: sinh hiệu (huyết áp, mạch, nhiệt độ, cân nặng, BMI)
     * và từng chỉ số xét nghiệm, kèm khoảng tham chiếu. Mỗi dãy: Ma, Ten, Nhom, DonVi, Duoi, Tren, Diem[{NgayKham,
     * MaLK, GiaTri, GiaTri2}] (GiaTri2 = tâm trương với huyết áp). Giao diện báo chưa đủ dữ liệu khi dãy dưới 2 điểm.
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> chiSoTheoLanKham(Integer maBN) {
        Map<String, Map<String, Object>> day = new java.util.LinkedHashMap<>();
        for (Map<String, Object> r : tv.ds("""
                SELECT lk.MaLK, lk.NgayKham, hs.HuyetAp, hs.Mach, hs.NhietDo, hs.CanNang, hs.ChieuCao
                FROM LuotKham lk JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK
                WHERE lk.MaBN = ? AND lk.TrangThai = 'HOAN_THANH' AND hs.TrangThai = 'HOAN_TAT'
                ORDER BY lk.NgayKham, lk.MaLK""", maBN)) {
            if (r.get("HuyetAp") instanceof String ha && ha.matches("\\d{2,3}/\\d{2,3}")) {
                String[] p = ha.split("/");
                // Tham chiếu tâm thu 90-139, tâm trương 60-89 mmHg (từ 140/90 là tăng huyết áp)
                them(day, "HUYET_AP", "Huyết áp", "Sinh hiệu", "mmHg", 90, 139, r, new BigDecimal(p[0]), new BigDecimal(p[1]));
            }
            if (r.get("Mach") instanceof Number m) {
                them(day, "MACH", "Mạch", "Sinh hiệu", "lần/phút", 60, 100, r, BigDecimal.valueOf(m.longValue()), null);
            }
            if (r.get("NhietDo") instanceof BigDecimal t) {
                them(day, "NHIET_DO", "Nhiệt độ", "Sinh hiệu", "°C", 36, 37.5, r, t, null);
            }
            if (r.get("CanNang") instanceof BigDecimal kg) {
                them(day, "CAN_NANG", "Cân nặng", "Sinh hiệu", "kg", null, null, r, kg, null);
                if (r.get("ChieuCao") instanceof BigDecimal cm && cm.signum() > 0) {
                    BigDecimal m = cm.divide(BigDecimal.valueOf(100));
                    // BMI người châu Á (WHO): bình thường 18,5-22,9
                    them(day, "BMI", "Chỉ số khối cơ thể (BMI)", "Sinh hiệu", "kg/m²", 18.5, 22.9, r,
                            kg.divide(m.multiply(m), 1, java.math.RoundingMode.HALF_UP), null);
                }
            }
        }
        for (Map<String, Object> r : tv.ds("""
                SELECT ms.MaChiSo, ms.TenChiSo, ms.DonVi, ms.GioiHanDuoi, ms.GioiHanTren, dv.TenDV, kq.GiaTri,
                       lk.MaLK, lk.NgayKham
                FROM KetQuaChiSo kq JOIN MauChiSo ms ON ms.MaChiSo = kq.MaChiSo JOIN DichVu dv ON dv.MaDV = ms.MaDV
                JOIN KetQuaCLS k ON k.MaKQ = kq.MaKQ JOIN PhieuChiDinh p ON p.MaPCD = k.MaPCD
                JOIN LuotKham lk ON lk.MaLK = p.MaLK
                WHERE lk.MaBN = ? AND lk.TrangThai = 'HOAN_THANH'
                ORDER BY dv.TenDV, ms.ThuTu, lk.NgayKham, lk.MaLK""", maBN)) {
            Number duoi = (Number) r.get("GioiHanDuoi");
            Number tren = (Number) r.get("GioiHanTren");
            them(day, "XN_" + r.get("MaChiSo"), (String) r.get("TenChiSo"), "Xét nghiệm: " + r.get("TenDV"),
                    (String) r.get("DonVi"), duoi, tren, r, (BigDecimal) r.get("GiaTri"), null);
        }
        return new ArrayList<>(day.values());
    }

    @SuppressWarnings("unchecked")
    private static void them(Map<String, Map<String, Object>> day, String ma, String ten, String nhom, String donVi,
                             Number duoi, Number tren, Map<String, Object> luot, BigDecimal giaTri, BigDecimal giaTri2) {
        Map<String, Object> d = day.computeIfAbsent(ma, k -> {
            Map<String, Object> m = new java.util.LinkedHashMap<>();
            m.put("Ma", ma);
            m.put("Ten", ten);
            m.put("Nhom", nhom);
            m.put("DonVi", donVi);
            m.put("Duoi", duoi);
            m.put("Tren", tren);
            if ("HUYET_AP".equals(ma)) {
                m.put("Duoi2", 60);
                m.put("Tren2", 89);
            }
            m.put("Diem", new ArrayList<Map<String, Object>>());
            return m;
        });
        Map<String, Object> diem = new java.util.LinkedHashMap<>();
        diem.put("NgayKham", luot.get("NgayKham"));
        diem.put("MaLK", luot.get("MaLK"));
        diem.put("GiaTri", giaTri);
        if (giaTri2 != null) {
            diem.put("GiaTri2", giaTri2);
        }
        ((List<Map<String, Object>>) d.get("Diem")).add(diem);
    }
}
