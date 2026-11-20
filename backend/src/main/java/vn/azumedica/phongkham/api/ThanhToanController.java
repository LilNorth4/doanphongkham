package vn.azumedica.phongkham.api;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import jakarta.servlet.http.HttpServletRequest;
import lombok.extern.slf4j.Slf4j;
import vn.azumedica.phongkham.chung.LoiQuyen;
import vn.azumedica.phongkham.dichvu.HoaDonService;
import vn.azumedica.phongkham.dichvu.NguoiThanService;
import vn.azumedica.phongkham.dichvu.ThanhToanMoMoService;
import vn.azumedica.phongkham.dichvu.ThanhToanVNPayService;
import vn.azumedica.phongkham.xacthuc.CanQuyen;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/** Gói 10: thanh toán hóa đơn cuối lượt khám tại quầy, qua ví MoMo hoặc cổng VNPay (UC10.1-10.3). */
@Slf4j
@RestController
@RequestMapping("/api/thanh-toan")
public class ThanhToanController {

    private final HoaDonService hoaDon;
    private final NguoiThanService nguoiThan;
    private final ThanhToanMoMoService moMo;
    private final ThanhToanVNPayService vnPay;

    public ThanhToanController(HoaDonService hoaDon, NguoiThanService nguoiThan, ThanhToanMoMoService moMo,
                               ThanhToanVNPayService vnPay) {
        this.hoaDon = hoaDon;
        this.nguoiThan = nguoiThan;
        this.moMo = moMo;
        this.vnPay = vnPay;
    }

    /** Ngân hàng / phương thức chọn trước khi sang VNPay; không gửi thân yêu cầu = chọn trên trang VNPay. */
    public record ChonNganHang(@JsonProperty("ngan_hang") String nganHang) {
    }

    public record ThuTien(@JsonProperty("hinh_thuc") String hinhThuc,
                          @JsonProperty("tien_khach_dua") BigDecimal tienKhachDua) {
    }

    // ---------- Thu ngân ----------

    /** Thu ngân thu tiền; quản trị viên (HOA_DON.HUY) tra cứu để hủy. */
    @GetMapping("/hoa-don")
    @CanQuyen({"THANH_TOAN.THU", "HOA_DON.HUY"})
    public List<Map<String, Object>> dsHoaDon(
            @RequestParam(value = "trang_thai", defaultValue = "CHUA_THANH_TOAN") String trangThai,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate ngay,
            @RequestParam(value = "tu_khoa", required = false) String tuKhoa) {
        return hoaDon.dsHoaDon(trangThai, ngay, tuKhoa);
    }

    @GetMapping("/hoa-don/so-cho")
    @CanQuyen("THANH_TOAN.THU")
    public Map<String, Object> soCho() {
        return Map.of("so_luong", hoaDon.soChoThanhToan());
    }

    @GetMapping("/hoa-don/{maHD}")
    @CanQuyen({"THANH_TOAN.THU", "HOA_DON.HUY"})
    public Map<String, Object> chiTiet(@PathVariable Integer maHD) {
        return hoaDon.chiTiet(maHD, null);
    }

    @PostMapping("/hoa-don/{maHD}/thu")
    @CanQuyen("THANH_TOAN.THU")
    public Map<String, Object> thu(@PathVariable Integer maHD, @RequestBody ThuTien b, NguoiDung nd) {
        if (nd.maNV() == null) {
            throw new LoiQuyen("Tài khoản không gắn với hồ sơ nhân viên");
        }
        return hoaDon.thuTaiQuay(maHD, b.hinhThuc(), b.tienKhachDua(), nd.maNV(), nd.maTK());
    }

    @PostMapping("/hoa-don/{maHD}/huy")
    @CanQuyen("HOA_DON.HUY")
    public Map<String, Object> huy(@PathVariable Integer maHD, @RequestBody DatLichController.LyDo b, NguoiDung nd) {
        if (nd.maNV() == null) {
            throw new LoiQuyen("Tài khoản không gắn với hồ sơ nhân viên");
        }
        return hoaDon.huyHoaDon(maHD, b.lyDo(), nd.maNV(), nd.maTK());
    }

    /** BR27: hóa đơn có thẻ BHYT chờ xác minh. */
    @GetMapping("/hoa-don/cho-xac-minh-bhyt")
    @CanQuyen("THANH_TOAN.THU")
    public List<Map<String, Object>> choXacMinhBhyt() {
        return hoaDon.dsChoXacMinhBhyt();
    }

    /** BR27: tra lại thẻ trên cổng giám định; hợp lệ thì lập phiếu hoàn phần BHYT cho bệnh nhân. */
    @PostMapping("/hoa-don/{maHD}/xac-minh-bhyt")
    @CanQuyen("THANH_TOAN.THU")
    public Map<String, Object> xacMinhBhyt(@PathVariable Integer maHD, NguoiDung nd) {
        return hoaDon.xacMinhBhyt(maHD, nd.maTK());
    }

    @PostMapping("/hoa-don/{maHD}/momo")
    @CanQuyen("THANH_TOAN.THU")
    public Map<String, Object> momoTaiQuay(@PathVariable Integer maHD, NguoiDung nd) {
        return moMo.taoThanhToanMoMo(maHD, null, nd.maTK());
    }

    @PostMapping("/hoa-don/{maHD}/vnpay")
    @CanQuyen("THANH_TOAN.THU")
    public Map<String, Object> vnpayTaiQuay(@PathVariable Integer maHD, NguoiDung nd, HttpServletRequest req,
                                            @RequestBody(required = false) ChonNganHang b) {
        return vnPay.taoThanhToan(maHD, null, nd.maTK(), ipKhach(req), b == null ? null : b.nganHang());
    }

    // ---------- Bệnh nhân ----------

    @GetMapping("/cua-toi")
    @CanQuyen("HO_SO.XEM_CUA_MINH")
    public List<Map<String, Object>> cuaToi(NguoiDung nd) {
        return hoaDon.cuaBenhNhan(nguoiThan.quanLy(nd));
    }

    @GetMapping("/cua-toi/{maHD}")
    @CanQuyen("HO_SO.XEM_CUA_MINH")
    public Map<String, Object> chiTietCuaToi(@PathVariable Integer maHD, NguoiDung nd) {
        return hoaDon.chiTiet(maHD, chuHoaDon(maHD, nd));
    }

    @PostMapping("/cua-toi/{maHD}/momo")
    @CanQuyen("HO_SO.XEM_CUA_MINH")
    public Map<String, Object> momoCuaToi(@PathVariable Integer maHD, NguoiDung nd) {
        return moMo.taoThanhToanMoMo(maHD, chuHoaDon(maHD, nd), nd.maTK());
    }

    @PostMapping("/cua-toi/{maHD}/vnpay")
    @CanQuyen("HO_SO.XEM_CUA_MINH")
    public Map<String, Object> vnpayCuaToi(@PathVariable Integer maHD, NguoiDung nd, HttpServletRequest req,
                                           @RequestBody(required = false) ChonNganHang b) {
        return vnPay.taoThanhToan(maHD, chuHoaDon(maHD, nd), nd.maTK(), ipKhach(req), b == null ? null : b.nganHang());
    }

    @GetMapping("/vnpay/ngan-hang")
    @CanQuyen({"HO_SO.XEM_CUA_MINH", "THANH_TOAN.THU"})
    public Map<String, Object> nganHangVNPay() {
        return vnPay.luaChonNganHang();
    }

    // ---------- Kết quả MoMo ----------

    /** Trạng thái giao dịch (trang chờ quét mã QR hỏi định kỳ). Thu ngân xem mọi giao dịch, bệnh nhân chỉ của mình. */
    @GetMapping("/momo/{maDon}")
    public Map<String, Object> trangThaiMoMo(@PathVariable String maDon, NguoiDung nd) {
        return moMo.capNhatMoMo(maDon, nd.co("THANH_TOAN.THU") ? null : chuGiaoDich(maDon, nd));
    }

    /** Trình duyệt quay về từ MoMo: giao diện gửi lại các tham số MoMo gắn trên đường dẫn. */
    @PostMapping("/momo/ket-qua")
    public Map<String, Object> ketQuaMoMo(@RequestBody Map<String, Object> thamSo, NguoiDung nd) {
        return moMo.xuLyKetQuaMoMo(chuoi(thamSo), nd.co("THANH_TOAN.THU") ? null : chuGiaoDich(String.valueOf(thamSo.get("orderId")), nd));
    }

    /** IPN: MoMo gọi thẳng máy chủ (chỉ tới được khi phòng khám có địa chỉ công khai). Không cần đăng nhập, xác thực bằng chữ ký. */
    @PostMapping("/momo/ipn")
    public ResponseEntity<Void> ipn(@RequestBody Map<String, Object> thamSo) {
        try {
            moMo.xuLyKetQuaMoMo(chuoi(thamSo), null);
        } catch (RuntimeException e) {
            log.warn("IPN MoMo không xử lý được: {}", e.getMessage());
        }
        return ResponseEntity.noContent().build();
    }

    // ---------- Kết quả VNPay ----------

    /** Trạng thái giao dịch VNPay (trang kết quả, màn hình thu ngân hỏi định kỳ). */
    @GetMapping("/vnpay/{maThamChieu}")
    public Map<String, Object> trangThaiVNPay(@PathVariable String maThamChieu, NguoiDung nd, HttpServletRequest req) {
        return vnPay.capNhat(maThamChieu, nd.co("THANH_TOAN.THU") ? null : chuGiaoDichVNPay(maThamChieu, nd), ipMayChu(req));
    }

    /** Trình duyệt quay về từ VNPay: giao diện gửi lại các tham số vnp_* trên đường dẫn. */
    @PostMapping("/vnpay/ket-qua")
    public Map<String, Object> ketQuaVNPay(@RequestBody Map<String, Object> thamSo, NguoiDung nd, HttpServletRequest req) {
        String maThamChieu = String.valueOf(thamSo.get("vnp_TxnRef"));
        return vnPay.xuLyKetQua(chuoi(thamSo), nd.co("THANH_TOAN.THU") ? null : chuGiaoDichVNPay(maThamChieu, nd), ipMayChu(req));
    }

    /**
     * Trang kết quả khi người thanh toán chưa đăng nhập trên trình duyệt đó (VD trả bằng điện thoại, quét mã QR thu ngân
     * đưa): không cần đăng nhập vì tham số vnp_* phải có chữ ký đúng của VNPay; chỉ trả trạng thái giao dịch, hóa đơn
     * (không có thông tin cá nhân).
     */
    @PostMapping("/vnpay/ket-qua-cong-khai")
    public Map<String, Object> ketQuaVNPayCongKhai(@RequestBody Map<String, Object> thamSo, HttpServletRequest req) {
        return vnPay.xuLyKetQua(chuoi(thamSo), null, ipMayChu(req));
    }

    /**
     * IPN: VNPay gọi thẳng máy chủ (GET, tham số trên đường dẫn). Không cần đăng nhập, xác thực bằng chữ ký;
     * luôn trả RspCode để VNPay biết đã nhận, lỗi bất ngờ trả 99 để VNPay gọi lại sau.
     */
    @GetMapping("/vnpay/ipn")
    public Map<String, String> ipnVNPay(@RequestParam Map<String, String> thamSo) {
        try {
            return vnPay.xuLyIpn(thamSo);
        } catch (RuntimeException e) {
            log.warn("IPN VNPay {} không xử lý được: {}", thamSo.get("vnp_TxnRef"), e.getMessage());
            return Map.of("RspCode", "99", "Message", "Unknown error");
        }
    }

    /** IP người thanh toán (VNPay yêu cầu vnp_IpAddr): sau Cloudflare, Apache thì lấy từ header chuyển tiếp. */
    private static String ipKhach(HttpServletRequest req) {
        for (String h : new String[] {"CF-Connecting-IP", "X-Real-IP", "X-Forwarded-For"}) {
            String v = req.getHeader(h);
            if (v != null && !v.isBlank()) {
                String ip = v.split(",")[0].trim();
                if (ip.length() <= 45 && ip.matches("[0-9A-Fa-f:.]+")) {
                    return ip;
                }
            }
        }
        return req.getRemoteAddr();
    }

    /** IP máy chủ gọi tra cứu querydr (VNPay chỉ dùng để ghi nhận). */
    private static String ipMayChu(HttpServletRequest req) {
        return req.getLocalAddr();
    }

    private static Map<String, String> chuoi(Map<String, Object> m) {
        Map<String, String> kq = new HashMap<>();
        m.forEach((k, v) -> kq.put(k, v == null ? "" : String.valueOf(v)));
        return kq;
    }

    /** Bệnh nhân xem / trả hóa đơn của mình và của người thân do tài khoản quản lý (UC1.7). */
    private Integer chuHoaDon(Integer maHD, NguoiDung nd) {
        Integer maBN = hoaDon.chuHoaDon(maHD);
        nguoiThan.kiemTra(nd, maBN, "Không tìm thấy hóa đơn");
        return maBN;
    }

    private Integer chuGiaoDichVNPay(String maThamChieu, NguoiDung nd) {
        Integer maBN = hoaDon.chuGiaoDichVNPay(maThamChieu);
        nguoiThan.kiemTra(nd, maBN, "Không tìm thấy giao dịch VNPay");
        return maBN;
    }

    private Integer chuGiaoDich(String maDon, NguoiDung nd) {
        Integer maBN = hoaDon.chuGiaoDich(maDon);
        nguoiThan.kiemTra(nd, maBN, "Không tìm thấy giao dịch MoMo");
        return maBN;
    }
}
