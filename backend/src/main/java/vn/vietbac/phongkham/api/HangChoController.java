package vn.vietbac.phongkham.api;

import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.dichvu.HangChoService;
import vn.vietbac.phongkham.xacthuc.CanQuyen;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/** UC6.8 theo dõi lượt khám hôm nay, UC7.9 màn hình gọi số: lễ tân xem cả tầng, bác sĩ xem phòng của mình. */
@RestController
@RequestMapping("/api")
public class HangChoController {

    private final HangChoService hangCho;
    private final TruyVan tv;

    public HangChoController(HangChoService hangCho, TruyVan tv) {
        this.hangCho = hangCho;
        this.tv = tv;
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

    @GetMapping("/man-hinh-goi-so/phong-cua-toi")
    @CanQuyen({"KHAM.THUC_HIEN", "CLS.THUC_HIEN"})
    public Map<String, Object> manHinhPhongCuaToi(@RequestParam(value = "sau", required = false) Long sauMaGoi,
                                                  NguoiDung nd) {
        return hangCho.manHinhPhongCuaToi(nd, sauMaGoi);
    }
}
