package vn.azumedica.phongkham.dichvu;

import static org.assertj.core.api.Assertions.assertThat;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class HangChoServiceTest {

    @Test
    @DisplayName("BR38: màn hình gọi số chỉ hiện tên viết tắt")
    void vietTat() {
        assertThat(HangChoService.vietTat("Nguyễn Văn An")).isEqualTo("N.V.A");
        assertThat(HangChoService.vietTat("  đặng   thị  hoa ")).isEqualTo("Đ.T.H");
        assertThat(HangChoService.vietTat(null)).isEmpty();
    }

    @Test
    @DisplayName("UC14.2: tóm tắt bằng luật nêu chỉ số cần lưu ý, thuốc, tái khám và lưu ý tham khảo")
    void tomTatLuat() {
        Map<String, Object> d = Map.of(
                "ngay_kham", "03/11/2026", "chuyen_khoa", "Nội tổng quát", "chan_doan", "Đái tháo đường týp 2",
                "chi_so", List.of(
                        Map.of("ten", "Glucose", "gia_tri", new BigDecimal("7.400"), "don_vi", "mmol/L",
                                "duoi", new BigDecimal("3.900"), "tren", new BigDecimal("6.400"), "danh_gia", "CAO"),
                        Map.of("ten", "WBC", "gia_tri", new BigDecimal("6.000"), "don_vi", "G/L",
                                "duoi", new BigDecimal("4"), "tren", new BigDecimal("10"), "danh_gia", "BINH_THUONG")),
                "don_thuoc", List.of(Map.of("ten", "Metformin", "lieu_dung", "1 viên x 2 lần/ngày", "so_ngay", 30)),
                "ngay_tai_kham", "03/12/2026");

        String s = TuVanSauKhamService.tomTatLuat(d);

        assertThat(s).contains("Đái tháo đường týp 2", "**Glucose: 7,4 mmol/L** (cao, tham chiếu 3,9–6,4)",
                "WBC 6 G/L", "Metformin: 1 viên x 2 lần/ngày – 30 ngày", "Tái khám:** ngày 03/12/2026", "tham khảo");
    }
}
