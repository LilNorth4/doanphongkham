package vn.azumedica.phongkham.dichvu;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class KhoKienThucServiceTest {

    private static KhoKienThucService.Muc muc(String tieuDe, String tuKhoa, String noiDung) {
        return new KhoKienThucService.Muc(1, "BENH", tieuDe, noiDung, tuKhoa, null);
    }

    @Test
    @DisplayName("tách từ bỏ dấu, bỏ từ vô nghĩa, giữ cặp từ liền nhau")
    void tachTu() {
        var t = KhoKienThucService.tu("Tôi bị đau ngực dữ dội");

        assertThat(t).contains("dau", "nguc", "dau nguc", "nguc du");
        assertThat(t).doesNotContain("toi", "bi");
    }

    @Test
    @DisplayName("từ có dấu trùng từ vô nghĩa khi bỏ dấu (chó/cho, cắn/cần) vẫn được giữ")
    void tuCoDau_khongBiBoNham() {
        var t = KhoKienThucService.tu("Bị chó cắn cần làm gì");

        assertThat(t).contains("cho", "can", "cho can");
        assertThat(t).doesNotContain("lam");
    }

    @Test
    @DisplayName("trùng cặp từ ở tiêu đề được điểm cao hơn trùng rải rác trong nội dung")
    void diemTuKhoa_uuTienTieuDe() {
        var hoi = KhoKienThucService.tu("đau ngực lan ra tay trái");
        var dungChuDe = muc("Đau ngực nghi nhồi máu cơ tim", "đau ngực, tức ngực", "Đau thắt giữa ngực lan lên tay trái.");
        var lacChuDe = muc("Bong gân", "trật khớp", "Đau ở tay khi ngã, chườm lạnh.");

        assertThat(KhoKienThucService.diemTuKhoa(hoi, dungChuDe)).isGreaterThan(KhoKienThucService.diemTuKhoa(hoi, lacChuDe) + 5);
    }

    @Test
    @DisplayName("gõ không dấu vẫn khớp nội dung có dấu")
    void khongDau() {
        var hoi = KhoKienThucService.tu("tre bi sot cao co giat");
        var m = muc("Co giật", "co giật, sốt cao co giật", "Đặt nằm nghiêng, không nhét vật vào miệng.");

        assertThat(KhoKienThucService.diemTuKhoa(hoi, m)).isGreaterThanOrEqualTo(3);
    }

    @Test
    @DisplayName("cosin: cùng hướng = 1, vuông góc = 0, khác số chiều = 0")
    void cosin() {
        assertThat(KhoKienThucService.cosin(new float[] {1, 2, 3}, new float[] {2, 4, 6})).isCloseTo(1, within(1e-6));
        assertThat(KhoKienThucService.cosin(new float[] {1, 0}, new float[] {0, 1})).isCloseTo(0, within(1e-9));
        assertThat(KhoKienThucService.cosin(new float[] {1, 0}, new float[] {1, 0, 0})).isZero();
    }

    @Test
    @DisplayName("vector lưu thành byte và đọc lại không đổi")
    void vectorByte() {
        float[] v = {0.125f, -3.5f, 1e-7f, 42f};

        assertThat(KhoKienThucService.sangFloat(KhoKienThucService.sangByte(v))).containsExactly(v);
    }
}
