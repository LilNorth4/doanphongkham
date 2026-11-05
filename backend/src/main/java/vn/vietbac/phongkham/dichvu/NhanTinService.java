package vn.vietbac.phongkham.dichvu;

import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.temporal.TemporalAdjusters;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.PhanTichCamXuc;
import vn.vietbac.phongkham.chung.TruyVan;

/**
 * UC13.11, UC7.14: đặt lịch qua tin nhắn Zalo / Messenger. Tin nhắn đến được lưu theo hội thoại; hệ thống bóc tách họ tên,
 * số điện thoại, chuyên khoa, ngày muốn khám thành yêu cầu đặt lịch, tự trả lời hỏi thêm phần còn thiếu. Lễ tân xử lý
 * trong hộp thư: đặt lịch (kênh TIN_NHAN, BR23 xác nhận ngay) rồi hệ thống báo lại mã lịch hẹn, hoặc đóng yêu cầu.
 * <p>
 * Ghi chú phát triển: chưa kết nối API gửi tin của Zalo OA / Messenger, tin trả lời được lưu trong hội thoại; cổng nhận
 * tin (webhook) đã sẵn để nối khi có tài khoản Zalo OA / trang Facebook.
 */
@Service
public class NhanTinService {

    public static final List<String> KENH = List.of("ZALO", "MESSENGER");
    private static final DateTimeFormatter NGAY = DateTimeFormatter.ofPattern("dd/MM/yyyy");

    /** SĐT viết liền hoặc ngăn bằng khoảng trắng, dấu chấm, gạch ngang: 0912345678, 0912.345.678, 0908-123-456, +84 912 345 678. */
    private static final Pattern SDT = Pattern.compile("(?<!\\d)(?:\\+84|84|0)\\s?(\\d{2,3})[\\s.\\-]?(\\d{3})[\\s.\\-]?(\\d{3,4})(?!\\d)");
    /** "tên (tôi) là X", "tôi là X"; khách hay nhắn không dấu nên nhận cả "ten toi la X". Họ tên viết hoa chữ cái đầu. */
    private static final Pattern TEN = Pattern.compile(
            "(?:[tT][eê]n\\s+(?:(?:t[oô]i|em|m[iì]nh|ch[aá]u|con)\\s+)?(?:l[aà]\\s+)?|(?:[tT][oô]i|[eE]m|[mM][iì]nh|[cC]h[aá]u)\\s+l[aà]\\s+)"
                    + "(\\p{Lu}\\p{Ll}*(?:\\s+\\p{Lu}\\p{Ll}*){1,4})", Pattern.UNICODE_CHARACTER_CLASS);
    private static final Pattern NGAY_SO = Pattern.compile("(?<!\\d)(\\d{1,2})[/\\-.](\\d{1,2})(?:[/\\-.](\\d{2,4}))?(?!\\d)");
    private static final Pattern THU = Pattern.compile(" (thu ([2-7]|hai|ba|tu|nam|sau|bay)|chu nhat) ");
    /** Cụm từ cho thấy khách muốn đặt lịch (không dùng "khám" đứng riêng: "chào phòng khám" không phải đặt lịch). */
    private static final List<String> Y_DINH = List.of("dat lich", "dat hen", "hen kham", "lich kham", "book", "muon kham",
            "dang ky kham", "di kham", "can kham", "kham benh", "kham cho", "cho kham", "lay lich");
    /** Cách gọi khác của chuyên khoa (đã bỏ dấu) -> tên chuyên khoa trong danh mục (đã bỏ dấu). */
    private static final Map<String, String> BI_DANH = Map.of("tre em", "nhi", "kham nhi", "nhi", "noi khoa", "noi tong quat",
            "kham noi", "noi tong quat", "tai mui", "tai mui hong", "hong", "tai mui hong", "da day", "tieu hoa",
            "ngoai da", "da lieu");

    /** Thông tin bóc từ tin nhắn; trường null là chưa nhận ra. */
    public record ThongTin(String hoTen, String sdt, Integer maCK, LocalDate ngay) {
    }

    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final TruyVan tv;
    private final DongHo dongHo;

    public NhanTinService(ThongBaoService thongBao, NhatKyService nhatKy, TruyVan tv, DongHo dongHo) {
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    // ================= Tin nhắn đến (UC13.11) =================

    /** Lưu tin nhắn của khách, cập nhật / tạo yêu cầu đặt lịch, trả về câu trả lời tự động đã lưu. */
    @Transactional
    public Map<String, Object> nhanTin(String kenh, String maNguoiDung, String tenHienThi, String noiDung) {
        if (!KENH.contains(kenh)) {
            throw new LoiNghiepVu("Kênh nhắn tin không hợp lệ (ZALO, MESSENGER)");
        }
        String ma = maNguoiDung == null ? "" : maNguoiDung.strip();
        String nd = noiDung == null ? "" : noiDung.strip();
        if (ma.isEmpty() || ma.length() > 100 || nd.isEmpty()) {
            throw new LoiNghiepVu("Thiếu mã người dùng hoặc nội dung tin nhắn");
        }
        if (nd.length() > 2000) {
            nd = nd.substring(0, 2000);
        }
        LocalDateTime bayGio = dongHo.bayGio();
        Integer maHT = tv.giaTri("SELECT MaHT FROM HoiThoai WHERE KenhNhanTin = ? AND MaNguoiDungNenTang = ? FOR UPDATE", kenh, ma);
        if (maHT == null) {
            tv.capNhat("""
                    INSERT INTO HoiThoai (LoaiHoiThoai, KenhNhanTin, MaNguoiDungNenTang, TenHienThi, ThoiDiemBatDau, CapNhatCuoi)
                    VALUES ('NHAN_TIN', ?, ?, ?, ?, ?)""", kenh, ma, gioiHan(tenHienThi, 100), bayGio, bayGio);
            maHT = ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
        } else {
            tv.capNhat("UPDATE HoiThoai SET CapNhatCuoi = ? WHERE MaHT = ?", bayGio, maHT);
        }
        luuTin(maHT, "NGUOI_DUNG", nd, bayGio);

        Map<String, Object> yc = tv.mot("SELECT * FROM YeuCauDatLich WHERE MaHT = ? AND TrangThai = 'CHO_XU_LY' FOR UPDATE", maHT);
        ThongTin tt = boc(nd, dongHo.homNay());
        String traLoi;
        Integer maYC = null;
        if (yc == null && !coYDinhDatLich(nd, tt)) {
            traLoi = "Phòng khám Đa khoa Việt Bắc xin chào! Để đặt lịch khám, anh/chị vui lòng nhắn họ tên, số điện thoại, "
                    + "chuyên khoa và ngày muốn khám. Lễ tân sẽ gọi lại xác nhận giờ khám.";
        } else {
            if (yc == null) {
                tv.capNhat("""
                        INSERT INTO YeuCauDatLich (MaHT, HoTen, SDT, MaCK, TrieuChung, NgayMongMuon, ThoiDiemTao)
                        VALUES (?, ?, ?, ?, ?, ?, ?)""", maHT, tt.hoTen(), tt.sdt(), tt.maCK(), gioiHan(nd, 500), tt.ngay(), bayGio);
                maYC = ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
                thongBao.vaiTro("LE_TAN", "LICH_HEN", "Yêu cầu đặt lịch qua " + tenKenh(kenh),
                        (tt.hoTen() != null ? tt.hoTen() : gioiHan(tenHienThi, 100) != null ? tenHienThi : "Khách") + ": "
                                + gioiHan(nd, 120), "YEU_CAU_DAT_LICH", maYC);
            } else {
                // Tin nhắn sau bổ sung phần còn thiếu, không ghi đè thông tin đã có; nội dung nối thêm vào triệu chứng
                maYC = (Integer) yc.get("MaYC");
                String trieuChung = yc.get("TrieuChung") == null ? nd : yc.get("TrieuChung") + " | " + nd;
                tv.capNhat("""
                        UPDATE YeuCauDatLich SET HoTen = COALESCE(HoTen, ?), SDT = COALESCE(SDT, ?), MaCK = COALESCE(MaCK, ?),
                               NgayMongMuon = COALESCE(NgayMongMuon, ?), TrieuChung = ? WHERE MaYC = ?""",
                        tt.hoTen(), tt.sdt(), tt.maCK(), tt.ngay(), gioiHan(trieuChung, 500), maYC);
            }
            Map<String, Object> moi = tv.mot("""
                    SELECT yc.HoTen, yc.SDT, yc.NgayMongMuon, ck.TenCK FROM YeuCauDatLich yc
                    LEFT JOIN ChuyenKhoa ck ON ck.MaCK = yc.MaCK WHERE yc.MaYC = ?""", maYC);
            traLoi = cauTraLoi(moi);
        }
        luuTin(maHT, "HE_THONG", traLoi, bayGio);
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("ma_ht", maHT);
        kq.put("ma_yc", maYC);
        kq.put("tra_loi", traLoi);
        return kq;
    }

    private static boolean coYDinhDatLich(String noiDung, ThongTin tt) {
        String t = PhanTichCamXuc.boDau(noiDung);
        return tt.sdt() != null || Y_DINH.stream().anyMatch(k -> t.contains(" " + k + " "));
    }

    private static String cauTraLoi(Map<String, Object> yc) {
        List<String> thieu = new ArrayList<>();
        if (yc.get("HoTen") == null) {
            thieu.add("họ tên người khám");
        }
        if (yc.get("SDT") == null) {
            thieu.add("số điện thoại");
        }
        if (yc.get("TenCK") == null) {
            thieu.add("chuyên khoa (Nội, Nhi, Tai Mũi Họng, Da liễu, Tiêu hóa)");
        }
        if (yc.get("NgayMongMuon") == null) {
            thieu.add("ngày muốn khám");
        }
        if (yc.get("HoTen") == null || yc.get("SDT") == null) {
            return "Phòng khám đã ghi nhận yêu cầu đặt lịch. Anh/chị vui lòng nhắn thêm: " + String.join(", ", thieu) + ".";
        }
        return "Phòng khám đã nhận yêu cầu đặt lịch của " + yc.get("HoTen")
                + (yc.get("TenCK") != null ? ", khám " + yc.get("TenCK") : "")
                + (yc.get("NgayMongMuon") instanceof LocalDate n ? ", ngày " + n.format(NGAY) : "")
                + ". Lễ tân sẽ gọi lại số " + yc.get("SDT") + " để xác nhận giờ khám."
                + (thieu.isEmpty() ? "" : " Anh/chị có thể nhắn thêm " + String.join(", ", thieu) + " để đặt nhanh hơn.");
    }

    /** Bóc họ tên, SĐT, chuyên khoa, ngày muốn khám từ một tin nhắn (luật, không cần dịch vụ ngoài). */
    public ThongTin boc(String noiDung, LocalDate homNay) {
        String sdt = null;
        Matcher m = SDT.matcher(noiDung);
        if (m.find()) {
            sdt = "0" + m.group(1) + m.group(2) + m.group(3);
            if (sdt.length() != 10) {
                sdt = null;
            }
        }
        Matcher t = TEN.matcher(noiDung);
        String hoTen = t.find() ? t.group(1).strip() : null;
        return new ThongTin(hoTen, sdt, chuyenKhoa(noiDung), ngay(noiDung, homNay));
    }

    private Integer chuyenKhoa(String noiDung) {
        String t = PhanTichCamXuc.boDau(noiDung);
        String khop = BI_DANH.entrySet().stream().filter(e -> t.contains(" " + e.getKey() + " ")).map(Map.Entry::getValue)
                .findFirst().orElse(null);
        for (Map<String, Object> ck : tv.ds("SELECT MaCK, TenCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG' ORDER BY CHAR_LENGTH(TenCK) DESC")) {
            String ten = PhanTichCamXuc.boDau((String) ck.get("TenCK")).strip();
            if (ten.equals(khop) || t.contains(" " + ten + " ")) {
                return (Integer) ck.get("MaCK");
            }
        }
        return null;
    }

    static LocalDate ngay(String noiDung, LocalDate homNay) {
        String t = PhanTichCamXuc.boDau(noiDung);
        Matcher m = NGAY_SO.matcher(noiDung);
        while (m.find()) {
            try {
                int nam = m.group(3) == null ? homNay.getYear() : Integer.parseInt(m.group(3));
                LocalDate d = LocalDate.of(nam < 100 ? 2000 + nam : nam, Integer.parseInt(m.group(2)), Integer.parseInt(m.group(1)));
                return m.group(3) == null && d.isBefore(homNay) ? d.plusYears(1) : d;
            } catch (RuntimeException e) {
                // Không phải ngày (VD 5/50 viên), thử cụm tiếp theo
            }
        }
        if (t.contains(" hom nay ") || t.contains(" chieu nay ") || t.contains(" sang nay ")) {
            return homNay;
        }
        if (t.contains(" ngay kia ")) {
            return homNay.plusDays(2);
        }
        // Không bắt "mai" đứng riêng: dễ nhầm với tên (VD Nguyễn Thị Mai)
        if (t.contains(" ngay mai ") || t.contains(" sang mai ") || t.contains(" chieu mai ")) {
            return homNay.plusDays(1);
        }
        Matcher th = THU.matcher(t);
        if (th.find()) {
            DayOfWeek thu = switch (th.group(2) == null ? "cn" : th.group(2)) {
                case "2", "hai" -> DayOfWeek.MONDAY;
                case "3", "ba" -> DayOfWeek.TUESDAY;
                case "4", "tu" -> DayOfWeek.WEDNESDAY;
                case "5", "nam" -> DayOfWeek.THURSDAY;
                case "6", "sau" -> DayOfWeek.FRIDAY;
                case "7", "bay" -> DayOfWeek.SATURDAY;
                default -> DayOfWeek.SUNDAY;
            };
            return homNay.with(TemporalAdjusters.next(thu));
        }
        return null;
    }

    // ================= Hộp thư đặt lịch của lễ tân (UC7.14) =================

    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsYeuCau(String trangThai) {
        boolean daXuLy = "DA_XU_LY".equals(trangThai);
        return tv.ds("""
                SELECT yc.MaYC, yc.HoTen, yc.SDT, yc.MaCK, ck.TenCK, yc.TrieuChung, yc.NgayMongMuon, yc.TrangThai,
                       yc.ThoiDiemTao, yc.ThoiDiemXuLy, yc.GhiChuXuLy, yc.MaLK, lk.MaLichHen, nv.HoTen AS LeTan,
                       ht.KenhNhanTin, ht.TenHienThi, ht.CapNhatCuoi,
                       (SELECT tn.NoiDung FROM TinNhan tn WHERE tn.MaHT = ht.MaHT ORDER BY tn.MaTN DESC LIMIT 1) AS TinCuoi
                FROM YeuCauDatLich yc JOIN HoiThoai ht ON ht.MaHT = yc.MaHT LEFT JOIN ChuyenKhoa ck ON ck.MaCK = yc.MaCK
                LEFT JOIN LuotKham lk ON lk.MaLK = yc.MaLK LEFT JOIN NhanVien nv ON nv.MaNV = yc.MaLeTanXuLy
                WHERE yc.TrangThai = ? ORDER BY\s""" + (daXuLy ? "yc.ThoiDiemXuLy DESC LIMIT 100" : "ht.CapNhatCuoi DESC"),
                daXuLy ? "DA_XU_LY" : "CHO_XU_LY");
    }

    @Transactional(readOnly = true)
    public long soCho() {
        return tv.dem("SELECT COUNT(*) FROM YeuCauDatLich WHERE TrangThai = 'CHO_XU_LY'");
    }

    @Transactional(readOnly = true)
    public Map<String, Object> chiTiet(Integer maYC) {
        Map<String, Object> yc = dsYeuCauMot(maYC);
        yc.put("TinNhan", tv.ds("SELECT MaTN, NguoiGui, NoiDung, ThoiGian FROM TinNhan WHERE MaHT = ? ORDER BY MaTN", yc.get("MaHT")));
        return yc;
    }

    private Map<String, Object> dsYeuCauMot(Integer maYC) {
        Map<String, Object> yc = tv.mot("""
                SELECT yc.MaYC, yc.MaHT, yc.HoTen, yc.SDT, yc.MaCK, ck.TenCK, yc.TrieuChung, yc.NgayMongMuon, yc.TrangThai,
                       yc.ThoiDiemTao, yc.ThoiDiemXuLy, yc.GhiChuXuLy, yc.MaLK, lk.MaLichHen, nv.HoTen AS LeTan,
                       ht.KenhNhanTin, ht.TenHienThi
                FROM YeuCauDatLich yc JOIN HoiThoai ht ON ht.MaHT = yc.MaHT LEFT JOIN ChuyenKhoa ck ON ck.MaCK = yc.MaCK
                LEFT JOIN LuotKham lk ON lk.MaLK = yc.MaLK LEFT JOIN NhanVien nv ON nv.MaNV = yc.MaLeTanXuLy
                WHERE yc.MaYC = ?""", maYC);
        if (yc == null) {
            throw new KhongTimThay("Không tìm thấy yêu cầu đặt lịch");
        }
        return yc;
    }

    /** Lễ tân nhắn lại cho khách (lưu vào hội thoại; gửi qua Zalo / Messenger khi đã kết nối cổng thật). */
    @Transactional
    public Map<String, Object> traLoi(Integer maYC, String noiDung, Integer maTK) {
        String nd = noiDung == null ? "" : noiDung.strip();
        if (nd.isEmpty() || nd.length() > 1000) {
            throw new LoiNghiepVu("Nội dung trả lời không được trống, tối đa 1000 ký tự");
        }
        Map<String, Object> yc = dsYeuCauMot(maYC);
        LocalDateTime bayGio = dongHo.bayGio();
        luuTin((Integer) yc.get("MaHT"), "LE_TAN", nd, bayGio);
        tv.capNhat("UPDATE HoiThoai SET CapNhatCuoi = ? WHERE MaHT = ?", bayGio, yc.get("MaHT"));
        nhatKy.ghi(maTK, "TRA_LOI_TIN_NHAN", "YeuCauDatLich", maYC, gioiHan(nd, 200));
        return chiTiet(maYC);
    }

    /** Đóng yêu cầu không đặt lịch (khách đổi ý, không liên lạc được...). */
    @Transactional
    public Map<String, Object> dong(Integer maYC, String lyDo, Integer maNV, Integer maTK) {
        String ly = lyDo == null ? "" : lyDo.strip();
        if (ly.isEmpty() || ly.length() > 255) {
            throw new LoiNghiepVu("Vui lòng nhập lý do đóng yêu cầu (tối đa 255 ký tự)");
        }
        Map<String, Object> yc = dsYeuCauMot(maYC);
        if (!"CHO_XU_LY".equals(yc.get("TrangThai"))) {
            throw new LoiNghiepVu("Yêu cầu đã được xử lý");
        }
        tv.capNhat("""
                UPDATE YeuCauDatLich SET TrangThai = 'DA_XU_LY', MaLeTanXuLy = ?, ThoiDiemXuLy = ?, GhiChuXuLy = ? WHERE MaYC = ?""",
                maNV, dongHo.bayGio(), ly, maYC);
        nhatKy.ghi(maTK, "DONG_YEU_CAU_DAT_LICH", "YeuCauDatLich", maYC, ly);
        return chiTiet(maYC);
    }

    /** Lễ tân đã đặt lịch cho yêu cầu (kênh TIN_NHAN): gắn lượt khám, nhắn lại cho khách mã lịch hẹn và giờ khám. */
    @Transactional
    public void ganLichHen(Integer maYC, Integer maLK, Integer maNV, Integer maTK) {
        Map<String, Object> yc = tv.mot("SELECT MaYC, MaHT, TrangThai FROM YeuCauDatLich WHERE MaYC = ? FOR UPDATE", maYC);
        if (yc == null) {
            throw new KhongTimThay("Không tìm thấy yêu cầu đặt lịch");
        }
        if (!"CHO_XU_LY".equals(yc.get("TrangThai"))) {
            throw new LoiNghiepVu("Yêu cầu đặt lịch đã được xử lý");
        }
        Map<String, Object> lk = tv.mot("""
                SELECT lk.MaLichHen, kg.NgayKham, kg.GioBatDau, bs.HoTen AS BacSi, p.MaSoPhong
                FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                LEFT JOIN CaLamViec ca ON ca.MaCa = kg.MaCa LEFT JOIN Phong p ON p.MaPhong = ca.MaPhong
                WHERE lk.MaLK = ?""", maLK);
        LocalDateTime bayGio = dongHo.bayGio();
        tv.capNhat("""
                UPDATE YeuCauDatLich SET TrangThai = 'DA_XU_LY', MaLK = ?, MaLeTanXuLy = ?, ThoiDiemXuLy = ?,
                       GhiChuXuLy = 'Đã đặt lịch' WHERE MaYC = ?""", maLK, maNV, bayGio, maYC);
        luuTin((Integer) yc.get("MaHT"), "HE_THONG", "Phòng khám đã đặt lịch khám cho anh/chị lúc " + lk.get("GioBatDau")
                + " ngày " + ((LocalDate) lk.get("NgayKham")).format(NGAY) + " với " + lk.get("BacSi")
                + (lk.get("MaSoPhong") != null ? ", phòng " + lk.get("MaSoPhong") : "") + ". Mã lịch hẹn: " + lk.get("MaLichHen")
                + ". Vui lòng đến trước giờ hẹn 15 phút và mang theo thẻ BHYT (nếu có).", bayGio);
        tv.capNhat("UPDATE HoiThoai SET CapNhatCuoi = ? WHERE MaHT = ?", bayGio, yc.get("MaHT"));
        nhatKy.ghi(maTK, "DAT_LICH_TU_TIN_NHAN", "YeuCauDatLich", maYC, "Lịch hẹn " + lk.get("MaLichHen"));
    }

    /** Chế độ thử: tin nhắn của một người dùng nền tảng (trang nhắn tin thử đóng vai khách). */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> hoiThoaiThu(String kenh, String maNguoiDung) {
        return tv.ds("""
                SELECT tn.MaTN, tn.NguoiGui, tn.NoiDung, tn.ThoiGian FROM TinNhan tn JOIN HoiThoai ht ON ht.MaHT = tn.MaHT
                WHERE ht.KenhNhanTin = ? AND ht.MaNguoiDungNenTang = ? ORDER BY tn.MaTN""", kenh, maNguoiDung);
    }

    private void luuTin(Integer maHT, String nguoiGui, String noiDung, LocalDateTime luc) {
        tv.capNhat("INSERT INTO TinNhan (MaHT, NguoiGui, NoiDung, ThoiGian) VALUES (?, ?, ?, ?)", maHT, nguoiGui, noiDung, luc);
    }

    private static String tenKenh(String kenh) {
        return "ZALO".equals(kenh) ? "Zalo" : "Messenger";
    }

    private static String gioiHan(String s, int toiDa) {
        if (s == null || s.isBlank()) {
            return null;
        }
        String t = s.strip();
        return t.length() <= toiDa ? t : t.substring(0, toiDa - 1) + "…";
    }
}
