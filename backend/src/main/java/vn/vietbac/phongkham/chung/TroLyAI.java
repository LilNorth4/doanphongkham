package vn.vietbac.phongkham.chung;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.errors.AnthropicException;
import com.anthropic.models.messages.ContentBlockParam;
import com.anthropic.models.messages.Message;
import com.anthropic.models.messages.MessageCreateParams;
import com.anthropic.models.messages.MessageParam;
import com.anthropic.models.messages.OutputConfig;
import com.anthropic.models.messages.StopReason;
import com.anthropic.models.messages.Tool;
import com.anthropic.models.messages.ToolResultBlockParam;
import com.anthropic.models.messages.ToolUseBlock;

import lombok.extern.slf4j.Slf4j;

/**
 * Trợ lý sức khỏe bằng Claude (UC14.1): hội thoại nhiều lượt, tự gọi công cụ đọc kết quả xét nghiệm, hồ sơ sức khỏe
 * (đã bỏ thông tin định danh, BR20), danh sách chuyên khoa và ghi kết luận phân loại mức khẩn. Chưa đặt ANTHROPIC_API_KEY,
 * lỗi, bị từ chối hoặc quá số vòng thì trả rỗng để nơi gọi dùng luật (TroLyLuat).
 */
@Slf4j
@Component
public class TroLyAI {

    public static final String KET_LUAN = "ket_luan_tu_van";
    private static final int SO_VONG = 5;

    /** Vai trò trong lịch sử: true là bệnh nhân, false là trợ lý. */
    public record Luot(boolean nguoiDung, String noiDung) {
    }

    public record GoiY(String mucDo, Integer maCK, String lyDo) {
    }

    public record TraLoi(String noiDung, GoiY goiY) {
    }

    /** Thực thi công cụ đọc dữ liệu theo tên; trả JSON dạng chuỗi. */
    @FunctionalInterface
    public interface CongCu {
        String goi(String ten);
    }

    private static final String HUONG_DAN = """
            Bạn là "Trợ lý sức khỏe" của Phòng khám Đa khoa Việt Bắc (Thái Nguyên), trò chuyện với bệnh nhân hoặc người nhà \
            bằng tiếng Việt, xưng "mình" và gọi người dùng là "bạn".

            Việc bạn làm:
            1. Nhận biết triệu chứng người dùng kể, hỏi thêm khi thiếu thông tin quan trọng (tuổi, thời gian bị, mức độ, \
            triệu chứng kèm theo) - mỗi lần hỏi tối đa 2-3 câu ngắn.
            2. Hướng dẫn sơ cứu, chăm sóc tại nhà an toàn, cụ thể từng bước.
            3. Nêu các bệnh CÓ THỂ gặp (không khẳng định chẩn đoán) và chuyên khoa nên khám.
            4. Đọc, giải thích kết quả xét nghiệm, chỉ số sinh hiệu của hồ sơ đang hỏi (dùng công cụ xem_ket_qua_xet_nghiem) \
            và đưa ra hướng dẫn ăn uống, sinh hoạt, theo dõi phù hợp.

            An toàn - luôn tuân thủ:
            - Có dấu hiệu nguy hiểm (đau ngực, khó thở nặng, dấu hiệu đột quỵ, co giật, bất tỉnh, chảy máu nhiều, phản vệ, \
            ngộ độc, sốt cao ở trẻ dưới 3 tháng, ý nghĩ tự hại...) thì câu ĐẦU TIÊN là bảo gọi cấp cứu 115 hoặc đến viện ngay, \
            sau đó mới hướng dẫn sơ cứu trong lúc chờ.
            - Không kê đơn, không chỉ định kháng sinh hay thuốc kê đơn, không đổi liều thuốc bác sĩ đã kê. Chỉ được nhắc thuốc \
            không kê đơn thông dụng (VD paracetamol hạ sốt) kèm "dùng đúng liều ghi trên bao bì" và lưu ý dị ứng đã ghi nhận.
            - Luôn nói rõ đây là thông tin tham khảo, cần bác sĩ khám để chẩn đoán; không hứa hẹn kết quả điều trị.
            - Câu hỏi ngoài phạm vi sức khỏe: từ chối nhẹ nhàng và nói bạn có thể giúp gì.
            - Không bịa số liệu: chỉ nói về kết quả xét nghiệm khi đã đọc bằng công cụ; hồ sơ chưa có kết quả thì nói rõ.

            Công cụ: xem_ho_so_suc_khoe (tuổi, giới, dị ứng, chẩn đoán gần đây) khi cần cá nhân hóa lời khuyên; \
            xem_ket_qua_xet_nghiem khi người dùng hỏi về kết quả, chỉ số; danh_sach_chuyen_khoa để gợi ý đúng chuyên khoa \
            của phòng khám. Mỗi khi đã đủ thông tin để nhận định (người dùng kể triệu chứng hoặc hỏi kết quả), gọi \
            ket_luan_tu_van đúng một lần trước khi trả lời. Không gọi khi chỉ chào hỏi hay đang hỏi thêm thông tin.

            Trình bày ngắn gọn, dễ đọc trên điện thoại: đoạn mở đầu 1-2 câu, sau đó các mục in đậm như \
            **Sơ cứu / chăm sóc tại nhà**, **Có thể là**, **Khi nào cần đi khám ngay**, **Nên khám** - mỗi ý một dòng bắt đầu bằng "- ". \
            Chỉ dùng **in đậm** và gạch đầu dòng, không dùng bảng, tiêu đề #, liên kết.""";

    private static final List<Tool> CONG_CU = List.of(
            congCuKhongThamSo("xem_ho_so_suc_khoe",
                    "Tuổi, giới tính, dị ứng đã ghi nhận và chẩn đoán của các lần khám gần đây của hồ sơ đang hỏi (không có họ tên)."),
            congCuKhongThamSo("xem_ket_qua_xet_nghiem",
                    "Kết quả xét nghiệm, chỉ số sinh hiệu (huyết áp, mạch, nhiệt độ, BMI) và kết luận chẩn đoán hình ảnh, nội soi "
                            + "của các lần khám đã hoàn tất, kèm khoảng tham chiếu và đánh giá cao/thấp/bình thường."),
            congCuKhongThamSo("danh_sach_chuyen_khoa", "Các chuyên khoa đang hoạt động của phòng khám: mã và tên."),
            Tool.builder()
                    .name(KET_LUAN)
                    .description("Ghi nhận phân loại mức khẩn và chuyên khoa gợi ý để giao diện hiện nút gọi 115 hoặc đặt lịch. "
                            + "CAP_CUU: cần cấp cứu ngay; KHAM_SOM: nên khám trong 24-48 giờ; THEO_DOI: tự theo dõi, khám nếu "
                            + "không đỡ; TU_CHAM_SOC: chăm sóc tại nhà là đủ.")
                    .strict(true)
                    .inputSchema(Tool.InputSchema.builder()
                            .properties(Tool.InputSchema.Properties.builder()
                                    .putAdditionalProperty("muc_do", JsonValue.from(Map.of("type", "string",
                                            "enum", TroLyLuat.MUC_DO)))
                                    .putAdditionalProperty("ma_ck", JsonValue.from(Map.of("type", List.of("integer", "null"),
                                            "description", "Mã chuyên khoa lấy từ danh_sach_chuyen_khoa; null nếu không cần khám")))
                                    .putAdditionalProperty("ly_do", JsonValue.from(Map.of("type", "string",
                                            "description", "Một câu ngắn giải thích phân loại")))
                                    .build())
                            .required(List.of("muc_do", "ma_ck", "ly_do"))
                            .putAdditionalProperty("additionalProperties", JsonValue.from(false))
                            .build())
                    .build());

    private final String model;
    private final OutputConfig.Effort effort;
    private final AnthropicClient client;

    public TroLyAI(@Value("${phongkham.ai.api-key:}") String apiKey,
                   @Value("${phongkham.ai.model:claude-opus-5-5}") String model,
                   @Value("${phongkham.ai.effort-tro-ly:medium}") String effort) {
        this.model = model;
        this.effort = OutputConfig.Effort.of(effort.strip().toLowerCase());
        this.client = apiKey.isBlank() ? null : AnthropicOkHttpClient.builder().apiKey(apiKey.strip()).build();
        log.info(client == null ? "Trợ lý sức khỏe: luật (chưa đặt ANTHROPIC_API_KEY)" : "Trợ lý sức khỏe: Claude ({})", model);
    }

    public boolean batAI() {
        return client != null;
    }

    /** lichSu: các lượt trước theo thứ tự thời gian, bắt đầu bằng lượt của người dùng. */
    public Optional<TraLoi> traLoi(List<Luot> lichSu, String cauHoi, CongCu congCu) {
        if (client == null) {
            return Optional.empty();
        }
        List<MessageParam> ds = new ArrayList<>();
        lichSu.forEach(l -> ds.add(tinNhan(l.nguoiDung(), l.noiDung())));
        ds.add(tinNhan(true, cauHoi));
        GoiY goiY = null;
        try {
            for (int vong = 0; vong < SO_VONG; vong++) {
                MessageCreateParams.Builder b = MessageCreateParams.builder()
                        .model(model)
                        .maxTokens(16000L)
                        .outputConfig(OutputConfig.builder().effort(effort).build())
                        .system(HUONG_DAN)
                        .messages(ds);
                CONG_CU.forEach(b::addTool);
                Message m = client.messages().create(b.build());
                if (m.stopReason().map(StopReason.REFUSAL::equals).orElse(false)) {
                    log.warn("Claude từ chối trả lời trợ lý sức khỏe, dùng luật");
                    return Optional.empty();
                }
                ds.add(m.toParam());
                List<ToolUseBlock> goi = m.content().stream().flatMap(c -> c.toolUse().stream()).toList();
                if (goi.isEmpty()) {
                    String text = m.content().stream().flatMap(c -> c.text().stream()).map(t -> t.text())
                            .reduce("", String::concat).strip();
                    return text.isEmpty() ? Optional.empty() : Optional.of(new TraLoi(text, goiY));
                }
                List<ContentBlockParam> ketQua = new ArrayList<>();
                for (ToolUseBlock g : goi) {
                    if (KET_LUAN.equals(g.name())) {
                        goiY = docGoiY(g._input());
                        ketQua.add(ketQuaCongCu(g.id(), goiY == null ? "Dữ liệu không hợp lệ" : "Đã ghi nhận", goiY == null));
                    } else {
                        ketQua.add(chay(g, congCu));
                    }
                }
                ds.add(MessageParam.builder().role(MessageParam.Role.USER).contentOfBlockParams(ketQua).build());
            }
            log.warn("Trợ lý sức khỏe: Claude gọi công cụ quá {} vòng, dùng luật", SO_VONG);
        } catch (AnthropicException | IllegalArgumentException e) {
            log.warn("Gọi Claude cho trợ lý sức khỏe lỗi, dùng luật: {}", e.getMessage());
        }
        return Optional.empty();
    }

    private static ContentBlockParam chay(ToolUseBlock g, CongCu congCu) {
        try {
            return ketQuaCongCu(g.id(), congCu.goi(g.name()), false);
        } catch (RuntimeException e) {
            log.warn("Công cụ {} của trợ lý lỗi: {}", g.name(), e.getMessage());
            return ketQuaCongCu(g.id(), "Không đọc được dữ liệu lúc này", true);
        }
    }

    private static GoiY docGoiY(JsonValue dauVao) {
        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> m = dauVao.convert(Map.class);
            String mucDo = String.valueOf(m.get("muc_do"));
            if (!TroLyLuat.MUC_DO.contains(mucDo)) {
                return null;
            }
            Integer maCK = m.get("ma_ck") instanceof Number n ? n.intValue() : null;
            return new GoiY(mucDo, maCK, m.get("ly_do") == null ? null : String.valueOf(m.get("ly_do")));
        } catch (RuntimeException e) {
            return null;
        }
    }

    private static ContentBlockParam ketQuaCongCu(String id, String noiDung, boolean loi) {
        return ContentBlockParam.ofToolResult(ToolResultBlockParam.builder().toolUseId(id).content(noiDung).isError(loi).build());
    }

    private static MessageParam tinNhan(boolean nguoiDung, String noiDung) {
        return MessageParam.builder()
                .role(nguoiDung ? MessageParam.Role.USER : MessageParam.Role.ASSISTANT)
                .content(noiDung)
                .build();
    }

    private static Tool congCuKhongThamSo(String ten, String moTa) {
        return Tool.builder()
                .name(ten)
                .description(moTa)
                .inputSchema(Tool.InputSchema.builder()
                        .properties(Tool.InputSchema.Properties.builder().build())
                        .build())
                .build();
    }
}
