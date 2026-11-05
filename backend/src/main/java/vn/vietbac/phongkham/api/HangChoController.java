package vn.vietbac.phongkham.api;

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

import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.dichvu.HangChoService;
import vn.vietbac.phongkham.xacthuc.CanQuyen;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/** UC6.8 theo dõi lượt khám hôm nay, UC7.9 màn hình gọi số ở sảnh, UC6.7 bệnh nhân tự check-in bằng mã QR. */
@RestController
@RequestMapping("/api")
public class HangChoController {

    private final HangChoService hangCho;
    private final TruyVan tv;

    public HangChoController(HangChoService hangCho, TruyVan tv) {
        this.hangCho = hangCho;
        this.tv = tv;
    }

    public record TuCheckIn(String ma, @JsonProperty("trieu_chung") String trieuChung,
                            @JsonProperty("khong_dung_bhyt") Boolean khongDungBhyt) {
    }

    @GetMapping("/lich-hen/hom-nay")
    @CanQuyen("LICH_HEN.DAT")
    public List<Map<String, Object>> luotHomNay(NguoiDung nd) {
        return hangCho.luotHomNay(nd);
    }

    @GetMapping("/man-hinh-goi-so/tang")
    @CanQuyen("LICH_HEN.DUYET")
    public List<Map<String, Object>> dsTang() {
        return tv.ds("SELECT MaTang, SoTang, TenTang FROM Tang ORDER BY SoTang");
    }

    @GetMapping("/man-hinh-goi-so")
    @CanQuyen("LICH_HEN.DUYET")
    public Map<String, Object> manHinh(@RequestParam("tang") Integer maTang,
                                       @RequestParam(value = "sau", required = false) Long sauMaGoi) {
        return hangCho.manHinh(maTang, sauMaGoi);
    }

    @GetMapping("/check-in")
    @CanQuyen("LICH_HEN.DAT")
    public List<Map<String, Object>> dsTuCheckIn(@RequestParam("ma") String ma, NguoiDung nd) {
        return hangCho.dsTuCheckIn(nd, ma);
    }

    @PostMapping("/check-in/{maLK}")
    @CanQuyen("LICH_HEN.DAT")
    public Map<String, Object> tuCheckIn(@PathVariable Integer maLK, @RequestBody TuCheckIn b, NguoiDung nd) {
        // BR37: tự check-in không dùng thẻ BHYT; dùng thẻ thì lễ tân kiểm tra tại quầy
        if (!Boolean.TRUE.equals(b.khongDungBhyt())) {
            throw new LoiNghiepVu("Lượt khám dùng thẻ BHYT cần check-in tại quầy tiếp đón");
        }
        return hangCho.tuCheckIn(nd, maLK, b.ma(), b.trieuChung());
    }
}
