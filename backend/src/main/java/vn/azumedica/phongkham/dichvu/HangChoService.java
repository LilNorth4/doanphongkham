package vn.azumedica.phongkham.dichvu;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/**
 * Hàng chờ nhìn từ phía bệnh nhân và màn hình sảnh:
 * UC6.8 theo dõi lượt khám hôm nay, UC7.9 màn hình gọi số (BR38). Mọi bệnh nhân check-in tại quầy tiếp đón.
 * Giao diện tự tải lại theo chu kỳ ngắn thay cho kết nối thời gian thực.
 */
@Service
public class HangChoService {

    /** Số kế tiếp hiện trên màn hình gọi số cho mỗi phòng. */
    static final int SO_KE_TIEP = 3;
    private static final List<String> DANG_CHO = List.of("DA_CHECK_IN", "DA_CO_KET_QUA");

    private final TruyVan tv;
    private final DongHo dongHo;
    private final NguoiThanService nguoiThan;

    public HangChoService(TruyVan tv, DongHo dongHo, NguoiThanService nguoiThan) {
        this.tv = tv;
        this.dongHo = dongHo;
        this.nguoiThan = nguoiThan;
    }

    // ================= UC6.8: theo dõi lượt khám hôm nay =================

    /**
     * Lượt khám hôm nay đã check-in của bản thân và người thân: phòng, số của mình, số đang khám, số người đứng trước,
     * chờ dự kiến, giờ dự kiến vào khám; đang làm cận lâm sàng thì kèm lộ trình gợi ý (UC15.5).
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> luotHomNay(NguoiDung nd) {
        // Số đang khám và số người đứng trước tính ngay trong một câu (truy vấn con dùng idx_lk_hangcho)
        List<Map<String, Object>> ds = tv.ds("""
                SELECT lk.MaLK, lk.MaLichHen, lk.MaBN, bn.HoTen, lk.MaBS, bs.HoTen AS BacSi, lk.TrangThai, lk.SoThuTu,
                       lk.ThoiGianChoDuKien, lk.GioDuKienVaoKham, kg.GioBatDau, p.MaSoPhong, p.TenPhong,
                       (SELECT d.SoThuTu FROM LuotKham d
                        WHERE d.MaBS = lk.MaBS AND d.NgayKham = lk.NgayKham AND d.TrangThai = 'DANG_KHAM'
                        LIMIT 1) AS SoDangKham,
                       CASE WHEN lk.TrangThai IN (?) THEN
                         (SELECT COUNT(*) FROM LuotKham t
                          WHERE t.MaBS = lk.MaBS AND t.NgayKham = lk.NgayKham AND t.TrangThai IN (?)
                            AND t.ThuTuHangCho < lk.ThuTuHangCho) END AS SoNguoiTruoc
                FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                JOIN KhungGio kg ON kg.MaKG = lk.MaKG JOIN CaLamViec ca ON ca.MaCa = kg.MaCa
                JOIN Phong p ON p.MaPhong = ca.MaPhong
                WHERE lk.MaBN IN (?) AND lk.NgayKham = ?
                  AND lk.TrangThai IN ('DA_CHECK_IN','DANG_KHAM','CHO_CLS','DA_CO_KET_QUA')
                ORDER BY kg.GioBatDau""", DANG_CHO, DANG_CHO, nguoiThan.quanLy(nd), dongHo.homNay());
        Map<Object, List<Map<String, Object>>> loTrinh = loTrinhCls(ds.stream()
                .filter(lk -> "CHO_CLS".equals(lk.get("TrangThai"))).map(lk -> lk.get("MaLK")).toList());
        for (Map<String, Object> lk : ds) {
            lk.put("LoTrinhCls", loTrinh.getOrDefault(lk.get("MaLK"), List.of()));
        }
        return ds;
    }

    /** Lộ trình cận lâm sàng của nhiều lượt khám trong một truy vấn, nhóm theo MaLK. */
    private Map<Object, List<Map<String, Object>>> loTrinhCls(List<Object> dsMaLK) {
        if (dsMaLK.isEmpty()) {
            return Map.of();
        }
        return TruyVan.nhomTheo(tv.ds("""
                SELECT p.MaLK, p.MaPCD, dv.TenDV, ph.MaSoPhong, ph.TenPhong, p.TrangThai, p.ThuTuGoiY, p.ThoiGianChoDuKien
                FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV JOIN Phong ph ON ph.MaPhong = p.MaPhong
                WHERE p.MaLK IN (?) AND p.TrangThai <> 'DA_HUY'
                ORDER BY FIELD(p.TrangThai, 'DANG_THUC_HIEN', 'CHO_THUC_HIEN', 'CHO_THANH_TOAN', 'CO_KET_QUA'),
                         p.ThuTuGoiY, p.MaPCD""", dsMaLK), "MaLK");
    }

    // ================= UC7.9: màn hình gọi số =================

    /** Ghi một lượt gọi số (bác sĩ gọi khám, phòng cận lâm sàng gọi bệnh nhân) để màn hình đọc và làm nổi bật. */
    void ghiGoi(Integer maPhong, Integer maLK) {
        Map<String, Object> lk = tv.mot("""
                SELECT lk.SoThuTu, bn.HoTen FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN WHERE lk.MaLK = ?""",
                maLK);
        if (lk == null || maPhong == null) {
            return;
        }
        tv.capNhat("INSERT INTO LuotGoiSo (MaPhong, MaLK, SoThuTu, TenVietTat, ThoiDiem) VALUES (?, ?, ?, ?, ?)",
                maPhong, maLK, lk.get("SoThuTu"), vietTat((String) lk.get("HoTen")), dongHo.bayGio());
    }

    /**
     * Màn hình một tầng cho lễ tân: mỗi phòng có số đang gọi và các số kế tiếp (chỉ số thứ tự và tên viết tắt – BR38),
     * các lượt gọi mới sau sauMaGoi để đọc lần lượt.
     */
    @Transactional(readOnly = true)
    public Map<String, Object> manHinh(Integer maTang, Long sauMaGoi) {
        Map<String, Object> tang = tv.mot("SELECT MaTang, SoTang, TenTang FROM Tang WHERE MaTang = ?", maTang);
        if (tang == null) {
            throw new KhongTimThay("Không tìm thấy tầng");
        }
        LocalDateTime bayGio = dongHo.bayGio();
        List<Map<String, Object>> dsPhong = new ArrayList<>();
        for (Map<String, Object> p : tv.ds("""
                SELECT MaPhong, MaSoPhong, TenPhong, LoaiPhong FROM Phong
                WHERE MaTang = ? AND TrangThai = 'HOAT_DONG' ORDER BY MaSoPhong""", maTang)) {
            dsPhong.add(oPhong(p, bayGio));
        }
        return ketQua(tang, dsPhong, tv.ds(LUOT_GOI + " WHERE p.MaTang = ? AND g.MaGoi > ? AND g.ThoiDiem >= ? ORDER BY g.MaGoi",
                maTang, sauMaGoi == null ? 0 : sauMaGoi, bayGio.minusMinutes(10)));
    }

    /**
     * Màn hình gọi số của riêng phòng bác sĩ đang làm: bác sĩ khám lấy phòng theo ca hôm nay (ca đang làm trước),
     * bác sĩ cận lâm sàng lấy phòng được phân công (BR11).
     */
    @Transactional(readOnly = true)
    public Map<String, Object> manHinhPhongCuaToi(NguoiDung nd, Long sauMaGoi) {
        LocalDateTime bayGio = dongHo.bayGio();
        Object maPhong = null;
        if (nd.maNV() != null && nd.co("KHAM.THUC_HIEN")) {
            maPhong = tv.giaTri("""
                    SELECT MaPhong FROM CaLamViec WHERE MaBS = ? AND NgayLam = ? ORDER BY CaLam = ? DESC""",
                    nd.maNV(), bayGio.toLocalDate(), bayGio.getHour() < 12 ? "SANG" : "CHIEU");
        }
        if (maPhong == null && nd.maNV() != null && nd.co("CLS.THUC_HIEN")) {
            maPhong = tv.giaTri("SELECT MaPhongPhuTrach FROM NhanVien WHERE MaNV = ?", nd.maNV());
        }
        if (maPhong == null) {
            throw new LoiNghiepVu("Hôm nay bạn chưa có ca làm việc hoặc chưa được phân công phòng");
        }
        Map<String, Object> p = tv.mot("SELECT MaPhong, MaSoPhong, TenPhong, LoaiPhong, MaTang FROM Phong WHERE MaPhong = ?",
                maPhong);
        Map<String, Object> tang = tv.mot("SELECT MaTang, SoTang, TenTang FROM Tang WHERE MaTang = ?", p.remove("MaTang"));
        return ketQua(tang, List.of(oPhong(p, bayGio)),
                tv.ds(LUOT_GOI + " WHERE g.MaPhong = ? AND g.MaGoi > ? AND g.ThoiDiem >= ? ORDER BY g.MaGoi",
                        maPhong, sauMaGoi == null ? 0 : sauMaGoi, bayGio.minusMinutes(10)));
    }

    private static final String LUOT_GOI = """
            SELECT g.MaGoi, g.SoThuTu, g.TenVietTat, g.ThoiDiem, p.MaSoPhong, p.TenPhong
            FROM LuotGoiSo g JOIN Phong p ON p.MaPhong = g.MaPhong""";

    private static Map<String, Object> ketQua(Map<String, Object> tang, List<Map<String, Object>> dsPhong,
                                              List<Map<String, Object>> luotGoi) {
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("Tang", tang);
        kq.put("Phong", dsPhong);
        kq.put("LuotGoi", luotGoi);
        return kq;
    }

    private Map<String, Object> oPhong(Map<String, Object> p, LocalDateTime bayGio) {
        return "KHAM_BENH".equals(p.get("LoaiPhong")) ? phongKham(p, bayGio) : phongCls(p, bayGio);
    }

    private Map<String, Object> phongKham(Map<String, Object> p, LocalDateTime bayGio) {
        Map<String, Object> ca = tv.mot("""
                SELECT ca.MaBS, bs.HoTen AS BacSi FROM CaLamViec ca JOIN NhanVien bs ON bs.MaNV = ca.MaBS
                WHERE ca.MaPhong = ? AND ca.NgayLam = ? ORDER BY ca.CaLam = ? DESC""",
                p.get("MaPhong"), bayGio.toLocalDate(), bayGio.getHour() < 12 ? "SANG" : "CHIEU");     // ca đang làm trước
        Map<String, Object> m = new LinkedHashMap<>(p);
        m.put("HoatDong", ca != null);
        if (ca == null) {
            return m;
        }
        m.put("BacSi", ca.get("BacSi"));
        List<Map<String, Object>> dangKham = tv.ds("""
                SELECT lk.SoThuTu, bn.HoTen FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                WHERE lk.MaBS = ? AND lk.NgayKham = ? AND lk.TrangThai = 'DANG_KHAM'""", ca.get("MaBS"), bayGio.toLocalDate());
        List<Map<String, Object>> keTiep = tv.ds("""
                SELECT lk.SoThuTu, bn.HoTen FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                WHERE lk.MaBS = ? AND lk.NgayKham = ? AND lk.TrangThai IN (?) ORDER BY lk.ThuTuHangCho""" + " LIMIT " + SO_KE_TIEP,
                ca.get("MaBS"), bayGio.toLocalDate(), DANG_CHO);
        m.put("DangGoi", dangKham.isEmpty() ? null : so(dangKham.get(0)));
        m.put("KeTiep", keTiep.stream().map(HangChoService::so).toList());
        return m;
    }

    private Map<String, Object> phongCls(Map<String, Object> p, LocalDateTime bayGio) {
        Map<String, Object> m = new LinkedHashMap<>(p);
        m.put("BacSi", tv.giaTri("""
                SELECT HoTen FROM NhanVien WHERE MaPhongPhuTrach = ? AND TrangThai = 'HOAT_DONG' ORDER BY MaNV""",
                p.get("MaPhong")));
        m.put("HoatDong", m.get("BacSi") != null);
        String chung = """
                SELECT lk.SoThuTu, bn.HoTen FROM PhieuChiDinh pc JOIN LuotKham lk ON lk.MaLK = pc.MaLK
                JOIN BenhNhan bn ON bn.MaBN = lk.MaBN WHERE pc.MaPhong = ? AND lk.NgayKham = ? AND pc.TrangThai = ?""";
        List<Map<String, Object>> dang = tv.ds(chung + " ORDER BY pc.ThoiDiemBatDau DESC",
                p.get("MaPhong"), bayGio.toLocalDate(), "DANG_THUC_HIEN");
        List<Map<String, Object>> keTiep = tv.ds(chung + " ORDER BY pc.ThoiDiemVaoHangCho LIMIT " + SO_KE_TIEP,
                p.get("MaPhong"), bayGio.toLocalDate(), "CHO_THUC_HIEN");
        m.put("DangGoi", dang.isEmpty() ? null : so(dang.get(0)));
        m.put("KeTiep", keTiep.stream().map(HangChoService::so).toList());
        return m;
    }

    private static Map<String, Object> so(Map<String, Object> r) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("SoThuTu", r.get("SoThuTu"));
        m.put("TenVietTat", vietTat((String) r.get("HoTen")));
        return m;
    }

    /** BR38: "Nguyễn Văn An" -> "N.V.A". */
    static String vietTat(String hoTen) {
        if (hoTen == null || hoTen.isBlank()) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        for (String t : hoTen.strip().split("\\s+")) {
            sb.append(sb.isEmpty() ? "" : ".").append(Character.toUpperCase(t.charAt(0)));
        }
        return sb.toString();
    }
}
