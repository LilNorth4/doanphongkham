package vn.azumedica.phongkham.chung;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import java.util.stream.Collectors;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import lombok.extern.slf4j.Slf4j;
import tools.jackson.databind.ObjectMapper;

/**
 * Cổng thanh toán VNPay (PAY API 2.1.0): tạo URL thanh toán có chữ ký, kiểm chữ ký kết quả trả về (Return URL, IPN),
 * tra cứu trạng thái giao dịch (querydr). Chữ ký là HMAC-SHA512 bằng vnp_HashSecret; khóa bí mật không bao giờ gửi đi,
 * không ghi log. Thời gian theo giờ Việt Nam (GMT+7), giống đồng hồ của hệ thống.
 */
@Slf4j
@Component
public class VNPay {

    public static final DateTimeFormatter NGAY_GIO = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");
    private static final String PHIEN_BAN = "2.1.0";
    private static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();

    private final ObjectMapper json;

    @Value("${phongkham.vnpay.pay-url}")
    private String payUrl;
    @Value("${phongkham.vnpay.api-url}")
    private String apiUrl;
    @Value("${phongkham.vnpay.tmn-code:}")
    private String tmnCode;
    @Value("${phongkham.vnpay.hash-secret:}")
    private String hashSecret;

    public VNPay(ObjectMapper json) {
        this.json = json;
    }

    /** Đã điền mã website và khóa bí mật (đăng ký tại sandbox.vnpayment.vn/devreg); chưa có thì ẩn nút VNPay. */
    public boolean daCauHinh() {
        return !tmnCode.isBlank() && !hashSecret.isBlank();
    }

    /** Đang dùng môi trường thử của VNPay (không trừ tiền thật). */
    public boolean laMoiTruongThu() {
        return payUrl.contains("sandbox");
    }

    public String tmnCode() {
        return tmnCode;
    }

    /** URL trang thanh toán VNPay cho một giao dịch; soTien tính bằng đồng (gửi đi nhân 100 theo quy định VNPay). */
    public String taoDuongDan(String maThamChieu, long soTien, String noiDung, String returnUrl, String ip,
                              LocalDateTime tao, LocalDateTime hetHan, String maNganHang) {
        Map<String, String> p = new TreeMap<>();
        p.put("vnp_Version", PHIEN_BAN);
        p.put("vnp_Command", "pay");
        p.put("vnp_TmnCode", tmnCode);
        p.put("vnp_Amount", String.valueOf(Math.multiplyExact(soTien, 100L)));
        if (maNganHang != null) {
            p.put("vnp_BankCode", maNganHang);                  // chọn sẵn: VNPay mở thẳng trang của ngân hàng / phương thức đó
        }
        p.put("vnp_CurrCode", "VND");
        p.put("vnp_TxnRef", maThamChieu);
        p.put("vnp_OrderInfo", noiDung);
        p.put("vnp_OrderType", "other");
        p.put("vnp_Locale", "vn");
        p.put("vnp_ReturnUrl", returnUrl);
        p.put("vnp_IpAddr", ip);
        p.put("vnp_CreateDate", tao.format(NGAY_GIO));
        p.put("vnp_ExpireDate", hetHan.format(NGAY_GIO));
        String duLieu = chuoiKy(p);
        return payUrl + "?" + duLieu + "&vnp_SecureHash=" + hmac(duLieu);
    }

    /**
     * Kiểm chữ ký trên tham số VNPay gửi về (Return URL, IPN): bỏ vnp_SecureHash, vnp_SecureHashType, sắp theo tên,
     * ký lại rồi so sánh thời gian hằng (tránh đoán chữ ký theo thời gian phản hồi).
     */
    public boolean dungChuKy(Map<String, String> thamSo) {
        Map<String, String> p = new TreeMap<>();
        thamSo.forEach((k, v) -> {
            if (k.startsWith("vnp_") && !"vnp_SecureHash".equals(k) && !"vnp_SecureHashType".equals(k)) {
                p.put(k, v);
            }
        });
        return bangNhau(hmac(chuoiKy(p)), thamSo.get("vnp_SecureHash"));
    }

    /**
     * Tra cứu giao dịch (querydr) server-server: dùng khi IPN chưa tới (máy chạy cục bộ, IPN chậm). Trả về phản hồi
     * VNPay đã kiểm chữ ký; chữ ký phản hồi sai thì coi như không tra được (rỗng).
     */
    public Map<String, Object> traCuu(String maThamChieu, String ngayTaoGiaoDich, String ip, LocalDateTime bayGio) {
        String requestId = UUID.randomUUID().toString().replace("-", "");
        String taoLuc = bayGio.format(NGAY_GIO);
        String noiDung = "Tra cuu " + maThamChieu;
        String duLieu = String.join("|", requestId, PHIEN_BAN, "querydr", tmnCode, maThamChieu, ngayTaoGiaoDich, taoLuc,
                ip, noiDung);
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("vnp_RequestId", requestId);
        body.put("vnp_Version", PHIEN_BAN);
        body.put("vnp_Command", "querydr");
        body.put("vnp_TmnCode", tmnCode);
        body.put("vnp_TxnRef", maThamChieu);
        body.put("vnp_OrderInfo", noiDung);
        body.put("vnp_TransactionDate", ngayTaoGiaoDich);
        body.put("vnp_CreateDate", taoLuc);
        body.put("vnp_IpAddr", ip);
        body.put("vnp_SecureHash", hmac(duLieu));
        Map<String, Object> kq = gui(body);
        if (kq.isEmpty() || !dungChuKyTraCuu(kq)) {
            log.warn("Tra cứu VNPay {} không hợp lệ: mã {}", maThamChieu, kq.get("vnp_ResponseCode"));
            return Map.of();
        }
        return kq;
    }

    private boolean dungChuKyTraCuu(Map<String, Object> kq) {
        String duLieu = java.util.stream.Stream.of("vnp_ResponseId", "vnp_Command", "vnp_ResponseCode", "vnp_Message",
                        "vnp_TmnCode", "vnp_TxnRef", "vnp_Amount", "vnp_BankCode", "vnp_PayDate", "vnp_TransactionNo",
                        "vnp_TransactionType", "vnp_TransactionStatus", "vnp_OrderInfo", "vnp_PromotionCode",
                        "vnp_PromotionAmount")
                .map(k -> kq.get(k) == null ? "" : String.valueOf(kq.get(k)))
                .collect(Collectors.joining("|"));
        return bangNhau(hmac(duLieu), kq.get("vnp_SecureHash") == null ? null : String.valueOf(kq.get("vnp_SecureHash")));
    }

    private Map<String, Object> gui(Map<String, Object> body) {
        try {
            HttpRequest req = HttpRequest.newBuilder(URI.create(apiUrl)).timeout(Duration.ofSeconds(30))
                    .header("Content-Type", "application/json; charset=UTF-8")
                    .POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(body), StandardCharsets.UTF_8))
                    .build();
            HttpResponse<String> res = HTTP.send(req, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            @SuppressWarnings("unchecked")
            Map<String, Object> kq = json.readValue(res.body(), Map.class);
            return kq;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return Map.of();
        } catch (Exception e) {
            log.warn("Gọi VNPay querydr lỗi: {}", e.toString());
            return Map.of();
        }
    }

    /** Chuỗi ký: các tham số có giá trị, sắp theo tên, "tên=giá trị" mã hóa URL, nối bằng &amp; (giống mẫu VNPay). */
    private static String chuoiKy(Map<String, String> p) {
        return new TreeMap<>(p).entrySet().stream()
                .filter(e -> e.getValue() != null && !e.getValue().isEmpty())
                .map(e -> maHoa(e.getKey()) + "=" + maHoa(e.getValue()))
                .collect(Collectors.joining("&"));
    }

    private static String maHoa(String s) {
        return URLEncoder.encode(s, StandardCharsets.UTF_8);
    }

    private static boolean bangNhau(String a, String b) {
        if (a == null || b == null) {
            return false;
        }
        return MessageDigest.isEqual(a.toLowerCase(Locale.ROOT).getBytes(StandardCharsets.US_ASCII),
                b.toLowerCase(Locale.ROOT).getBytes(StandardCharsets.US_ASCII));
    }

    private String hmac(String duLieu) {
        try {
            Mac mac = Mac.getInstance("HmacSHA512");
            mac.init(new SecretKeySpec(hashSecret.getBytes(StandardCharsets.UTF_8), "HmacSHA512"));
            return HexFormat.of().formatHex(mac.doFinal(duLieu.getBytes(StandardCharsets.UTF_8)));
        } catch (Exception e) {
            throw new IllegalStateException("Không tạo được chữ ký VNPay", e);
        }
    }
}
