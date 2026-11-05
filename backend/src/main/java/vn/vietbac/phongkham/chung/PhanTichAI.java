package vn.vietbac.phongkham.chung;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.errors.AnthropicException;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.OutputConfig;
import com.anthropic.models.messages.StopReason;

import lombok.extern.slf4j.Slf4j;
import tools.jackson.databind.ObjectMapper;

/**
 * Phân tích đánh giá, góp ý bằng Claude (UC15.8): cảm xúc, chủ đề (mã trong PhanTichCamXuc.CHU_DE), mức độ nghiêm trọng.
 * Chưa đặt ANTHROPIC_API_KEY, gọi lỗi, bị từ chối hoặc trả sai định dạng thì trả rỗng để nơi gọi dùng luật từ khóa.
 */
@Slf4j
@Component
public class PhanTichAI {

    private static final Set<String> CAM_XUC = Set.of("TICH_CUC", "TRUNG_TINH", "TIEU_CUC");
    private static final Set<String> MUC_DO = Set.of("THAP", "TRUNG_BINH", "CAO");

    private static final String HUONG_DAN = """
            Bạn phân loại nhận xét của bệnh nhân gửi Phòng khám Đa khoa Việt Bắc để quản trị viên tổng hợp báo cáo.
            Trả về đúng một đối tượng JSON, không kèm chữ nào khác:
            {"cam_xuc": "TICH_CUC" | "TRUNG_TINH" | "TIEU_CUC",
             "chu_de": [mã chủ đề được nhắc tới, có thể rỗng],
             "muc_do": "THAP" | "TRUNG_BINH" | "CAO"}
            Mã chủ đề: THOI_GIAN_CHO (chờ đợi, đúng giờ), THAI_DO (thái độ nhân viên, bác sĩ), CHUYEN_MON (chẩn đoán,
            tư vấn, kê đơn, điều trị), CO_SO_VAT_CHAT (vệ sinh, phòng, thiết bị, chỗ ngồi, gửi xe), CHI_PHI (giá, BHYT,
            thanh toán), THU_TUC (tiếp đón, đặt lịch, giấy tờ, hướng dẫn).
            Mức độ: CAO khi có dấu hiệu sai sót chuyên môn, nguy hại sức khỏe, xúc phạm, lừa đảo, đòi bồi thường hoặc
            khiếu nại lên cơ quan, báo chí; TRUNG_BINH khi phàn nàn rõ ràng; THAP khi khen hoặc góp ý nhẹ.
            Hiểu cả cách nói mỉa mai, khen trước chê sau và tiếng Việt không dấu. Số sao (nếu có) là thang 1-5 bệnh nhân
            tự chấm; nội dung chữ quyết định khi mâu thuẫn với số sao.""";

    private final ObjectMapper json;
    private final String model;
    private final OutputConfig.Effort effort;
    private final AnthropicClient client;

    public PhanTichAI(ObjectMapper json, @Value("${phongkham.ai.api-key:}") String apiKey,
                      @Value("${phongkham.ai.model:claude-opus-5-5}") String model,
                      @Value("${phongkham.ai.effort:low}") String effort) {
        this.json = json;
        this.model = model;
        this.effort = OutputConfig.Effort.of(effort.strip().toLowerCase());
        this.client = apiKey.isBlank() ? null : AnthropicOkHttpClient.builder().apiKey(apiKey.strip()).build();
        log.info(client == null ? "Phân tích đánh giá, góp ý: luật từ khóa (chưa đặt ANTHROPIC_API_KEY)"
                : "Phân tích đánh giá, góp ý: Claude ({})", model);
    }

    public boolean batAI() {
        return client != null;
    }

    /** loai: "Đánh giá sau khám", "Khiếu nại"...; diemTB: trung bình số sao, null nếu không chấm. */
    public Optional<PhanTichCamXuc.KetQua> phanTich(String loai, String vanBan, Double diemTB) {
        if (client == null || vanBan == null || vanBan.isBlank()) {
            return Optional.empty();
        }
        String noiDung = "Loại: " + loai + (diemTB == null ? "" : String.format("%nSố sao trung bình: %.1f", diemTB))
                + "\nNhận xét:\n" + vanBan.strip();
        try {
            Message m = client.messages().create(MessageCreateParams.builder()
                    .model(model)
                    .maxTokens(4000L)
                    .outputConfig(OutputConfig.builder().effort(effort).build())
                    .system(HUONG_DAN)
                    .addUserMessage(noiDung)
                    .build());
            if (m.stopReason().map(StopReason.REFUSAL::equals).orElse(false)) {
                log.warn("Claude từ chối phân tích, dùng luật từ khóa");
                return Optional.empty();
            }
            String text = m.content().stream().flatMap(b -> b.text().stream()).map(t -> t.text())
                    .reduce("", String::concat);
            return docKetQua(text);
        } catch (AnthropicException | IllegalArgumentException e) {
            log.warn("Gọi Claude phân tích lỗi, dùng luật từ khóa: {}", e.getMessage());
            return Optional.empty();
        }
    }

    /** Lấy đối tượng JSON trong câu trả lời, bỏ giá trị ngoài danh mục; sai định dạng thì rỗng. */
    private Optional<PhanTichCamXuc.KetQua> docKetQua(String text) {
        int dau = text.indexOf('{');
        int cuoi = text.lastIndexOf('}');
        if (dau < 0 || cuoi <= dau) {
            return Optional.empty();
        }
        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> kq = json.readValue(text.substring(dau, cuoi + 1), Map.class);
            String camXuc = String.valueOf(kq.get("cam_xuc"));
            String mucDo = String.valueOf(kq.get("muc_do"));
            if (!CAM_XUC.contains(camXuc) || !MUC_DO.contains(mucDo)) {
                return Optional.empty();
            }
            List<String> chuDe = new ArrayList<>();
            if (kq.get("chu_de") instanceof List<?> ds) {
                ds.stream().map(String::valueOf).filter(PhanTichCamXuc.CHU_DE::containsKey).distinct().forEach(chuDe::add);
            }
            return Optional.of(new PhanTichCamXuc.KetQua(camXuc, chuDe, mucDo));
        } catch (RuntimeException e) {
            return Optional.empty();
        }
    }
}
