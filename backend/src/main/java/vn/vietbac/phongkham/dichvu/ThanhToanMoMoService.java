package vn.vietbac.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.LoiQuyen;
import vn.vietbac.phongkham.chung.MoMo;
import vn.vietbac.phongkham.chung.TruyVan;
import static vn.vietbac.phongkham.dichvu.HoaDonService.*;

/**
 * UC10.2: thanh toán hóa đơn qua ví MoMo: tạo lệnh (thu ngân đưa mã QR hoặc bệnh nhân tự trả), tra cứu kết quả,
 * xử lý IPN có kiểm chữ ký. Tách khỏi HoaDonService (lập, xem, hủy, thu tại quầy, BHYT xác minh sau).
 */
@Slf4j
@Service
public class ThanhToanMoMoService {

    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final MoMo moMo;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final HoaDonService hoaDon;

    public ThanhToanMoMoService(ThongBaoService thongBao, NhatKyService nhatKy, MoMo moMo, TruyVan tv, DongHo dongHo, HoaDonService hoaDon) {
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.moMo = moMo;
        this.tv = tv;
        this.dongHo = dongHo;
        this.hoaDon = hoaDon;
    }

    private static final long MOMO_TOI_THIEU = 1000;

    @Value("${phongkham.dia-chi-web}")
    private String diaChiWeb;

    /**
     * UC10.2: tạo lệnh thanh toán MoMo cho phần còn phải thu, trả về đường dẫn trang thanh toán của MoMo.
     * maBN khác null: bệnh nhân tự thanh toán hóa đơn của mình. Lệnh đang chờ cùng số tiền trong 10 phút thì dùng lại.
     */
    @Transactional
    public Map<String, Object> taoThanhToanMoMo(Integer maHD, Integer maBN, Integer maTK) {
        Map<String, Object> hd = hoaDon.khoaHoaDonChuaThu(maHD);
        if (maBN != null && !maBN.equals(hd.get("MaBN"))) {
            throw new LoiQuyen("Không phải hóa đơn của bạn");
        }
        BigDecimal phaiThu = (BigDecimal) hd.get("ConPhaiThu");
        if (phaiThu.signum() <= 0) {
            throw new LoiNghiepVu("Hóa đơn không còn khoản phải thanh toán, vui lòng xác nhận tại quầy");
        }
        if (phaiThu.longValue() < MOMO_TOI_THIEU) {
            throw new LoiNghiepVu("MoMo chỉ nhận thanh toán từ " + tien(BigDecimal.valueOf(MOMO_TOI_THIEU)));
        }
        Map<String, Object> cu = tv.mot("""
                SELECT MaDonMoMo, DuongDanThanhToan FROM GiaoDichMoMo
                WHERE MaHD = ? AND TrangThai = 'CHO_THANH_TOAN' AND SoTien = ? AND ThoiDiemTao > ?
                ORDER BY MaGD DESC LIMIT 1""", maHD, phaiThu, dongHo.bayGio().minusMinutes(10));
        if (cu != null && cu.get("DuongDanThanhToan") != null) {
            return Map.of("ma_don", cu.get("MaDonMoMo"), "pay_url", cu.get("DuongDanThanhToan"), "so_tien", phaiThu);
        }
        String maDon = "PKVB" + maHD + "-" + System.currentTimeMillis();
        Map<String, Object> kq = moMo.taoThanhToan(maDon, phaiThu.longValue(), "Thanh toán hóa đơn " + hd.get("MaSoHoaDon"),
                diaChiWeb + "/thanh-toan/momo", diaChiWeb + "/api/thanh-toan/momo/ipn");
        if (!"0".equals(String.valueOf(kq.get("resultCode"))) || kq.get("payUrl") == null) {
            log.warn("MoMo từ chối tạo lệnh {}: {}", maDon, kq);
            throw new LoiNghiepVu("MoMo từ chối tạo lệnh thanh toán: " + kq.get("message"));
        }
        tv.capNhat("""
                INSERT INTO GiaoDichMoMo (MaDonMoMo, MaHD, SoTien, DuongDanThanhToan, MaNguoiTao, ThoiDiemTao)
                VALUES (?, ?, ?, ?, ?, ?)""", maDon, maHD, phaiThu, kq.get("payUrl"), maTK, dongHo.bayGio());
        nhatKy.ghi(maTK, "TAO_THANH_TOAN_MOMO", "HoaDon", maHD, hd.get("MaSoHoaDon") + ": " + maDon + ", " + tien(phaiThu));
        return Map.of("ma_don", maDon, "pay_url", kq.get("payUrl"), "so_tien", phaiThu);
    }

    /**
     * Cập nhật trạng thái một giao dịch: hỏi thẳng MoMo (không tin kết quả từ trình duyệt), thành công thì
     * hóa đơn chuyển Đã thanh toán. maBN khác null thì giao dịch phải thuộc hóa đơn của bệnh nhân đó.
     */
    @Transactional
    public Map<String, Object> capNhatMoMo(String maDon, Integer maBN) {
        Map<String, Object> gd = tv.mot("""
                SELECT gd.MaGD, gd.MaDonMoMo, gd.MaHD, gd.SoTien, gd.TrangThai, lk.MaBN FROM GiaoDichMoMo gd
                JOIN HoaDon hd ON hd.MaHD = gd.MaHD JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                WHERE gd.MaDonMoMo = ? FOR UPDATE""", maDon);
        if (gd == null || (maBN != null && !maBN.equals(gd.get("MaBN")))) {
            throw new KhongTimThay("Không tìm thấy giao dịch MoMo");
        }
        if ("CHO_THANH_TOAN".equals(gd.get("TrangThai"))) {
            Map<String, Object> kq = moMo.traCuu(maDon);
            int ma = Integer.parseInt(String.valueOf(kq.getOrDefault("resultCode", "-1")));
            String thongDiep = String.valueOf(kq.getOrDefault("message", ""));
            if (ma == 0) {
                long soTien = Long.parseLong(String.valueOf(kq.get("amount")));
                if (soTien != ((BigDecimal) gd.get("SoTien")).longValue()) {
                    throw new LoiNghiepVu("Số tiền MoMo xác nhận không khớp giao dịch, vui lòng liên hệ quầy thu ngân");
                }
                thanhCong(gd, kq.get("transId"), thongDiep);
            } else if (!List.of(1000, 7000, 7002, 9000).contains(ma)) {     // các mã còn đang xử lý
                tv.capNhat("""
                        UPDATE GiaoDichMoMo SET TrangThai = 'THAT_BAI', MaKetQua = ?, ThongDiep = ?, ThoiDiemCapNhat = ?
                        WHERE MaGD = ?""", ma, thongDiep, dongHo.bayGio(), gd.get("MaGD"));
            }
        }
        Map<String, Object> kq = tv.mot("""
                SELECT gd.MaDonMoMo, gd.MaHD, gd.SoTien, gd.TrangThai, gd.MaGiaoDichMoMo, gd.ThongDiep, hd.MaSoHoaDon,
                       hd.TrangThai AS TrangThaiHoaDon
                FROM GiaoDichMoMo gd JOIN HoaDon hd ON hd.MaHD = gd.MaHD WHERE gd.MaDonMoMo = ?""", maDon);
        return kq;
    }

    /**
     * Kết quả MoMo gửi về (trình duyệt quay lại trang phòng khám, hoặc IPN server-server): kiểm tra chữ ký rồi
     * tra cứu lại MoMo để chốt. Chữ ký sai thì bỏ qua.
     */
    @Transactional
    public Map<String, Object> xuLyKetQuaMoMo(Map<String, String> thamSo, Integer maBN) {
        if (!moMo.dungChuKy(thamSo)) {
            throw new LoiNghiepVu("Kết quả thanh toán không hợp lệ (sai chữ ký MoMo)");
        }
        return capNhatMoMo(thamSo.get("orderId"), maBN);
    }

    private void thanhCong(Map<String, Object> gd, Object transId, String thongDiep) {
        LocalDateTime bayGio = dongHo.bayGio();
        tv.capNhat("""
                UPDATE GiaoDichMoMo SET TrangThai = 'THANH_CONG', MaGiaoDichMoMo = ?, MaKetQua = 0, ThongDiep = ?,
                       ThoiDiemCapNhat = ? WHERE MaGD = ?""",
                transId == null ? null : Long.parseLong(String.valueOf(transId)), thongDiep, bayGio, gd.get("MaGD"));
        Map<String, Object> hd = tv.mot("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.TrangThai, hd.ConPhaiThu, lk.MaBN, lk.MaLichHen FROM HoaDon hd
                JOIN LuotKham lk ON lk.MaLK = hd.MaLK WHERE hd.MaHD = ? FOR UPDATE""", gd.get("MaHD"));
        if (!"CHUA_THANH_TOAN".equals(hd.get("TrangThai"))) {
            // Đã thu bằng cách khác trong lúc chờ MoMo: ghi lại để hoàn tiền
            tv.capNhat("UPDATE GiaoDichMoMo SET ThongDiep = ? WHERE MaGD = ?",
                    "Hóa đơn đã thanh toán trước đó, cần hoàn tiền MoMo", gd.get("MaGD"));
            nhatKy.ghi(null, "MOMO_CAN_HOAN_TIEN", "HoaDon", hd.get("MaHD"), hd.get("MaSoHoaDon") + ": " + gd.get("MaDonMoMo"));
            return;
        }
        tv.capNhat("""
                UPDATE HoaDon SET TrangThai = 'DA_THANH_TOAN', HinhThuc = 'MOMO', NgayThanhToan = ?, MaThuNgan = NULL,
                       TienKhachDua = NULL WHERE MaHD = ?""", bayGio, hd.get("MaHD"));
        nhatKy.ghi(null, "THANH_TOAN_MOMO", "HoaDon", hd.get("MaHD"), hd.get("MaSoHoaDon") + ": " + gd.get("MaDonMoMo")
                + ", mã MoMo " + transId + ", " + tien((BigDecimal) gd.get("SoTien")));
        hoaDon.baoDaThanhToan(hd, (BigDecimal) gd.get("SoTien"), "qua MoMo");
    }
}
