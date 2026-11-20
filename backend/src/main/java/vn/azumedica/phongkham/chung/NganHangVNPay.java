package vn.azumedica.phongkham.chung;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

import lombok.extern.slf4j.Slf4j;

/**
 * Danh sách ngân hàng / thẻ cho phép bệnh nhân chọn trước khi sang trang VNPay (vnp_BankCode), giống các trang thanh
 * toán thương mại: chọn ngân hàng thì VNPay mở thẳng trang nhập thẻ của ngân hàng đó. Lấy từ API get_bank_list của
 * VNPay (theo mã website), giữ trong bộ nhớ 6 giờ; VNPay không trả lời thì chỉ còn 3 phương thức chung.
 */
@Slf4j
@Component
public class NganHangVNPay {

    /** Ba phương thức chung VNPay nhận ở vnp_BankCode (tài liệu "Thanh toán PAY" 2.1.0). */
    public static final Map<String, String> PHUONG_THUC = Map.of(
            "VNPAYQR", "Quét mã VNPAY-QR bằng app ngân hàng",
            "VNBANK", "Thẻ ATM / tài khoản ngân hàng nội địa",
            "INTCARD", "Thẻ quốc tế (Visa, Mastercard, JCB...)");

    public record NganHang(String ma, String ten, String logo, String loai) {
    }

    private static final Pattern MA_HOP_LE = Pattern.compile("^[A-Z0-9_]{2,30}$");
    private static final Duration GIU = Duration.ofHours(6);
    private static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();

    private final VNPay vnPay;
    private final ObjectMapper json;
    private final String payUrl;
    private final String bankListUrl;

    private volatile List<NganHang> boNho = List.of();
    private volatile Instant hetHan = Instant.EPOCH;

    public NganHangVNPay(VNPay vnPay, ObjectMapper json, @Value("${phongkham.vnpay.pay-url}") String payUrl,
                         @Value("${phongkham.vnpay.bank-list-url:}") String bankListUrl) {
        this.vnPay = vnPay;
        this.json = json;
        this.payUrl = payUrl;
        this.bankListUrl = bankListUrl;
    }

    /** Ngân hàng nội địa và thẻ quốc tế VNPay đang nhận; lỗi mạng thì trả danh sách lần trước (có thể rỗng). */
    public List<NganHang> danhSach() {
        if (!vnPay.daCauHinh()) {
            return List.of();
        }
        if (Instant.now().isBefore(hetHan)) {
            return boNho;
        }
        synchronized (this) {
            if (Instant.now().isBefore(hetHan)) {
                return boNho;
            }
            List<NganHang> moi = taiVe();
            if (!moi.isEmpty()) {
                boNho = moi;
                hetHan = Instant.now().plus(GIU);
            } else {
                hetHan = Instant.now().plus(Duration.ofMinutes(5));   // lỗi: thử lại sau 5 phút, không gọi dồn
            }
            return boNho;
        }
    }

    /** Mã người dùng chọn có được gửi sang VNPay không. */
    public boolean hopLe(String ma) {
        return hopLe(ma, danhSach().stream().map(NganHang::ma).collect(Collectors.toSet()));
    }

    static boolean hopLe(String ma, Set<String> coSan) {
        return ma == null || ma.isBlank() || PHUONG_THUC.containsKey(ma) || coSan.contains(ma);
    }

    /** Dòng thô của VNPay -> ngân hàng nội địa (bank_type 1, 2) và thẻ quốc tế (3); ví / app (4, 5, 7) bỏ qua. */
    static List<NganHang> chuyenDoi(List<Map<String, Object>> dong, String goc) {
        return dong.stream()
                .filter(r -> r.get("bank_code") instanceof String m && MA_HOP_LE.matcher(m).matches())
                .filter(r -> r.get("bank_type") instanceof Number n && n.intValue() >= 1 && n.intValue() <= 3)
                .sorted(Comparator.comparingInt(r -> r.get("display_order") instanceof Number n ? n.intValue() : 999))
                .map(r -> new NganHang((String) r.get("bank_code"), String.valueOf(r.get("bank_name")),
                        logo(r.get("logo_link"), goc), ((Number) r.get("bank_type")).intValue() == 3 ? "QUOC_TE" : "NOI_DIA"))
                .toList();
    }

    private static String logo(Object duongDan, String goc) {
        if (!(duongDan instanceof String s) || s.isBlank()) {
            return null;
        }
        if (s.startsWith("https://")) {
            return s;
        }
        return s.startsWith("~/") ? goc + s.substring(1) : null;
    }

    private List<NganHang> taiVe() {
        String goc = URI.create(payUrl).resolve("/").toString().replaceAll("/$", "");
        String url = bankListUrl.isBlank() ? goc + "/qrpayauth/api/merchant/get_bank_list" : bankListUrl;
        try {
            HttpRequest req = HttpRequest.newBuilder(URI.create(url)).timeout(Duration.ofSeconds(15))
                    .header("Content-Type", "application/x-www-form-urlencoded")
                    .POST(HttpRequest.BodyPublishers.ofString(
                            "tmn_code=" + URLEncoder.encode(vnPay.tmnCode(), StandardCharsets.UTF_8)))
                    .build();
            HttpResponse<String> res = HTTP.send(req, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            if (res.statusCode() != 200) {
                log.warn("VNPay get_bank_list trả mã HTTP {}", res.statusCode());
                return List.of();
            }
            return chuyenDoi(json.readValue(res.body(), new TypeReference<List<Map<String, Object>>>() { }), goc);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return List.of();
        } catch (Exception e) {
            log.warn("Không lấy được danh sách ngân hàng VNPay: {}", e.toString());
            return List.of();
        }
    }
}
