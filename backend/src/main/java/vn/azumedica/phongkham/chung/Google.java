package vn.azumedica.phongkham.chung;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.Set;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import lombok.extern.slf4j.Slf4j;
import tools.jackson.databind.ObjectMapper;

/**
 * Xác minh ID token do nút "Đăng nhập bằng Google" (Google Identity Services) trả về trình duyệt.
 * Gửi token tới tokeninfo của Google (Google kiểm tra chữ ký) rồi tự kiểm tra lại: token cấp cho đúng Client ID
 * của phòng khám, đúng nơi phát hành, còn hạn và email đã được Google xác minh.
 */
@Slf4j
@Component
public class Google {

    private static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    private static final String TOKENINFO = "https://oauth2.googleapis.com/tokeninfo?id_token=";
    private static final Set<String> NOI_PHAT_HANH = Set.of("accounts.google.com", "https://accounts.google.com");
    static final String LOI_TOKEN = "Phiên đăng nhập Google không hợp lệ hoặc đã hết hạn, vui lòng bấm lại nút Google";

    /** Thông tin tài khoản Google đã xác minh. */
    public record NguoiDungGoogle(String googleId, String email, String hoTen) {
    }

    private final ObjectMapper json;

    @Value("${phongkham.google.client-id:}")
    private String clientId;

    public Google(ObjectMapper json) {
        this.json = json;
    }

    public String clientId() {
        return clientId == null ? "" : clientId.strip();
    }

    public boolean daCauHinh() {
        return !clientId().isEmpty();
    }

    public NguoiDungGoogle xacMinh(String idToken) {
        if (!daCauHinh()) {
            throw new LoiNghiepVu("Phòng khám chưa bật đăng nhập bằng Google");
        }
        if (idToken == null || idToken.isBlank() || idToken.length() > 4096) {
            throw new LoiXacThuc(LOI_TOKEN);
        }
        Map<String, Object> t = goiTokenInfo(idToken.strip());
        if (!clientId().equals(t.get("aud")) || !NOI_PHAT_HANH.contains(String.valueOf(t.get("iss")))) {
            throw new LoiXacThuc(LOI_TOKEN);
        }
        long hetHan = Long.parseLong(String.valueOf(t.getOrDefault("exp", "0")));
        if (Instant.ofEpochSecond(hetHan).isBefore(Instant.now())) {
            throw new LoiXacThuc(LOI_TOKEN);
        }
        if (!"true".equals(String.valueOf(t.get("email_verified"))) || t.get("email") == null) {
            throw new LoiNghiepVu("Email của tài khoản Google này chưa được Google xác minh");
        }
        String ten = t.get("name") == null ? "" : String.valueOf(t.get("name"));
        return new NguoiDungGoogle(String.valueOf(t.get("sub")), ChuanHoa.email(String.valueOf(t.get("email"))), ten);
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> goiTokenInfo(String idToken) {
        HttpRequest req = HttpRequest.newBuilder(
                        URI.create(TOKENINFO + URLEncoder.encode(idToken, StandardCharsets.UTF_8)))
                .timeout(Duration.ofSeconds(10)).GET().build();
        HttpResponse<String> res;
        try {
            res = HTTP.send(req, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new LoiNghiepVu("Không kết nối được Google, vui lòng thử lại");
        } catch (Exception e) {
            log.warn("Gọi tokeninfo Google thất bại: {}", e.getMessage());
            throw new LoiNghiepVu("Không kết nối được Google, vui lòng thử lại");
        }
        if (res.statusCode() != 200) {
            throw new LoiXacThuc(LOI_TOKEN);
        }
        return json.readValue(res.body(), Map.class);
    }
}
