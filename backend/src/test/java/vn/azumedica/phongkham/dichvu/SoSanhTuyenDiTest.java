package vn.azumedica.phongkham.dichvu;

import static org.assertj.core.api.Assertions.assertThat;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.function.ToIntBiFunction;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Dich;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Diem;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.KeHoach;

/**
 * Phép đo cho báo cáo: trên các bộ dữ liệu ngẫu nhiên (có hạt giống cố định nên chạy lại ra cùng số), so tuyến vét cạn có
 * cắt nhánh với tuyến tham lam và với thứ tự chỉ định mặc định (theo mã phiếu). Bản đồ là lưới giả lập hai tầng, không phải
 * sơ đồ thật của phòng khám; thời gian chờ, thực hiện, trả kết quả lấy ngẫu nhiên trong khoảng hợp lý.
 */
class SoSanhTuyenDiTest {

    private static final int SO_BO = 2000;
    private static final int SO_DIEM = 21;                       // bằng số nút của sơ đồ mặt bằng mẫu

    /** Điểm i nằm ở tầng i/11, ô (i%11) trên một hành lang; đi 25 giây mỗi ô, đổi tầng thêm 90 giây (thang máy). */
    private static final ToIntBiFunction<Integer, Integer> DI_BO = (a, b) ->
            Math.abs(a % 11 - b % 11) * 25 + (a / 11 == b / 11 ? 0 : 90 + (a % 11 + b % 11) * 25);

    private record BoDuLieu(List<Diem> ds, Dich kham, Dich thuNgan) {
    }

    private static BoDuLieu taoBo(Random r, int n) {
        List<Integer> diem = new ArrayList<>();
        for (int i = 1; i < SO_DIEM; i++) {
            diem.add(i);
        }
        java.util.Collections.shuffle(diem, r);
        List<Diem> ds = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            int nhom = r.nextDouble() < 0.2 ? 0 : 1;            // khoảng 1/5 dịch vụ cần nhịn ăn
            ds.add(new Diem(i + 1, i + 1, diem.get(i), nhom, 300 + r.nextInt(601), r.nextInt(3601), r.nextInt(1801)));
        }
        return new BoDuLieu(ds, new Dich(diem.get(n), r.nextInt(901), 300), new Dich(diem.get(n + 1), r.nextInt(301), 120));
    }

    /** Ràng buộc "làm trước" theo chuỗi mã phiếu: chỉ còn đúng một thứ tự là thứ tự chỉ định. */
    private static Map<Integer, Set<Integer>> chuoiMacDinh(int n) {
        Map<Integer, Set<Integer>> m = new HashMap<>();
        for (int i = 2; i <= n; i++) {
            Set<Integer> truoc = new HashSet<>();
            for (int j = 1; j < i; j++) {
                truoc.add(j);
            }
            m.put(i, truoc);
        }
        return m;
    }

    /** Gọi nhánh tham lam (private) của ToiUuTuyenDi trên cùng bộ dữ liệu. */
    private static KeHoach thamLam(ToiUuTuyenDi bo, List<Diem> ds) throws Exception {
        Class<?> lopTT = Class.forName(ToiUuTuyenDi.class.getName() + "$TrangThai");
        Constructor<?> tao = lopTT.getDeclaredConstructor();
        tao.setAccessible(true);
        Object tt = tao.newInstance();
        Method m = ToiUuTuyenDi.class.getDeclaredMethod("thamLam", List.class, lopTT, boolean.class);
        m.setAccessible(true);
        m.invoke(bo, new ArrayList<>(ds), tt, true);
        Field tot = lopTT.getDeclaredField("tot");
        tot.setAccessible(true);
        return (KeHoach) tot.get(tt);
    }

    @Test
    @DisplayName("vét cạn không kém tham lam và thứ tự mặc định; in số liệu so sánh")
    void soSanh() throws Exception {
        Random r = new Random(20261207L);
        StringBuilder bang = new StringBuilder("\nSO_PHONG | SO_BO | THAM_LAM_TOI_UU% | CHENH_TB_GIAY | CHENH_MAX_GIAY | "
                + "MAC_DINH_TOI_UU% | GIAM_SO_MAC_DINH_TB_GIAY | GIAM_TB% | VET_CAN_TB_MS\n");
        for (int n = 3; n <= ToiUuTuyenDi.TOI_DA_VET_CAN; n++) {
            int thamLamBang = 0;
            int macDinhBang = 0;
            long chenh = 0;
            long chenhMax = 0;
            long giam = 0;
            double giamTiLe = 0;
            long thoiGian = 0;
            for (int k = 0; k < SO_BO; k++) {
                BoDuLieu b = taoBo(r, n);
                ToiUuTuyenDi bo = new ToiUuTuyenDi(0, 0, Map.of(), DI_BO, b.kham(), b.thuNgan());
                long t0 = System.nanoTime();
                KeHoach tot = bo.toiUu(b.ds(), null);
                thoiGian += System.nanoTime() - t0;
                KeHoach tl = thamLam(bo, b.ds());
                KeHoach md = new ToiUuTuyenDi(0, 0, chuoiMacDinh(n), DI_BO, b.kham(), b.thuNgan()).toiUu(b.ds(), null);
                assertThat(tot.chiPhi()).isLessThanOrEqualTo(tl.chiPhi()).isLessThanOrEqualTo(Integer.MAX_VALUE);
                assertThat(tot.chiPhi()).isLessThanOrEqualTo(md.chiPhi());
                thamLamBang += tl.chiPhi() == tot.chiPhi() ? 1 : 0;
                macDinhBang += md.chiPhi() == tot.chiPhi() ? 1 : 0;
                chenh += tl.chiPhi() - tot.chiPhi();
                chenhMax = Math.max(chenhMax, tl.chiPhi() - tot.chiPhi());
                giam += md.chiPhi() - tot.chiPhi();
                giamTiLe += (md.chiPhi() - tot.chiPhi()) * 100.0 / md.chiPhi();
            }
            bang.append(String.format("%d | %d | %.1f | %.0f | %d | %.1f | %.0f | %.1f | %.3f%n", n, SO_BO,
                    thamLamBang * 100.0 / SO_BO, chenh * 1.0 / SO_BO, chenhMax, macDinhBang * 100.0 / SO_BO,
                    giam * 1.0 / SO_BO, giamTiLe / SO_BO, thoiGian / 1e6 / SO_BO));
        }
        System.out.println(bang);
    }
}
