package vn.azumedica.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import lombok.extern.slf4j.Slf4j;
import vn.azumedica.phongkham.chung.BaoHiemYTe;
import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.MoMo;
import vn.azumedica.phongkham.chung.VNPay;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * Gói 10 – hóa đơn cuối lượt khám (UC10.1-10.3, BR09, BR26): lập khi bác sĩ hoàn tất khám gồm phí khám, cận lâm sàng,
 * thuốc; trừ phần BHYT chi trả và tiền CLS đã tạm thu. Thu tại quầy (tiền mặt, chuyển khoản) hoặc qua ví MoMo
 * (thu ngân đưa mã QR, hoặc bệnh nhân tự thanh toán trên điện thoại). Hóa đơn đã thanh toán không sửa được (trigger).
 */
@Slf4j
@Service
public class HoaDonService {

    static final List<String> HINH_THUC_QUAY = List.of("TIEN_MAT", "CHUYEN_KHOAN");

    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final MoMo moMo;
    private final VNPay vnPay;
    private final HoanTienService hoanTien;
    private final TiepDonService tiepDon;
    private final TruyVan tv;
    private final DongHo dongHo;

    public HoaDonService(ThongBaoService thongBao, NhatKyService nhatKy, MoMo moMo, VNPay vnPay, HoanTienService hoanTien,
                         TiepDonService tiepDon, TruyVan tv, DongHo dongHo) {
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.moMo = moMo;
        this.vnPay = vnPay;
        this.hoanTien = hoanTien;
        this.tiepDon = tiepDon;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    // ================= Lập hóa đơn =================

    /**
     * Lập hóa đơn cho lượt khám đã hoàn tất (gọi khi bác sĩ hoàn tất; lượt cũ chưa có thì lập khi mở danh sách).
     * Giá và phần BHYT chốt theo giá lúc chỉ định / kê đơn; mỗi lượt chỉ một hóa đơn còn hiệu lực.
     */
    @Transactional
    public Integer lapHoaDon(Integer maLK) {
        return lap(maLK, null);
    }

    /** maHDGoc khác null: hóa đơn thay thế cho hóa đơn vừa hủy (UC10.5), không báo bệnh nhân như hóa đơn mới. */
    private Integer lap(Integer maLK, Integer maHDGoc) {
        Integer co = tv.giaTri("SELECT MaHD FROM HoaDon WHERE MaLK = ? AND TrangThai <> 'DA_HUY'", maLK);
        if (co != null) {
            return co;
        }
        Map<String, Object> lk = docLuot(maLK);
        if (lk == null || !"HOAN_THANH".equals(lk.get("TrangThai"))) {
            throw new LoiNghiepVu("Chỉ lập hóa đơn cho lượt khám đã hoàn tất");
        }
        TinhTien t = tinh(lk, false);
        // BR27: thẻ chờ xác minh thì hóa đơn tính theo giá dịch vụ, đánh dấu để hoàn phần BHYT sau khi xác minh
        boolean choXacMinh = "CHO_XAC_MINH".equals(lk.get("TrangThaiBHYT"));
        String ghiChuBhyt = choXacMinh ? GHI_CHU_CHO_XAC_MINH : t.ghiChuBhyt();
        List<Object[]> dong = t.dong();
        BigDecimal tong = t.tong(), daTamThu = t.daTamThu(), bhytTra = t.bhytTra();
        LocalDateTime bayGio = dongHo.bayGio();
        tv.capNhat("""
                INSERT INTO HoaDon (MaSoHoaDon, MaLK, NgayLap, TongTien, BHYTChiTra, DaTamThu, MaHDGoc, GhiChuBHYT, ChoHoanBHYT)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                "T" + UUID.randomUUID().toString().replace("-", "").substring(0, 19), maLK, bayGio, tong, bhytTra, daTamThu,
                maHDGoc, ghiChuBhyt, choXacMinh);
        Integer maHD = ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
        String maSo = "HD" + bayGio.format(DateTimeFormatter.ofPattern("yyMMdd")) + String.format("%04d", maHD % 10000);
        tv.capNhat("UPDATE HoaDon SET MaSoHoaDon = ? WHERE MaHD = ?", maSo, maHD);
        for (Object[] d : dong) {
            tv.capNhat("""
                    INSERT INTO ChiTietHoaDon (MaHD, LoaiMuc, NoiDung, SoLuong, GiaDichVu, GiaBHYT, BHYTChiTra, DaTamThu,
                           MaPCD, MaThuoc) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    maHD, d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7], d[8]);
        }
        BigDecimal conPhaiThu = tong.subtract(bhytTra).subtract(daTamThu);
        if (maHDGoc != null) {
            return maHD;
        }
        if (conPhaiThu.signum() < 0) {
            hoanTamThuThua(maLK, conPhaiThu.negate(), ghiChuBhyt);
        }
        thongBao.benhNhan((Integer) lk.get("MaBN"), "HOA_DON", "Hóa đơn lượt khám " + lk.get("MaLichHen"),
                conPhaiThu.signum() > 0
                        ? "Hóa đơn " + maSo + ": còn phải thanh toán " + tien(conPhaiThu)
                                + ". Thanh toán tại quầy thu ngân hoặc qua ví MoMo trong mục Hóa đơn."
                        : "Hóa đơn " + maSo + " không còn khoản phải thanh toán.",
                "HOA_DON", maHD);
        return maHD;
    }

    /** Các dòng hóa đơn (LoaiMuc, NoiDung, SoLuong, Gia, GiaBHYT, BHYT trả, Đã tạm thu, MaPCD, MaThuoc) và các tổng. */
    private record TinhTien(List<Object[]> dong, BigDecimal tong, BigDecimal daTamThu, BigDecimal bhytTra, String ghiChuBhyt) {
    }

    static final String GHI_CHU_CHO_XAC_MINH =
            "Thẻ BHYT chờ xác minh: thanh toán theo giá dịch vụ, hoàn phần BHYT sau khi thẻ được xác minh (BR27)";

    /** SoTheChoXacMinh: số thẻ lưu lúc check-in (BR27); lượt cũ trước khi có cột này đã gắn sẵn MaThe thì lấy MaThe. */
    private Map<String, Object> docLuot(Integer maLK) {
        return tv.mot("""
                SELECT lk.MaLK, lk.MaLichHen, lk.MaBN, lk.NgayKham, lk.TrangThai, lk.TrangThaiBHYT, lk.MucHuong,
                       lk.MaMucHuong, lk.MienCungChiTra, COALESCE(lk.SoTheChoXacMinh, lk.MaThe) AS SoTheChoXacMinh, bs.MaCK
                FROM LuotKham lk JOIN NhanVien bs ON bs.MaNV = lk.MaBS WHERE lk.MaLK = ? FOR UPDATE""", maLK);
    }

    /** Tính tiền một lượt theo BHYT đang ghi trên lượt; tinhLaiCls: tính lại phần BHYT của CLS thay vì lấy lúc chỉ định. */
    private TinhTien tinh(Map<String, Object> lk, boolean tinhLaiCls) {
        boolean coThe = "HOP_LE".equals(lk.get("TrangThaiBHYT"));
        int muc = coThe && lk.get("MucHuong") instanceof Number n ? n.intValue() : 0;
        // Lượt cũ trước khi có cột MaMucHuong: suy từ tỷ lệ (100% coi như mức 2, chỉ trả trong phạm vi)
        Integer maMuc = !coThe ? null : lk.get("MaMucHuong") instanceof Number m ? m.intValue() : muc == 95 ? 3 : muc == 80 ? 4 : 2;
        String ghiChuBhyt = Boolean.TRUE.equals(lk.get("MienCungChiTra"))
                ? "Giấy miễn cùng chi trả trong năm: quỹ BHYT trả 100% trong phạm vi" : null;
        List<Object[]> dong = new ArrayList<>();      // LoaiMuc, NoiDung, SoLuong, Gia, GiaBHYT, BHYT trả, Đã tạm thu, MaPCD, MaThuoc

        Map<String, Object> kham = tv.mot("""
                SELECT TenDV, GiaDichVu, GiaBHYT FROM DichVu WHERE LoaiDV = 'KHAM' AND MaCK = ?
                ORDER BY TrangThai = 'HOAT_DONG' DESC, MaDV LIMIT 1""", lk.get("MaCK"));
        if (kham == null) {
            kham = tv.mot("SELECT CONCAT('Khám ', TenCK) AS TenDV, PhiKhamCoBan AS GiaDichVu, NULL AS GiaBHYT "
                    + "FROM ChuyenKhoa WHERE MaCK = ?", lk.get("MaCK"));
        }
        BigDecimal giaKham = (BigDecimal) kham.get("GiaDichVu");
        dong.add(new Object[] {"KHAM", kham.get("TenDV"), 1, giaKham, kham.get("GiaBHYT"),
                BaoHiemYTe.chiTra(maMuc, muc, (BigDecimal) kham.get("GiaBHYT"), 1, giaKham), false, null, null});

        for (Map<String, Object> p : tv.ds("""
                SELECT p.MaPCD, dv.TenDV, p.GiaDichVu, p.GiaBHYT, p.BHYTChiTra, p.MaBL FROM PhieuChiDinh p
                JOIN DichVu dv ON dv.MaDV = p.MaDV WHERE p.MaLK = ? AND p.TrangThai = 'CO_KET_QUA'
                ORDER BY p.MaPCD""", (Integer) lk.get("MaLK"))) {
            // Phần BHYT của CLS chốt lúc chỉ định; xác minh thẻ sau (BR27) thì tính lại theo mức hưởng vừa xác minh
            Object bhytCls = tinhLaiCls ? BaoHiemYTe.chiTra(maMuc, muc, (BigDecimal) p.get("GiaBHYT"), 1, (BigDecimal) p.get("GiaDichVu"))
                    : p.get("BHYTChiTra");
            dong.add(new Object[] {"CLS", p.get("TenDV"), 1, p.get("GiaDichVu"), p.get("GiaBHYT"), bhytCls,
                    p.get("MaBL") != null, p.get("MaPCD"), null});
        }
        for (Map<String, Object> t : tv.ds("""
                SELECT ct.MaThuoc, CONCAT(t.TenThuoc, COALESCE(CONCAT(' ', t.HamLuong), '')) AS Ten, ct.SoLuong,
                       ct.DonGia, ct.GiaBHYT
                FROM HoSoBenhAn hs JOIN DonThuoc d ON d.MaHSBA = hs.MaHSBA
                JOIN ChiTietDonThuoc ct ON ct.MaDon = d.MaDon JOIN Thuoc t ON t.MaThuoc = ct.MaThuoc
                WHERE hs.MaLK = ? ORDER BY t.TenThuoc""", (Integer) lk.get("MaLK"))) {
            int sl = ((Number) t.get("SoLuong")).intValue();
            BigDecimal gia = (BigDecimal) t.get("DonGia");
            dong.add(new Object[] {"THUOC", t.get("Ten"), sl, gia, t.get("GiaBHYT"),
                    BaoHiemYTe.chiTra(maMuc, muc, (BigDecimal) t.get("GiaBHYT"), sl, gia.multiply(BigDecimal.valueOf(sl))),
                    false, null, t.get("MaThuoc")});
        }

        // Tiền CLS đã tạm thu = phần bệnh nhân trả lúc thu (theo BHYT tính khi chỉ định), tính trước khi miễn cùng chi trả
        BigDecimal tong = BigDecimal.ZERO, daTamThu = BigDecimal.ZERO, phamVi = BigDecimal.ZERO;
        for (Object[] d : dong) {
            BigDecimal thanhTien = ((BigDecimal) d[3]).multiply(BigDecimal.valueOf(((Number) d[2]).longValue()));
            tong = tong.add(thanhTien);
            if (Boolean.TRUE.equals(d[6])) {
                daTamThu = daTamThu.add(thanhTien.subtract((BigDecimal) d[5]));
            }
            if (d[4] != null) {
                phamVi = phamVi.add(((BigDecimal) d[4]).multiply(BigDecimal.valueOf(((Number) d[2]).longValue())).min(thanhTien));
            }
        }
        // Mức 3, 4: chi phí một lần khám trong phạm vi BHYT dưới 15% lương cơ sở thì quỹ trả 100%
        LocalDate ngayKham = (LocalDate) lk.get("NgayKham");
        if (coThe && muc < 100 && BaoHiemYTe.coCungChiTra(maMuc) && phamVi.signum() > 0
                && phamVi.compareTo(BaoHiemYTe.nguongMienCungChiTra(ngayKham)) < 0) {
            for (Object[] d : dong) {
                BigDecimal thanhTien = ((BigDecimal) d[3]).multiply(BigDecimal.valueOf(((Number) d[2]).longValue()));
                d[5] = BaoHiemYTe.chiTra(maMuc, 100, (BigDecimal) d[4], ((Number) d[2]).intValue(), thanhTien);
            }
            ghiChuBhyt = "Chi phí trong phạm vi BHYT " + tien(phamVi) + " dưới 15% lương cơ sở ("
                    + tien(BaoHiemYTe.nguongMienCungChiTra(ngayKham)) + "): quỹ BHYT trả 100%";
        }
        BigDecimal bhytTra = BigDecimal.ZERO;
        for (Object[] d : dong) {
            bhytTra = bhytTra.add((BigDecimal) d[5]);
        }
        return new TinhTien(dong, tong, daTamThu, bhytTra, ghiChuBhyt);
    }

    /**
     * Miễn cùng chi trả sau khi đã tạm thu CLS theo mức 80% / 95%: phần bệnh nhân trả thừa được tự lập phiếu hoàn
     * trên các biên lai tạm thu của lượt (mới nhất trước), lễ tân chi trả như phiếu hoàn thường (BR31).
     */
    private void hoanTamThuThua(Integer maLK, BigDecimal thua, String ghiChu) {
        BigDecimal con = thua;
        for (Map<String, Object> bl : tv.ds("""
                SELECT bl.MaBL, bl.TongTien - COALESCE((SELECT SUM(p.SoTien) FROM PhieuHoanTien p
                                                         WHERE p.MaBL = bl.MaBL AND p.TrangThai <> 'TU_CHOI'), 0) AS TongTien
                FROM BienLaiTamThu bl WHERE bl.MaLK = ? AND bl.TrangThai = 'DA_THU'
                ORDER BY bl.MaBL DESC""", maLK)) {
            if (con.signum() <= 0) {
                break;
            }
            BigDecimal soTien = con.min((BigDecimal) bl.get("TongTien"));
            if (soTien.signum() <= 0) {
                continue;
            }
            hoanTien.taoDeNghi((Integer) bl.get("MaBL"), null, null, "BHYT_XAC_MINH",
                    ghiChu == null ? "Hoàn phần đã tạm thu thừa sau khi tính BHYT" : ghiChu, soTien, null);
            con = con.subtract(soTien);
        }
    }

    // ================= BHYT xác minh sau (BR27) =================

    /** Hóa đơn của lượt có thẻ BHYT chờ xác minh, chưa xác minh xong (mới nhất trước). */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> dsChoXacMinhBhyt() {
        return tv.ds("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.MaLK, lk.MaLichHen, lk.NgayKham,
                       COALESCE(lk.SoTheChoXacMinh, lk.MaThe) AS SoTheChoXacMinh, bn.HoTen, bn.SDT,
                       hd.TongTien, hd.TrangThai, hd.NgayThanhToan
                FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                WHERE hd.ChoHoanBHYT AND hd.NgayHoanBHYT IS NULL AND hd.TrangThai <> 'DA_HUY'
                ORDER BY hd.NgayLap DESC""");
    }

    /**
     * BR27: tra lại thẻ BHYT của lượt đã thanh toán theo giá dịch vụ. Thẻ hợp lệ: ghi BHYT cho lượt, tính phần quỹ lẽ ra
     * trả (cả CLS, miễn cùng chi trả dưới 15% lương cơ sở) và lập đề nghị hoàn tiền BHYT_XAC_MINH trên hóa đơn, phần vượt
     * số thu cuối lượt hoàn trên biên lai tạm thu; thu ngân chi như phiếu hoàn thường (BR31). Thẻ không hợp lệ: kết thúc,
     * không hoàn. Cổng vẫn chưa có thẻ: giữ nguyên trạng thái chờ.
     */
    @Transactional
    public Map<String, Object> xacMinhBhyt(Integer maHD, Integer maTK) {
        Map<String, Object> hd = tv.mot("""
                SELECT MaHD, MaSoHoaDon, MaLK, TrangThai, TongTien, ConPhaiThu, ChoHoanBHYT, NgayHoanBHYT FROM HoaDon
                WHERE MaHD = ? FOR UPDATE""", maHD);
        if (hd == null) {
            throw new KhongTimThay("Không tìm thấy hóa đơn");
        }
        if (!Boolean.TRUE.equals(hd.get("ChoHoanBHYT")) || hd.get("NgayHoanBHYT") != null || "DA_HUY".equals(hd.get("TrangThai"))) {
            throw new LoiNghiepVu("Hóa đơn không có thẻ BHYT đang chờ xác minh");
        }
        if (!"DA_THANH_TOAN".equals(hd.get("TrangThai"))) {
            throw new LoiNghiepVu("Thu hóa đơn theo giá dịch vụ trước, sau đó xác minh thẻ để hoàn phần BHYT (BR27)");
        }
        Integer maLK = (Integer) hd.get("MaLK");
        Map<String, Object> lk = docLuot(maLK);
        Integer maBN = (Integer) lk.get("MaBN");
        TiepDonService.KetQuaBhyt kq = tiepDon.kiemTraBhyt((String) lk.get("SoTheChoXacMinh"), maBN, (LocalDate) lk.get("NgayKham"));
        Map<String, Object> ra = new LinkedHashMap<>();
        ra.put("TrangThaiBHYT", kq.trangThai());
        ra.put("ly_do", kq.lyDo());
        ra.put("so_tien_hoan", BigDecimal.ZERO);
        if ("CHO_XAC_MINH".equals(kq.trangThai())) {
            return ra;
        }
        LocalDateTime bayGio = dongHo.bayGio();
        String maSo = (String) hd.get("MaSoHoaDon");
        if (!"HOP_LE".equals(kq.trangThai())) {
            tv.capNhat("UPDATE LuotKham SET TrangThaiBHYT = 'KHONG_HOP_LE' WHERE MaLK = ?", maLK);
            tv.capNhat("UPDATE HoaDon SET SoTienHoanBHYT = 0, NgayHoanBHYT = ?, GhiChuBHYT = ? WHERE MaHD = ?", bayGio,
                    "Thẻ BHYT xác minh không hợp lệ: " + kq.lyDo(), maHD);
            nhatKy.ghi(maTK, "XAC_MINH_BHYT", "HoaDon", maHD, maSo + ": thẻ không hợp lệ (" + kq.lyDo() + ")");
            thongBao.benhNhan(maBN, "HOA_DON", "Kết quả xác minh thẻ BHYT", "Thẻ BHYT của lượt khám " + lk.get("MaLichHen")
                    + " không hợp lệ (" + kq.lyDo() + "), hóa đơn " + maSo + " giữ theo giá dịch vụ.", "HOA_DON", maHD);
            return ra;
        }
        tv.capNhat("""
                UPDATE LuotKham SET TrangThaiBHYT = 'HOP_LE', MaThe = ?, SoTheChoXacMinh = NULL, MucHuong = ?, MaMucHuong = ?,
                       MienCungChiTra = ? WHERE MaLK = ?""", kq.maThe(), kq.mucHuong(), kq.maMuc(), kq.mien(), maLK);
        BigDecimal hoan = tinh(docLuot(maLK), true).bhytTra().min((BigDecimal) hd.get("TongTien"));
        String ghiChu = "Thẻ BHYT xác minh sau (BR27), mức hưởng " + kq.mucHuong() + "%: hoàn phần quỹ BHYT trả";
        if (hoan.signum() > 0) {
            BigDecimal trenHoaDon = hoan.min(((BigDecimal) hd.get("ConPhaiThu")).max(BigDecimal.ZERO));
            if (trenHoaDon.signum() > 0) {
                hoanTien.taoDeNghi(null, maHD, null, "BHYT_XAC_MINH", ghiChu, trenHoaDon, maTK);
            }
            if (hoan.compareTo(trenHoaDon) > 0) {
                hoanTamThuThua(maLK, hoan.subtract(trenHoaDon), ghiChu);
            }
        }
        tv.capNhat("UPDATE HoaDon SET SoTienHoanBHYT = ?, NgayHoanBHYT = ?, GhiChuBHYT = ? WHERE MaHD = ?", hoan, bayGio,
                "Thẻ BHYT xác minh ngày " + bayGio.format(DateTimeFormatter.ofPattern("dd/MM/yyyy")) + ", mức hưởng "
                        + kq.mucHuong() + "%: hoàn " + tien(hoan), maHD);
        nhatKy.ghi(maTK, "XAC_MINH_BHYT", "HoaDon", maHD, maSo + ": thẻ hợp lệ, hoàn " + tien(hoan));
        thongBao.benhNhan(maBN, "HOA_DON", "Hoàn tiền BHYT", "Thẻ BHYT của lượt khám " + lk.get("MaLichHen")
                + " đã được xác minh. Phòng khám hoàn " + tien(hoan) + " phần BHYT chi trả, vui lòng nhận tại quầy thu ngân.",
                "HOA_DON", maHD);
        ra.put("so_tien_hoan", hoan);
        return ra;
    }

    /** Lượt hoàn tất gần đây chưa có hóa đơn (VD hoàn tất trước khi có chức năng này) thì lập bù. */
    private void lapBu() {
        for (Map<String, Object> r : tv.ds("""
                SELECT lk.MaLK FROM LuotKham lk WHERE lk.TrangThai = 'HOAN_THANH' AND lk.NgayKham >= ?
                  AND NOT EXISTS (SELECT 1 FROM HoaDon h WHERE h.MaLK = lk.MaLK AND h.TrangThai <> 'DA_HUY')""",
                dongHo.homNay().minusDays(30))) {
            lapHoaDon((Integer) r.get("MaLK"));
        }
    }

    // ================= Xem hóa đơn =================

    /** Thu ngân: hóa đơn chờ thanh toán (mọi ngày) hoặc đã thanh toán trong một ngày. */
    @Transactional
    public List<Map<String, Object>> dsHoaDon(String trangThai, LocalDate ngay, String tuKhoa) {
        lapBu();
        String k = tuKhoa == null || tuKhoa.isBlank() ? null : "%" + tuKhoa.strip() + "%";
        List<Object> ts = new ArrayList<>();
        boolean daThanhToan = "DA_THANH_TOAN".equals(trangThai), daHuy = "DA_HUY".equals(trangThai);
        StringBuilder dk = new StringBuilder(daThanhToan ? "hd.TrangThai = 'DA_THANH_TOAN' AND hd.NgayThanhToan >= ? "
                + "AND hd.NgayThanhToan < ?" : daHuy ? "hd.TrangThai = 'DA_HUY' AND hd.NgayLap >= ? AND hd.NgayLap < ?"
                : "hd.TrangThai = 'CHUA_THANH_TOAN'");
        if (daThanhToan || daHuy) {
            LocalDate d = ngay == null ? dongHo.homNay() : ngay;
            ts.add(d.atStartOfDay());
            ts.add(d.plusDays(1).atStartOfDay());
        }
        if (k != null) {
            dk.append(" AND (bn.HoTen LIKE ? OR bn.SDT LIKE ? OR lk.MaLichHen LIKE ? OR hd.MaSoHoaDon LIKE ?)");
            ts.addAll(List.of(k, k, k, k));
        }
        return tv.ds("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.MaLK, lk.MaLichHen, lk.NgayKham, bn.HoTen, bn.NgaySinh, bn.GioiTinh, bn.SDT,
                       bs.HoTen AS BacSi, ck.TenCK, hd.NgayLap, hd.TongTien, hd.BHYTChiTra, hd.DaTamThu, hd.ConPhaiThu,
                       hd.TrangThai, hd.HinhThuc, hd.NgayThanhToan, tn.HoTen AS ThuNgan, hd.LyDoHuy
                FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                JOIN NhanVien bs ON bs.MaNV = lk.MaBS LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
                LEFT JOIN NhanVien tn ON tn.MaNV = hd.MaThuNgan
                WHERE\s""" + dk + " ORDER BY " + (daThanhToan ? "hd.NgayThanhToan DESC" : daHuy ? "hd.NgayLap DESC" : "hd.NgayLap")
                        + " LIMIT " + TruyVan.GIOI_HAN_DS,
                ts.toArray());
    }

    @Transactional(readOnly = true)
    public long soChoThanhToan() {
        return tv.dem("SELECT COUNT(*) FROM HoaDon WHERE TrangThai = 'CHUA_THANH_TOAN'");
    }

    /** Chi tiết hóa đơn: các dòng, giao dịch MoMo, thông tin phòng khám để in. maBN khác null thì phải là của bệnh nhân đó. */
    @Transactional(readOnly = true)
    public Map<String, Object> chiTiet(Integer maHD, Integer maBN) {
        Map<String, Object> hd = tv.mot("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.MaLK, lk.MaLichHen, lk.NgayKham, lk.MaBN, lk.TrangThaiBHYT, lk.MucHuong, lk.MaMucHuong,
                       bn.HoTen, bn.NgaySinh, bn.GioiTinh, bn.SDT, bs.HoTen AS BacSi, ck.TenCK, hd.NgayLap, hd.TongTien,
                       hd.BHYTChiTra, hd.GhiChuBHYT, hd.DaTamThu, hd.ConPhaiThu, hd.TrangThai, hd.HinhThuc, hd.TienKhachDua,
                       hd.ChoHoanBHYT, hd.SoTienHoanBHYT, hd.NgayHoanBHYT, COALESCE(lk.SoTheChoXacMinh, lk.MaThe) AS SoTheChoXacMinh,
                       hd.NgayThanhToan, tn.HoTen AS ThuNgan, hd.LyDoHuy, nh.HoTen AS NguoiHuy, goc.MaSoHoaDon AS MaSoHoaDonGoc,
                       (SELECT t.MaSoHoaDon FROM HoaDon t WHERE t.MaHDGoc = hd.MaHD ORDER BY t.MaHD DESC LIMIT 1) AS HoaDonThayThe
                FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                JOIN NhanVien bs ON bs.MaNV = lk.MaBS LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
                LEFT JOIN NhanVien tn ON tn.MaNV = hd.MaThuNgan LEFT JOIN NhanVien nh ON nh.MaNV = hd.MaNguoiHuy
                LEFT JOIN HoaDon goc ON goc.MaHD = hd.MaHDGoc WHERE hd.MaHD = ?""", maHD);
        if (hd == null || (maBN != null && !maBN.equals(hd.get("MaBN")))) {
            throw new KhongTimThay("Không tìm thấy hóa đơn");
        }
        hd.put("ChiTiet", tv.ds("""
                SELECT MaCTHD, LoaiMuc, NoiDung, SoLuong, GiaDichVu, GiaBHYT, ThanhTien, BHYTChiTra, BenhNhanTra, DaTamThu
                FROM ChiTietHoaDon WHERE MaHD = ? ORDER BY FIELD(LoaiMuc, 'KHAM', 'CLS', 'THUOC'), MaCTHD""", maHD));
        hd.put("GiaoDichMoMo", tv.ds("""
                SELECT MaDonMoMo, SoTien, TrangThai, MaGiaoDichMoMo, ThongDiep, ThoiDiemTao, ThoiDiemCapNhat
                FROM GiaoDichMoMo WHERE MaHD = ? ORDER BY MaGD DESC""", maHD));
        hd.put("PhongKham", tv.mot("SELECT TenPhongKham, DiaChi, Hotline FROM ThongTinPhongKham WHERE Id = 1"));
        hd.put("MoMoThu", moMo.laMoiTruongThu());
        hd.put("GiaoDichVNPay", tv.ds("""
                SELECT MaThamChieu, SoTien, TrangThai, MaGiaoDichVNPay, MaNganHang, ThongDiep, ThoiDiemTao, ThoiDiemCapNhat
                FROM GiaoDichVNPay WHERE MaHD = ? ORDER BY MaGD DESC""", maHD));
        hd.put("VNPayBat", vnPay.daCauHinh());
        hd.put("VNPayThu", vnPay.laMoiTruongThu());
        // Phiếu hoàn tiền liên quan: của hóa đơn này và của các biên lai tạm thu cùng lượt khám
        hd.put("PhieuHoanTien", tv.ds("""
                SELECT p.MaPHT, p.MaSoPhieu, p.LyDo, p.SoTien, p.TrangThai, p.ThoiDiemLap, p.ThoiDiemHoan,
                       COALESCE(bl.MaSoBienLai, h.MaSoHoaDon) AS MaChungTu
                FROM PhieuHoanTien p LEFT JOIN BienLaiTamThu bl ON bl.MaBL = p.MaBL LEFT JOIN HoaDon h ON h.MaHD = p.MaHD
                WHERE COALESCE(bl.MaLK, h.MaLK) = ? ORDER BY p.ThoiDiemLap DESC""", hd.get("MaLK")));
        return hd;
    }

    /** Hóa đơn của bệnh nhân (mới nhất trước). */
    @Transactional
    public List<Map<String, Object>> cuaBenhNhan(List<Integer> dsMaBN) {
        lapBu();
        return tv.ds("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.MaLK, lk.MaLichHen, lk.NgayKham, bs.HoTen AS BacSi, ck.TenCK, hd.NgayLap,
                       lk.MaBN, bn.HoTen AS BenhNhan,
                       hd.TongTien, hd.BHYTChiTra, hd.DaTamThu, hd.ConPhaiThu, hd.TrangThai, hd.HinhThuc, hd.NgayThanhToan
                FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                JOIN BenhNhan bn ON bn.MaBN = lk.MaBN LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
                WHERE lk.MaBN IN (?) AND hd.TrangThai <> 'DA_HUY'
                ORDER BY hd.TrangThai = 'CHUA_THANH_TOAN' DESC, hd.NgayLap DESC""", dsMaBN);
    }

    /** Bệnh nhân của hóa đơn / giao dịch MoMo (để kiểm tra tài khoản có quản lý hồ sơ đó không, UC1.7). */
    @Transactional(readOnly = true)
    public Integer chuHoaDon(Integer maHD) {
        return tv.giaTri("SELECT lk.MaBN FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK WHERE hd.MaHD = ?", maHD);
    }

    @Transactional(readOnly = true)
    public Integer chuGiaoDich(String maDon) {
        return tv.giaTri("""
                SELECT lk.MaBN FROM GiaoDichMoMo gd JOIN HoaDon hd ON hd.MaHD = gd.MaHD JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                WHERE gd.MaDonMoMo = ?""", maDon);
    }

    @Transactional(readOnly = true)
    public Integer chuGiaoDichVNPay(String maThamChieu) {
        return tv.giaTri("""
                SELECT lk.MaBN FROM GiaoDichVNPay gd JOIN HoaDon hd ON hd.MaHD = gd.MaHD JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                WHERE gd.MaThamChieu = ?""", maThamChieu);
    }

    // ================= Hủy hóa đơn (UC10.5, BR26) =================

    /**
     * Quản trị viên hủy hóa đơn (kèm lý do), hệ thống lập hóa đơn thay thế từ dữ liệu lượt khám; hóa đơn hủy giữ lại
     * để đối soát. Hóa đơn đã thanh toán: thay thế được ghi đã thanh toán bằng chính khoản đã thu, phần thu thừa
     * thành đề nghị hoàn tiền (BR31); nếu thay thế lớn hơn số đã thu thì không cho hủy.
     */
    @Transactional
    public Map<String, Object> huyHoaDon(Integer maHD, String lyDo, Integer maNV, Integer maTK) {
        String ly = lyDo == null || lyDo.isBlank() ? null : lyDo.strip();
        if (ly == null) {
            throw new LoiNghiepVu("Vui lòng nhập lý do hủy hóa đơn");
        }
        if (ly.length() > 255) {
            throw new LoiNghiepVu("Lý do hủy tối đa 255 ký tự");
        }
        Map<String, Object> hd = tv.mot("""
                SELECT MaHD, MaSoHoaDon, MaLK, TrangThai, ConPhaiThu, HinhThuc, MaThuNgan, TienKhachDua, NgayThanhToan
                FROM HoaDon WHERE MaHD = ? FOR UPDATE""", maHD);
        if (hd == null) {
            throw new KhongTimThay("Không tìm thấy hóa đơn");
        }
        if ("DA_HUY".equals(hd.get("TrangThai"))) {
            throw new LoiNghiepVu("Hóa đơn đã bị hủy trước đó");
        }
        boolean daThu = "DA_THANH_TOAN".equals(hd.get("TrangThai"));
        tv.capNhat("UPDATE HoaDon SET TrangThai = 'DA_HUY', LyDoHuy = ?, MaNguoiHuy = ? WHERE MaHD = ?", ly, maNV, maHD);
        Integer maMoi = lap((Integer) hd.get("MaLK"), maHD);
        Map<String, Object> moi = tv.mot("SELECT MaSoHoaDon, ConPhaiThu FROM HoaDon WHERE MaHD = ?", maMoi);
        String ghi = hd.get("MaSoHoaDon") + " → " + moi.get("MaSoHoaDon") + ": " + ly;
        if (daThu) {
            BigDecimal daThuCu = ((BigDecimal) hd.get("ConPhaiThu")).max(BigDecimal.ZERO);
            BigDecimal phaiThuMoi = ((BigDecimal) moi.get("ConPhaiThu")).max(BigDecimal.ZERO);
            if (phaiThuMoi.compareTo(daThuCu) > 0) {
                throw new LoiNghiepVu("Hóa đơn thay thế (" + tien(phaiThuMoi) + ") lớn hơn số đã thu (" + tien(daThuCu)
                        + "), không hủy được");
            }
            // Giữ ngày thanh toán gốc: tiền thu từ hôm đó, hủy vào ngày khác thì doanh thu theo ngày không bị dời sang
            // ngày hủy (phần thừa hoàn lại ghi theo ngày chi trên phiếu hoàn tiền)
            tv.capNhat("""
                    UPDATE HoaDon SET TrangThai = 'DA_THANH_TOAN', HinhThuc = ?, MaThuNgan = ?, TienKhachDua = ?, NgayThanhToan = ?
                    WHERE MaHD = ?""", hd.get("HinhThuc"), hd.get("MaThuNgan") != null ? hd.get("MaThuNgan") : maNV,
                    "TIEN_MAT".equals(hd.get("HinhThuc")) ? phaiThuMoi : null, hd.get("NgayThanhToan"), maMoi);
            BigDecimal thua = daThuCu.subtract(phaiThuMoi);
            if (thua.signum() > 0) {
                hoanTien.taoDeNghi(null, maHD, null, "HOA_DON_THAY_THE", "Hóa đơn thay thế " + moi.get("MaSoHoaDon"), thua, maTK);
                ghi += "; hoàn " + tien(thua);
            }
        }
        nhatKy.ghi(maTK, "HUY_HOA_DON", "HoaDon", maHD, ghi);
        return chiTiet(maMoi, null);
    }

    // ================= Thu tại quầy =================

    /** UC10.1: thu ngân thu tiền mặt / chuyển khoản phần còn phải thu (sau BHYT và tạm thu). */
    @Transactional
    public Map<String, Object> thuTaiQuay(Integer maHD, String hinhThuc, BigDecimal tienKhachDua, Integer maNV, Integer maTK) {
        if (!HINH_THUC_QUAY.contains(hinhThuc)) {
            throw new LoiNghiepVu("Hình thức thanh toán không hợp lệ");
        }
        Map<String, Object> hd = khoaHoaDonChuaThu(maHD);
        BigDecimal phaiThu = ((BigDecimal) hd.get("ConPhaiThu")).max(BigDecimal.ZERO);
        boolean tienMat = "TIEN_MAT".equals(hinhThuc);
        if (tienMat && phaiThu.signum() > 0 && (tienKhachDua == null || tienKhachDua.compareTo(phaiThu) < 0)) {
            throw new LoiNghiepVu("Tiền khách đưa chưa đủ " + tien(phaiThu));
        }
        tv.capNhat("""
                UPDATE HoaDon SET TrangThai = 'DA_THANH_TOAN', MaThuNgan = ?, HinhThuc = ?, TienKhachDua = ?, NgayThanhToan = ?
                WHERE MaHD = ?""", maNV, hinhThuc, tienMat ? (tienKhachDua == null ? phaiThu : tienKhachDua) : null,
                dongHo.bayGio(), maHD);
        nhatKy.ghi(maTK, "THANH_TOAN_HOA_DON", "HoaDon", maHD, hd.get("MaSoHoaDon") + ": " + tien(phaiThu) + ", "
                + ("TIEN_MAT".equals(hinhThuc) ? "tiền mặt" : "chuyển khoản"));
        baoDaThanhToan(hd, phaiThu, "tại quầy");
        return chiTiet(maHD, null);
    }

    Map<String, Object> khoaHoaDonChuaThu(Integer maHD) {
        Map<String, Object> hd = tv.mot("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.TrangThai, hd.ConPhaiThu, lk.MaBN, lk.MaLichHen FROM HoaDon hd
                JOIN LuotKham lk ON lk.MaLK = hd.MaLK WHERE hd.MaHD = ? FOR UPDATE""", maHD);
        if (hd == null) {
            throw new KhongTimThay("Không tìm thấy hóa đơn");
        }
        if (!"CHUA_THANH_TOAN".equals(hd.get("TrangThai"))) {
            throw new LoiNghiepVu("Hóa đơn đã thanh toán hoặc đã hủy");
        }
        return hd;
    }

    /**
     * Ghi nhận hóa đơn đã trả qua cổng trực tuyến (MOMO, VNPAY) sau khi giao dịch được xác nhận server-server.
     * Hóa đơn đã thu bằng cách khác trong lúc chờ thì không ghi đè, ghi nhật ký cần hoàn tiền và trả về false.
     */
    boolean ghiNhanTrucTuyen(Integer maHD, String hinhThuc, BigDecimal soTien, String giaoDich, String cach) {
        Map<String, Object> hd = tv.mot("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.TrangThai, hd.ConPhaiThu, lk.MaBN, lk.MaLichHen FROM HoaDon hd
                JOIN LuotKham lk ON lk.MaLK = hd.MaLK WHERE hd.MaHD = ? FOR UPDATE""", maHD);
        if (!"CHUA_THANH_TOAN".equals(hd.get("TrangThai"))) {
            nhatKy.ghi(null, hinhThuc + "_CAN_HOAN_TIEN", "HoaDon", maHD, hd.get("MaSoHoaDon") + ": " + giaoDich);
            // Bệnh nhân bị trừ tiền hai lần: báo quầy ngay để liên hệ hoàn, không để nằm im trong nhật ký
            thongBao.vaiTro("LE_TAN", "HOA_DON", "Thanh toán trùng hóa đơn " + hd.get("MaSoHoaDon"),
                    "Bệnh nhân vừa trả " + tien(soTien) + " " + cach + " (" + giaoDich + ") nhưng hóa đơn đã được thanh toán "
                            + "trước đó. Vui lòng liên hệ bệnh nhân để hoàn khoản tiền này.", "HOA_DON", maHD);
            return false;
        }
        tv.capNhat("""
                UPDATE HoaDon SET TrangThai = 'DA_THANH_TOAN', HinhThuc = ?, NgayThanhToan = ?, MaThuNgan = NULL,
                       TienKhachDua = NULL WHERE MaHD = ?""", hinhThuc, dongHo.bayGio(), maHD);
        nhatKy.ghi(null, "THANH_TOAN_" + hinhThuc, "HoaDon", maHD, hd.get("MaSoHoaDon") + ": " + giaoDich + ", " + tien(soTien));
        baoDaThanhToan(hd, soTien, cach);
        return true;
    }

    void baoDaThanhToan(Map<String, Object> hd, BigDecimal soTien, String cach) {
        thongBao.benhNhan((Integer) hd.get("MaBN"), "HOA_DON", "Đã thanh toán hóa đơn " + hd.get("MaSoHoaDon"),
                "Phòng khám đã nhận " + tien(soTien) + " " + cach + " cho lượt khám " + hd.get("MaLichHen")
                        + ". Cảm ơn bạn!", "HOA_DON", (Integer) hd.get("MaHD"));
    }

    static String tien(BigDecimal so) {
        return String.format("%,d", so.longValue()).replace(',', '.') + " đ";
    }
}
