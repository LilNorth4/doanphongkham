package vn.vietbac.phongkham.api;

import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import vn.vietbac.phongkham.dichvu.TroLySucKhoeService;
import vn.vietbac.phongkham.dichvu.TuVanSauKhamService;
import vn.vietbac.phongkham.xacthuc.CanQuyen;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/** Gói 14: trợ lý sức khỏe (UC14.1), tư vấn sau khám (UC14.2) – triệu chứng, sơ cứu, đọc kết quả xét nghiệm của bản thân hoặc người thân. */
@RestController
@RequestMapping("/api/tro-ly")
public class TroLyController {

    private static final String QUYEN = "AI.TU_VAN";

    private final TroLySucKhoeService troLy;
    private final TuVanSauKhamService tuVan;

    public TroLyController(TroLySucKhoeService troLy, TuVanSauKhamService tuVan) {
        this.troLy = troLy;
        this.tuVan = tuVan;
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
        return tuVan.giaiThich(nd, maLK);
    }
}
