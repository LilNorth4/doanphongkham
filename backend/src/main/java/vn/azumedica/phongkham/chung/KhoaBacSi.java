package vn.azumedica.phongkham.chung;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Bác sĩ dùng chung một vai trò BAC_SI và chia theo khoa (NhanVien.Khoa). Khoa Khám bệnh cần chuyên khoa; khoa cận
 * lâm sàng cần phòng phụ trách đúng loại (BR11). Quyền thực tế = quyền của vai trò, bỏ các quyền dành riêng cho khoa khác.
 */
public final class KhoaBacSi {

    public static final String KHAM_BENH = "KHAM_BENH";

    /** Mã khoa -> tên hiển thị, theo thứ tự hiển thị. */
    public static final Map<String, String> TEN = new LinkedHashMap<>();

    static {
        TEN.put(KHAM_BENH, "Khám bệnh");
        TEN.put("XET_NGHIEM", "Xét nghiệm");
        TEN.put("CHAN_DOAN_HINH_ANH", "Chẩn đoán hình ảnh");
        TEN.put("NOI_SOI", "Nội soi");
    }

    /** BR11: khoa cận lâm sàng -> loại phòng được phụ trách. */
    public static final Map<String, List<String>> LOAI_PHONG = Map.of(
            "XET_NGHIEM", List.of("XET_NGHIEM"),
            "CHAN_DOAN_HINH_ANH", List.of("X_QUANG", "SIEU_AM"),
            "NOI_SOI", List.of("NOI_SOI"));

    private static final Set<String> KHOA_CLS = LOAI_PHONG.keySet();
    private static final Set<String> CHI_KHAM_BENH = Set.of(KHAM_BENH);

    /** Quyền chỉ khoa nào dùng được; quyền không có trong bảng thì mọi khoa đều dùng. */
    private static final Map<String, Set<String>> QUYEN_THEO_KHOA = Map.of(
            "KHAM.THUC_HIEN", CHI_KHAM_BENH,
            "KHAM.CHI_DINH", CHI_KHAM_BENH,
            "KHAM.KE_DON", CHI_KHAM_BENH,
            // LICH_LV.DANG_KY, LICH_LV.XEM: mọi khoa (bác sĩ CLS có ca trực, đăng ký, xin nghỉ / đổi ca - UC4.5)
            "KHUNG_GIO.KHOA", CHI_KHAM_BENH,
            "CLS.THUC_HIEN", KHOA_CLS);

    private KhoaBacSi() {
    }

    public static boolean hopLe(String khoa) {
        return khoa != null && TEN.containsKey(khoa);
    }

    public static boolean laCanLamSang(String khoa) {
        return khoa != null && KHOA_CLS.contains(khoa);
    }

    /** Quyền làm việc của bác sĩ trên bệnh nhân của mình: tài khoản không phải bác sĩ (không có khoa) dùng không được. */
    private static final Set<String> CHI_BAC_SI = Set.of(
            "KHAM.THUC_HIEN", "KHAM.CHI_DINH", "KHAM.KE_DON", "CLS.THUC_HIEN", "LICH_LV.DANG_KY");

    /** Quyền "của mình" của bệnh nhân: tài khoản không gắn hồ sơ bệnh nhân dùng không được. */
    private static final Set<String> CHI_BENH_NHAN = Set.of("LICH_HEN.DAT", "HO_SO.XEM_CUA_MINH", "DANH_GIA.GUI");

    /** Lọc quyền của vai trò theo khoa; khoa null (không phải bác sĩ) giữ nguyên. */
    public static List<String> locQuyen(List<String> quyen, String khoa) {
        if (khoa == null) {
            return quyen;
        }
        return quyen.stream().filter(q -> QUYEN_THEO_KHOA.getOrDefault(q, TEN.keySet()).contains(khoa)).toList();
    }

    /**
     * Quyền dùng được thực tế. Vai trò có thể được cấp rộng (VD quản trị viên toàn quyền, V24) nhưng quyền gắn với
     * hồ sơ thì chỉ giữ khi tài khoản có hồ sơ đó: không phải bác sĩ thì bỏ quyền khám/CLS, không có hồ sơ bệnh nhân
     * thì bỏ quyền "của mình", để menu không hiện chức năng mà tài khoản không dùng được.
     */
    public static List<String> locQuyen(List<String> quyen, String khoa, boolean coHoSoBenhNhan) {
        return locQuyen(quyen, khoa).stream()
                .filter(q -> khoa != null || !CHI_BAC_SI.contains(q))
                .filter(q -> coHoSoBenhNhan || !CHI_BENH_NHAN.contains(q))
                .toList();
    }
}
