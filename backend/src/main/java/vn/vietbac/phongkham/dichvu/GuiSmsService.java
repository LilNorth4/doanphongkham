package vn.vietbac.phongkham.dichvu;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.time.Duration;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;

import lombok.extern.slf4j.Slf4j;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.TruyVan;

/**
 * Gửi SMS trong hàng chờ GuiThongBao (kênh SMS): OTP liên kết hồ sơ, nhắc lịch, lịch hẹn của bệnh nhân chưa có tài
 * khoản. Chế độ thử (CHE_DO_THU=1) luôn giả lập: tin được đánh dấu đã gửi (GiaLap) và xem ở hộp thư SMS giả lập, không
 * tốn tiền, không nhắn tới số của người khác trong dữ liệu mẫu. Chạy thật: gửi qua nhà cung cấp đặt ở SMS_NHA_CUNG_CAP
 * (esms: eSMS.vn, speedsms: SpeedSMS.vn); chưa đặt thì tin chờ trong hàng và báo lỗi trong nhật ký máy chủ.
 * Nội dung bỏ dấu tiếng Việt (tin không dấu rẻ hơn, 160 ký tự / tin) và cắt tối đa 2 tin.
 */
@Slf4j
@Service
public class GuiSmsService {

    private static final int SO_TIN_MOI_LUOT = 50;
    private static final int SO_LAN_THU_TOI_DA = 3;
    /** Tin xếp hàng quá bấy nhiêu giờ (mã OTP đã hết hạn, lịch đã qua) thì không gửi nữa. */
    private static final int HAN_GUI_GIO = 6;
    private static final int DO_DAI_TOI_DA = 306;
    private static final int DO_DAI_LOI = 500;
    private static final String ESMS_URL = "https://rest.esms.vn/MainService.svc/json/SendMultipleMessage_V4_post_json/";
    private static final String SPEEDSMS_URL = "https://api.speedsms.vn/index.php/sms/send";

    private final TruyVan tv;
    private final DongHo dongHo;
    private final TransactionTemplate tx;
    private final ObjectMapper json;
    private final boolean giaLap;
    private final String nhaCungCap;
    private final String apiKey;
    private final String secretKey;
    private final String brandname;
    private final HttpClient http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();

    public GuiSmsService(TruyVan tv, DongHo dongHo, TransactionTemplate tx, ObjectMapper json,
                         @Value("${phongkham.che-do-thu}") String cheDoThu,
                         @Value("${phongkham.sms.nha-cung-cap:}") String nhaCungCap,
                         @Value("${phongkham.sms.api-key:}") String apiKey,
                         @Value("${phongkham.sms.secret-key:}") String secretKey,
                         @Value("${phongkham.sms.brandname:}") String brandname) {
        this.tv = tv;
        this.dongHo = dongHo;
        this.tx = tx;
        this.json = json;
        this.giaLap = "1".equals(cheDoThu) || "true".equalsIgnoreCase(cheDoThu);
        this.nhaCungCap = nhaCungCap.strip().toLowerCase();
        this.apiKey = apiKey.strip();
        this.secretKey = secretKey.strip();
        this.brandname = brandname.strip();
        if (giaLap) {
            log.info("Gửi SMS: chế độ thử, chỉ giả lập (xem /api/dev/hop-thu-sms)");
        } else if (!List.of("esms", "speedsms").contains(this.nhaCungCap) || this.apiKey.isEmpty()) {
            log.warn("Gửi SMS: CHƯA cấu hình nhà cung cấp (SMS_NHA_CUNG_CAP = esms | speedsms, SMS_API_KEY...), "
                    + "tin SMS sẽ nằm chờ trong hàng");
        } else {
            log.info("Gửi SMS: qua {}", this.nhaCungCap);
        }
    }

    /** Đã sẵn sàng gửi tin thật (không phải chế độ thử, đã có nhà cung cấp và khóa). */
    public boolean guiThat() {
        return !giaLap && List.of("esms", "speedsms").contains(nhaCungCap) && !apiKey.isEmpty();
    }

    @Scheduled(initialDelay = 20_000, fixedDelay = 30_000)
    public void guiHangCho() {
        if (!giaLap && !guiThat()) {
            return;
        }
        try {
            capNhat("""
                    UPDATE GuiThongBao g JOIN ThongBao t ON t.MaTB = g.MaTB
                    SET g.TrangThai = 'THAT_BAI', g.LoiCuoi = 'Quá hạn gửi'
                    WHERE g.Kenh = 'SMS' AND g.TrangThai = 'CHO_GUI' AND t.ThoiGianTao < ?""",
                    dongHo.bayGio().minusHours(HAN_GUI_GIO));
            guiMotLuot();
        } catch (RuntimeException e) {
            log.error("Gửi SMS trong hàng chờ lỗi", e);
        }
    }

    private void guiMotLuot() {
        List<Map<String, Object>> ds = tv.ds("""
                SELECT g.MaGui, g.SoLanThu, g.SDTNhan, t.NoiDung FROM GuiThongBao g JOIN ThongBao t ON t.MaTB = g.MaTB
                WHERE g.Kenh = 'SMS' AND g.TrangThai = 'CHO_GUI'
                ORDER BY t.LoaiSuKien <> 'TAI_KHOAN', g.MaGui LIMIT ?""", SO_TIN_MOI_LUOT);
        for (Map<String, Object> r : ds) {
            Long maGui = ((Number) r.get("MaGui")).longValue();
            String sdt = chuanSo((String) r.get("SDTNhan"));
            String noiDung = noiDungSms((String) r.get("NoiDung"));
            if (giaLap) {
                capNhat("""
                        UPDATE GuiThongBao SET TrangThai = 'DA_GUI', GiaLap = TRUE, SoLanThu = SoLanThu + 1, LoiCuoi = NULL,
                        ThoiDiemGui = ? WHERE MaGui = ?""", dongHo.bayGio(), maGui);
                continue;
            }
            if (sdt == null) {
                capNhat("UPDATE GuiThongBao SET TrangThai = 'THAT_BAI', LoiCuoi = ? WHERE MaGui = ?",
                        "Số điện thoại không hợp lệ", maGui);
                continue;
            }
            try {
                String loi = "esms".equals(nhaCungCap) ? guiESms(sdt, noiDung) : guiSpeedSms(sdt, noiDung);
                if (loi == null) {
                    capNhat("""
                            UPDATE GuiThongBao SET TrangThai = 'DA_GUI', SoLanThu = SoLanThu + 1, LoiCuoi = NULL,
                            ThoiDiemGui = ? WHERE MaGui = ?""", dongHo.bayGio(), maGui);
                } else {
                    ghiLoi(maGui, ((Number) r.get("SoLanThu")).intValue() + 1, loi);
                }
            } catch (IOException | RuntimeException e) {
                ghiLoi(maGui, ((Number) r.get("SoLanThu")).intValue() + 1, String.valueOf(e.getMessage()));
                return;                                     // thường do mạng / nhà cung cấp: để lượt sau thử tiếp
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                return;
            }
        }
    }

    /** eSMS.vn: tin chăm sóc khách hàng có brandname (SmsType 2) hoặc đầu số cố định (SmsType 8). null = thành công. */
    private String guiESms(String sdt, String noiDung) throws IOException, InterruptedException {
        Map<String, Object> b = new LinkedHashMap<>();
        b.put("ApiKey", apiKey);
        b.put("SecretKey", secretKey);
        b.put("Phone", sdt);
        b.put("Content", noiDung);
        b.put("IsUnicode", "0");
        if (brandname.isEmpty()) {
            b.put("SmsType", "8");
        } else {
            b.put("SmsType", "2");
            b.put("Brandname", brandname);
        }
        JsonNode kq = post(ESMS_URL, json.writeValueAsString(b), null);
        String ma = kq.path("CodeResult").asString("");
        return "100".equals(ma) ? null : "eSMS " + ma + ": " + kq.path("ErrorMessage").asString("");
    }

    /** SpeedSMS.vn: xác thực Basic bằng access token; sms_type 5 = brandname, 2 = đầu số ngẫu nhiên. null = thành công. */
    private String guiSpeedSms(String sdt, String noiDung) throws IOException, InterruptedException {
        Map<String, Object> b = new LinkedHashMap<>();
        b.put("to", List.of(sdt));
        b.put("content", noiDung);
        b.put("sms_type", brandname.isEmpty() ? 2 : 5);
        if (!brandname.isEmpty()) {
            b.put("sender", brandname);
        }
        String auth = "Basic " + Base64.getEncoder().encodeToString((apiKey + ":x").getBytes(StandardCharsets.UTF_8));
        JsonNode kq = post(SPEEDSMS_URL, json.writeValueAsString(b), auth);
        return "success".equals(kq.path("status").asString("")) ? null
                : "SpeedSMS " + kq.path("code").asString("") + ": " + kq.path("message").asString("");
    }

    private JsonNode post(String url, String body, String auth) throws IOException, InterruptedException {
        HttpRequest.Builder rb = HttpRequest.newBuilder(URI.create(url)).timeout(Duration.ofSeconds(20))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body, StandardCharsets.UTF_8));
        if (auth != null) {
            rb.header("Authorization", auth);
        }
        HttpResponse<String> res = http.send(rb.build(), HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        if (res.statusCode() / 100 != 2) {
            throw new IOException("HTTP " + res.statusCode());
        }
        return json.readTree(res.body());
    }

    /** Số di động Việt Nam 10 số (0xxxxxxxxx); +84 / 84 đổi về 0. Không hợp lệ thì null. */
    static String chuanSo(String sdt) {
        if (sdt == null) {
            return null;
        }
        String s = sdt.replaceAll("[\\s.\\-()]", "");
        if (s.startsWith("+84")) {
            s = "0" + s.substring(3);
        } else if (s.startsWith("84") && s.length() == 11) {
            s = "0" + s.substring(2);
        }
        return s.matches("0\\d{9}") ? s : null;
    }

    /** Bỏ dấu tiếng Việt, gộp khoảng trắng, thêm tên người gửi; dài quá 2 tin thì cắt. */
    static String noiDungSms(String noiDung) {
        String s = Normalizer.normalize(noiDung == null ? "" : noiDung, Normalizer.Form.NFD)
                .replaceAll("\\p{M}", "").replace('đ', 'd').replace('Đ', 'D')
                .replace("_", "").replaceAll("\\s+", " ").strip();
        s = "PK Viet Bac: " + s;
        return s.length() > DO_DAI_TOI_DA ? s.substring(0, DO_DAI_TOI_DA - 3) + "..." : s;
    }

    private void capNhat(String sql, Object... thamSo) {
        tx.executeWithoutResult(t -> tv.capNhat(sql, thamSo));
    }

    private void ghiLoi(Long maGui, int soLanThu, String loi) {
        log.warn("Gửi SMS {} lỗi (lần {}): {}", maGui, soLanThu, loi);
        capNhat("UPDATE GuiThongBao SET SoLanThu = ?, TrangThai = ?, LoiCuoi = ? WHERE MaGui = ?",
                soLanThu, soLanThu >= SO_LAN_THU_TOI_DA ? "THAT_BAI" : "CHO_GUI",
                loi.length() > DO_DAI_LOI ? loi.substring(0, DO_DAI_LOI) : loi, maGui);
    }
}
