package vn.azumedica.phongkham.chung;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicLong;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class GioiHanTanSuatTest {

    private static final Duration MOT_PHUT = Duration.ofMinutes(1);

    private final AtomicLong bayGio = new AtomicLong(1_000_000);
    private GioiHanTanSuat gioiHan;

    @BeforeEach
    void setUp() {
        gioiHan = new GioiHanTanSuat(bayGio::get);
    }

    @Test
    @DisplayName("cho phép đủ số lần trong cửa sổ, lần vượt thì báo lỗi 429")
    void chanKhiVuot() {
        for (int i = 0; i < 3; i++) {
            assertThatCode(() -> gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "Hỏi nhanh quá")).doesNotThrowAnyException();
        }
        assertThatThrownBy(() -> gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "Hỏi nhanh quá"))
                .isInstanceOf(LoiQuaTanSuat.class).hasMessageContaining("Hỏi nhanh quá");
    }

    @Test
    @DisplayName("hết cửa sổ thời gian thì được gửi lại")
    void moLaiSauCuaSo() {
        for (int i = 0; i < 3; i++) {
            gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "x");
        }
        bayGio.addAndGet(MOT_PHUT.toMillis() + 1);
        assertThatCode(() -> gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "x")).doesNotThrowAnyException();
    }

    @Test
    @DisplayName("mỗi tài khoản có hạn mức riêng")
    void tachTheoKhoa() {
        for (int i = 0; i < 3; i++) {
            gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "x");
        }
        assertThatCode(() -> gioiHan.kiemTra("tk:2", 3, MOT_PHUT, "x")).doesNotThrowAnyException();
    }

    @Test
    @DisplayName("lần bị chặn không tính vào hạn mức")
    void lanBiChanKhongTinh() {
        for (int i = 0; i < 3; i++) {
            gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "x");
        }
        bayGio.addAndGet(30_000);
        assertThatThrownBy(() -> gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "x")).isInstanceOf(LoiQuaTanSuat.class);
        bayGio.addAndGet(30_001);   // 3 lần đầu đã ra khỏi cửa sổ; lần bị chặn ở giây 30 không giữ chỗ
        assertThatCode(() -> gioiHan.kiemTra("tk:1", 3, MOT_PHUT, "x")).doesNotThrowAnyException();
    }
}
