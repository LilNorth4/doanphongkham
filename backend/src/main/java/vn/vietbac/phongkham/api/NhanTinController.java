package vn.vietbac.phongkham.api;

import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.LoiQuyen;
import vn.vietbac.phongkham.dichvu.NhanTinService;
import vn.vietbac.phongkham.xacthuc.CanQuyen;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/** UC13.11, UC7.14: nhận tin nhắn đặt lịch từ Zalo / Messenger và hộp thư đặt lịch của lễ tân. */
@RestController
@RequestMapping("/api")
public class NhanTinController {

    private final NhanTinService nhanTin;

    public NhanTinController(NhanTinService nhanTin) {
        this.nhanTin = nhanTin;
    }

    @Value("${phongkham.che-do-thu}")
    private String cheDoThu;

    /** Khóa chung với dịch vụ chuyển tiếp tin nhắn Zalo OA / Messenger; để trống thì cổng nhận tin bị tắt. */
    @Value("${phongkham.nhan-tin.khoa:}")
    private String khoaCong;

    public record TinNhanDen(String kenh, @JsonProperty("ma_nguoi_dung") String maNguoiDung,
                             @JsonProperty("ten_hien_thi") String tenHienThi, @JsonProperty("noi_dung") String noiDung) {
    }

    public record NoiDung(@JsonProperty("noi_dung") String noiDung) {
    }

    private boolean batCheDoThu() {
        return "1".equals(cheDoThu) || "true".equalsIgnoreCase(cheDoThu);
    }

    // ---------- Cổng nhận tin (dịch vụ chuyển tiếp của Zalo OA / Messenger gọi vào) ----------

    @PostMapping("/nhan-tin/webhook")
    public Map<String, Object> webhook(@RequestHeader(value = "X-Nhan-Tin-Khoa", required = false) String khoa,
                                       @RequestBody TinNhanDen b) {
        if (khoaCong.isBlank()) {
            throw new KhongTimThay("Not Found");
        }
        if (khoa == null || !MessageDigest.isEqual(khoaCong.getBytes(StandardCharsets.UTF_8), khoa.getBytes(StandardCharsets.UTF_8))) {
            throw new LoiQuyen("Sai khóa cổng nhận tin");
        }
        return nhanTin.nhanTin(b.kenh(), b.maNguoiDung(), b.tenHienThi(), b.noiDung());
    }

    // ---------- Chế độ thử: trang nhắn tin thử đóng vai khách nhắn qua Zalo / Messenger ----------

    @PostMapping("/dev/nhan-tin")
    public Map<String, Object> nhanTinThu(@RequestBody TinNhanDen b) {
        if (!batCheDoThu()) {
            throw new KhongTimThay("Not Found");
        }
        return nhanTin.nhanTin(b.kenh(), b.maNguoiDung(), b.tenHienThi(), b.noiDung());
    }

    @GetMapping("/dev/nhan-tin")
    public List<Map<String, Object>> hoiThoaiThu(@RequestParam String kenh, @RequestParam("ma_nguoi_dung") String maNguoiDung) {
        if (!batCheDoThu()) {
            throw new KhongTimThay("Not Found");
        }
        return nhanTin.hoiThoaiThu(kenh, maNguoiDung);
    }

    // ---------- Hộp thư đặt lịch của lễ tân ----------

    @GetMapping("/le-tan/yeu-cau-dat-lich")
    @CanQuyen("LICH_HEN.DUYET")
    public List<Map<String, Object>> dsYeuCau(@RequestParam(value = "trang_thai", defaultValue = "CHO_XU_LY") String trangThai) {
        return nhanTin.dsYeuCau(trangThai);
    }

    @GetMapping("/le-tan/yeu-cau-dat-lich/so-cho")
    @CanQuyen("LICH_HEN.DUYET")
    public Map<String, Object> soCho() {
        return Map.of("so_luong", nhanTin.soCho());
    }

    @GetMapping("/le-tan/yeu-cau-dat-lich/{maYC}")
    @CanQuyen("LICH_HEN.DUYET")
    public Map<String, Object> chiTiet(@PathVariable Integer maYC) {
        return nhanTin.chiTiet(maYC);
    }

    @PostMapping("/le-tan/yeu-cau-dat-lich/{maYC}/tra-loi")
    @CanQuyen("LICH_HEN.DUYET")
    public Map<String, Object> traLoi(@PathVariable Integer maYC, @RequestBody NoiDung b, NguoiDung nd) {
        return nhanTin.traLoi(maYC, b.noiDung(), nd.maTK());
    }

    @PostMapping("/le-tan/yeu-cau-dat-lich/{maYC}/dong")
    @CanQuyen("LICH_HEN.DUYET")
    public Map<String, Object> dong(@PathVariable Integer maYC, @RequestBody DatLichController.LyDo b, NguoiDung nd) {
        return nhanTin.dong(maYC, b.lyDo(), nd.maNV(), nd.maTK());
    }
}
