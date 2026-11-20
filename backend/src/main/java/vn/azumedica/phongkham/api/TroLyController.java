package vn.azumedica.phongkham.api;

import java.time.Duration;
import java.util.Map;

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

    public TroLyController(TroLySucKhoeService troLy, TuVanSauKhamService tuVan, GioiHanTanSuat gioiHan) {
        this.troLy = troLy;
        this.tuVan = tuVan;
        this.gioiHan = gioiHan;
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
