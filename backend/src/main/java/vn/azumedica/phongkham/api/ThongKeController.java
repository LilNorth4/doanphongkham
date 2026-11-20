package vn.azumedica.phongkham.api;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import vn.azumedica.phongkham.dichvu.ThongKeChiTietService;
import vn.azumedica.phongkham.dichvu.ThongKeChiTietService.LocLuot;
import vn.azumedica.phongkham.dichvu.ThongKeService;
import vn.azumedica.phongkham.dichvu.ThongKeService.BoLoc;
import vn.azumedica.phongkham.xacthuc.CanQuyen;

/** Gói 13: dashboard tổng quan (UC13.1) và thống kê theo tiêu chí (UC13.2) cho quản trị viên. */
@RestController
@RequestMapping("/api/thong-ke")
public class ThongKeController {

    private final ThongKeService thongKe;
    private final ThongKeChiTietService chiTiet;

    public ThongKeController(ThongKeService thongKe, ThongKeChiTietService chiTiet) {
        this.thongKe = thongKe;
        this.chiTiet = chiTiet;
    }

    // ---------- Xem chi tiết một dòng / ô thống kê ----------

    /** Lượt khám tạo nên một dòng / ô: nhom = nhóm trạng thái theo cột (HOAN_THANH, DA_HUY...), gio/thu cho giờ đông khách. */
    @GetMapping("/chi-tiet/luot-kham")
    @CanQuyen("THONG_KE.XEM")
    public List<Map<String, Object>> dsLuotKham(
            @RequestParam("tu_ngay") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate tuNgay,
            @RequestParam("den_ngay") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate denNgay,
            @RequestParam(value = "ma_ck", required = false) Integer maCK,
            @RequestParam(value = "ma_bs", required = false) Integer maBS,
            @RequestParam(required = false) String kenh,
            @RequestParam(value = "ten_ck", required = false) String tenCK,
            @RequestParam(required = false) String nhom,
            @RequestParam(required = false) Integer gio,
            @RequestParam(required = false) Integer thu) {
        return chiTiet.dsLuotKham(new LocLuot(tuNgay, denNgay, maCK, maBS, rong(kenh), rong(tenCK), rong(nhom), gio, thu));
    }

    @GetMapping("/chi-tiet/luot-kham/{maLK}")
    @CanQuyen("THONG_KE.XEM")
    public Map<String, Object> chiTietLuot(@PathVariable Integer maLK) {
        return chiTiet.chiTietLuot(maLK);
    }

    /** Khoản thu, hoàn tiền tạo nên một dòng thống kê doanh thu. */
    @GetMapping("/chi-tiet/thu-chi")
    @CanQuyen("THONG_KE.XEM")
    public List<Map<String, Object>> dsThuChi(
            @RequestParam("tu_ngay") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate tuNgay,
            @RequestParam("den_ngay") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate denNgay,
            @RequestParam(value = "ma_ck", required = false) Integer maCK,
            @RequestParam(value = "ma_bs", required = false) Integer maBS,
            @RequestParam(required = false) String kenh,
            @RequestParam(value = "hinh_thuc", required = false) String hinhThuc) {
        return chiTiet.dsThuChi(tuNgay, denNgay, maCK, maBS, rong(kenh), rong(hinhThuc));
    }

    private static String rong(String s) {
        return s == null || s.isBlank() ? null : s.strip();
    }

    @GetMapping("/tong-quan")
    @CanQuyen("THONG_KE.XEM")
    public Map<String, Object> tongQuan() {
        return thongKe.tongQuan();
    }

    /** loai: LUOT_KHAM, DOANH_THU, HUY_VANG, HIEU_SUAT, THOI_GIAN_CHO. */
    @GetMapping("/{loai}")
    @CanQuyen("THONG_KE.XEM")
    public Map<String, Object> thongKe(@PathVariable String loai,
            @RequestParam("tu_ngay") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate tuNgay,
            @RequestParam("den_ngay") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate denNgay,
            @RequestParam(value = "ma_ck", required = false) Integer maCK,
            @RequestParam(value = "ma_bs", required = false) Integer maBS,
            @RequestParam(required = false) String kenh) {
        return thongKe.thongKe(loai.toUpperCase(), tuNgay, denNgay, new BoLoc(maCK, maBS, kenh == null || kenh.isBlank() ? null : kenh));
    }
}
