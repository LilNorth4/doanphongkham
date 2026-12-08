package vn.azumedica.phongkham.chung;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.regex.Pattern;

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
 * Phân tích đánh giá, góp ý (UC15.8): cảm xúc, chủ đề (mã trong PhanTichCamXuc.CHU_DE), mức độ nghiêm trọng.
 * Thứ tự: Claude (có ANTHROPIC_API_KEY; chỉ gửi loại, số sao và nội dung nhận xét đã che số điện thoại, email, không kèm
 * họ tên hay mã bệnh nhân) → mô hình mở trên máy qua Ollama (dữ liệu không rời máy chủ) → rỗng để nơi gọi
 * dùng luật từ khóa. Kết quả của mô hình trên máy được đối chiếu với luật: gộp chủ đề, luật thấy dấu hiệu nghiêm trọng
 * thì giữ mức CAO (mô hình 7B đôi khi bỏ sót).
 */
@Slf4j
@Component
public class PhanTichAI {

    private static final Set<String> CAM_XUC = Set.of("TICH_CUC", "TRUNG_TINH", "TIEU_CUC");
    private static final List<String> MUC_DO = List.of("THAP", "TRUNG_BINH", "CAO");
    /** Số điện thoại (có thể viết cách, chấm, +84) và email bệnh nhân tự gõ vào nhận xét: che trước khi gửi ra ngoài. */
    private static final Pattern SDT = Pattern.compile("(?<!\\d)(?:\\+?84|0)(?:[\\s.-]?\\d){8,10}(?!\\d)");
    private static final Pattern EMAIL = Pattern.compile("[^@\\s]+@[^@\\s]+\\.[^@\\s]+");

    private static final String HUONG_DAN = """
            Bạn phân loại nhận xét của bệnh nhân gửi MediFlow để quản trị viên tổng hợp báo cáo.
            Trả về đúng một đối tượng JSON, không kèm chữ nào khác:
            {"ly_do": "một câu ngắn: bệnh nhân khen hay chê điều gì",
             "cam_xuc": "TICH_CUC" | "TRUNG_TINH" | "TIEU_CUC",
             "chu_de": [mã chủ đề được nhắc tới, có thể rỗng],
             "muc_do": "THAP" | "TRUNG_BINH" | "CAO"}
            Viết ly_do TRƯỚC rồi mới chọn cam_xuc: TICH_CUC khi chủ yếu khen, hài lòng; TIEU_CUC khi chủ yếu chê, phàn nàn,
            bị hại; TRUNG_TINH khi khen chê ngang nhau hoặc không nêu ý kiến.
            Mã chủ đề: THOI_GIAN_CHO (chờ đợi, đúng giờ), THAI_DO (thái độ nhân viên, bác sĩ), CHUYEN_MON (chẩn đoán,
            tư vấn, kê đơn, điều trị), CO_SO_VAT_CHAT (vệ sinh, phòng, thiết bị, chỗ ngồi, gửi xe), CHI_PHI (giá, BHYT,
            thanh toán), THU_TUC (tiếp đón, đặt lịch, giấy tờ, hướng dẫn).
            Mức độ: CAO khi có dấu hiệu sai sót chuyên môn, nguy hại sức khỏe, xúc phạm, lừa đảo, đòi bồi thường hoặc
            khiếu nại lên cơ quan, báo chí; TRUNG_BINH khi phàn nàn rõ ràng; THAP khi khen hoặc góp ý nhẹ.
            Ví dụ:
            - "Bác sĩ nhiệt tình, phòng sạch" -> TICH_CUC, [THAI_DO, CO_SO_VAT_CHAT], THAP
            - "Nhân viên quát bệnh nhân, chờ cả buổi" -> TIEU_CUC, [THAI_DO, THOI_GIAN_CHO], TRUNG_BINH
            - "Khám nhanh quá, chẳng hỏi han gì, về uống thuốc bị nổi mẩn khắp người" -> TIEU_CUC, [CHUYEN_MON], CAO
            - "Tuyệt vời, chỉ phải đợi 4 tiếng" (mỉa mai) -> TIEU_CUC, [THOI_GIAN_CHO], TRUNG_BINH
            Hiểu cả cách nói mỉa mai, khen trước chê sau và tiếng Việt không dấu. Số sao (nếu có) là thang 1-5 bệnh nhân
            tự chấm; nội dung chữ quyết định khi mâu thuẫn với số sao.""";

    /** Lược đồ ép đầu ra của mô hình trên máy: chỉ được chọn trong danh mục, ly_do đứng đầu để mô hình "nghĩ" trước. */
    private static final Map<String, Object> LUOC_DO = Map.of(
            "type", "object",
            "properties", Map.of(
                    "ly_do", Map.of("type", "string"),
                    "cam_xuc", Map.of("type", "string", "enum", List.copyOf(CAM_XUC)),
                    "chu_de", Map.of("type", "array", "items",
                            Map.of("type", "string", "enum", List.copyOf(PhanTichCamXuc.CHU_DE.keySet()))),
                    "muc_do", Map.of("type", "string", "enum", MUC_DO)),
            "required", List.of("ly_do", "cam_xuc", "chu_de", "muc_do"));

    private final ObjectMapper json;
    private final Ollama ollama;
    private final String model;
    private final OutputConfig.Effort effort;
    private final AnthropicClient client;

    public PhanTichAI(ObjectMapper json, Ollama ollama, @Value("${phongkham.ai.api-key:}") String apiKey,
                      @Value("${phongkham.ai.model:claude-opus-5-5}") String model,
                      @Value("${phongkham.ai.effort:low}") String effort) {
        this.json = json;
        this.ollama = ollama;
        this.model = model;
        this.effort = OutputConfig.Effort.of(effort.strip().toLowerCase());
        this.client = apiKey.isBlank() ? null : AnthropicOkHttpClient.builder().apiKey(apiKey.strip()).build();
        log.info(client == null ? "Phân tích đánh giá, góp ý: mô hình trên máy nếu Ollama sẵn sàng, không thì luật từ khóa"
                : "Phân tích đánh giá, góp ý: Claude ({})", model);
    }

    /** Có phân tích bằng AI (Claude hoặc mô hình trên máy) hay chỉ luật từ khóa. */
    public boolean batAI() {
        return client != null || ollama.sanSang();
    }

    /** Tên nguồn phân tích hiện cho quản trị viên ở trang báo cáo. */
    public String nguon() {
        return client != null ? "AI Claude" : ollama.sanSang() ? "AI trên máy chủ (" + ollama.moHinh() + ")" : "luật từ khóa";
    }

    /** loai: "Đánh giá sau khám", "Khiếu nại"...; diemTB: trung bình số sao, null nếu không chấm. */
    public Optional<PhanTichCamXuc.KetQua> phanTich(String loai, String vanBan, Double diemTB) {
        return phanTich(loai, vanBan, diemTB, null);
    }

    /** choToiDa: thời gian chờ tối đa mô hình trên máy chủ (null = mặc định); quá hạn thì trả rỗng để dùng luật. */
    public Optional<PhanTichCamXuc.KetQua> phanTich(String loai, String vanBan, Double diemTB, java.time.Duration choToiDa) {
        if (vanBan == null || vanBan.isBlank()) {
            return Optional.empty();
        }
        String noiDung = "Loại: " + loai + (diemTB == null ? "" : String.format("%nSố sao trung bình: %.1f", diemTB))
                + "\nNhận xét:\n" + vanBan.strip();
        if (client != null) {
            Optional<PhanTichCamXuc.KetQua> kq = claude(cheDinhDanh(noiDung));
            if (kq.isPresent()) {
                return kq;
            }
        }
        if (!ollama.sanSang()) {
            return Optional.empty();
        }
        List<Map<String, String>> tinNhan = List.of(Map.of("role", "system", "content", HUONG_DAN),
                Map.of("role", "user", "content", noiDung));
        return (choToiDa == null ? ollama.json(tinNhan, LUOC_DO) : ollama.json(tinNhan, LUOC_DO, choToiDa))
                .flatMap(this::docKetQua)
                .map(kq -> doiChieuLuat(kq, vanBan, diemTB));
    }

    /** Che số điện thoại, email trong nhận xét (PCN-05) trước khi gửi Claude. */
    static String cheDinhDanh(String vanBan) {
        return EMAIL.matcher(SDT.matcher(vanBan).replaceAll("[SĐT]")).replaceAll("[email]");
    }

    private Optional<PhanTichCamXuc.KetQua> claude(String noiDung) {
        try {
            Message m = client.messages().create(MessageCreateParams.builder()
                    .model(model)
                    .maxTokens(4000L)
                    .outputConfig(OutputConfig.builder().effort(effort).build())
                    .system(HUONG_DAN)
                    .addUserMessage(noiDung)
                    .build());
            if (m.stopReason().map(StopReason.REFUSAL::equals).orElse(false)) {
                log.warn("Claude từ chối phân tích, chuyển sang cách khác");
                return Optional.empty();
            }
            String text = m.content().stream().flatMap(b -> b.text().stream()).map(t -> t.text())
                    .reduce("", String::concat);
            return docKetQua(text);
        } catch (AnthropicException | IllegalArgumentException e) {
            log.warn("Gọi Claude phân tích lỗi, chuyển sang cách khác: {}", e.getMessage());
            return Optional.empty();
        }
    }

    /**
     * Mô hình 7B: gộp chủ đề luật nhận ra (mô hình hay bỏ sót chủ đề phụ); luật thấy dấu hiệu nghiêm trọng (sai bệnh,
     * nhầm thuốc, báo chí, kiện...) thì luôn giữ mức CAO để quản trị viên được cảnh báo.
     */
    private static PhanTichCamXuc.KetQua doiChieuLuat(PhanTichCamXuc.KetQua mh, String vanBan, Double diemTB) {
        PhanTichCamXuc.KetQua luat = PhanTichCamXuc.phanTich(vanBan, diemTB, null);
        Set<String> chuDe = new LinkedHashSet<>(mh.chuDe());
        chuDe.addAll(luat.chuDe());
        // Mô hình đã thấy là chê, luật thấy dấu hiệu nghiêm trọng (sai thuốc, nhập viện, sở y tế...): luôn mức CAO.
        // Không dùng cảm xúc của luật vì luật đọc câu mỉa mai ("tuyệt vời, chờ có 3 tiếng") thành khen.
        boolean nang = "CAO".equals(luat.mucDo()) || ("TIEU_CUC".equals(mh.camXuc()) && PhanTichCamXuc.coDauHieuNang(vanBan));
        return new PhanTichCamXuc.KetQua(mh.camXuc(), List.copyOf(chuDe), nang ? "CAO" : mh.mucDo());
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
