package vn.azumedica.phongkham.chung;

/**
 * Kiểu dữ liệu chung của trợ lý sức khỏe (UC14.1, UC14.2): lượt hội thoại, gợi ý mức khẩn và câu trả lời. Trợ lý chỉ
 * dùng mô hình chạy trên máy chủ phòng khám (Ollama) hoặc luật, không gửi câu hỏi hay hồ sơ bệnh án ra dịch vụ bên ngoài.
 */
public final class TroLyAI {

    private TroLyAI() {
    }

    /** Vai trò trong lịch sử: true là bệnh nhân, false là trợ lý. */
    public record Luot(boolean nguoiDung, String noiDung) {
    }

    public record GoiY(String mucDo, Integer maCK, String lyDo) {
    }

    public record TraLoi(String noiDung, GoiY goiY) {
    }
}
