package vn.vietbac.phongkham.api;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.fasterxml.jackson.annotation.JsonProperty;

import vn.vietbac.phongkham.chung.ChuanHoa;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.Google;
import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.chung.VNPay;
import vn.vietbac.phongkham.dichvu.XacThucService;
import vn.vietbac.phongkham.xacthuc.CanQuyen;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/** Gói 1: đăng ký, xác thực email, đăng nhập, đăng xuất, đổi/khôi phục mật khẩu. */
@RestController
@RequestMapping("/api")
public class XacThucController {

    private final XacThucService xacThuc;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final Google google;
    private final VNPay vnPay;

    public XacThucController(XacThucService xacThuc, TruyVan tv, DongHo dongHo, Google google, VNPay vnPay) {
        this.xacThuc = xacThuc;
        this.tv = tv;
        this.dongHo = dongHo;
        this.google = google;
        this.vnPay = vnPay;
    }

    @Value("${phongkham.che-do-thu}")
    private String cheDoThu;

    private boolean batCheDoThu() {
        return "1".equals(cheDoThu) || "true".equalsIgnoreCase(cheDoThu);
    }

    public record DangKy(@JsonProperty("ho_ten") String hoTen, @JsonProperty("ngay_sinh") LocalDate ngaySinh,
                         @JsonProperty("gioi_tinh") String gioiTinh, String sdt, String email,
                         @JsonProperty("mat_khau") String matKhau, String cccd,
                         @JsonProperty("dia_chi") String diaChi) {
    }

    public record DinhDanh(@JsonProperty("dinh_danh") String dinhDanh) {
    }

    public record XacThucOtp(@JsonProperty("dinh_danh") String dinhDanh, @JsonProperty("ma_otp") String maOtp) {
    }

    public record DangNhap(@JsonProperty("dinh_danh") String dinhDanh, @JsonProperty("mat_khau") String matKhau) {
    }

    public record DangNhapGoogle(String credential) {
    }

    public record DangKyGoogle(String credential, @JsonProperty("ho_ten") String hoTen,
                               @JsonProperty("ngay_sinh") LocalDate ngaySinh,
                               @JsonProperty("gioi_tinh") String gioiTinh, String sdt, String cccd,
                               @JsonProperty("dia_chi") String diaChi) {
    }

    public record DatLaiMatKhau(@JsonProperty("dinh_danh") String dinhDanh, @JsonProperty("ma_otp") String maOtp,
                                @JsonProperty("mat_khau_moi") String matKhauMoi) {
    }

    public record DoiMatKhau(@JsonProperty("mat_khau_cu") String matKhauCu,
                             @JsonProperty("mat_khau_moi") String matKhauMoi) {
    }

    static final Map<String, Object> OK = Map.of("ok", true);

    /**
     * Chế độ thử còn trả tên CSDL đang kết nối (giao diện phát hiện backend đang chạy nhầm CSDL: dữ liệu nhập vào
     * sẽ không nằm trong CSDL bạn đang xem) và giờ máy chủ (chay_phongkham.bat chờ API này để biết máy chủ đã lên).
     * google_client_id (công khai) để giao diện hiện nút Google; rỗng là chưa bật.
     */
    @GetMapping("/cau-hinh")
    public Map<String, Object> cauHinh() {
        if (!batCheDoThu()) {
            return Map.of("che_do_thu", false, "google_client_id", google.clientId(), "vnpay", vnPay.daCauHinh());
        }
        String csdl = tv.giaTri("SELECT DATABASE()");
        return Map.of("che_do_thu", true, "csdl", csdl == null ? "" : csdl, "bay_gio", dongHo.bayGio().toString(),
                "google_client_id", google.clientId(), "vnpay", vnPay.daCauHinh());
    }

    public record DatGio(LocalDateTime den) {
    }

    /**
     * Chế độ thử: đặt giờ máy chủ (den = null là về giờ thật), để kịch bản kiểm thử chạy luồng khám cả ngoài giờ làm việc.
     * Tự về giờ thật sau 60 phút; tác vụ định kỳ tạm dừng trong lúc lệch giờ.
     */
    @PostMapping("/dev/dong-ho")
    @CanQuyen("TAI_KHOAN.QUAN_LY")
    public Map<String, Object> datDongHo(@RequestBody DatGio b) {
        if (!batCheDoThu()) {
            throw new KhongTimThay("Not Found");
        }
        dongHo.datGio(b.den());
        return Map.of("bay_gio", dongHo.bayGio().toString());
    }

    /** Thông tin liên hệ của phòng khám cho chân trang (công khai, không kèm tài khoản ngân hàng). */
    @GetMapping("/thong-tin-phong-kham")
    public Map<String, Object> thongTinPhongKham() {
        Map<String, Object> tt = tv.mot("""
                SELECT TenPhongKham, GioiThieu, DiaChi, GioLamViec, Hotline, Email, LinkZalo, LinkMessenger
                FROM ThongTinPhongKham WHERE Id = 1""");
        return tt == null ? Map.of() : tt;
    }

    @PostMapping("/auth/dang-ky")
    public Map<String, Object> dangKy(@RequestBody DangKy b) {
        return Map.of("ma_tk", xacThuc.dangKyBenhNhan(b.hoTen(), b.ngaySinh(), b.gioiTinh(), b.sdt(), b.email(),
                b.matKhau(), b.cccd(), b.diaChi()));
    }

    /** Nhập đúng OTP: kích hoạt tài khoản và trả phiên đăng nhập (kèm Token) để vào hệ thống ngay. */
    @PostMapping("/auth/xac-thuc-email")
    public Map<String, Object> xacThucEmail(@RequestBody XacThucOtp b,
                                            @RequestHeader(value = "User-Agent", required = false) String thietBi) {
        return xacThuc.xacThucEmailVaDangNhap(b.dinhDanh(), b.maOtp(), thietBi);
    }

    @PostMapping("/auth/gui-lai-ma")
    public Map<String, Object> guiLaiMa(@RequestBody DinhDanh b) {
        xacThuc.guiLaiMaXacThuc(b.dinhDanh());
        return OK;
    }

    @PostMapping("/auth/dang-nhap")
    public Map<String, Object> dangNhap(@RequestBody DangNhap b,
                                        @RequestHeader(value = "User-Agent", required = false) String thietBi) {
        return xacThuc.dangNhap(b.dinhDanh(), b.matKhau(), thietBi);
    }

    /** Đăng nhập bằng ID token Google; tài khoản mới / chưa xác thực thì trả can_xac_thuc = true kèm email (đã gửi OTP). */
    @PostMapping("/auth/google")
    public Map<String, Object> dangNhapGoogle(@RequestBody DangNhapGoogle b,
                                              @RequestHeader(value = "User-Agent", required = false) String thietBi) {
        return xacThuc.dangNhapGoogle(b.credential(), thietBi);
    }

    /** Đăng ký bệnh nhân bằng Google: tạo tài khoản chờ xác thực và gửi OTP tới email Google. */
    @PostMapping("/auth/dang-ky-google")
    public Map<String, Object> dangKyGoogle(@RequestBody DangKyGoogle b) {
        return xacThuc.dangKyGoogle(b.credential(), b.hoTen(), b.ngaySinh(), b.gioiTinh(), b.sdt(), b.cccd(),
                b.diaChi());
    }

    @GetMapping("/auth/toi")
    public Map<String, Object> toi(NguoiDung nd) {
        return nd.thongTin();
    }

    @PostMapping("/auth/dang-xuat")
    public Map<String, Object> dangXuat(NguoiDung nd) {
        xacThuc.dangXuat(nd.token());
        return OK;
    }

    @PostMapping("/auth/doi-mat-khau")
    public Map<String, Object> doiMatKhau(@RequestBody DoiMatKhau b, NguoiDung nd) {
        xacThuc.doiMatKhau(nd, b.matKhauCu(), b.matKhauMoi());
        return OK;
    }

    @PostMapping("/auth/quen-mat-khau")
    public Map<String, Object> quenMatKhau(@RequestBody DinhDanh b) {
        xacThuc.quenMatKhau(b.dinhDanh());
        return OK;
    }

    @PostMapping("/auth/dat-lai-mat-khau")
    public Map<String, Object> datLaiMatKhau(@RequestBody DatLaiMatKhau b) {
        xacThuc.datLaiMatKhau(b.dinhDanh(), b.maOtp(), b.matKhauMoi());
        return OK;
    }

    /** Hộp thư SMS giả lập: tin SMS đã xếp hàng / giả lập gửi tới một số điện thoại (chỉ ở chế độ thử). */
    @GetMapping("/dev/hop-thu-sms")
    public List<Map<String, Object>> hopThuSms(@RequestParam String sdt) {
        if (!batCheDoThu()) {
            throw new KhongTimThay("Not Found");
        }
        return tv.ds("""
                SELECT t.TieuDe, t.NoiDung, t.ThoiGianTao, g.TrangThai, g.GiaLap FROM ThongBao t
                JOIN GuiThongBao g ON g.MaTB = t.MaTB AND g.Kenh = 'SMS'
                WHERE g.SDTNhan = ? ORDER BY t.MaTB DESC LIMIT 10""", sdt.strip());
    }

    /** Hộp thư giả lập: email đã xếp hàng gửi cho tài khoản (chỉ ở chế độ thử). */
    @GetMapping("/dev/hop-thu")
    public List<Map<String, Object>> hopThu(@RequestParam("dinh_danh") String dinhDanh) {
        if (!batCheDoThu()) {
            throw new KhongTimThay("Not Found");
        }
        String[] c = ChuanHoa.dinhDanh(dinhDanh);
        return tv.ds("""
                SELECT t.TieuDe, t.NoiDung, t.ThoiGianTao FROM ThongBao t
                JOIN GuiThongBao g ON g.MaTB = t.MaTB AND g.Kenh = 'EMAIL'
                JOIN TaiKhoan tk ON tk.MaTK = t.MaTKNhan
                WHERE tk.%s = ? ORDER BY t.MaTB DESC LIMIT 5""".formatted(c[0]), c[1]);
    }
}
