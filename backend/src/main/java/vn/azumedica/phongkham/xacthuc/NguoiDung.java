package vn.azumedica.phongkham.xacthuc;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import vn.azumedica.phongkham.chung.KhoaBacSi;

/**
 * Người dùng của phiên hiện tại: vai trò, hồ sơ gắn kèm và quyền (UC2.7), đọc mới ở mỗi yêu cầu.
 * khoa: khoa của bác sĩ (KhoaBacSi), null với vai trò khác.
 */
public record NguoiDung(Integer maTK, String email, String sdt, boolean phaiDoiMatKhau, String vaiTro,
                        String tenVaiTro, Integer maNV, Integer maBN, String hoTen, String anhDaiDien, List<String> quyen,
                        String khoa, String token) {

    public boolean co(String maQuyen) {
        return quyen.contains(maQuyen);
    }

    /** Bác sĩ khoa Khám bệnh (có lịch làm việc, khám bệnh); bác sĩ cận lâm sàng không tính. */
    public boolean laBacSiKham() {
        return "BAC_SI".equals(vaiTro) && KhoaBacSi.KHAM_BENH.equals(khoa);
    }

    /** Dạng JSON giao diện đang dùng (không kèm token). */
    public Map<String, Object> thongTin() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("MaTK", maTK);
        m.put("Email", email);
        m.put("SDT", sdt);
        m.put("PhaiDoiMatKhau", phaiDoiMatKhau);
        m.put("VaiTro", vaiTro);
        m.put("TenVaiTro", tenVaiTro);
        m.put("MaNV", maNV);
        m.put("MaBN", maBN);
        m.put("HoTen", hoTen);
        m.put("AnhDaiDien", anhDaiDien);
        m.put("Quyen", quyen);
        m.put("Khoa", khoa);
        m.put("TenKhoa", khoa == null ? null : KhoaBacSi.TEN.get(khoa));
        return m;
    }

    public NguoiDung voiToken(String t) {
        return new NguoiDung(maTK, email, sdt, phaiDoiMatKhau, vaiTro, tenVaiTro, maNV, maBN, hoTen, anhDaiDien, quyen,
                khoa, t);
    }
}
