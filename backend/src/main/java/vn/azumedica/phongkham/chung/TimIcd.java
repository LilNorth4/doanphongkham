package vn.azumedica.phongkham.chung;

import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Tìm mã ICD-10 theo mã (khớp đầu mã, VD "J06") hoặc theo tên bệnh không phân biệt dấu (VD "dau dau", "xay xuoc"):
 * mọi từ trong từ khóa phải có trong tên bệnh. Danh mục nhỏ nên lọc trong bộ nhớ thay vì LIKE của MySQL
 * (LIKE không coi "đ" là "d").
 */
public final class TimIcd {

    private TimIcd() {
    }

    public static List<Map<String, Object>> loc(List<Map<String, Object>> ds, String tuKhoa, int toiDa) {
        String k = tuKhoa == null ? "" : tuKhoa.strip();
        if (k.isEmpty()) {
            return ds.stream().limit(toiDa).toList();
        }
        String ma = k.toUpperCase(Locale.ROOT);
        String cum = PhanTichCamXuc.boDau(k);       // dạng " tu1 tu2 ", có khoảng trắng hai đầu
        List<String> tu = Arrays.stream(cum.strip().split(" ")).filter(s -> !s.isEmpty()).toList();
        // Tên chứa nguyên cụm từ khóa (VD "dau dau" -> Đau đầu) xếp trước, sau đó theo mã
        return ds.stream().filter(r -> khop(r, ma, tu))
                .sorted(Comparator.comparing((Map<String, Object> r) -> !PhanTichCamXuc.boDau((String) r.get("TenBenh")).contains(cum)))
                .limit(toiDa).toList();
    }

    private static boolean khop(Map<String, Object> r, String ma, List<String> tu) {
        if (String.valueOf(r.get("MaICD")).toUpperCase(Locale.ROOT).startsWith(ma)) {
            return true;
        }
        // Mỗi từ trong từ khóa phải là đầu của một từ trong tên bệnh ("viem ho" khớp "viêm họng")
        String ten = PhanTichCamXuc.boDau((String) r.get("TenBenh"));
        return !tu.isEmpty() && tu.stream().allMatch(t -> ten.contains(" " + t));
    }
}
