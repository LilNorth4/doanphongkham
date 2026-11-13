package vn.vietbac.phongkham.api;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import vn.vietbac.phongkham.dichvu.YeuCauDoiCaService;
import vn.vietbac.phongkham.xacthuc.CanQuyen;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/** UC4.5: bác sĩ xin nghỉ / đổi ca đã xếp, quản trị viên duyệt. */
@RestController
@RequestMapping("/api/lich-lam-viec/yeu-cau")
public class YeuCauDoiCaController {

    private static final String DANG_KY = "LICH_LV.DANG_KY";
    private static final String QUAN_LY = "LICH_LV.QUAN_LY";

    private final YeuCauDoiCaService yeuCau;

    public YeuCauDoiCaController(YeuCauDoiCaService yeuCau) {
        this.yeuCau = yeuCau;
    }

    public record GuiYeuCau(@JsonProperty("ma_ca") Integer maCa, String loai, @JsonProperty("ngay_moi") LocalDate ngayMoi,
                            @JsonProperty("ca_moi") String caMoi, @JsonProperty("ly_do") String lyDo) {
    }

    // ---------- Bác sĩ ----------

    @GetMapping("/cua-toi")
    @CanQuyen(DANG_KY)
    public List<Map<String, Object>> cuaToi(NguoiDung nd) {
        return yeuCau.ds(nd.maNV(), null);
    }

    @PostMapping
    @CanQuyen(DANG_KY)
    public Map<String, Object> gui(@RequestBody GuiYeuCau b, NguoiDung nd) {
        return Map.of("ma_yc", yeuCau.gui(nd.maNV(), b.maCa(), b.loai(), b.ngayMoi(), b.caMoi(), b.lyDo()));
    }

    @PostMapping("/{maYC}/rut")
    @CanQuyen(DANG_KY)
    public Map<String, Object> rut(@PathVariable Integer maYC, NguoiDung nd) {
        yeuCau.rut(maYC, nd.maNV());
        return XacThucController.OK;
    }

    // ---------- Quản trị viên ----------

    @GetMapping
    @CanQuyen(QUAN_LY)
    public List<Map<String, Object>> ds(@RequestParam(value = "trang_thai", required = false) List<String> trangThai) {
        return yeuCau.ds(null, trangThai);
    }

    @GetMapping("/cho-duyet")
    @CanQuyen(QUAN_LY)
    public Map<String, Object> soChoDuyet() {
        return Map.of("so_luong", yeuCau.soChoDuyet());
    }

    @PostMapping("/{maYC}/duyet")
    @CanQuyen(QUAN_LY)
    public Map<String, Object> duyet(@PathVariable Integer maYC, NguoiDung nd) {
        return yeuCau.duyet(maYC, nd.maNV(), nd.maTK());
    }

    @PostMapping("/{maYC}/tu-choi")
    @CanQuyen(QUAN_LY)
    public Map<String, Object> tuChoi(@PathVariable Integer maYC, @RequestBody DatLichController.LyDo b, NguoiDung nd) {
        yeuCau.tuChoi(maYC, b.lyDo(), nd.maNV(), nd.maTK());
        return XacThucController.OK;
    }
}
