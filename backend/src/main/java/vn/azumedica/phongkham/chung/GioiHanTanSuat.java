package vn.azumedica.phongkham.chung;

import java.time.Duration;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.LongSupplier;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/**
 * Giới hạn tần suất theo cửa sổ trượt, giữ trong bộ nhớ (một máy chủ): mỗi khóa (VD "tro-ly:tk:12") được tối đa
 * toiDa lần trong cuaSo. Dùng cho các API gọi mô hình AI tốn tiền / tốn card đồ họa để một tài khoản không gửi dồn dập.
 * Dùng đồng hồ hệ thống thật chứ không theo DongHo, vì chế độ thử có thể tua giờ nghiệp vụ.
 */
@Component
public class GioiHanTanSuat {

    private final LongSupplier dongHoMs;
    private final Map<String, Deque<Long>> theoKhoa = new ConcurrentHashMap<>();

    @Autowired
    public GioiHanTanSuat() {
        this(System::currentTimeMillis);
    }

    GioiHanTanSuat(LongSupplier dongHoMs) {
        this.dongHoMs = dongHoMs;
    }

    /** Ghi nhận một lần gọi; đã đủ toiDa lần trong cuaSo thì ném LoiQuaTanSuat (lần bị chặn không được tính). */
    public void kiemTra(String khoa, int toiDa, Duration cuaSo, String thongBao) {
        long bayGio = dongHoMs.getAsLong();
        long moc = bayGio - cuaSo.toMillis();
        Deque<Long> moi = theoKhoa.computeIfAbsent(khoa, k -> new ArrayDeque<>());
        synchronized (moi) {
            while (!moi.isEmpty() && moi.peekFirst() <= moc) {
                moi.pollFirst();
            }
            if (moi.size() >= toiDa) {
                throw new LoiQuaTanSuat(thongBao);
            }
            moi.addLast(bayGio);
        }
    }

    /** Mỗi 10 phút bỏ các khóa đã lâu không dùng để bộ nhớ không lớn dần theo số tài khoản. */
    @Scheduled(fixedDelay = 600_000)
    void donDep() {
        long moc = dongHoMs.getAsLong() - Duration.ofHours(1).toMillis();
        theoKhoa.entrySet().removeIf(e -> {
            synchronized (e.getValue()) {
                Long cuoi = e.getValue().peekLast();
                return cuoi == null || cuoi <= moc;
            }
        });
    }
}
