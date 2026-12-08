package vn.azumedica.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import tools.jackson.databind.ObjectMapper;
import vn.azumedica.phongkham.chung.BaoHiemYTe;
import vn.azumedica.phongkham.chung.ChuanHoa;
import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * Gói 7 – tiếp đón: hồ sơ bệnh nhân tại quầy (UC7.8), thẻ BHYT (UC7.10, BR08), check-in (UC7.5),
 * vắng mặt (UC7.9); kèm tóm tắt tiền sử (UC13.7) và thời gian chờ dự kiến (UC13.4, UC13.5, BR16, BR17).
 */
@Service
public class TiepDonService {

    private static final DateTimeFormatter NGAY = DateTimeFormatter.ofPattern("dd/MM/yyyy");

    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final ObjectMapper json;

    public TiepDonService(ThongBaoService thongBao, NhatKyService nhatKy, TruyVan tv, DongHo dongHo, ObjectMapper json) {
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.tv = tv;
        this.dongHo = dongHo;
        this.json = json;
    }

    // ================= Hồ sơ bệnh nhân (UC7.8) =================

    /** Tìm theo CCCD, hoặc theo SĐT (dữ liệu cũ có thể còn vài hồ sơ chung một SĐT). */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> timBenhNhan(String sdt, String cccd) {
        if (cccd != null && !cccd.isBlank()) {
            return tv.ds("SELECT * FROM BenhNhan WHERE CCCD = ?", cccd.strip());
        }
        if (sdt == null || sdt.isBlank()) {
            throw new LoiNghiepVu("Nhập số điện thoại hoặc CCCD");
        }
        return tv.ds("SELECT * FROM BenhNhan WHERE SDT = ? ORDER BY MaBN", ChuanHoa.sdt(sdt));
    }

    /**
     * Lễ tân tạo hồ sơ cho bệnh nhân chưa có tài khoản (BR23). Mỗi SĐT một hồ sơ; trẻ em không có SĐT riêng
     * thì ghi SĐT của bố mẹ vào mục người liên hệ.
     */
    @Transactional
    public Integer themBenhNhan(String hoTen, LocalDate ngaySinh, String gioiTinh, String sdt, String cccd,
                                String diaChi, String nguoiLienHe, String sdtNguoiLienHe, NhapThe the, Integer maTK) {
        String ten = ChuanHoa.hoTen(hoTen);
        if (ten.isEmpty()) {
            throw new LoiNghiepVu("ho_ten", "Vui lòng nhập họ tên bệnh nhân");
        }
        String soDt = ChuanHoa.sdt(sdt);
        String trungSdt = tv.giaTri("SELECT HoTen FROM BenhNhan WHERE SDT = ?", soDt);
        if (trungSdt != null) {
            throw new LoiNghiepVu("sdt", "Số điện thoại đã có hồ sơ (" + trungSdt + "), hãy tìm theo SĐT thay vì tạo mới");
        }
        String soCccd = rong(cccd);
        if (soCccd != null) {
            ChuanHoa.cccd(soCccd);
            if (tv.dem("SELECT COUNT(*) FROM BenhNhan WHERE CCCD = ?", soCccd) > 0) {
                throw new LoiNghiepVu("cccd", "Số CCCD đã có hồ sơ, hãy tìm theo CCCD thay vì tạo mới");
            }
        }
        tv.capNhat("""
                INSERT INTO BenhNhan (HoTen, NgaySinh, GioiTinh, SDT, CCCD, DiaChi, NguoiLienHe, SDTNguoiLienHe, NgayTao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                ten, ngaySinh, rong(gioiTinh), soDt, soCccd, rong(diaChi), rong(nguoiLienHe), rong(sdtNguoiLienHe),
                dongHo.bayGio());
        int maBN = ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
        nhatKy.ghi(maTK, "TAO_HO_SO_BENH_NHAN", "BenhNhan", maBN, ten + ", SĐT " + soDt);
        // Lễ tân nhập luôn thẻ BHYT lúc đăng ký; thẻ sai thì cả hồ sơ không được tạo để nhập lại một lần
        if (the != null && rong(the.soThe()) != null) {
            luuThe(maBN, the, maTK);
        }
        return maBN;
    }

    /** Thẻ của bệnh nhân, mới nhất trước, kèm giải mã 4 ô và trạng thái hạn thẻ hôm nay. */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> theBhyt(Integer maBN) {
        List<Map<String, Object>> ds = tv.ds("SELECT * FROM TheBHYT WHERE MaBN = ? ORDER BY NgayHetHan DESC", maBN);
        LocalDate homNay = dongHo.homNay();
        for (Map<String, Object> t : ds) {
            String doiTuong = (String) t.get("MaDoiTuong");
            t.put("TenDoiTuong", BaoHiemYTe.TEN_DOI_TUONG.getOrDefault(doiTuong, "Mã đối tượng " + doiTuong));
            t.put("ConHan", !homNay.isBefore((LocalDate) t.get("NgayBatDau")) && !homNay.isAfter((LocalDate) t.get("NgayHetHan")));
            t.put("MienCungChiTra", mienCungChiTra(t, homNay));
        }
        return ds;
    }

    /** Thông tin lễ tân nhập từ thẻ giấy / ảnh thẻ trên VssID. Họ tên, ngày sinh trên thẻ bỏ trống = lấy theo hồ sơ. */
    public record NhapThe(String soThe, LocalDate ngayBatDau, LocalDate ngayHetHan, String noiDKKCB,
                          String hoTenTrenThe, LocalDate ngaySinhTrenThe, LocalDate ngayDu5Nam, LocalDate mienCungChiTraTu) {
    }

    /**
     * Cổng giám định BHYT giả lập: kiểm tra định dạng, giải mã 4 ô; thẻ đã có trên cổng (bảng TheBHYT) thì trả kèm
     * thông tin đã đăng ký. Thẻ thật cần tra cổng BHXH, ở đây chưa kết nối.
     */
    @Transactional(readOnly = true)
    public Map<String, Object> traCuuThe(String soThe) {
        BaoHiemYTe.The the = BaoHiemYTe.giaiMa(soThe);
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("MaThe", the.maThe());
        kq.put("MaDoiTuong", the.doiTuong());
        kq.put("TenDoiTuong", the.tenDoiTuong());
        kq.put("MaMucHuong", the.maMuc());
        kq.put("MucHuong", the.tyLe());
        kq.put("MaTinh", the.maTinh());
        kq.put("MaSoBHXH", the.maSoBhxh());
        kq.put("CoCungChiTra", BaoHiemYTe.coCungChiTra(the.maMuc()));
        Map<String, Object> daCo = tv.mot("""
                SELECT t.*, bn.HoTen FROM TheBHYT t JOIN BenhNhan bn ON bn.MaBN = t.MaBN
                WHERE t.MaThe = ? OR t.MaSoBHXH = ? ORDER BY t.MaThe = ? DESC, t.NgayHetHan DESC LIMIT 1""",
                the.maThe(), the.maSoBhxh(), the.maThe());
        kq.put("TrenCong", daCo);
        return kq;
    }

    /**
     * Lễ tân nhập / cập nhật thẻ cho bệnh nhân (khi đăng ký hồ sơ hoặc khi bệnh nhân mang thẻ mới).
     * Một mã số BHXH chỉ thuộc một bệnh nhân; mức hưởng lấy theo ô 2, không nhập tay.
     */
    @Transactional
    public String luuThe(Integer maBN, NhapThe b, Integer maTK) {
        Map<String, Object> bn = tv.mot("SELECT HoTen, NgaySinh FROM BenhNhan WHERE MaBN = ?", maBN);
        if (bn == null) {
            throw new LoiNghiepVu("Không tìm thấy bệnh nhân");
        }
        BaoHiemYTe.The the = BaoHiemYTe.giaiMa(b.soThe());
        if (b.ngayBatDau() == null || b.ngayHetHan() == null) {
            throw new LoiNghiepVu("Nhập giá trị sử dụng của thẻ (từ ngày, đến ngày)");
        }
        if (b.ngayHetHan().isBefore(b.ngayBatDau())) {
            throw new LoiNghiepVu("Ngày hết hạn thẻ phải sau ngày bắt đầu");
        }
        String chuKhac = tv.giaTri("""
                SELECT bn.HoTen FROM TheBHYT t JOIN BenhNhan bn ON bn.MaBN = t.MaBN
                WHERE (t.MaThe = ? OR t.MaSoBHXH = ?) AND t.MaBN <> ?""", the.maThe(), the.maSoBhxh(), maBN);
        if (chuKhac != null) {
            throw new LoiNghiepVu("Mã số BHXH " + the.maSoBhxh() + " đã gắn với hồ sơ " + chuKhac + ". Kiểm tra lại số thẻ");
        }
        LocalDate ngaySinh = b.ngaySinhTrenThe() != null ? b.ngaySinhTrenThe() : (LocalDate) bn.get("NgaySinh");
        if (ngaySinh == null) {
            throw new LoiNghiepVu("Hồ sơ chưa có ngày sinh, nhập ngày sinh in trên thẻ");
        }
        String hoTen = rong(b.hoTenTrenThe()) != null ? ChuanHoa.hoTen(b.hoTenTrenThe()) : (String) bn.get("HoTen");
        if (b.mienCungChiTraTu() != null && !BaoHiemYTe.coCungChiTra(the.maMuc())) {
            throw new LoiNghiepVu("Thẻ mức hưởng " + the.maMuc() + " đã được trả 100%, không cần giấy miễn cùng chi trả");
        }
        boolean daCo = tv.dem("SELECT COUNT(*) FROM TheBHYT WHERE MaThe = ?", the.maThe()) > 0;
        if (daCo) {
            tv.capNhat("""
                    UPDATE TheBHYT SET HoTenTrenThe = ?, NgaySinhTrenThe = ?, NoiDKKCB = ?, NgayBatDau = ?, NgayHetHan = ?,
                           MucHuong = ?, NgayDu5NamLienTuc = ?, MienCungChiTraTu = ?, MaTKCapNhat = ? WHERE MaThe = ?""",
                    hoTen, ngaySinh, rong(b.noiDKKCB()), b.ngayBatDau(), b.ngayHetHan(), the.tyLe(), b.ngayDu5Nam(),
                    b.mienCungChiTraTu(), maTK, the.maThe());
        } else {
            tv.capNhat("""
                    INSERT INTO TheBHYT (MaThe, MaSoBHXH, MaBN, HoTenTrenThe, NgaySinhTrenThe, NoiDKKCB, NgayBatDau, NgayHetHan,
                           MucHuong, NgayDu5NamLienTuc, MienCungChiTraTu, MaTKCapNhat)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    the.maThe(), the.maSoBhxh(), maBN, hoTen, ngaySinh, rong(b.noiDKKCB()), b.ngayBatDau(), b.ngayHetHan(),
                    the.tyLe(), b.ngayDu5Nam(), b.mienCungChiTraTu(), maTK);
        }
        nhatKy.ghi(maTK, daCo ? "SUA_THE_BHYT" : "THEM_THE_BHYT", "BenhNhan", maBN, bn.get("HoTen") + ": thẻ "
                + the.maThe() + ", mức hưởng " + the.maMuc() + " (" + the.tyLe() + "%), hạn " + b.ngayHetHan().format(NGAY));
        return the.maThe();
    }

    /** Giấy miễn cùng chi trả còn hiệu lực tại ngày khám: từ ngày ghi trên giấy đến hết 31/12 năm đó. */
    private static boolean mienCungChiTra(Map<String, Object> the, LocalDate ngay) {
        return the.get("MienCungChiTraTu") instanceof LocalDate tu && !ngay.isBefore(tu) && ngay.getYear() == tu.getYear();
    }

    /**
     * Kết quả giám định thẻ; maThe chỉ có khi thẻ có trong hệ thống (cột LuotKham.MaThe là khóa ngoại).
     * mucHuong là tỷ lệ quỹ trả (%), maMuc là ô 2 của thẻ (5 = trả cả ngoài phạm vi), mien = có giấy miễn cùng chi trả.
     */
    record KetQuaBhyt(String trangThai, Integer mucHuong, String lyDo, String maThe, Integer maMuc, boolean mien) {
        KetQuaBhyt(String trangThai, String lyDo, String maThe) {
            this(trangThai, null, lyDo, maThe, null, false);
        }
    }

    /** BR08: thẻ còn hạn tại ngày khám, trùng họ tên và ngày sinh với hồ sơ. Cổng giám định giả lập bằng bảng TheBHYT. */
    KetQuaBhyt kiemTraBhyt(String maThe, Integer maBN, LocalDate ngayKham) {
        String soThe = BaoHiemYTe.chuanHoa(maThe);
        if (soThe.length() == 15) {
            try {
                BaoHiemYTe.giaiMa(soThe);
            } catch (LoiNghiepVu e) {
                return new KetQuaBhyt("KHONG_HOP_LE", e.getMessage(), null);
            }
        } else if (!soThe.matches("\\d{10}")) {
            return new KetQuaBhyt("KHONG_HOP_LE", "Nhập số thẻ 15 ký tự hoặc mã số BHXH 10 số", null);
        }
        Map<String, Object> the = tv.mot("""
                SELECT t.MaThe, t.MaBN, t.NgayBatDau, t.NgayHetHan, t.MucHuong, t.MaMucHuong, t.MienCungChiTraTu,
                       t.HoTenTrenThe, t.NgaySinhTrenThe, bn.HoTen, bn.NgaySinh
                FROM TheBHYT t JOIN BenhNhan bn ON bn.MaBN = t.MaBN WHERE t.MaThe = ? OR t.MaSoBHXH = ?
                ORDER BY t.NgayHetHan DESC LIMIT 1""",
                soThe, soThe);
        if (the == null) {
            // BR27: số thẻ đúng định dạng nhưng cổng chưa có (thẻ mới cấp): tạm tính theo giá dịch vụ, xác minh lại sau
            return new KetQuaBhyt("CHO_XAC_MINH", "Chưa tra được thẻ trên cổng giám định: thanh toán theo giá dịch vụ, "
                    + "hoàn phần BHYT sau khi thẻ được xác minh (BR27)", null);
        }
        String ma = (String) the.get("MaThe");
        if (!maBN.equals(the.get("MaBN"))) {
            return new KetQuaBhyt("KHONG_HOP_LE", "Thẻ không thuộc bệnh nhân này", null);
        }
        LocalDate batDau = (LocalDate) the.get("NgayBatDau");
        LocalDate hetHan = (LocalDate) the.get("NgayHetHan");
        if (ngayKham.isBefore(batDau)) {
            return new KetQuaBhyt("KHONG_HOP_LE", "Thẻ có giá trị từ ngày " + batDau.format(NGAY), ma);
        }
        if (ngayKham.isAfter(hetHan)) {
            return new KetQuaBhyt("KHONG_HOP_LE", "Thẻ hết hạn ngày " + hetHan.format(NGAY), ma);
        }
        if (!((String) the.get("HoTenTrenThe")).equalsIgnoreCase((String) the.get("HoTen"))
                || !the.get("NgaySinhTrenThe").equals(the.get("NgaySinh"))) {
            return new KetQuaBhyt("KHONG_HOP_LE", "Họ tên hoặc ngày sinh không trùng khớp hồ sơ", ma);
        }
        int maMuc = ((Number) the.get("MaMucHuong")).intValue();
        int tyLe = ((Number) the.get("MucHuong")).intValue();
        if (BaoHiemYTe.coCungChiTra(maMuc) && mienCungChiTra(the, ngayKham)) {
            return new KetQuaBhyt("HOP_LE", 100, "Thẻ hợp lệ, mức " + maMuc + " (" + tyLe + "%), có giấy miễn cùng chi trả: hưởng 100%",
                    ma, maMuc, true);
        }
        return new KetQuaBhyt("HOP_LE", tyLe, "Thẻ hợp lệ, mức " + maMuc + ": hưởng " + tyLe + "%"
                + (maMuc == 5 ? " kể cả chi phí ngoài phạm vi BHYT" : ""), ma, maMuc, false);
    }

    // ================= Check-in, vắng mặt =================

    /** UC7.5: cấp số thứ tự, đưa vào hàng chờ của bác sĩ, khởi tạo tóm tắt tiền sử (UC13.7). */
    @Transactional
    public Map<String, Object> checkIn(Integer maLK, Integer maNVLeTan, String maThe, Integer maTK) {
        LocalDateTime bayGio = dongHo.bayGio();
        Map<String, Object> hen = tv.mot("SELECT MaBS, NgayKham FROM LuotKham WHERE MaLK = ?", maLK);
        if (hen == null) {
            throw new LoiNghiepVu("Lịch hẹn chưa được xác nhận hoặc đã chuyển trạng thái");
        }
        // Check-in cùng bác sĩ xếp hàng trên khóa dòng NhanVien của bác sĩ (khóa một dòng theo khóa chính, không khóa
        // khoảng), rồi mới đọc số lớn nhất và khóa lượt khám. Nếu chỉ khóa các dòng LuotKham, hai giao dịch cùng giữ khóa
        // khoảng ở cuối chỉ mục (MaBS, NgayKham, SoThuTu) rồi chờ nhau ghi số mới vào khoảng đó: MySQL báo deadlock
        tv.mot("SELECT MaNV FROM NhanVien WHERE MaNV = ? FOR UPDATE", hen.get("MaBS"));
        Map<String, Object> so = tv.mot("""
                SELECT COALESCE(MAX(SoThuTu), 0) + 1 AS stt, COALESCE(MAX(ThuTuHangCho), 0) + 1 AS vt
                FROM LuotKham WHERE MaBS = ? AND NgayKham = ? FOR UPDATE""", hen.get("MaBS"), hen.get("NgayKham"));
        Map<String, Object> lk = tv.mot(
                "SELECT MaLK, MaLichHen, MaBN, MaBS, NgayKham, TrangThai FROM LuotKham WHERE MaLK = ? FOR UPDATE", maLK);
        if (lk == null || !"DA_XAC_NHAN".equals(lk.get("TrangThai"))) {
            throw new LoiNghiepVu("Lịch hẹn chưa được xác nhận hoặc đã chuyển trạng thái");
        }
        if (!hen.get("MaBS").equals(lk.get("MaBS")) || !hen.get("NgayKham").equals(lk.get("NgayKham"))) {
            throw new LoiNghiepVu("Lịch hẹn vừa được đổi bác sĩ hoặc ngày khám, vui lòng thử lại");
        }
        LocalDate ngayKham = (LocalDate) lk.get("NgayKham");
        if (!ngayKham.equals(bayGio.toLocalDate())) {
            throw new LoiNghiepVu("Lịch hẹn vào ngày " + ngayKham.format(NGAY) + ", không thể check-in hôm nay");
        }
        Integer maBN = (Integer) lk.get("MaBN");
        Integer maBS = (Integer) lk.get("MaBS");
        KetQuaBhyt bhyt = rong(maThe) == null ? new KetQuaBhyt("KHONG_CO", null, null)
                : kiemTraBhyt(maThe.strip(), maBN, ngayKham);

        int stt = ((Number) so.get("stt")).intValue();
        tv.capNhat("""
                UPDATE LuotKham SET TrangThai = 'DA_CHECK_IN', ThoiDiemCheckIn = ?, MaLeTanCheckIn = ?, SoThuTu = ?,
                       ThuTuHangCho = ?, MaThe = ?, SoTheChoXacMinh = ?, TrangThaiBHYT = ?, MucHuong = ?, MaMucHuong = ?,
                       MienCungChiTra = ?
                WHERE MaLK = ?""",
                bayGio, maNVLeTan, stt, so.get("vt"), bhyt.maThe(),
                "CHO_XAC_MINH".equals(bhyt.trangThai()) ? BaoHiemYTe.chuanHoa(maThe) : null, bhyt.trangThai(),
                bhyt.mucHuong(), bhyt.maMuc(), bhyt.mien(), maLK);
        taoTomTatTienSu(maLK, maBN);
        capNhatThoiGianCho(maBS);
        nhatKy.ghi(maTK, "CHECK_IN", "LuotKham", maLK, lk.get("MaLichHen") + " - "
                + tv.giaTri("SELECT HoTen FROM BenhNhan WHERE MaBN = ?", maBN) + ", số thứ tự " + stt
                + (bhyt.lyDo() != null ? ". BHYT: " + bhyt.lyDo() : ""));

        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("so_thu_tu", stt);
        kq.put("TrangThaiBHYT", bhyt.trangThai());
        kq.put("MucHuong", bhyt.mucHuong());
        kq.put("MaMucHuong", bhyt.maMuc());
        kq.put("ly_do_bhyt", bhyt.lyDo());
        return kq;
    }

    /** UC7.9: lễ tân đánh dấu vắng mặt khi đã qua giờ hẹn. */
    @Transactional
    public void danhDauVangMat(Integer maLK, Integer maTK) {
        int n = tv.capNhat("""
                UPDATE LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG SET lk.TrangThai = 'VANG_MAT'
                WHERE lk.MaLK = ? AND lk.TrangThai = 'DA_XAC_NHAN' AND TIMESTAMP(kg.NgayKham, kg.GioBatDau) < ?""",
                maLK, dongHo.bayGio());
        if (n == 0) {
            throw new LoiNghiepVu("Lịch hẹn chưa qua giờ hẹn hoặc không ở trạng thái Đã xác nhận");
        }
        nhatKy.ghi(maTK, "DANH_DAU_VANG_MAT", "LuotKham", maLK, tv.giaTri("""
                SELECT CONCAT(lk.MaLichHen, ' - ', bn.HoTen) FROM LuotKham lk JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
                WHERE lk.MaLK = ?""", maLK));
        Map<String, Object> lk = tv.mot("""
                SELECT lk.MaBN, lk.MaLichHen, TIMESTAMP(kg.NgayKham, kg.GioBatDau) AS GioKham
                FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG WHERE lk.MaLK = ?""", maLK);
        thongBao.benhNhan((Integer) lk.get("MaBN"), "LICH_HEN", "Lịch hẹn chuyển Vắng mặt",
                DatLichService.noiDungVangMat((String) lk.get("MaLichHen"), (LocalDateTime) lk.get("GioKham"), false),
                "LUOT_KHAM", maLK);
    }

    // ================= Tóm tắt tiền sử (UC13.7, BR14) =================

    /**
     * Gom dữ liệu tối đa 10 lượt khám hoàn tất gần nhất thành bản tóm tắt có cấu trúc. Bản tóm tắt do mã nguồn tổng
     * hợp từ CSDL, không gửi hồ sơ bệnh án tới mô hình ngôn ngữ nào.
     */
    void taoTomTatTienSu(Integer maLK, Integer maBN) {
        LocalDateTime bayGio = dongHo.bayGio();
        List<Map<String, Object>> lichSu = tv.ds("""
                SELECT lk.MaLK, lk.NgayKham, hs.MaHSBA, hs.MaICD, hs.ChanDoan, hs.LoiDan, hs.NgayTaiKham
                FROM LuotKham lk JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK
                WHERE lk.MaBN = ? AND lk.TrangThai = 'HOAN_THANH' AND lk.MaLK <> ?
                ORDER BY lk.NgayKham DESC, lk.MaLK DESC LIMIT 10""", maBN, maLK);
        if (lichSu.isEmpty()) {
            tv.capNhat("""
                    INSERT INTO TomTatTienSu (MaLK, TrangThai, ThoiDiemTao) VALUES (?, 'KHAM_LAN_DAU', ?)
                    ON DUPLICATE KEY UPDATE TrangThai = 'KHAM_LAN_DAU', ThoiDiemTao = VALUES(ThoiDiemTao)""",
                    maLK, bayGio);
            return;
        }
        Map<String, Object> ganNhat = lichSu.get(0);
        String ngayGanNhat = ((LocalDate) ganNhat.get("NgayKham")).format(NGAY);
        List<String> thuoc = tv.ds("""
                SELECT t.TenThuoc, t.HamLuong, ct.LieuDung FROM DonThuoc d
                JOIN ChiTietDonThuoc ct ON ct.MaDon = d.MaDon JOIN Thuoc t ON t.MaThuoc = ct.MaThuoc
                WHERE d.MaHSBA = ?""", ganNhat.get("MaHSBA")).stream()
                .map(r -> (r.get("TenThuoc") + " " + khongNull(r.get("HamLuong")) + " - "
                        + khongNull(r.get("LieuDung"))).strip())
                .toList();
        List<Object> dsLK = lichSu.stream().map(r -> r.get("MaLK")).toList();
        List<Map<String, Object>> batThuong = new ArrayList<>();
        for (Map<String, Object> r : tv.ds("""
                SELECT lk.NgayKham, ms.TenChiSo, kq.GiaTri, ms.DonVi, kq.DanhGia
                FROM KetQuaChiSo kq JOIN MauChiSo ms ON ms.MaChiSo = kq.MaChiSo
                JOIN KetQuaCLS k ON k.MaKQ = kq.MaKQ JOIN PhieuChiDinh p ON p.MaPCD = k.MaPCD
                JOIN LuotKham lk ON lk.MaLK = p.MaLK
                WHERE p.MaLK IN (?) AND kq.DanhGia <> 'BINH_THUONG' ORDER BY lk.NgayKham""", dsLK)) {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("ngay", ((LocalDate) r.get("NgayKham")).format(NGAY));
            m.put("chi_so", r.get("TenChiSo"));
            m.put("gia_tri", r.get("GiaTri") instanceof BigDecimal b ? b.doubleValue() : r.get("GiaTri"));
            m.put("don_vi", r.get("DonVi"));
            m.put("danh_gia", r.get("DanhGia"));
            batThuong.add(m);
        }
        List<Map<String, Object>> benh = lichSu.stream().map(r -> {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("ngay", ((LocalDate) r.get("NgayKham")).format(NGAY));
            m.put("icd", r.get("MaICD"));
            m.put("chan_doan", r.get("ChanDoan"));
            m.put("ma_luot_kham", r.get("MaLK"));
            return m;
        }).toList();
        Map<String, Object> loiDan = new LinkedHashMap<>();
        loiDan.put("ngay", ngayGanNhat);
        loiDan.put("loi_dan", ganNhat.get("LoiDan"));
        loiDan.put("ngay_tai_kham", ganNhat.get("NgayTaiKham") instanceof LocalDate d ? d.format(NGAY) : null);

        Map<String, Object> noiDung = new LinkedHashMap<>();
        noiDung.put("nhan", "Hệ thống tự tổng hợp, cần đối chiếu hồ sơ gốc");
        noiDung.put("benh_da_chan_doan", benh);
        noiDung.put("di_ung", tv.giaTri("SELECT DiUng FROM BenhNhan WHERE MaBN = ?", maBN));
        noiDung.put("thuoc_don_gan_nhat", Map.of("ngay", ngayGanNhat, "thuoc", thuoc));
        noiDung.put("chi_so_bat_thuong", batThuong);
        noiDung.put("loi_dan_lan_truoc", loiDan);
        tv.capNhat("""
                INSERT INTO TomTatTienSu (MaLK, TrangThai, NoiDung, ThoiDiemTao) VALUES (?, 'DA_TAO', ?, ?)
                ON DUPLICATE KEY UPDATE TrangThai = 'DA_TAO', NoiDung = VALUES(NoiDung), ThoiDiemTao = VALUES(ThoiDiemTao)""",
                maLK, json.writeValueAsString(noiDung), bayGio);
    }

    // ================= Thời gian chờ dự kiến (UC13.4, UC13.5) =================

    /** BR16: TB 30 lượt hoàn tất gần nhất (không qua CLS); dưới 10 lượt thì lấy thời lượng khung giờ. */
    private double thoiLuongTrungBinh(Integer maBS, LocalDate ngay) {
        Map<String, Object> r = tv.mot("""
                SELECT COUNT(*) AS n, AVG(TIMESTAMPDIFF(SECOND, ThoiDiemBatDauKham, ThoiDiemKetThucKham)) / 60 AS tb
                FROM (SELECT lk.ThoiDiemBatDauKham, lk.ThoiDiemKetThucKham FROM LuotKham lk
                      WHERE lk.MaBS = ? AND lk.TrangThai = 'HOAN_THANH' AND lk.ThoiDiemKetThucKham IS NOT NULL
                        AND NOT EXISTS (SELECT 1 FROM PhieuChiDinh p WHERE p.MaLK = lk.MaLK)
                      ORDER BY lk.ThoiDiemKetThucKham DESC LIMIT 30) x""", maBS);
        if (((Number) r.get("n")).longValue() >= 10) {
            return ((Number) r.get("tb")).doubleValue();
        }
        Number t = tv.giaTri("SELECT MAX(ThoiLuongKhungGio) FROM CaLamViec WHERE MaBS = ? AND NgayLam = ?", maBS, ngay);
        return t == null ? 15 : t.doubleValue();
    }

    /** W = thời gian còn lại của người đang khám + tổng thời lượng người đứng trước; BR17 báo sắp đến lượt. */
    @Transactional
    public void capNhatThoiGianCho(Integer maBS) {
        LocalDateTime bayGio = dongHo.bayGio();
        LocalDate ngay = bayGio.toLocalDate();
        List<Integer> dsBS = maBS != null ? List.of(maBS) : tv.ds("""
                SELECT DISTINCT MaBS FROM LuotKham
                WHERE NgayKham = ? AND TrangThai IN ('DA_CHECK_IN','DANG_KHAM','DA_CO_KET_QUA')""", ngay)
                .stream().map(r -> (Integer) r.get("MaBS")).toList();
        for (Integer bs : dsBS) {
            double t = thoiLuongTrungBinh(bs, ngay);
            LocalDateTime batDauKham = tv.giaTri("""
                    SELECT ThoiDiemBatDauKham FROM LuotKham WHERE MaBS = ? AND NgayKham = ? AND TrangThai = 'DANG_KHAM'""",
                    bs, ngay);
            double cho = batDauKham == null ? 0
                    : Math.max(t - Duration.between(batDauKham, bayGio).toSeconds() / 60.0, 2);
            List<Map<String, Object>> hang = tv.ds("""
                    SELECT lk.MaLK, lk.MaBN, lk.TrangThai, lk.DaThongBaoSapDenLuot, p.MaSoPhong
                    FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                    JOIN CaLamViec ca ON ca.MaCa = kg.MaCa JOIN Phong p ON p.MaPhong = ca.MaPhong
                    WHERE lk.MaBS = ? AND lk.NgayKham = ? AND lk.TrangThai IN ('DA_CHECK_IN','DA_CO_KET_QUA')
                    ORDER BY lk.ThuTuHangCho""", bs, ngay);
            if (hang.isEmpty()) {
                continue;
            }
            // Cả hàng của bác sĩ ghi bằng một câu UPDATE thay vì một câu cho mỗi người
            List<Object[]> ghi = new ArrayList<>();
            List<Integer> daBao = new ArrayList<>();
            for (int k = 0; k < hang.size(); k++) {
                Map<String, Object> lk = hang.get(k);
                Integer ma = (Integer) lk.get("MaLK");
                ghi.add(new Object[] {ma, Math.round(cho), bayGio.plusSeconds(Math.round(cho * 60))});
                if (!dung(lk.get("DaThongBaoSapDenLuot")) && (k <= 2 || cho <= 10)) {      // BR17
                    long phut = Math.round(cho);
                    thongBao.benhNhan((Integer) lk.get("MaBN"), "SAP_DEN_LUOT", "Sắp đến lượt khám",
                            (phut < 1 ? "Đã đến lượt bạn." : "Còn khoảng " + phut + " phút đến lượt bạn.")
                                    + " Vui lòng có mặt tại phòng " + lk.get("MaSoPhong") + ".", "LUOT_KHAM", ma);
                    daBao.add(ma);
                }
                cho += t * ("DA_CO_KET_QUA".equals(lk.get("TrangThai")) ? 0.5 : 1);            // BR16 quay lại 50%
            }
            tv.capNhatHangLoat("LuotKham", "MaLK", List.of("ThoiGianChoDuKien", "GioDuKienVaoKham"), ghi);
            if (!daBao.isEmpty()) {
                tv.capNhat("UPDATE LuotKham SET DaThongBaoSapDenLuot = TRUE WHERE MaLK IN (?)", daBao);
            }
        }
    }

    private static String rong(String s) {
        return s == null || s.isBlank() ? null : s.strip();
    }

    /** Cột BOOLEAN của MySQL có thể về dạng Boolean hoặc số 0/1. */
    private static boolean dung(Object o) {
        return Boolean.TRUE.equals(o) || (o instanceof Number n && n.intValue() != 0);
    }

    private static Object khongNull(Object o) {
        return o == null ? "" : o;
    }
}
