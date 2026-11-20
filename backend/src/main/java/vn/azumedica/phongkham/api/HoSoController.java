package vn.azumedica.phongkham.api;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.Map;

import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.LoiQuyen;
import vn.azumedica.phongkham.dichvu.TiepDonService;
import vn.azumedica.phongkham.dichvu.HoSoService;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/** Hồ sơ cá nhân của người đang đăng nhập: xem, sửa thông tin, đổi ảnh đại diện. */
@RestController
@RequestMapping("/api/ho-so")
public class HoSoController {

    private final HoSoService hoSo;
    private final TiepDonService tiepDon;

    public HoSoController(HoSoService hoSo, TiepDonService tiepDon) {
        this.hoSo = hoSo;
        this.tiepDon = tiepDon;
    }

    /**
     * Bệnh nhân tra số thẻ trước khi lưu: giải mã 4 ô của thẻ. Chỉ trả thông tin trên cổng khi thẻ đã thuộc chính
     * hồ sơ của mình (không để lộ họ tên người khác).
     */
    @GetMapping("/bhyt/tra-cuu")
    public Map<String, Object> traCuuThe(@RequestParam("so_the") String soThe, NguoiDung nd) {
        if (nd.maBN() == null) {
            throw new LoiQuyen("Chỉ bệnh nhân mới tra cứu thẻ BHYT của mình");
        }
        Map<String, Object> kq = new java.util.LinkedHashMap<>(tiepDon.traCuuThe(soThe));
        if (kq.get("TrenCong") instanceof Map<?, ?> tc && !nd.maBN().equals(tc.get("MaBN"))) {
            kq.put("TrenCong", null);
        }
        return kq;
    }

    /** Bệnh nhân tự nhập thẻ BHYT mới hoặc gia hạn / sửa thẻ của mình (cùng kiểm tra như lễ tân nhập). */
    @PostMapping("/the-bhyt")
    public Map<String, Object> luuTheBhyt(@RequestBody LeTanController.TheBhyt b, NguoiDung nd) {
        if (nd.maBN() == null) {
            throw new LoiQuyen("Chỉ bệnh nhân mới nhập thẻ BHYT cho mình");
        }
        tiepDon.luuThe(nd.maBN(), b.sangDichVu(), nd.maTK());
        return hoSo.xem(nd);
    }

    @GetMapping
    public Map<String, Object> xem(NguoiDung nd) {
        return hoSo.xem(nd);
    }

    /**
     * Sửa một phần: trường không gửi lên giữ nguyên giá trị hiện tại; gửi null hoặc chuỗi rỗng là xóa trường đó.
     * Tên trường: ho_ten, ngay_sinh (yyyy-MM-dd), gioi_tinh, dia_chi, cccd, nguoi_lien_he, sdt_nguoi_lien_he, gioi_thieu,
     * sdt, di_ung (sdt và di_ung chỉ áp dụng cho bệnh nhân).
     */
    @PutMapping
    public Map<String, Object> capNhat(@RequestBody Map<String, Object> b, NguoiDung nd) {
        Map<String, Object> ht = hoSo.xem(nd);
        return hoSo.capNhat(nd, new HoSoService.CapNhat(chuoi(b, ht, "ho_ten", "HoTen"), ngaySinh(b, ht),
                chuoi(b, ht, "gioi_tinh", "GioiTinh"), chuoi(b, ht, "dia_chi", "DiaChi"), chuoi(b, ht, "cccd", "CCCD"),
                chuoi(b, ht, "nguoi_lien_he", "NguoiLienHe"), chuoi(b, ht, "sdt_nguoi_lien_he", "SDTNguoiLienHe"),
                chuoi(b, ht, "gioi_thieu", "GioiThieu"), chuoi(b, ht, "sdt", "SDT"), chuoi(b, ht, "di_ung", "DiUng")));
    }

    private static String chuoi(Map<String, Object> b, Map<String, Object> ht, String khoa, String cot) {
        Object v = b.containsKey(khoa) ? b.get(khoa) : ht.get(cot);
        return v == null ? null : v.toString();
    }

    private static LocalDate ngaySinh(Map<String, Object> b, Map<String, Object> ht) {
        Object v = b.containsKey("ngay_sinh") ? b.get("ngay_sinh") : ht.get("NgaySinh");
        if (v == null || v.toString().isBlank()) {
            return null;
        }
        if (v instanceof LocalDate d) {
            return d;
        }
        if (v instanceof java.sql.Date d) {
            return d.toLocalDate();
        }
        try {
            return LocalDate.parse(v.toString());
        } catch (DateTimeParseException e) {
            throw new LoiNghiepVu("Ngày sinh không hợp lệ");
        }
    }

    @PostMapping("/anh-dai-dien")
    public Map<String, Object> doiAnh(@RequestParam("anh") MultipartFile anh, NguoiDung nd) {
        return hoSo.doiAnh(nd, anh);
    }

    @DeleteMapping("/anh-dai-dien")
    public Map<String, Object> xoaAnh(NguoiDung nd) {
        hoSo.xoaAnh(nd);
        return XacThucController.OK;
    }
}
