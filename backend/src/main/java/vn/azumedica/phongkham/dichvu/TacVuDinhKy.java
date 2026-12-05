package vn.azumedica.phongkham.dichvu;

import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import lombok.extern.slf4j.Slf4j;
import vn.azumedica.phongkham.chung.DongHo;

/**
 * Gói 13: tác vụ tự động chạy mỗi phút (giữ chỗ hết hạn UC13.9, tự vắng mặt UC13.3, nhắc lịch UC13.2), mỗi 15 phút
 * (mời đánh giá UC15.10, tự đóng góp ý BR25), mỗi 5 phút (đối soát thanh toán MoMo / VNPay còn treo) và mỗi giờ (phân tích đánh giá UC15.8, dọn phiên và OTP hết hạn).
 */
@Slf4j
@Component
public class TacVuDinhKy {

    private final DatLichService datLich;
    private final TiepDonService tiepDon;
    private final DanhGiaService danhGia;
    private final BaoCaoDanhGiaService baoCaoDanhGia;
    private final GopYService gopY;
    private final XacThucService xacThuc;
    private final ThanhToanMoMoService moMo;
    private final ThanhToanVNPayService vnPay;
    private final DongHo dongHo;

    public TacVuDinhKy(DatLichService datLich, TiepDonService tiepDon, DanhGiaService danhGia,
                       BaoCaoDanhGiaService baoCaoDanhGia, GopYService gopY,
                       XacThucService xacThuc, ThanhToanMoMoService moMo, ThanhToanVNPayService vnPay, DongHo dongHo) {
        this.datLich = datLich;
        this.tiepDon = tiepDon;
        this.danhGia = danhGia;
        this.baoCaoDanhGia = baoCaoDanhGia;
        this.gopY = gopY;
        this.xacThuc = xacThuc;
        this.moMo = moMo;
        this.vnPay = vnPay;
        this.dongHo = dongHo;
    }

    @Scheduled(initialDelay = 60_000, fixedDelay = 60_000)
    public void chay() {
        chay("xử lý giữ chỗ hết hạn", datLich::xuLyGiuChoHetHan);
        chay("tự hủy lịch chưa duyệt", datLich::tuDongHuyChuaDuyet);
        chay("tự động vắng mặt", datLich::tuDongVangMat);
        chay("đóng lượt khám chưa hoàn tất qua ngày", datLich::tuDongKhongHoanTat);
        chay("nhắc lịch", datLich::nhacLich);
        // Giờ dự kiến vào khám trôi theo thời gian thực, không chỉ đổi khi có người check-in (UC13.4)
        chay("cập nhật thời gian chờ", () -> tiepDon.capNhatThoiGianCho(null));
    }

    /**
     * Đối soát giao dịch trực tuyến còn chờ: hỏi lại cổng thanh toán từng giao dịch (mỗi giao dịch một giao dịch CSDL
     * riêng qua proxy của service) để hóa đơn đã trả tiền không bị kẹt ở "chưa thanh toán" khi IPN không tới.
     */
    @Scheduled(initialDelay = 150_000, fixedDelay = 5 * 60_000)
    public void moiNamPhut() {
        chay("đối soát MoMo", () -> moMo.dsChoDoiSoat().forEach(ma -> doiSoat("MoMo", ma, () -> moMo.capNhatMoMo(ma, null))));
        chay("đối soát VNPay", () -> vnPay.dsChoDoiSoat().forEach(ma -> doiSoat("VNPay", ma, () -> vnPay.capNhat(ma, null, IP_MAY_CHU))));
    }

    /** VNPay querydr cần IP bên gọi; tác vụ nền gọi từ chính máy chủ. */
    private static final String IP_MAY_CHU = "127.0.0.1";

    /** Một giao dịch lỗi (cổng không phản hồi...) không làm dừng các giao dịch còn lại. */
    private static void doiSoat(String cong, String ma, Runnable viec) {
        try {
            viec.run();
        } catch (RuntimeException e) {
            log.warn("Đối soát {} {} chưa được: {}", cong, ma, e.getMessage());
        }
    }

    @Scheduled(initialDelay = 90_000, fixedDelay = 15 * 60_000)
    public void moiMuoiLamPhut() {
        chay("mời đánh giá", danhGia::guiLoiMoi);
        chay("tự đóng góp ý", gopY::tuDongDong);
    }

    @Scheduled(initialDelay = 120_000, fixedDelay = 60 * 60_000)
    public void moiGio() {
        chay("phân tích đánh giá", baoCaoDanhGia::phanTich);
        chay("dọn phiên, OTP hết hạn", xacThuc::donPhienVaOtpHetHan);
    }

    /** Mỗi tác vụ chạy riêng: một tác vụ lỗi không chặn các tác vụ còn lại. */
    private void chay(String ten, Runnable viec) {
        // Đồng hồ thử đang lệch (kịch bản kiểm thử): không đánh vắng mặt, nhắc lịch... dữ liệu thật theo giờ giả
        if (dongHo.dangLech()) {
            return;
        }
        try {
            viec.run();
        } catch (RuntimeException e) {
            log.error("Tác vụ định kỳ '{}' lỗi", ten, e);
        }
    }
}
