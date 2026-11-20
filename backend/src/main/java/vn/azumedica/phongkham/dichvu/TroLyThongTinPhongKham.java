package vn.azumedica.phongkham.dichvu;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

import org.springframework.stereotype.Component;

import vn.azumedica.phongkham.chung.PhanTichCamXuc;
import vn.azumedica.phongkham.chung.TroLyLuat;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * Trợ lý trả lời câu hỏi về chính phòng khám (địa chỉ, đường đi, hotline, email, Zalo/Facebook, giờ làm việc, các chuyên
 * khoa) bằng dữ liệu đang lưu trong ThongTinPhongKham và ChuyenKhoa, nên luôn đúng với thông tin quản trị viên cập nhật
 * và không để mô hình AI tự bịa. Nhận diện bằng cụm từ đặc trưng (đã bỏ dấu), không ghép từ lẻ như "phòng", "khám".
 */
@Component
public class TroLyThongTinPhongKham {

    enum ChuDe { DIA_CHI, LIEN_HE, GIO, CHUYEN_KHOA, TAT_CA }

    // Lưu ý: bỏ dấu thì "đâu" và "đau" đều thành "dau", nên không dùng "dau" đứng một mình
    private static final List<String> DIA_CHI = List.of("dia chi", "o dau", "nam o", "o cho nao", "cho nao", "duong nao",
            "chi duong", "duong di", "ban do", "google map", "vi tri", "den phong kham", "toi phong kham", "toa lac",
            "phong kham o", "co so o");
    private static final List<String> LIEN_HE = List.of("hotline", "so dien thoai", "sdt", "so dt", "goi dien", "goi cho",
            "lien he", "lien lac", "email", "mail", "zalo", "facebook", "fanpage", "messenger", "nhan tin");
    private static final List<String> GIO = List.of("gio lam viec", "lam viec", "mo cua", "dong cua", "may gio mo",
            "may gio dong", "gio mo", "gio dong", "gio kham", "kham gio nao", "lam den may gio", "chu nhat", "ngay le",
            "thu 7", "thu bay", "buoi toi", "buoi trua", "nghi trua");
    private static final List<String> CHUYEN_KHOA = List.of("cac chuyen khoa", "nhung chuyen khoa", "chuyen khoa gi",
            "co nhung khoa", "co khoa", "cac khoa", "kham nhung gi", "kham duoc gi", "kham nhung benh");
    private static final List<String> TAT_CA = List.of("thong tin phong kham", "gioi thieu phong kham", "phong kham la gi",
            "ve phong kham");

    private final TruyVan tv;

    public TroLyThongTinPhongKham(TruyVan tv) {
        this.tv = tv;
    }

    /** Câu trả lời nếu câu hỏi là về thông tin phòng khám (không kèm triệu chứng); ngược lại rỗng. */
    public Optional<String> traLoi(String cau) {
        String t = PhanTichCamXuc.boDau(cau);
        Set<ChuDe> hoi = chuDe(t);
        if (hoi.isEmpty() || TroLyLuat.phanLoai(cau, null) != null) {
            return Optional.empty();
        }
        Map<String, Object> tt = tv.mot("""
                SELECT TenPhongKham, DiaChi, Hotline, Email, GioLamViec, LinkZalo, LinkMessenger
                FROM ThongTinPhongKham WHERE Id = 1""");
        if (tt == null) {
            return Optional.empty();
        }
        boolean tatCa = hoi.contains(ChuDe.TAT_CA);
        List<String> dong = new ArrayList<>();
        if (tatCa || hoi.contains(ChuDe.DIA_CHI)) {
            diaChi(tt).ifPresent(dong::add);
        }
        if (tatCa || hoi.contains(ChuDe.GIO)) {
            giaTri(tt, "GioLamViec").ifPresent(g -> dong.add("**Giờ làm việc:** " + g));
        }
        if (tatCa || hoi.contains(ChuDe.LIEN_HE) || hoi.contains(ChuDe.DIA_CHI)) {
            dong.addAll(lienHe(tt, t, tatCa || !hoi.contains(ChuDe.LIEN_HE)));
        }
        if (tatCa || hoi.contains(ChuDe.CHUYEN_KHOA)) {
            List<String> ck = tv.ds("SELECT TenCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG' ORDER BY MaCK").stream()
                    .map(r -> (String) r.get("TenCK")).toList();
            if (!ck.isEmpty()) {
                dong.add("**Các chuyên khoa:** " + String.join(", ", ck));
            }
        }
        if (dong.isEmpty()) {
            return Optional.empty();
        }
        String ten = giaTri(tt, "TenPhongKham").orElse("Phòng khám");
        return Optional.of(ten + ":\n" + TroLyLuat.dong(dong)
                + "\nBạn có thể đặt lịch khám trực tuyến ở mục **Đặt lịch khám**. Cần mình hỗ trợ gì về sức khỏe không?");
    }

    private static Set<ChuDe> chuDe(String t) {
        Set<ChuDe> kq = new LinkedHashSet<>();
        if (TroLyLuat.khop(t, DIA_CHI)) {
            kq.add(ChuDe.DIA_CHI);
        }
        if (TroLyLuat.khop(t, LIEN_HE)) {
            kq.add(ChuDe.LIEN_HE);
        }
        if (TroLyLuat.khop(t, GIO)) {
            kq.add(ChuDe.GIO);
        }
        if (TroLyLuat.khop(t, CHUYEN_KHOA)) {
            kq.add(ChuDe.CHUYEN_KHOA);
        }
        // Hỏi chung ("thông tin phòng khám") chỉ khi không hỏi cụ thể gì: "sđt phòng khám là gì" chỉ trả hotline
        if (kq.isEmpty() && TroLyLuat.khop(t, TAT_CA)) {
            kq.add(ChuDe.TAT_CA);
        }
        return kq;
    }

    private static Optional<String> diaChi(Map<String, Object> tt) {
        return giaTri(tt, "DiaChi").map(d -> "**Địa chỉ:** " + d + " ([xem đường đi trên Google Maps](https://www.google.com/maps/search/?api=1&query="
                + java.net.URLEncoder.encode(d, java.nio.charset.StandardCharsets.UTF_8) + "))");
    }

    /**
     * Các kênh liên hệ. chiHotline: hỏi địa chỉ / giờ thì chỉ kèm hotline; hỏi liên hệ thì nêu kênh được hỏi
     * (hỏi chung chung thì nêu hết).
     */
    private static List<String> lienHe(Map<String, Object> tt, String t, boolean chiHotline) {
        List<String> ds = new ArrayList<>();
        giaTri(tt, "Hotline").ifPresent(h -> ds.add("**Hotline:** " + docSo(h)));
        if (chiHotline) {
            return ds;
        }
        boolean hoiRieng = TroLyLuat.khop(t, List.of("email", "mail", "zalo", "facebook", "fanpage", "messenger"));
        if (!hoiRieng || TroLyLuat.khop(t, List.of("email", "mail"))) {
            giaTri(tt, "Email").ifPresent(e -> ds.add("**Email:** " + e));
        }
        if (!hoiRieng || TroLyLuat.khop(t, List.of("zalo", "nhan tin"))) {
            giaTri(tt, "LinkZalo").ifPresent(z -> ds.add("**Zalo:** " + z));
        }
        if (!hoiRieng || TroLyLuat.khop(t, List.of("facebook", "fanpage", "messenger", "nhan tin"))) {
            giaTri(tt, "LinkMessenger").ifPresent(m -> ds.add("**Facebook/Messenger:** " + m));
        }
        return ds;
    }

    private static Optional<String> giaTri(Map<String, Object> tt, String cot) {
        Object v = tt.get(cot);
        return v == null || v.toString().isBlank() ? Optional.empty() : Optional.of(v.toString().strip());
    }

    /** 0867871340 -> 0867 871 340 cho dễ đọc. */
    private static String docSo(String s) {
        String so = s.replaceAll("\\D", "");
        return so.length() == 10 ? so.substring(0, 4) + " " + so.substring(4, 7) + " " + so.substring(7) : s;
    }
}
