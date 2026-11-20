package vn.azumedica.phongkham.chung;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import lombok.extern.slf4j.Slf4j;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

/**
 * Gọi mô hình mở chạy trên máy chủ phòng khám qua Ollama (UC14.1): tạo vector nhúng cho kho kiến thức (RAG) và sinh câu
 * trả lời. Dữ liệu bệnh nhân không rời khỏi máy chủ. LLM_URL trống hoặc Ollama chưa chạy, chưa tải mô hình thì các hàm
 * trả rỗng để nơi gọi dùng cách khác (Claude hoặc luật).
 */
@Slf4j
@Component
public class Ollama {

    private static final Duration KIEM_TRA_LAI = Duration.ofSeconds(60);
    /** Cửa sổ ngữ cảnh dùng chung cho mọi lời gọi: đổi num_ctx giữa các lời gọi buộc Ollama nạp lại mô hình (chậm). */
    static final int SO_TOKEN_NGU_CANH = 8192;

    private final ObjectMapper json;
    private final String url;
    private final String moHinh;
    private final String moHinhNhung;
    private final HttpClient http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build();

    private volatile boolean sanSang;
    private volatile long lanKiemTra;

    public Ollama(ObjectMapper json, @Value("${phongkham.llm.url:}") String url,
                  @Value("${phongkham.llm.model:qwen2.5:7b}") String moHinh,
                  @Value("${phongkham.llm.nhung:bge-m3}") String moHinhNhung) {
        this.json = json;
        this.url = url.strip().replaceAll("/+$", "");
        this.moHinh = moHinh.strip();
        this.moHinhNhung = moHinhNhung.strip();
        log.info(this.url.isEmpty() ? "Mô hình trên máy: tắt (LLM_URL trống)" : "Mô hình trên máy: {} ({}), tìm kiếm: {}",
                this.url, this.moHinh, this.moHinhNhung);
    }

    public String moHinh() {
        return moHinh;
    }

    public String moHinhNhung() {
        return moHinhNhung;
    }

    /** Ollama đang chạy và đã có đủ hai mô hình; kết quả nhớ 60 giây để không hỏi lại mỗi tin nhắn. */
    public boolean sanSang() {
        if (url.isEmpty()) {
            return false;
        }
        long bayGio = System.currentTimeMillis();
        if (bayGio - lanKiemTra > KIEM_TRA_LAI.toMillis()) {
            lanKiemTra = bayGio;
            sanSang = kiemTra();
        }
        return sanSang;
    }

    private boolean kiemTra() {
        try {
            JsonNode tags = json.readTree(gui("GET", "/api/tags", null, Duration.ofSeconds(3)));
            List<String> co = new ArrayList<>();
            tags.path("models").forEach(m -> co.add(m.path("name").asString()));
            boolean du = co.stream().anyMatch(n -> trung(n, moHinh)) && co.stream().anyMatch(n -> trung(n, moHinhNhung));
            if (!du) {
                log.info("Ollama chạy nhưng chưa đủ mô hình ({}, {}); đang có {}", moHinh, moHinhNhung, co);
            }
            return du;
        } catch (IOException | RuntimeException e) {
            return false;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return false;
        }
    }

    /** "bge-m3" khớp "bge-m3:latest"; "qwen2.5:7b" khớp đúng tên đó. */
    private static boolean trung(String coSan, String can) {
        return coSan.equals(can) || coSan.equals(can + ":latest");
    }

    /** Vector nhúng cho danh sách văn bản (cùng thứ tự); lỗi thì rỗng. */
    public Optional<List<float[]>> nhung(List<String> vanBan) {
        if (url.isEmpty() || vanBan.isEmpty()) {
            return Optional.empty();
        }
        try {
            // Mô hình tìm kiếm chạy bằng CPU (num_gpu 0) để card đồ họa 6 GB dành trọn cho mô hình trả lời; nếu cả hai cùng
            // nằm trên card thì Ollama phải đẩy qua đẩy lại, mỗi câu hỏi chờ nạp lại mô hình vài chục giây
            String kq = gui("POST", "/api/embed", Map.of("model", moHinhNhung, "input", vanBan, "keep_alive", "30m",
                    "options", Map.of("num_gpu", 0)), Duration.ofSeconds(120));
            List<float[]> ds = new ArrayList<>();
            for (JsonNode v : json.readTree(kq).path("embeddings")) {
                float[] f = new float[v.size()];
                for (int i = 0; i < f.length; i++) {
                    f[i] = (float) v.get(i).asDouble();
                }
                ds.add(f);
            }
            return ds.size() == vanBan.size() ? Optional.of(ds) : Optional.empty();
        } catch (IOException | RuntimeException e) {
            log.warn("Ollama tạo vector lỗi: {}", e.getMessage());
            return Optional.empty();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return Optional.empty();
        }
    }

    /** Trò chuyện một lượt (không dùng công cụ); tinNhan theo dạng {role, content}. Lỗi hoặc rỗng thì Optional rỗng. */
    public Optional<String> troChuyen(List<Map<String, String>> tinNhan) {
        if (url.isEmpty()) {
            return Optional.empty();
        }
        try {
            String kq = gui("POST", "/api/chat", Map.of(
                    "model", moHinh,
                    "messages", tinNhan,
                    "stream", false,
                    "keep_alive", "30m",
                    // Nhiệt độ thấp: trả lời bám tài liệu, ít bịa
                    "options", Map.of("temperature", 0.2, "num_ctx", SO_TOKEN_NGU_CANH)), Duration.ofSeconds(150));
            String text = json.readTree(kq).path("message").path("content").asString("").strip();
            return text.isEmpty() ? Optional.empty() : Optional.of(text);
        } catch (IOException | RuntimeException e) {
            log.warn("Ollama trả lời lỗi: {}", e.getMessage());
            sanSang = false;
            return Optional.empty();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return Optional.empty();
        }
    }

    /**
     * Trả lời đúng một đối tượng JSON theo lược đồ (Ollama ép định dạng đầu ra), nhiệt độ 0 để cùng câu luôn ra cùng
     * kết quả; dùng cho phân loại đánh giá, góp ý. Cùng num_ctx với trò chuyện để Ollama không phải nạp lại mô hình.
     */
    public Optional<String> json(List<Map<String, String>> tinNhan, Map<String, Object> luocDo) {
        return json(tinNhan, luocDo, CHO_PHAN_LOAI);
    }

    /** Mặc định chờ một lượt phân loại (gồm cả lúc nạp mô hình lần đầu). */
    private static final Duration CHO_PHAN_LOAI = Duration.ofSeconds(90);

    /** Như trên, chờ tối đa choToiDa (VD phần thời gian còn lại khi quản trị viên bấm "Phân tích ngay"). */
    public Optional<String> json(List<Map<String, String>> tinNhan, Map<String, Object> luocDo, Duration choToiDa) {
        if (url.isEmpty()) {
            return Optional.empty();
        }
        try {
            String kq = gui("POST", "/api/chat", Map.of(
                    "model", moHinh,
                    "messages", tinNhan,
                    "stream", false,
                    "format", luocDo,
                    "keep_alive", "30m",
                    "options", Map.of("temperature", 0, "num_ctx", SO_TOKEN_NGU_CANH)), choToiDa);
            String text = json.readTree(kq).path("message").path("content").asString("").strip();
            return text.isEmpty() ? Optional.empty() : Optional.of(text);
        } catch (IOException | RuntimeException e) {
            log.warn("Ollama phân loại lỗi: {}", e.getMessage());
            return Optional.empty();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return Optional.empty();
        }
    }

    /** Nạp sẵn mô hình vào card đồ họa để câu hỏi đầu tiên không phải chờ nạp. */
    public void napSan() {
        if (!sanSang()) {
            return;
        }
        try {
            gui("POST", "/api/generate", Map.of("model", moHinh, "keep_alive", "30m"), Duration.ofSeconds(120));
            log.info("Đã nạp sẵn mô hình {} vào bộ nhớ", moHinh);
        } catch (IOException | RuntimeException e) {
            log.warn("Nạp sẵn mô hình lỗi: {}", e.getMessage());
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    private String gui(String phuongThuc, String duong, Object duLieu, Duration choToiDa)
            throws IOException, InterruptedException {
        HttpRequest.Builder b = HttpRequest.newBuilder(URI.create(url + duong)).timeout(choToiDa);
        if (duLieu == null) {
            b.GET();
        } else {
            b.header("Content-Type", "application/json")
                    .method(phuongThuc, HttpRequest.BodyPublishers.ofString(json.writeValueAsString(duLieu)));
        }
        HttpResponse<String> r = http.send(b.build(), HttpResponse.BodyHandlers.ofString());
        if (r.statusCode() / 100 != 2) {
            throw new IOException("HTTP " + r.statusCode() + ": " + r.body().substring(0, Math.min(200, r.body().length())));
        }
        return r.body();
    }
}
