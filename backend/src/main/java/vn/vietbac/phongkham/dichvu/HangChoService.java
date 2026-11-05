package vn.vietbac.phongkham.dichvu;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/**
 * Hàng chờ nhìn từ phía bệnh nhân và màn hình sảnh:
 * UC6.8 theo dõi lượt khám hôm nay, UC7.9 màn hình gọi số (BR38), UC6.7 tự check-in bằng mã QR ở sảnh (BR37).
 * Giao diện tự tải lại theo chu kỳ ngắn thay cho kết nối thời gian thực.
 */
@Service
public class HangChoService {

    /** BR37: mã QR làm mới mỗi 60 giây; nhận cả mã của phút trước để người quét đúng lúc đổi mã không bị từ chối. */
    static final long GIAY_MOI_MA = 60;
    static final int PHUT_TRUOC_GIO_HEN = 60;
    static final int PHUT_SAU_GIO_HEN = 30;
    /** Số kế tiếp hiện trên màn hình gọi số cho mỗi phòng. */
    static final int SO_KE_TIEP = 3;
    private static final List<String> DANG_CHO = List.of("DA_CHECK_IN", "DA_CO_KET_QUA");

    // Khóa ký mã QR sinh lại mỗi lần khởi động: mã chỉ sống 2 phút nên không cần lưu
    private final byte[] khoaQr = new byte[32];

    private final TruyVan tv;
    private final DongHo dongHo;
    private final NguoiThanService nguoiThan;
    private final TiepDonService tiepDon;
    private final NhatKyService nhatKy;

    public HangChoService(TruyVan tv, DongHo dongHo, NguoiThanService nguoiThan, TiepDonService tiepDon,
                          NhatKyService nhatKy) {
        this.tv = tv;
        this.dongHo = dongHo;
        this.nguoiThan = nguoiThan;
        this.tiepDon = tiepDon;
        this.nhatKy = nhatKy;
        new SecureRandom().nextBytes(khoaQr);
    }

    // ================= UC6.8: theo dõi lượt khám hôm nay =================

    /**
     * Lượt khám hôm nay đã check-in của bản thân và người thân: phòng, số của mình, số đang khám, số người đứng trước,
     * chờ dự kiến, giờ dự kiến vào khám; đang làm cận lâm sàng thì kèm lộ trình gợi ý (UC15.5).
     */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> luotHomNay(NguoiDung nd) {
        List<Map<String, Object>> ds = tv.ds("""
                SELECT lk.MaLK, lk.MaLichHen, lk.MaBN, bn.HoTen, lk.MaBS, bs.HoTen AS BacSi, lk.TrangThai, lk.SoThuTu,
                       lk.ThuTuHangCho, lk.ThoiGianChoDuKien, lk.GioDuKienVaoKham, kg.GioBatDau, p.MaSoPhong, p.TenPhong
                FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                JOIN KhungGio kg ON kg.MaKG = lk.MaKG JOIN CaLamViec ca ON ca.MaCa = kg.MaCa
                JOIN Phong p ON p.MaPhong = ca.MaPhong
                WHERE lk.MaBN IN (?) AND lk.NgayKham = ?
                  AND lk.TrangThai IN ('DA_CHECK_IN','DANG_KHAM','CHO_CLS','DA_CO_KET_QUA')
                ORDER BY kg.GioBatDau""", nguoiThan.quanLy(nd), dongHo.homNay());
        for (Map<String, Object> lk : ds) {
            Integer maBS = (Integer) lk.get("MaBS");
            lk.put("SoDangKham", tv.giaTri("""
                    SELECT SoThuTu FROM LuotKham WHERE MaBS = ? AND NgayKham = ? AND TrangThai = 'DANG_KHAM'""",
                    maBS, dongHo.homNay()));
            lk.put("SoNguoiTruoc", DANG_CHO.contains(lk.get("TrangThai")) ? tv.dem("""
                    SELECT COUNT(*) FROM LuotKham WHERE MaBS = ? AND NgayKham = ? AND TrangThai IN (?)
                      AND ThuTuHangCho < ?""", maBS, dongHo.homNay(), DANG_CHO, lk.get("ThuTuHangCho")) : null);
            lk.remove("ThuTuHangCho");
            lk.put("LoTrinhCls", "CHO_CLS".equals(lk.get("TrangThai")) ? tv.ds("""
                    SELECT p.MaPCD, dv.TenDV, ph.MaSoPhong, ph.TenPhong, p.TrangThai, p.ThuTuGoiY, p.ThoiGianChoDuKien
                    FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV JOIN Phong ph ON ph.MaPhong = p.MaPhong
                    WHERE p.MaLK = ? AND p.TrangThai <> 'DA_HUY'
                    ORDER BY FIELD(p.TrangThai, 'DANG_THUC_HIEN', 'CHO_THUC_HIEN', 'CHO_THANH_TOAN', 'CO_KET_QUA'),
                             p.ThuTuGoiY, p.MaPCD""", lk.get("MaLK")) : List.of());
        }
        return ds;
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
     * Màn hình một tầng: mỗi phòng có số đang gọi và các số kế tiếp (chỉ số thứ tự và tên viết tắt – BR38), các lượt gọi
     * mới sau sauMaGoi để đọc lần lượt, và mã QR check-in nếu tầng có sảnh hoặc quầy tiếp đón (BR37).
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
            dsPhong.add("KHAM_BENH".equals(p.get("LoaiPhong")) ? phongKham(p, bayGio) : phongCls(p, bayGio));
        }
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("Tang", tang);
        kq.put("Phong", dsPhong);
        kq.put("LuotGoi", tv.ds("""
                SELECT g.MaGoi, g.SoThuTu, g.TenVietTat, g.ThoiDiem, p.MaSoPhong, p.TenPhong
                FROM LuotGoiSo g JOIN Phong p ON p.MaPhong = g.MaPhong
                WHERE p.MaTang = ? AND g.MaGoi > ? AND g.ThoiDiem >= ? ORDER BY g.MaGoi""",
                maTang, sauMaGoi == null ? 0 : sauMaGoi, bayGio.minusMinutes(10)));
        boolean coSanh = tv.dem("""
                SELECT COUNT(*) FROM DiemNut WHERE MaTang = ? AND LoaiDiem IN ('SANH', 'QUAY_TIEP_DON')""", maTang) > 0;
        kq.put("MaQr", coSanh ? maQr(bayGio, 0) : null);
        kq.put("GiayLamMoiQr", GIAY_MOI_MA - (giayEpoch(bayGio) % GIAY_MOI_MA));
        return kq;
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

    // ================= UC6.7: tự check-in bằng mã QR (BR37) =================

    /** Lượt khám hôm nay chờ check-in của bản thân và người thân, kèm được tự check-in hay lý do phải ra quầy. */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsTuCheckIn(NguoiDung nd, String ma) {
        kiemTraMa(ma);
        List<Map<String, Object>> ds = tv.ds("""
                SELECT lk.MaLK, lk.MaLichHen, lk.MaBN, bn.HoTen, bs.HoTen AS BacSi, ck.TenCK, kg.GioBatDau, lk.TrangThai,
                       lk.TrieuChungSoBo, p.MaSoPhong, bn.NgaySinh, bn.GioiTinh, bn.SDT, bn.DiaChi, bn.DiUng
                FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                JOIN CaLamViec ca ON ca.MaCa = kg.MaCa JOIN Phong p ON p.MaPhong = ca.MaPhong
                WHERE lk.MaBN IN (?) AND lk.NgayKham = ? AND lk.TrangThai IN ('DA_XAC_NHAN', 'VANG_MAT')
                ORDER BY kg.GioBatDau""", nguoiThan.quanLy(nd), dongHo.homNay());
        for (Map<String, Object> lk : ds) {
            String lyDo = lyDoKhongTuCheckIn(lk);
            lk.put("DuocCheckIn", lyDo == null);
            lk.put("LyDo", lyDo);
        }
        return ds;
    }

    /**
     * Bệnh nhân quét mã QR ở sảnh, xác nhận thông tin, cập nhật triệu chứng rồi check-in (không dùng thẻ BHYT). Cấp số,
     * xếp hàng chờ như check-in tại quầy (BR28); trả về số thứ tự và lượt khám để chuyển sang màn hình theo dõi.
     */
    @Transactional
    public Map<String, Object> tuCheckIn(NguoiDung nd, Integer maLK, String ma, String trieuChung) {
        kiemTraMa(ma);
        Map<String, Object> lk = tv.mot("""
                SELECT lk.MaLK, lk.MaBN, lk.TrangThai, kg.GioBatDau FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                WHERE lk.MaLK = ? AND lk.NgayKham = ?""", maLK, dongHo.homNay());
        if (lk == null || !nguoiThan.quanLy(nd).contains((Integer) lk.get("MaBN"))) {
            throw new KhongTimThay("Không tìm thấy lịch hẹn hôm nay");
        }
        String lyDo = lyDoKhongTuCheckIn(lk);
        if (lyDo != null) {
            throw new LoiNghiepVu(lyDo);
        }
        String tc = trieuChung == null || trieuChung.isBlank() ? null : trieuChung.strip();
        if (tc != null && tc.length() > 500) {
            throw new LoiNghiepVu("Triệu chứng tối đa 500 ký tự");
        }
        if (tc != null) {
            tv.capNhat("UPDATE LuotKham SET TrieuChungSoBo = ? WHERE MaLK = ?", tc, maLK);
        }
        Map<String, Object> kq = tiepDon.checkIn(maLK, null, null, nd.maTK());
        tv.capNhat("UPDATE LuotKham SET TuCheckIn = TRUE WHERE MaLK = ?", maLK);
        nhatKy.ghi(nd.maTK(), "TU_CHECK_IN", "LuotKham", maLK, "Bệnh nhân tự check-in bằng mã QR");
        kq.put("MaLK", maLK);
        return kq;
    }

    /** BR37 và UC6.7 3b, 3c; null là được tự check-in. */
    private String lyDoKhongTuCheckIn(Map<String, Object> lk) {
        if ("VANG_MAT".equals(lk.get("TrangThai"))) {
            return "Lượt khám đã chuyển Vắng mặt. Vui lòng đến quầy tiếp đón để lễ tân đặt lịch hộ";
        }
        if (!"DA_XAC_NHAN".equals(lk.get("TrangThai"))) {
            return "Lịch hẹn đã check-in hoặc không còn hiệu lực";
        }
        Object gio = lk.get("GioBatDau");          // TruyVan trả cột TIME dạng chuỗi "HH:mm:ss"
        LocalDateTime gioHen = dongHo.homNay().atTime(gio instanceof LocalTime t ? t : LocalTime.parse(gio.toString()));
        LocalDateTime bayGio = dongHo.bayGio();
        if (bayGio.isBefore(gioHen.minusMinutes(PHUT_TRUOC_GIO_HEN))) {
            return "Chưa đến giờ check-in: mở từ " + gioHen.minusMinutes(PHUT_TRUOC_GIO_HEN).toLocalTime()
                    + " (60 phút trước giờ hẹn)";
        }
        if (bayGio.isAfter(gioHen.plusMinutes(PHUT_SAU_GIO_HEN))) {
            return "Đã quá 30 phút sau giờ hẹn, vui lòng check-in tại quầy tiếp đón";
        }
        if (tv.dem("SELECT COUNT(*) FROM LuotKham WHERE MaBN = ? AND TrangThai = 'HOAN_THANH'", lk.get("MaBN")) == 0) {
            return "Lần khám đầu tiên tại phòng khám cần check-in tại quầy để lễ tân đối chiếu giấy tờ";
        }
        return null;
    }

    private void kiemTraMa(String ma) {
        LocalDateTime bayGio = dongHo.bayGio();
        if (ma == null || !(bang(ma, maQr(bayGio, 0)) || bang(ma, maQr(bayGio, -1)))) {
            throw new LoiNghiepVu("Mã QR đã hết hiệu lực, vui lòng quét lại mã mới trên màn hình tại sảnh");
        }
    }

    /** Mã của khoảng 60 giây chứa bayGio (lech = -1: khoảng trước); HMAC nên không đoán được mã kế tiếp. */
    String maQr(LocalDateTime bayGio, int lech) {
        long khoang = giayEpoch(bayGio) / GIAY_MOI_MA + lech;
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(khoaQr, "HmacSHA256"));
            byte[] h = mac.doFinal(("check-in:" + khoang).getBytes(StandardCharsets.UTF_8));
            return Base64.getUrlEncoder().withoutPadding().encodeToString(h).substring(0, 16);
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException("Không tạo được mã QR check-in", e);
        }
    }

    private static long giayEpoch(LocalDateTime t) {
        return t.atZone(ZoneId.systemDefault()).toEpochSecond();
    }

    private static boolean bang(String a, String b) {
        return MessageDigest.isEqual(a.getBytes(StandardCharsets.UTF_8), b.getBytes(StandardCharsets.UTF_8));
    }
}
