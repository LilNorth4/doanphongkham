package vn.azumedica.phongkham.api;

import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.dichvu.HangChoService;
import vn.azumedica.phongkham.dichvu.MatBangService;
import vn.azumedica.phongkham.dichvu.TuyenDiService;
import vn.azumedica.phongkham.xacthuc.CanQuyen;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/** UC6.8 theo dõi lượt khám hôm nay, UC7.9 màn hình gọi số: lễ tân xem cả tầng, bác sĩ xem phòng của mình. */
@RestController
@RequestMapping("/api")
public class HangChoController {

    private final HangChoService hangCho;
    private final TruyVan tv;
    private final TuyenDiService tuyenDi;
    private final MatBangService matBang;

    public HangChoController(HangChoService hangCho, TruyVan tv, TuyenDiService tuyenDi, MatBangService matBang) {
        this.hangCho = hangCho;
        this.tv = tv;
        this.tuyenDi = tuyenDi;
        this.matBang = matBang;
    }

    /** Sơ đồ phòng khám cho bệnh nhân (chỉ xem): các tầng, điểm, đoạn đường. */
    @GetMapping("/so-do-phong-kham")
    @CanQuyen("LICH_HEN.DAT")
    public Map<String, Object> soDoPhongKham() {
        return matBang.soDo();
    }

    /** Bệnh nhân tự tìm đường giữa hai điểm bất kỳ trên sơ đồ (BR22). */
    @GetMapping("/so-do-phong-kham/chi-duong")
    @CanQuyen("LICH_HEN.DAT")
    public Map<String, Object> chiDuongBenhNhan(@RequestParam Integer tu, @RequestParam Integer den,
                                                @RequestParam(value = "tranh_cau_thang", defaultValue = "false") boolean tranhCauThang) {
        return matBang.chiDuong(tu, den, tranhCauThang);
    }

    @GetMapping("/lich-hen/hom-nay")
    @CanQuyen("LICH_HEN.DAT")
    public List<Map<String, Object>> luotHomNay(NguoiDung nd) {
        return hangCho.luotHomNay(nd);
    }

    /** Gợi ý tuyến đi: các phòng cận lâm sàng còn lại, về phòng khám, ra thu ngân; bệnh nhân chọn được phòng tiếp theo. */
    @GetMapping("/lich-hen/hom-nay/{maLK}/tuyen-di")
    @CanQuyen("LICH_HEN.DAT")
    public Map<String, Object> tuyenDi(@PathVariable Integer maLK,
                                       @RequestParam(value = "tiep_theo", required = false) Integer tiepTheo,
                                       @RequestParam(value = "tu", required = false) Integer tu,
                                       @RequestParam(value = "tranh_cau_thang", defaultValue = "false") boolean tranhCauThang,
                                       NguoiDung nd) {
        return tuyenDi.tuyenDi(nd, maLK, tiepTheo, tu, tranhCauThang);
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
