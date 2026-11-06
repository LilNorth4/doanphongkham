package vn.vietbac.phongkham.dichvu;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.TruyVan;
import static vn.vietbac.phongkham.dichvu.DanhMucService.*;

/**
 * UC3.4, UC3.6, UC3.8: danh mục thuốc, mã ICD-10 và thông tin liên hệ của phòng khám.
 * Tách khỏi DanhMucService (chuyên khoa, phòng, dịch vụ, mẫu chỉ số xét nghiệm).
 */
@Service
public class DanhMucThuocService {

    private final NhatKyService nhatKy;
    private final TruyVan tv;
    private final DongHo dongHo;

    private Integer moiNhat() {
        return ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
    }

    public DanhMucThuocService(NhatKyService nhatKy, TruyVan tv, DongHo dongHo) {
        this.nhatKy = nhatKy;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    public record Thuoc(String tenThuoc, String hoatChat, String hamLuong, String donViTinh, BigDecimal donGia,
                        BigDecimal giaBHYT) {
    }

    public record ThongTin(String tenPhongKham, String gioiThieu, String diaChi, String gioLamViec, String hotline,
                           String email, String maNganHang, String soTaiKhoan, String tenTaiKhoan, String linkZalo,
                           String linkMessenger) {
    }

    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsThuoc() {
        return tv.ds("""
                SELECT MaThuoc, TenThuoc, HoatChat, HamLuong, DonViTinh, DonGia, GiaBHYT, TrangThai
                FROM Thuoc ORDER BY TenThuoc""");
    }

    @Transactional
    public Integer themThuoc(Thuoc b, Integer maTK) {
        kiemTraThuoc(null, b);
        tv.capNhat("""
                INSERT INTO Thuoc (TenThuoc, HoatChat, HamLuong, DonViTinh, DonGia, GiaBHYT) VALUES (?, ?, ?, ?, ?, ?)""",
                b.tenThuoc().strip(), rong(b.hoatChat()), rong(b.hamLuong()), b.donViTinh().strip(), b.donGia(), b.giaBHYT());
        Integer ma = moiNhat();
        nhatKy.ghi(maTK, "THEM_DANH_MUC", "Thuoc", ma, b.tenThuoc().strip());
        return ma;
    }

    /** Đơn đã kê giữ đơn giá lúc kê (ChiTietDonThuoc.DonGia), sửa giá chỉ áp dụng cho đơn mới. */
    @Transactional
    public void suaThuoc(Integer maThuoc, Thuoc b, Integer maTK) {
        timThay(tv.giaTri("SELECT TenThuoc FROM Thuoc WHERE MaThuoc = ?", maThuoc), "thuốc");
        kiemTraThuoc(maThuoc, b);
        tv.capNhat("""
                UPDATE Thuoc SET TenThuoc = ?, HoatChat = ?, HamLuong = ?, DonViTinh = ?, DonGia = ?, GiaBHYT = ?
                WHERE MaThuoc = ?""",
                b.tenThuoc().strip(), rong(b.hoatChat()), rong(b.hamLuong()), b.donViTinh().strip(), b.donGia(),
                b.giaBHYT(), maThuoc);
        nhatKy.ghi(maTK, "SUA_DANH_MUC", "Thuoc", maThuoc, b.tenThuoc().strip());
    }

    @Transactional
    public void doiTrangThaiThuoc(Integer maThuoc, boolean hoatDong, Integer maTK) {
        String ten = timThay(tv.giaTri("SELECT TenThuoc FROM Thuoc WHERE MaThuoc = ?", maThuoc), "thuốc");
        tv.capNhat("UPDATE Thuoc SET TrangThai = ? WHERE MaThuoc = ?", hoatDong ? HOAT_DONG : NGUNG, maThuoc);
        nhatKy.ghi(maTK, hoatDong ? "MO_DANH_MUC" : "NGUNG_DANH_MUC", "Thuoc", maThuoc, ten);
    }

    /** Xóa thuốc nhập nhầm; đã có trong đơn thuốc hoặc hóa đơn thì chỉ được ngừng. */
    @Transactional
    public void xoaThuoc(Integer maThuoc, Integer maTK) {
        String ten = timThay(tv.giaTri("SELECT TenThuoc FROM Thuoc WHERE MaThuoc = ?", maThuoc), "thuốc");
        if (tv.dem("""
                SELECT (SELECT COUNT(*) FROM ChiTietDonThuoc WHERE MaThuoc = ?)
                     + (SELECT COUNT(*) FROM ChiTietHoaDon WHERE MaThuoc = ?)""", maThuoc, maThuoc) > 0) {
            throw new LoiNghiepVu("Thuốc đã được kê trong đơn nên không thể xóa. Hãy ngừng thuốc để giữ lịch sử");
        }
        tv.capNhat("DELETE FROM Thuoc WHERE MaThuoc = ?", maThuoc);
        nhatKy.ghi(maTK, "XOA_DANH_MUC", "Thuoc", maThuoc, ten);
    }

    private void kiemTraThuoc(Integer maThuoc, Thuoc b) {
        String ten = batBuoc(b.tenThuoc(), "tên thuốc");
        batBuoc(b.donViTinh(), "đơn vị tính");
        BigDecimal gia = khongAm(b.donGia(), "Đơn giá");
        if (b.giaBHYT() != null && (b.giaBHYT().signum() < 0 || b.giaBHYT().compareTo(gia) > 0)) {
            throw new LoiNghiepVu("Giá BHYT từ 0 đến đơn giá (để trống nếu thuốc ngoài danh mục BHYT)");
        }
        if (tv.dem("SELECT COUNT(*) FROM Thuoc WHERE TenThuoc = ? AND COALESCE(HamLuong, '') = ? AND MaThuoc <> ?",
                ten, rong(b.hamLuong()) == null ? "" : b.hamLuong().strip(), maThuoc == null ? 0 : maThuoc) > 0) {
            throw new LoiNghiepVu("Đã có thuốc " + ten + (rong(b.hamLuong()) == null ? "" : " " + b.hamLuong().strip()));
        }
    }

    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsICD(String tuKhoa) {
        String k = rong(tuKhoa);
        return k == null ? tv.ds("SELECT MaICD, TenBenh, TrangThai FROM BenhICD ORDER BY MaICD")
                : tv.ds("SELECT MaICD, TenBenh, TrangThai FROM BenhICD WHERE MaICD LIKE ? OR TenBenh LIKE ? ORDER BY MaICD",
                        k + "%", "%" + k + "%");
    }

    @Transactional
    public void themICD(String maICD, String tenBenh, Integer maTK) {
        String ma = batBuoc(maICD, "mã ICD").toUpperCase();
        if (!ma.matches("[A-Z]\\d{2}(\\.\\d{1,2})?")) {
            throw new LoiNghiepVu("Mã ICD-10 gồm 1 chữ cái và 2 chữ số, có thể thêm phần thập phân (VD J06.9)");
        }
        String ten = batBuoc(tenBenh, "tên bệnh");
        if (tv.dem("SELECT COUNT(*) FROM BenhICD WHERE MaICD = ?", ma) > 0) {
            throw new LoiNghiepVu("Mã " + ma + " đã có trong danh mục");
        }
        tv.capNhat("INSERT INTO BenhICD (MaICD, TenBenh) VALUES (?, ?)", ma, ten);
        nhatKy.ghi(maTK, "THEM_DANH_MUC", "BenhICD", ma, ten);
    }

    @Transactional
    public void suaICD(String maICD, String tenBenh, Integer maTK) {
        timThay(tv.giaTri("SELECT TenBenh FROM BenhICD WHERE MaICD = ?", maICD), "mã ICD");
        String ten = batBuoc(tenBenh, "tên bệnh");
        tv.capNhat("UPDATE BenhICD SET TenBenh = ? WHERE MaICD = ?", ten, maICD);
        nhatKy.ghi(maTK, "SUA_DANH_MUC", "BenhICD", maICD, ten);
    }

    @Transactional
    public void doiTrangThaiICD(String maICD, boolean hoatDong, Integer maTK) {
        String ten = timThay(tv.giaTri("SELECT TenBenh FROM BenhICD WHERE MaICD = ?", maICD), "mã ICD");
        tv.capNhat("UPDATE BenhICD SET TrangThai = ? WHERE MaICD = ?", hoatDong ? HOAT_DONG : NGUNG, maICD);
        nhatKy.ghi(maTK, hoatDong ? "MO_DANH_MUC" : "NGUNG_DANH_MUC", "BenhICD", maICD, ten);
    }

    /** Xóa mã ICD nhập nhầm; đã dùng trong hồ sơ bệnh án thì chỉ được ngừng. */
    @Transactional
    public void xoaICD(String maICD, Integer maTK) {
        String ten = timThay(tv.giaTri("SELECT TenBenh FROM BenhICD WHERE MaICD = ?", maICD), "mã ICD");
        if (tv.dem("SELECT COUNT(*) FROM HoSoBenhAn WHERE MaICD = ?", maICD) > 0) {
            throw new LoiNghiepVu("Mã " + maICD + " đã dùng trong hồ sơ bệnh án nên không thể xóa. Hãy ngừng mã để giữ lịch sử");
        }
        tv.capNhat("DELETE FROM BenhICD WHERE MaICD = ?", maICD);
        nhatKy.ghi(maTK, "XOA_DANH_MUC", "BenhICD", maICD, ten);
    }

    @Transactional(readOnly = true)
    public Map<String, Object> thongTin() {
        return tv.mot("SELECT * FROM ThongTinPhongKham WHERE Id = 1");
    }

    @Transactional
    public void luuThongTin(ThongTin b, Integer maTK) {
        String hotline = batBuoc(b.hotline(), "hotline").replaceAll("[\\s.-]", "");
        if (!hotline.matches("\\d{8,11}")) {
            throw new LoiNghiepVu("Hotline gồm 8 đến 11 chữ số");
        }
        String email = rong(b.email());
        if (email != null && !email.matches("[^@\\s]+@[^@\\s]+\\.[^@\\s]+")) {
            throw new LoiNghiepVu("Email không hợp lệ");
        }
        String zalo = lienKet(b.linkZalo(), "Zalo");
        String messenger = lienKet(b.linkMessenger(), "Messenger");
        String stk = rong(b.soTaiKhoan());
        if (stk != null && !stk.matches("\\d{6,30}")) {
            throw new LoiNghiepVu("Số tài khoản chỉ gồm chữ số");
        }
        tv.capNhat("""
                UPDATE ThongTinPhongKham SET TenPhongKham = ?, GioiThieu = ?, DiaChi = ?, GioLamViec = ?, Hotline = ?,
                       Email = ?, LinkZalo = ?, LinkMessenger = ?, MaNganHang = ?, SoTaiKhoan = ?, TenTaiKhoan = ?
                WHERE Id = 1""",
                batBuoc(b.tenPhongKham(), "tên phòng khám"), rong(b.gioiThieu()), batBuoc(b.diaChi(), "địa chỉ"),
                batBuoc(b.gioLamViec(), "giờ làm việc"), hotline, email, zalo, messenger, rong(b.maNganHang()), stk,
                rong(b.tenTaiKhoan()) == null ? null : b.tenTaiKhoan().strip().toUpperCase());
        nhatKy.ghi(maTK, "SUA_DANH_MUC", "ThongTinPhongKham", 1, "Cập nhật thông tin phòng khám");
    }

    /** Đường dẫn trò chuyện (Zalo, Messenger) mở trên trình duyệt bệnh nhân: chỉ nhận https:// để không chèn được javascript:. */
    private static String lienKet(String giaTri, String ten) {
        String s = rong(giaTri);
        if (s != null && (!s.matches("https://[^\\s<>\"']+") || s.length() > 255)) {
            throw new LoiNghiepVu("Link " + ten + " phải là địa chỉ https://, VD https://zalo.me/0901234567");
        }
        return s;
    }
}
