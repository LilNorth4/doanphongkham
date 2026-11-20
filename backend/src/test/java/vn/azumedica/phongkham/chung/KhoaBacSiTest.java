package vn.azumedica.phongkham.chung;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class KhoaBacSiTest {

    private static final List<String> QUYEN_BAC_SI = List.of("LICH_LV.DANG_KY", "KHUNG_GIO.KHOA", "LICH_LV.XEM",
            "KHAM.THUC_HIEN", "KHAM.CHI_DINH", "KHAM.KE_DON", "CLS.THUC_HIEN");

    @Test
    @DisplayName("bác sĩ khoa Khám bệnh không có quyền trả kết quả cận lâm sàng")
    void khamBenh() {
        assertThat(KhoaBacSi.locQuyen(QUYEN_BAC_SI, "KHAM_BENH"))
                .contains("KHAM.THUC_HIEN", "LICH_LV.DANG_KY").doesNotContain("CLS.THUC_HIEN");
    }

    @Test
    @DisplayName("bác sĩ khoa cận lâm sàng chỉ còn quyền cận lâm sàng và lịch làm việc (UC4.5)")
    void canLamSang() {
        assertThat(KhoaBacSi.locQuyen(QUYEN_BAC_SI, "NOI_SOI"))
                .containsExactlyInAnyOrder("CLS.THUC_HIEN", "LICH_LV.DANG_KY", "LICH_LV.XEM")
                .doesNotContain("KHAM.THUC_HIEN");
    }

    @Test
    @DisplayName("quyền không gắn khoa (VD quản trị thêm sau) giữ cho mọi khoa; vai trò khác không lọc")
    void quyenChung() {
        assertThat(KhoaBacSi.locQuyen(List.of("THONG_KE.XEM", "CLS.THUC_HIEN"), "XET_NGHIEM"))
                .containsExactly("THONG_KE.XEM", "CLS.THUC_HIEN");
        assertThat(KhoaBacSi.locQuyen(QUYEN_BAC_SI, null)).isEqualTo(QUYEN_BAC_SI);
    }
}
