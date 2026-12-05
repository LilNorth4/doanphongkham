package vn.azumedica.phongkham.api;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntSupplier;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.dichvu.DanhGiaService;
import vn.azumedica.phongkham.dichvu.DatLichService;
import vn.azumedica.phongkham.dichvu.GopYService;
import vn.azumedica.phongkham.dichvu.XoaDuLieuBenhNhanService;
import vn.azumedica.phongkham.xacthuc.CanQuyen;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/**
 * Chế độ thử: chạy ngay một tác vụ định kỳ theo đồng hồ máy chủ hiện tại (kể cả đang đặt lệch bằng /api/dev/dong-ho),
 * để kịch bản kiểm thử kiểm tra các quy tắc theo thời gian (tự hủy lịch chưa duyệt, vắng mặt, tự đóng góp ý, mời
 * đánh giá) mà không phải chờ thật. Tác vụ nền (TacVuDinhKy) tạm dừng khi đồng hồ lệch nên không chạy chen vào.
 */
@RestController
@RequestMapping("/api/dev/tac-vu")
public class TacVuThuController {

    private static final Logger log = LoggerFactory.getLogger(TacVuThuController.class);

    private final DatLichService datLich;
    private final GopYService gopY;
    private final DanhGiaService danhGia;
    private final DongHo dongHo;
    private final XoaDuLieuBenhNhanService xoaBenhNhan;
    private final TruyVan tv;

    @Value("${phongkham.che-do-thu}")
    private boolean cheDoThu;

    public TacVuThuController(DatLichService datLich, GopYService gopY, DanhGiaService danhGia, DongHo dongHo,
                              XoaDuLieuBenhNhanService xoaBenhNhan, TruyVan tv) {
        this.datLich = datLich;
        this.gopY = gopY;
        this.danhGia = danhGia;
        this.dongHo = dongHo;
        this.xoaBenhNhan = xoaBenhNhan;
        this.tv = tv;
    }

    public record DonDuLieu(@com.fasterxml.jackson.annotation.JsonProperty("ho_ten") List<String> hoTen) {
    }

    /**
     * Chế độ thử: xóa mọi hồ sơ bệnh nhân có đúng các họ tên kiểm thử (kịch bản gọi khi chạy xong để không để lại dữ liệu
     * thử). Mỗi hồ sơ xóa trong giao dịch riêng; hồ sơ có tài khoản xóa qua tài khoản, hồ sơ người thân của tài khoản
     * xóa sau cùng. Hồ sơ đang có lượt khám dở thì bỏ qua và báo lại.
     */
    @PostMapping("/don-du-lieu-thu")
    @CanQuyen("TAI_KHOAN.QUAN_LY")
    public Map<String, Object> donDuLieuThu(@RequestBody DonDuLieu b, NguoiDung nd) {
        chiKhiThu();
        if (b.hoTen() == null || b.hoTen().isEmpty()) {
            return Map.of("da_xoa", 0);
        }
        List<Map<String, Object>> ds = tv.ds("""
                SELECT MaBN, MaTK FROM BenhNhan WHERE HoTen COLLATE utf8mb4_bin IN (?) ORDER BY MaTK IS NULL, MaBN""",
                b.hoTen());
        int daXoa = 0;
        List<String> boQua = new ArrayList<>();
        for (Map<String, Object> r : ds) {
            try {
                if (r.get("MaTK") != null) {
                    xoaBenhNhan.xoa((Integer) r.get("MaTK"), nd.maTK(), true);
                } else {
                    xoaBenhNhan.xoaHoSo((Integer) r.get("MaBN"), nd.maTK(), true);
                }
                daXoa++;
            } catch (RuntimeException e) {
                log.warn("Không xóa được hồ sơ {}", r.get("MaBN"), e);
                boQua.add(r.get("MaBN") + ": " + (e.getMessage() != null ? e.getMessage() : e.getClass().getSimpleName()));
            }
        }
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("da_xoa", daXoa);
        kq.put("bo_qua", boQua);
        return kq;
    }

    private void chiKhiThu() {
        if (!cheDoThu) {
            throw new KhongTimThay("Not Found");
        }
    }

    @PostMapping("/{ten}")
    @CanQuyen("TAI_KHOAN.QUAN_LY")
    public Map<String, Object> chay(@PathVariable String ten) {
        chiKhiThu();
        IntSupplier tacVu = switch (ten) {
            case "tu-huy-lich-chua-duyet" -> datLich::tuDongHuyChuaDuyet;
            case "tu-dong-vang-mat" -> datLich::tuDongVangMat;
            case "tu-dong-khong-hoan-tat" -> datLich::tuDongKhongHoanTat;
            case "tu-dong-dong-gop-y" -> gopY::tuDongDong;
            case "moi-danh-gia" -> danhGia::guiLoiMoi;
            default -> throw new KhongTimThay("Không có tác vụ " + ten);
        };
        return Map.of("so_luong", tacVu.getAsInt(), "bay_gio", dongHo.bayGio().toString());
    }
}
