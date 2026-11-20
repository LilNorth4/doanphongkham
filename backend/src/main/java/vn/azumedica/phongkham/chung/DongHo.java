package vn.azumedica.phongkham.chung;

import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalDateTime;

import org.springframework.stereotype.Component;

/**
 * Mọi mốc thời gian nghiệp vụ lấy từ đây (làm tròn tới giây như cột DATETIME).
 * Chế độ thử có thể đặt đồng hồ lệch khỏi giờ thật (kịch bản kiểm thử chạy luồng khám ngoài giờ làm việc);
 * độ lệch tự hết hiệu lực sau HAN_LECH để máy chủ không bị kẹt ở giờ giả nếu kịch bản dừng giữa chừng.
 */
@Component
public class DongHo {

    static final Duration HAN_LECH = Duration.ofMinutes(60);

    /** Độ lệch và thời điểm thật hết hiệu lực; null là đang dùng giờ thật. */
    private record Lech(Duration doLech, LocalDateTime hetHan) {
    }

    private volatile Lech lech;

    public LocalDateTime bayGio() {
        return LocalDateTime.now().plus(doLech()).withNano(0);
    }

    public LocalDate homNay() {
        return bayGio().toLocalDate();
    }

    /** Đặt đồng hồ chạy từ mốc den (giờ thật trôi tiếp như thường); den null là về giờ thật. */
    public void datGio(LocalDateTime den) {
        lech = den == null ? null : new Lech(Duration.between(LocalDateTime.now(), den), LocalDateTime.now().plus(HAN_LECH));
    }

    /** Đồng hồ đang lệch khỏi giờ thật: tác vụ định kỳ tạm dừng để không xử lý dữ liệu thật theo giờ giả. */
    public boolean dangLech() {
        return !doLech().isZero();
    }

    private Duration doLech() {
        Lech l = lech;
        if (l == null) {
            return Duration.ZERO;
        }
        if (LocalDateTime.now().isAfter(l.hetHan())) {
            lech = null;
            return Duration.ZERO;
        }
        return l.doLech();
    }
}
