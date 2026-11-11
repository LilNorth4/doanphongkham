package vn.vietbac.phongkham.dichvu;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

import lombok.extern.slf4j.Slf4j;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.LuuAnh;
import vn.vietbac.phongkham.chung.TruyVan;

/**
 * Quản trị viên xóa vĩnh viễn tài khoản bệnh nhân kèm toàn bộ dữ liệu: lượt khám, hồ sơ bệnh án, đơn thuốc, kết quả cận
 * lâm sàng (kèm ảnh), biên lai, hóa đơn, phiếu hoàn tiền, đánh giá, góp ý, hội thoại trợ lý, thẻ BHYT, thông báo, liên
 * kết người thân. Thống kê, báo cáo tính lại từ dữ liệu còn lại nên số liệu thay đổi theo. Khung giờ đã đặt được trả về
 * trống. Hồ sơ người thân do tài khoản này quản lý (không có tài khoản riêng) được giữ, chỉ bỏ liên kết. Nhật ký thao tác
 * giữ lại (bỏ liên kết tới tài khoản đã xóa) để còn dấu vết ai đã xóa.
 */
@Slf4j
@Service
public class XoaDuLieuBenhNhanService {

    /** Lượt đang diễn ra tại phòng khám: chưa cho xóa để không làm hỏng hàng chờ, phòng cận lâm sàng. */
    private static final List<String> DANG_KHAM = List.of("DA_CHECK_IN", "DANG_KHAM", "CHO_CLS", "DA_CO_KET_QUA");

    private final TruyVan tv;
    private final LuuAnh luuAnh;
    private final NhatKyService nhatKy;

    public XoaDuLieuBenhNhanService(TruyVan tv, LuuAnh luuAnh, NhatKyService nhatKy) {
        this.tv = tv;
        this.luuAnh = luuAnh;
        this.nhatKy = nhatKy;
    }

    /** Số dữ liệu sẽ bị xóa, hiện cho quản trị viên xem trước khi xác nhận. */
    @Transactional(readOnly = true)
    public Map<String, Object> xemTruoc(Integer maTK) {
        Map<String, Object> bn = benhNhan(maTK);
        Integer maBN = (Integer) bn.get("MaBN");
        Map<String, Object> kq = new LinkedHashMap<>(tv.mot("""
                SELECT (SELECT COUNT(*) FROM LuotKham WHERE MaBN = ?) AS SoLuotKham,
                       (SELECT COUNT(*) FROM LuotKham WHERE MaBN = ? AND TrangThai = 'HOAN_THANH') AS SoLuotHoanThanh,
                       (SELECT COUNT(*) FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK WHERE lk.MaBN = ?) AS SoHoaDon,
                       (SELECT COALESCE(SUM(hd.BenhNhanTra), 0) FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                        WHERE lk.MaBN = ? AND hd.TrangThai = 'DA_THANH_TOAN') AS TienDaThu,
                       (SELECT COUNT(*) FROM DanhGia WHERE MaBN = ?) AS SoDanhGia,
                       (SELECT COUNT(*) FROM PhieuGopY WHERE MaBN = ?) AS SoGopY,
                       (SELECT COUNT(*) FROM LuotKham WHERE MaBN = ? AND TrangThai IN (?)) AS SoDangKham""",
                maBN, maBN, maBN, maBN, maBN, maBN, maBN, DANG_KHAM));
        kq.put("HoTen", bn.get("HoTen"));
        return kq;
    }

    @Transactional
    public Map<String, Object> xoa(Integer maTK, Integer maTKQuanTri) {
        if (maTK.equals(maTKQuanTri)) {
            throw new LoiNghiepVu("Không thể tự xóa tài khoản của mình");
        }
        Map<String, Object> bn = benhNhan(maTK);
        Integer maBN = (Integer) bn.get("MaBN");
        if (tv.dem("SELECT COUNT(*) FROM LuotKham WHERE MaBN = ? AND TrangThai IN (?)", maBN, DANG_KHAM) > 0) {
            throw new LoiNghiepVu("Bệnh nhân đang có lượt khám diễn ra tại phòng khám; chờ khám xong rồi mới xóa được");
        }
        Map<String, Object> thongKe = xemTruoc(maTK);
        String chiTiet = bn.get("HoTen") + " (" + (bn.get("Email") != null ? bn.get("Email") : bn.get("SDT")) + ", BENH_NHAN): "
                + thongKe.get("SoLuotKham") + " lượt khám, " + thongKe.get("SoHoaDon") + " hóa đơn, "
                + thongKe.get("SoDanhGia") + " đánh giá, " + thongKe.get("SoGopY") + " góp ý";

        List<Integer> lk = ids("SELECT MaLK FROM LuotKham WHERE MaBN = ?", maBN);
        List<Integer> kg = ids("SELECT MaKG FROM LuotKham WHERE MaBN = ? AND MaKG IS NOT NULL", maBN);
        List<Integer> pcd = lk.isEmpty() ? List.of() : ids("SELECT MaPCD FROM PhieuChiDinh WHERE MaLK IN (?)", lk);
        List<Integer> kq = pcd.isEmpty() ? List.of() : ids("SELECT MaKQ FROM KetQuaCLS WHERE MaPCD IN (?)", pcd);
        List<Integer> hsba = lk.isEmpty() ? List.of() : ids("SELECT MaHSBA FROM HoSoBenhAn WHERE MaLK IN (?)", lk);
        List<Integer> hd = lk.isEmpty() ? List.of() : ids("SELECT MaHD FROM HoaDon WHERE MaLK IN (?)", lk);
        List<Integer> bl = lk.isEmpty() ? List.of() : ids("SELECT MaBL FROM BienLaiTamThu WHERE MaLK IN (?)", lk);
        List<Integer> dg = ids("SELECT MaDG FROM DanhGia WHERE MaBN = ?" + (lk.isEmpty() ? "" : " OR MaLK IN (?)"),
                thamSo(maBN, lk));
        List<Integer> phieu = ids("SELECT MaPhieu FROM PhieuGopY WHERE MaBN = ?" + (lk.isEmpty() ? "" : " OR MaLK IN (?)"),
                thamSo(maBN, lk));
        List<Integer> ht = ids("SELECT MaHT FROM HoiThoai WHERE MaBN = ? OR MaTK = ?" + (lk.isEmpty() ? "" : " OR MaLK IN (?)"),
                lk.isEmpty() ? new Object[] {maBN, maTK} : new Object[] {maBN, maTK, lk});

        // Trigger BR06 cho phép xóa đơn thuốc của hồ sơ đã hoàn tất trong đúng thao tác này (V33)
        tv.capNhat("SET @xoa_du_lieu_benh_nhan = 1");
        try {
            List<String> tep = xoaTep(maTK, hsba, kq, pcd, dg, phieu);
            xoa("DELETE FROM GuiKetQuaCLS WHERE MaPCD IN (?)", pcd);
            xoa("DELETE FROM LichSuKetQua WHERE MaKQ IN (?)", kq);
            xoa("DELETE FROM KetQuaCLS WHERE MaPCD IN (?)", pcd);           // KetQuaChiSo xóa theo (CASCADE)
            xoa("DELETE FROM PhieuHoanTien WHERE MaPCD IN (?)", pcd);
            xoa("DELETE FROM PhieuHoanTien WHERE MaBL IN (?)", bl);
            xoa("DELETE FROM PhieuHoanTien WHERE MaHD IN (?)", hd);
            xoa("DELETE FROM GiaoDichMoMo WHERE MaHD IN (?)", hd);
            xoa("DELETE FROM GiaoDichVNPay WHERE MaHD IN (?)", hd);
            xoaHoaDon(hd);
            xoa("DELETE FROM PhieuChiDinh WHERE MaLK IN (?)", lk);
            xoa("DELETE FROM BienLaiTamThu WHERE MaLK IN (?)", lk);
            xoa("DELETE FROM DonThuoc WHERE MaHSBA IN (?)", hsba);         // ChiTietDonThuoc xóa theo (CASCADE)
            xoa("DELETE FROM GhiChuHoSo WHERE MaHSBA IN (?)", hsba);
            xoa("DELETE FROM NhatKyTruyCapHoSo WHERE MaHSBA IN (?)", hsba);
            tv.capNhat("DELETE FROM NhatKyTruyCapHoSo WHERE MaTK = ?", maTK);
            xoa("DELETE FROM HoSoBenhAn WHERE MaLK IN (?)", lk);
            tv.capNhat("DELETE FROM DangKyCho WHERE MaBN = ?", maBN);
            xoa("DELETE FROM DangKyCho WHERE MaLK IN (?)", lk);
            xoa("DELETE FROM DanhGia WHERE MaDG IN (?)", dg);              // DanhGiaNhanVien xóa theo (CASCADE)
            tv.capNhat("DELETE FROM TraoDoiGopY WHERE MaTK = ?", maTK);
            xoa("DELETE FROM PhieuGopY WHERE MaPhieu IN (?)", phieu);       // TraoDoiGopY xóa theo (CASCADE)
            xoa("UPDATE YeuCauDatLich SET MaLK = NULL WHERE MaLK IN (?)", lk);
            xoa("DELETE FROM YeuCauDatLich WHERE MaHT IN (?)", ht);
            xoa("DELETE FROM HoiThoai WHERE MaHT IN (?)", ht);               // TinNhan xóa theo (CASCADE)
            xoa("DELETE FROM LuotGoiSo WHERE MaLK IN (?)", lk);
            xoa("DELETE FROM TomTatTienSu WHERE MaLK IN (?)", lk);
            xoa("DELETE FROM LuotKham WHERE MaLK IN (?)", lk);
            // Khung giờ bệnh nhân đã đặt trở lại trống cho người khác đặt (khung đã qua giờ thì không còn hiện để đặt)
            xoa("""
                    UPDATE KhungGio kg SET kg.TrangThai = 'TRONG' WHERE kg.MaKG IN (?) AND kg.TrangThai IN ('DA_DAT', 'DANG_GIU_CHO')
                      AND NOT EXISTS (SELECT 1 FROM LuotKham l WHERE l.MaKG = kg.MaKG)""", kg);
            tv.capNhat("DELETE FROM TheBHYT WHERE MaBN = ?", maBN);
            tv.capNhat("DELETE FROM ThongBao WHERE MaBN = ? OR MaTKNhan = ?", maBN, maTK);   // GuiThongBao xóa theo
            tv.capNhat("DELETE FROM NguoiThan WHERE MaBN = ? OR MaTK = ?", maBN, maTK);
            // Dấu vết tài khoản này để lại ở dữ liệu của người khác: bỏ liên kết, giữ bản ghi
            tv.capNhat("UPDATE NguoiThan SET MaTKXacNhan = NULL WHERE MaTKXacNhan = ?", maTK);
            tv.capNhat("UPDATE LuotKham SET MaNguoiTao = NULL WHERE MaNguoiTao = ?", maTK);
            tv.capNhat("UPDATE LuotKham SET MaNguoiDuyet = NULL WHERE MaNguoiDuyet = ?", maTK);
            tv.capNhat("UPDATE LuotKham SET MaNguoiHuy = NULL WHERE MaNguoiHuy = ?", maTK);
            tv.capNhat("UPDATE GiaoDichMoMo SET MaNguoiTao = NULL WHERE MaNguoiTao = ?", maTK);
            tv.capNhat("UPDATE GiaoDichVNPay SET MaNguoiTao = NULL WHERE MaNguoiTao = ?", maTK);
            tv.capNhat("UPDATE PhieuHoanTien SET MaNguoiLap = NULL WHERE MaNguoiLap = ?", maTK);
            tv.capNhat("UPDATE TheBHYT SET MaTKCapNhat = NULL WHERE MaTKCapNhat = ?", maTK);
            tv.capNhat("UPDATE NhatKyThaoTac SET MaTK = NULL WHERE MaTK = ?", maTK);
            tv.capNhat("DELETE FROM BenhNhan WHERE MaBN = ?", maBN);
            tv.capNhat("DELETE FROM TaiKhoan WHERE MaTK = ?", maTK);         // MaOTP, phiên đăng nhập xóa theo
            xoaTepSauKhiLuu(tep, bn.get("AnhDaiDien"));
        } finally {
            tv.capNhat("SET @xoa_du_lieu_benh_nhan = NULL");
        }
        nhatKy.taiKhoan(maTKQuanTri, "XOA_TAI_KHOAN_KEM_DU_LIEU", maTK, chiTiet);
        log.info("Quản trị viên {} xóa tài khoản bệnh nhân {} kèm dữ liệu: {}", maTKQuanTri, maTK, chiTiet);
        return thongKe;
    }

    private Map<String, Object> benhNhan(Integer maTK) {
        Map<String, Object> bn = tv.mot("""
                SELECT bn.MaBN, bn.HoTen, bn.AnhDaiDien, tk.Email, tk.SDT FROM TaiKhoan tk
                JOIN VaiTro vt ON vt.MaVaiTro = tk.MaVaiTro JOIN BenhNhan bn ON bn.MaTK = tk.MaTK
                WHERE tk.MaTK = ? AND vt.MaCode = 'BENH_NHAN'""", maTK);
        if (bn == null) {
            throw new LoiNghiepVu("Chỉ xóa kèm dữ liệu được với tài khoản bệnh nhân");
        }
        return bn;
    }

    /** Hóa đơn thay thế trỏ tới hóa đơn gốc (MaHDGoc): xóa hóa đơn không còn bị trỏ tới trước, lặp tới hết. */
    private void xoaHoaDon(List<Integer> hd) {
        List<Integer> con = new ArrayList<>(hd);
        while (!con.isEmpty()) {
            List<Integer> xoaDuoc = ids("""
                    SELECT h.MaHD FROM HoaDon h WHERE h.MaHD IN (?)
                      AND NOT EXISTS (SELECT 1 FROM HoaDon t WHERE t.MaHDGoc = h.MaHD)""", con);
            if (xoaDuoc.isEmpty()) {
                throw new LoiNghiepVu("Không xóa được hóa đơn của bệnh nhân (hóa đơn thay thế thuộc người khác)");
            }
            xoa("DELETE FROM HoaDon WHERE MaHD IN (?)", xoaDuoc);           // ChiTietHoaDon xóa theo (CASCADE)
            con.removeAll(xoaDuoc);
        }
    }

    /** Xóa bản ghi tệp đính kèm, trả về đường dẫn để xóa tệp trên đĩa sau khi lưu thành công. */
    private List<String> xoaTep(Integer maTK, List<Integer> hsba, List<Integer> kq, List<Integer> pcd, List<Integer> dg,
                                List<Integer> phieu) {
        List<String> dk = new ArrayList<>(List.of("MaNguoiTaiLen = ?"));
        List<Object> ts = new ArrayList<>(List.of(maTK));
        Map<String, List<Integer>> theoCot = Map.of("MaHSBA", hsba, "MaKQ", kq, "MaPCD", pcd, "MaDG", dg, "MaPhieu", phieu);
        theoCot.forEach((cot, ds) -> {
            if (!ds.isEmpty()) {
                dk.add(cot + " IN (?)");
                ts.add(ds);
            }
        });
        String where = String.join(" OR ", dk);
        List<String> duongDan = tv.ds("SELECT DuongDan FROM TepDinhKem WHERE " + where, ts.toArray()).stream()
                .map(r -> String.valueOf(r.get("DuongDan"))).toList();
        tv.capNhat("DELETE FROM TepDinhKem WHERE " + where, ts.toArray());
        return duongDan;
    }

    /** Tệp ảnh, PDF chỉ xóa khỏi đĩa khi giao dịch đã lưu (xóa thất bại thì dữ liệu và tệp vẫn còn nguyên). */
    private void xoaTepSauKhiLuu(List<String> tep, Object anhDaiDien) {
        List<String> tatCa = new ArrayList<>(tep);
        if (anhDaiDien instanceof String a && !a.isBlank()) {
            tatCa.add(a);
        }
        if (tatCa.isEmpty() || !TransactionSynchronizationManager.isSynchronizationActive()) {
            return;
        }
        TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
            @Override
            public void afterCommit() {
                for (String d : tatCa) {
                    try {
                        Path p = luuAnh.tepTrenDia(d);
                        if (p != null) {
                            Files.deleteIfExists(p);
                        }
                    } catch (IOException | RuntimeException e) {
                        log.warn("Không xóa được tệp {}: {}", d, e.getMessage());
                    }
                }
            }
        });
    }

    private void xoa(String sql, List<Integer> ds) {
        if (!ds.isEmpty()) {
            tv.capNhat(sql, ds);
        }
    }

    private List<Integer> ids(String sql, Object... thamSo) {
        return tv.ds(sql, thamSo).stream().map(r -> ((Number) r.values().iterator().next()).intValue()).toList();
    }

    private static Object[] thamSo(Integer maBN, List<Integer> lk) {
        return lk.isEmpty() ? new Object[] {maBN} : new Object[] {maBN, lk};
    }
}
