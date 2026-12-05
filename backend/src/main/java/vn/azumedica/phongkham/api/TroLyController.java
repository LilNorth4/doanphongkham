package vn.azumedica.phongkham.api;

import java.io.IOException;
import java.io.PrintWriter;
import java.time.Duration;
import java.util.Map;

import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import tools.jackson.databind.ObjectMapper;
import vn.azumedica.phongkham.chung.LoiNghiepVu;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import vn.azumedica.phongkham.chung.GioiHanTanSuat;
import vn.azumedica.phongkham.dichvu.TroLySucKhoeService;
import vn.azumedica.phongkham.dichvu.TuVanSauKhamService;
import vn.azumedica.phongkham.xacthuc.CanQuyen;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/** Gói 14: trợ lý sức khỏe (UC14.1), tư vấn sau khám (UC14.2) – triệu chứng, sơ cứu, đọc kết quả xét nghiệm của bản thân hoặc người thân. */
@Slf4j
@RestController
@RequestMapping("/api/tro-ly")
public class TroLyController {

    private static final String QUYEN = "AI.TU_VAN";
    /** Mỗi câu hỏi có thể gọi mô hình AI (tốn phí / card đồ họa): một tài khoản tối đa 20 câu mỗi phút
     *  (người thật hỏi dồn các câu tra cứu ngắn vẫn dưới mức này, chỉ chặn gửi tự động / dồn dập). */
    private static final int SO_CAU_MOI_PHUT = 20;
    private static final String QUA_NHANH = "Bạn gửi câu hỏi hơi nhanh. Vui lòng đợi khoảng một phút rồi hỏi tiếp.";

    private final TroLySucKhoeService troLy;
    private final TuVanSauKhamService tuVan;
    private final GioiHanTanSuat gioiHan;
    private final ObjectMapper json;

    public TroLyController(TroLySucKhoeService troLy, TuVanSauKhamService tuVan, GioiHanTanSuat gioiHan, ObjectMapper json) {
        this.troLy = troLy;
        this.tuVan = tuVan;
        this.gioiHan = gioiHan;
        this.json = json;
    }

    /** Câu hỏi thường và "Hỏi AI về kết quả này" dùng chung một hạn mức theo tài khoản. */
    private void kiemTraTanSuat(NguoiDung nd) {
        gioiHan.kiemTra("tro-ly:" + nd.maTK(), SO_CAU_MOI_PHUT, Duration.ofMinutes(1), QUA_NHANH);
    }

    public record CauHoi(@JsonProperty("noi_dung") String noiDung, @JsonProperty("ma_bn") Integer maBN) {
    }

    public record HoSo(@JsonProperty("ma_bn") Integer maBN) {
    }

    @GetMapping
    @CanQuyen(QUYEN)
    public Map<String, Object> hoiThoai(@RequestParam(value = "ma_bn", required = false) Integer maBN, NguoiDung nd) {
        return troLy.hoiThoai(nd, maBN);
    }

    @PostMapping("/tin-nhan")
    @CanQuyen(QUYEN)
    public Map<String, Object> gui(@RequestBody CauHoi b, NguoiDung nd) {
        kiemTraTanSuat(nd);
        return troLy.gui(nd, b.maBN(), b.noiDung());
    }

    /**
     * Như /tin-nhan nhưng trả dạng luồng sự kiện (text/event-stream) để chữ hiện dần khi mô hình trên máy đang viết:
     * "chu" {t} cho từng đoạn, cuối cùng "xong" {MaHT, TinNhan} là câu trả lời đã hoàn chỉnh (thay phần hiện dần), hoặc
     * "loi" {detail}. Lỗi kiểm tra đầu vào, quá tần suất ném trước khi mở luồng nên vẫn trả JSON lỗi như thường.
     * Ghi thẳng ra luồng phản hồi trong luồng xử lý của yêu cầu (đồng bộ), không cần cơ chế bất đồng bộ của Spring.
     */
    @PostMapping("/tin-nhan/luong")
    @CanQuyen(QUYEN)
    public void guiLuong(@RequestBody CauHoi b, NguoiDung nd, HttpServletResponse res) throws IOException {
        kiemTraTanSuat(nd);
        if (b.noiDung() == null || b.noiDung().isBlank()) {
            throw new LoiNghiepVu("Vui lòng nhập câu hỏi");
        }
        res.setContentType("text/event-stream");
        res.setCharacterEncoding("UTF-8");
        res.setHeader("Cache-Control", "no-cache");
        // Báo proxy (Apache, Nginx) không gom phản hồi lại rồi mới gửi
        res.setHeader("X-Accel-Buffering", "no");
        PrintWriter out = res.getWriter();
        SuKien suKien = new SuKien(out);
        suKien.gui("bat-dau", Map.of());
        try {
            Map<String, Object> kq = troLy.gui(nd, b.maBN(), b.noiDung(), t -> suKien.gui("chu", Map.of("t", t)));
            suKien.gui("xong", kq);
        } catch (LoiNghiepVu e) {
            suKien.gui("loi", Map.of("detail", e.getMessage()));
        } catch (RuntimeException e) {
            log.error("Trợ lý trả lời dạng luồng lỗi", e);
            suKien.gui("loi", Map.of("detail", "Trợ lý đang gặp sự cố, vui lòng thử lại"));
        }
    }

    /** Ghi một sự kiện SSE và đẩy đi ngay; người dùng đã đóng trang thì bỏ qua (mô hình vẫn viết xong, câu trả lời vẫn được lưu). */
    private final class SuKien {
        private final PrintWriter out;

        SuKien(PrintWriter out) {
            this.out = out;
        }

        void gui(String ten, Object duLieu) {
            out.write("event: " + ten + "\ndata: " + json.writeValueAsString(duLieu) + "\n\n");
            out.flush();
        }
    }

    /** Tin cũ hơn tin "truoc" của một cuộc trò chuyện (nút "Xem tin cũ hơn"). */
    @GetMapping("/{maHT}/tin-cu")
    @CanQuyen(QUYEN)
    public Map<String, Object> tinCu(@PathVariable Integer maHT, @RequestParam("truoc") Long truoc, NguoiDung nd) {
        return troLy.tinCu(nd, maHT, truoc);
    }

    @PostMapping("/moi")
    @CanQuyen(QUYEN)
    public Map<String, Object> moi(@RequestBody HoSo b, NguoiDung nd) {
        return troLy.moi(nd, b.maBN());
    }

    /** UC14.2: "Hỏi AI về kết quả này" ở một lần khám đã hoàn tất của bản thân hoặc người thân. */
    @PostMapping("/luot-kham/{maLK}")
    @CanQuyen(QUYEN)
    public Map<String, Object> giaiThichLuot(@PathVariable Integer maLK, NguoiDung nd) {
        kiemTraTanSuat(nd);
        return tuVan.giaiThich(nd, maLK);
    }
}
