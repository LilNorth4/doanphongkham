package vn.azumedica.phongkham.dichvu;

import static vn.azumedica.phongkham.dichvu.HoaDonService.tien;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import lombok.extern.slf4j.Slf4j;
import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.LoiQuyen;
import vn.azumedica.phongkham.chung.NganHangVNPay;
import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.chung.VNPay;

/**
 * Thanh toán hóa đơn qua cổng VNPay: tạo giao dịch (bệnh nhân tự trả hoặc thu ngân đưa mã QR), nhận IPN, xử lý trang
 * kết quả. Chỉ ghi nhận đã thanh toán khi VNPay xác nhận server-server (IPN có chữ ký, hoặc tra cứu querydr), không tin
 * kết quả trên trình duyệt. IPN có thể tới nhiều lần: giao dịch khóa theo mã tham chiếu, đã ở trạng thái cuối thì bỏ qua.
 */
@Slf4j
@Service
public class ThanhToanVNPayService {

    /** VNPay nhận giao dịch từ 5.000 đ. */
    private static final long VNPAY_TOI_THIEU = 5000;
    /** Trang thanh toán VNPay hết hạn sau 15 phút (vnp_ExpireDate). */
    private static final int HIEU_LUC_PHUT = 15;
    /** Giao dịch còn ít nhất chừng này phút trước khi hết hạn thì dùng lại, không tạo giao dịch mới. */
    private static final int CON_HAN_TOI_THIEU_PHUT = 5;
    /** Giờ thật Việt Nam cho các mốc gửi VNPay (đồng hồ hệ thống có thể bị lệch khi kiểm thử). */
    private static final ZoneId GIO_VN = ZoneId.of("Asia/Ho_Chi_Minh");
    /** Trạng thái giao dịch VNPay coi là thất bại hẳn (02 lỗi, 04 đảo, 07 nghi ngờ gian lận, 09 hoàn bị từ chối). */
    private static final Set<String> VNPAY_THAT_BAI = Set.of("02", "04", "07", "09");

    private static final Map<String, String> THONG_DIEP = Map.ofEntries(
            Map.entry("00", "Giao dịch thành công"),
            Map.entry("07", "Đã trừ tiền nhưng giao dịch bị nghi ngờ, vui lòng liên hệ quầy thu ngân"),
            Map.entry("09", "Thẻ/tài khoản chưa đăng ký Internet Banking"),
            Map.entry("10", "Xác thực thông tin thẻ/tài khoản sai quá 3 lần"),
            Map.entry("11", "Hết thời gian chờ thanh toán"),
            Map.entry("12", "Thẻ/tài khoản bị khóa"),
            Map.entry("13", "Nhập sai mật khẩu xác thực (OTP)"),
            Map.entry("24", "Bạn đã hủy giao dịch"),
            Map.entry("51", "Tài khoản không đủ số dư"),
            Map.entry("65", "Tài khoản vượt hạn mức giao dịch trong ngày"),
            Map.entry("75", "Ngân hàng thanh toán đang bảo trì"),
            Map.entry("79", "Nhập sai mật khẩu thanh toán quá số lần quy định"));

    private final VNPay vnPay;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final NhatKyService nhatKy;
    private final HoaDonService hoaDon;
    private final NganHangVNPay nganHang;

    @Value("${phongkham.dia-chi-web}")
    private String diaChiWeb;

    public ThanhToanVNPayService(VNPay vnPay, TruyVan tv, DongHo dongHo, NhatKyService nhatKy, HoaDonService hoaDon,
                                 NganHangVNPay nganHang) {
        this.vnPay = vnPay;
        this.nganHang = nganHang;
        this.tv = tv;
        this.dongHo = dongHo;
        this.nhatKy = nhatKy;
        this.hoaDon = hoaDon;
    }

    /**
     * Tạo giao dịch VNPay cho phần còn phải thu, trả về URL trang thanh toán. Số tiền lấy từ hóa đơn trong CSDL, không
     * nhận từ giao diện. maBN khác null: bệnh nhân tự trả hóa đơn của mình. maNganHang (tùy chọn): phương thức chung
     * (VNPAYQR, VNBANK, INTCARD) hoặc mã ngân hàng trong danh sách VNPay; bỏ trống thì chọn trên trang VNPay.
     */
    @Transactional
    public Map<String, Object> taoThanhToan(Integer maHD, Integer maBN, Integer maTK, String ip, String maNganHang) {
        if (!vnPay.daCauHinh()) {
            throw new LoiNghiepVu("Phòng khám chưa bật thanh toán VNPay");
        }
        String nh = maNganHang == null || maNganHang.isBlank() ? null : maNganHang.strip().toUpperCase();
        if (!nganHang.hopLe(nh)) {
            throw new LoiNghiepVu("ngan_hang", "Ngân hàng / phương thức thanh toán không hợp lệ, vui lòng chọn lại");
        }
        Map<String, Object> hd = hoaDon.khoaHoaDonChuaThu(maHD);
        if (maBN != null && !maBN.equals(hd.get("MaBN"))) {
            throw new LoiQuyen("Không phải hóa đơn của bạn");
        }
        BigDecimal phaiThu = (BigDecimal) hd.get("ConPhaiThu");
        if (phaiThu.signum() <= 0) {
            throw new LoiNghiepVu("Hóa đơn không còn khoản phải thanh toán, vui lòng xác nhận tại quầy");
        }
        if (phaiThu.longValue() < VNPAY_TOI_THIEU) {
            throw new LoiNghiepVu("VNPay chỉ nhận thanh toán từ " + tien(BigDecimal.valueOf(VNPAY_TOI_THIEU)));
        }
        LocalDateTime bayGio = LocalDateTime.now(GIO_VN);
        Map<String, Object> cu = tv.mot("""
                SELECT MaThamChieu, DuongDanThanhToan FROM GiaoDichVNPay
                WHERE MaHD = ? AND TrangThai = 'CHO_THANH_TOAN' AND SoTien = ? AND HetHan > ?
                ORDER BY MaGD DESC LIMIT 1""", maHD, phaiThu, bayGio.plusMinutes(CON_HAN_TOI_THIEU_PHUT));
        // Dùng lại lệnh còn hạn chỉ khi cùng lựa chọn ngân hàng (mã ngân hàng nằm sẵn trong URL đã ký)
        if (cu != null && cungNganHang((String) cu.get("DuongDanThanhToan"), nh)) {
            return lenh(cu.get("MaThamChieu"), cu.get("DuongDanThanhToan"), phaiThu);
        }
        String maThamChieu = "HD" + maHD + "T" + System.currentTimeMillis();
        LocalDateTime hetHan = bayGio.plusMinutes(HIEU_LUC_PHUT);
        String url = vnPay.taoDuongDan(maThamChieu, phaiThu.longValueExact(), "Thanh toan hoa don " + hd.get("MaSoHoaDon"),
                diaChiWeb + "/thanh-toan/vnpay", ip, bayGio, hetHan, nh);
        tv.capNhat("""
                INSERT INTO GiaoDichVNPay (MaThamChieu, MaHD, SoTien, DuongDanThanhToan, NgayTaoVNPay, HetHan, MaNguoiTao,
                                           ThoiDiemTao) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                maThamChieu, maHD, phaiThu, url, bayGio.format(VNPay.NGAY_GIO), hetHan, maTK, dongHo.bayGio());
        nhatKy.ghi(maTK, "TAO_THANH_TOAN_VNPAY", "HoaDon", maHD, hd.get("MaSoHoaDon") + ": " + maThamChieu + ", " + tien(phaiThu));
        return lenh(maThamChieu, url, phaiThu);
    }

    /**
     * IPN: VNPay gọi thẳng máy chủ. Trả RspCode theo quy định VNPay: 00 đã ghi nhận, 01 không có giao dịch, 02 đã xử lý
     * trước đó, 04 sai số tiền, 97 sai chữ ký, 99 lỗi khác. Mọi trường hợp đều không ném lỗi ra ngoài.
     */
    @Transactional
    public Map<String, String> xuLyIpn(Map<String, String> p) {
        if (!vnPay.dungChuKy(p) || !vnPay.tmnCode().equals(p.get("vnp_TmnCode"))) {
            return phanHoiIpn("97", "Invalid signature");
        }
        Map<String, Object> gd = khoa(p.get("vnp_TxnRef"));
        if (gd == null) {
            return phanHoiIpn("01", "Order not found");
        }
        if (!dungSoTien(p.get("vnp_Amount"), gd)) {
            return phanHoiIpn("04", "Invalid amount");
        }
        if (!"CHO_THANH_TOAN".equals(gd.get("TrangThai"))) {
            return phanHoiIpn("02", "Order already confirmed");
        }
        chotKetQua(gd, p.get("vnp_ResponseCode"), p.get("vnp_TransactionStatus"), p.get("vnp_TransactionNo"),
                p.get("vnp_BankCode"));
        return phanHoiIpn("00", "Confirm Success");
    }

    /**
     * Trình duyệt quay về từ VNPay: kiểm chữ ký rồi hỏi lại VNPay (querydr) để chốt. VNPay chưa tra được (IPN chưa tới,
     * querydr lỗi - môi trường thử của VNPay hay trả mã 99) thì chốt theo chính kết quả có chữ ký HMAC của VNPay: chỉ VNPay
     * (có khóa bí mật) tạo được chữ ký, số tiền phải khớp, và chốt nhiều lần vẫn chỉ ghi một lần (khóa giao dịch).
     */
    @Transactional
    public Map<String, Object> xuLyKetQua(Map<String, String> p, Integer maBN, String ip) {
        if (!vnPay.dungChuKy(p)) {
            throw new LoiNghiepVu("Kết quả thanh toán không hợp lệ (sai chữ ký VNPay)");
        }
        String maThamChieu = p.get("vnp_TxnRef");
        Map<String, Object> kq = capNhat(maThamChieu, maBN, ip);
        String maPhanHoi = p.get("vnp_ResponseCode");
        if ("CHO_THANH_TOAN".equals(kq.get("TrangThai")) && maPhanHoi != null
                && vnPay.tmnCode().equals(p.get("vnp_TmnCode"))) {
            Map<String, Object> gd = khoa(maThamChieu);
            if (gd != null && "CHO_THANH_TOAN".equals(gd.get("TrangThai")) && dungSoTien(p.get("vnp_Amount"), gd)) {
                chotKetQua(gd, maPhanHoi, p.get("vnp_TransactionStatus"), p.get("vnp_TransactionNo"),
                        p.get("vnp_BankCode"));
            }
            return trangThai(maThamChieu);
        }
        return kq;
    }

    /**
     * Trạng thái giao dịch (trang kết quả, màn hình thu ngân hỏi định kỳ). Còn chờ thì tra cứu VNPay; quá hạn mà VNPay
     * vẫn chưa có giao dịch thì ghi hết hạn. maBN khác null thì giao dịch phải thuộc hóa đơn của bệnh nhân đó.
     */
    @Transactional
    public Map<String, Object> capNhat(String maThamChieu, Integer maBN, String ip) {
        Map<String, Object> gd = khoa(maThamChieu);
        if (gd == null || (maBN != null && !maBN.equals(gd.get("MaBN")))) {
            throw new KhongTimThay("Không tìm thấy giao dịch VNPay");
        }
        if ("CHO_THANH_TOAN".equals(gd.get("TrangThai"))) {
            doiSoat(gd, ip);
        }
        return trangThai(maThamChieu);
    }

    private void doiSoat(Map<String, Object> gd, String ip) {
        Map<String, Object> kq = vnPay.traCuu((String) gd.get("MaThamChieu"), (String) gd.get("NgayTaoVNPay"), ip,
                LocalDateTime.now(GIO_VN));
        boolean quaHan = LocalDateTime.now(GIO_VN).isAfter(((LocalDateTime) gd.get("HetHan")).plusMinutes(CON_HAN_TOI_THIEU_PHUT));
        String maTraCuu = kq.isEmpty() ? null : String.valueOf(kq.get("vnp_ResponseCode"));
        if ("00".equals(maTraCuu)) {
            String trangThaiVnp = String.valueOf(kq.get("vnp_TransactionStatus"));
            if (!dungSoTien(String.valueOf(kq.get("vnp_Amount")), gd)) {
                log.warn("VNPay {} xác nhận số tiền khác giao dịch", gd.get("MaThamChieu"));
                return;
            }
            if ("00".equals(trangThaiVnp) || VNPAY_THAT_BAI.contains(trangThaiVnp)) {
                chotKetQua(gd, "00".equals(trangThaiVnp) ? "00" : null, trangThaiVnp,
                        str(kq.get("vnp_TransactionNo")), str(kq.get("vnp_BankCode")));
                return;
            }
        }
        // VNPay không có giao dịch (91: khách chưa mở trang) hoặc vẫn đang chờ (01) mà đã quá hạn
        if (quaHan && ("91".equals(maTraCuu) || "00".equals(maTraCuu))) {
            thatBai(gd, "11", null, null);
        }
    }

    static boolean cungNganHang(String url, String maNganHang) {
        return maNganHang == null ? !url.contains("vnp_BankCode=") : url.contains("vnp_BankCode=" + maNganHang + "&");
    }

    /** Danh sách để giao diện hiện hộp chọn: 3 phương thức chung và các ngân hàng / thẻ VNPay đang nhận. */
    public Map<String, Object> luaChonNganHang() {
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("MoiTruongThu", vnPay.laMoiTruongThu());
        kq.put("PhuongThuc", NganHangVNPay.PHUONG_THUC);
        kq.put("NganHang", nganHang.danhSach());
        return kq;
    }

    /** Giao dịch còn chờ cần đối soát (như MoMo): tạo từ 2 phút đến 24 giờ trước; chưa cấu hình VNPay thì không có. */
    @Transactional(readOnly = true)
    public List<String> dsChoDoiSoat() {
        if (!vnPay.daCauHinh()) {
            return List.of();
        }
        LocalDateTime bayGio = dongHo.bayGio();
        return tv.ds("""
                SELECT MaThamChieu FROM GiaoDichVNPay WHERE TrangThai = 'CHO_THANH_TOAN' AND ThoiDiemTao BETWEEN ? AND ?
                ORDER BY MaGD LIMIT 50""", bayGio.minusHours(24), bayGio.minusMinutes(2))
                .stream().map(r -> (String) r.get("MaThamChieu")).toList();
    }

    /** Chốt giao dịch theo kết quả VNPay: thành công khi ResponseCode = 00 (nếu có) và TransactionStatus = 00. */
    private void chotKetQua(Map<String, Object> gd, String maPhanHoi, String trangThaiVnp, String maGiaoDich, String nganHang) {
        boolean thanhCong = (maPhanHoi == null || "00".equals(maPhanHoi)) && "00".equals(trangThaiVnp);
        if (thanhCong) {
            thanhCong(gd, maGiaoDich, nganHang);
        } else {
            thatBai(gd, maPhanHoi, trangThaiVnp, nganHang);
        }
    }

    private void thanhCong(Map<String, Object> gd, String maGiaoDich, String nganHang) {
        tv.capNhat("""
                UPDATE GiaoDichVNPay SET TrangThai = 'THANH_CONG', MaGiaoDichVNPay = ?, MaNganHang = ?, MaPhanHoi = '00',
                       TrangThaiVNPay = '00', ThongDiep = ?, ThoiDiemCapNhat = ? WHERE MaGD = ?""",
                maGiaoDich, nganHang, THONG_DIEP.get("00"), dongHo.bayGio(), gd.get("MaGD"));
        boolean daGhi = hoaDon.ghiNhanTrucTuyen((Integer) gd.get("MaHD"), "VNPAY", (BigDecimal) gd.get("SoTien"),
                gd.get("MaThamChieu") + ", mã VNPay " + maGiaoDich, "qua VNPay");
        if (!daGhi) {
            // Hóa đơn đã thu bằng cách khác trong lúc chờ VNPay: ghi lại để hoàn tiền
            tv.capNhat("UPDATE GiaoDichVNPay SET ThongDiep = ? WHERE MaGD = ?",
                    "Hóa đơn đã thanh toán trước đó, cần hoàn tiền VNPay", gd.get("MaGD"));
        }
    }

    private void thatBai(Map<String, Object> gd, String maPhanHoi, String trangThaiVnp, String nganHang) {
        String thongDiep = maPhanHoi == null ? "Giao dịch không thành công"
                : THONG_DIEP.getOrDefault(maPhanHoi, "Giao dịch không thành công (mã " + maPhanHoi + ")");
        tv.capNhat("""
                UPDATE GiaoDichVNPay SET TrangThai = 'THAT_BAI', MaPhanHoi = ?, TrangThaiVNPay = ?, MaNganHang = ?,
                       ThongDiep = ?, ThoiDiemCapNhat = ? WHERE MaGD = ?""",
                maPhanHoi, trangThaiVnp, nganHang, thongDiep, dongHo.bayGio(), gd.get("MaGD"));
    }

    private Map<String, Object> khoa(String maThamChieu) {
        return tv.mot("""
                SELECT gd.MaGD, gd.MaThamChieu, gd.MaHD, gd.SoTien, gd.TrangThai, gd.NgayTaoVNPay, gd.HetHan, lk.MaBN
                FROM GiaoDichVNPay gd JOIN HoaDon hd ON hd.MaHD = gd.MaHD JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                WHERE gd.MaThamChieu = ? FOR UPDATE""", maThamChieu);
    }

    private Map<String, Object> trangThai(String maThamChieu) {
        return tv.mot("""
                SELECT gd.MaThamChieu, gd.MaHD, gd.SoTien, gd.TrangThai, gd.MaGiaoDichVNPay, gd.MaNganHang, gd.ThongDiep,
                       hd.MaSoHoaDon, hd.TrangThai AS TrangThaiHoaDon
                FROM GiaoDichVNPay gd JOIN HoaDon hd ON hd.MaHD = gd.MaHD WHERE gd.MaThamChieu = ?""", maThamChieu);
    }

    /** vnp_Amount (đồng x 100) khớp số tiền đã lưu; sai định dạng coi như không khớp. */
    private static boolean dungSoTien(String vnpAmount, Map<String, Object> gd) {
        try {
            return new BigDecimal(vnpAmount).movePointLeft(2).compareTo((BigDecimal) gd.get("SoTien")) == 0;
        } catch (RuntimeException e) {
            return false;
        }
    }

    private static Map<String, Object> lenh(Object maThamChieu, Object url, BigDecimal soTien) {
        return Map.of("ma_don", maThamChieu, "pay_url", url, "so_tien", soTien);
    }

    private static Map<String, String> phanHoiIpn(String ma, String thongDiep) {
        Map<String, String> kq = new LinkedHashMap<>();
        kq.put("RspCode", ma);
        kq.put("Message", thongDiep);
        return kq;
    }

    private static String str(Object o) {
        return o == null ? null : String.valueOf(o);
    }
}
