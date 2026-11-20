package vn.azumedica.phongkham.chung;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.Map;
import java.util.Set;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class NganHangVNPayTest {

    private static final String GOC = "https://sandbox.vnpayment.vn";

    private static Map<String, Object> dong(String ma, String ten, int loai, int thuTu) {
        return Map.of("bank_code", ma, "bank_name", ten, "logo_link", "~/images/bank/" + ma.toLowerCase() + "_logo.png",
                "bank_type", loai, "display_order", thuTu);
    }

    @Test
    @DisplayName("chỉ giữ ngân hàng nội địa (loại 1, 2) và thẻ quốc tế (loại 3), sắp theo thứ tự hiển thị")
    void phanLoai() {
        List<NganHangVNPay.NganHang> ds = NganHangVNPay.chuyenDoi(List.of(
                dong("VISA", "Thẻ Visa", 3, 40), dong("BIDV", "Ngân hàng BIDV", 1, 3), dong("ZALOPAY", "Ví ZaloPay", 5, 50),
                dong("NCB", "Ngân hàng NCB", 2, 7)), GOC);

        assertThat(ds).extracting(NganHangVNPay.NganHang::ma).containsExactly("BIDV", "NCB", "VISA");
        assertThat(ds).extracting(NganHangVNPay.NganHang::loai).containsExactly("NOI_DIA", "NOI_DIA", "QUOC_TE");
    }

    @Test
    @DisplayName("logo dạng ~/images/... đổi thành địa chỉ tuyệt đối trên máy chủ VNPay")
    void logo() {
        List<NganHangVNPay.NganHang> ds = NganHangVNPay.chuyenDoi(List.of(dong("BIDV", "Ngân hàng BIDV", 1, 1)), GOC);

        assertThat(ds.get(0).logo()).isEqualTo("https://sandbox.vnpayment.vn/images/bank/bidv_logo.png");
    }

    @Test
    @DisplayName("bỏ dòng thiếu mã hoặc mã có ký tự lạ (không cho chèn tham số vào URL thanh toán)")
    void boDongLoi() {
        List<NganHangVNPay.NganHang> ds = NganHangVNPay.chuyenDoi(List.of(
                dong("BIDV&vnp_Amount=1", "Lừa", 1, 1), Map.of("bank_name", "Thiếu mã", "bank_type", 1)), GOC);

        assertThat(ds).isEmpty();
    }

    @Test
    @DisplayName("mã chọn hợp lệ: bỏ trống, 3 phương thức chung, hoặc mã có trong danh sách VNPay")
    void hopLe() {
        Set<String> coSan = Set.of("BIDV", "NCB");

        assertThat(NganHangVNPay.hopLe(null, coSan)).isTrue();
        assertThat(NganHangVNPay.hopLe("VNPAYQR", Set.of())).isTrue();
        assertThat(NganHangVNPay.hopLe("NCB", coSan)).isTrue();
        assertThat(NganHangVNPay.hopLe("ZALOPAY", coSan)).isFalse();
        assertThat(NganHangVNPay.hopLe("NCB", Set.of())).isFalse();
    }
}
