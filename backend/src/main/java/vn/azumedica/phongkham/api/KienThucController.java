package vn.azumedica.phongkham.api;

import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import vn.azumedica.phongkham.dichvu.KhoKienThucService;
import vn.azumedica.phongkham.xacthuc.CanQuyen;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/** UC12.6: quản trị viên quản lý kho kiến thức của trợ lý sức khỏe (RAG) và thử tìm kiếm. */
@RestController
@RequestMapping("/api/kien-thuc")
public class KienThucController {

    private static final String QUYEN = "CHATBOT.TRI_THUC";

    private final KhoKienThucService kho;

    public KienThucController(KhoKienThucService kho) {
        this.kho = kho;
    }

    public record Muc(@JsonProperty("chu_de") String chuDe, @JsonProperty("tieu_de") String tieuDe,
                      @JsonProperty("noi_dung") String noiDung, @JsonProperty("tu_khoa") String tuKhoa,
                      @JsonProperty("nguon") String nguon) {
        KhoKienThucService.MucNhap nhap() {
            return new KhoKienThucService.MucNhap(chuDe, tieuDe, noiDung, tuKhoa, nguon);
        }
    }

    public record TrangThai(@JsonProperty("hoat_dong") boolean hoatDong) {
    }

    @GetMapping
    @CanQuyen(QUYEN)
    public Map<String, Object> ds(@RequestParam(value = "chu_de", required = false) String chuDe,
                                  @RequestParam(value = "tu_khoa", required = false) String tuKhoa) {
        return Map.of("ds", kho.ds(chuDe, tuKhoa), "tim_theo_nghia", kho.timTheoNghia());
    }

    @PostMapping
    @CanQuyen(QUYEN)
    public Map<String, Object> them(@RequestBody Muc b, NguoiDung nd) {
        return Map.of("ma_kt", kho.luu(null, b.nhap(), nd.maTK()));
    }

    @PutMapping("/{maKT}")
    @CanQuyen(QUYEN)
    public Map<String, Object> sua(@PathVariable Integer maKT, @RequestBody Muc b, NguoiDung nd) {
        kho.luu(maKT, b.nhap(), nd.maTK());
        return XacThucController.OK;
    }

    @PostMapping("/{maKT}/trang-thai")
    @CanQuyen(QUYEN)
    public Map<String, Object> trangThai(@PathVariable Integer maKT, @RequestBody TrangThai b, NguoiDung nd) {
        kho.doiTrangThai(maKT, b.hoatDong(), nd.maTK());
        return XacThucController.OK;
    }

    /** Tính lại vector cho mục mới, đã sửa (bình thường chạy tự động mỗi 5 phút). */
    @PostMapping("/dong-bo")
    @CanQuyen(QUYEN)
    public Map<String, Object> dongBo() {
        return Map.of("so_luong", kho.dongBoVector());
    }

    /** Thử tìm: xem trợ lý sẽ lấy những đoạn nào cho một câu hỏi. */
    @GetMapping("/tim")
    @CanQuyen(QUYEN)
    public List<Map<String, Object>> tim(@RequestParam("q") String q) {
        return kho.tim(q, 5).stream().map(k -> Map.<String, Object>of("MaKT", k.muc().maKT(), "ChuDe", k.muc().chuDe(),
                "TieuDe", k.muc().tieuDe(), "Diem", Math.round(k.diem() * 1000) / 1000.0)).toList();
    }
}
