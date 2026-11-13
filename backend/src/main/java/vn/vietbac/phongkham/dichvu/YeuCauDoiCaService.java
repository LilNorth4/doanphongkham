package vn.vietbac.phongkham.dichvu;

import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.LoiQuyen;
import vn.vietbac.phongkham.chung.TruyVan;

/**
 * UC4.5: bác sĩ (khám bệnh và cận lâm sàng) xin nghỉ hoặc đổi một ca đã xếp; quản trị viên duyệt hoặc từ chối.
 * Duyệt: lịch hẹn chưa đến của ca được chuyển sang bác sĩ cùng chuyên khoa còn trống đúng giờ, không ai trống thì
 * hủy và báo bệnh nhân; xin đổi thì tạo ca mới trước rồi mới hủy ca cũ.
 */
@Service
public class YeuCauDoiCaService {

    private static final List<String> LOAI = List.of("NGHI", "DOI");
    private static final List<String> LICH_CHUA_DEN = List.of("CHO_XAC_NHAN", "DA_XAC_NHAN");
    private static final int DO_DAI_LY_DO = 255;
    private static final DateTimeFormatter GIO_NGAY = DateTimeFormatter.ofPattern("HH:mm dd/MM/yyyy");

    private final LichLamViecService lichLV;
    private final ThongBaoService thongBao;
    private final NhatKyService nhatKy;
    private final TruyVan tv;
    private final DongHo dongHo;

    public YeuCauDoiCaService(LichLamViecService lichLV, ThongBaoService thongBao, NhatKyService nhatKy, TruyVan tv,
                              DongHo dongHo) {
        this.lichLV = lichLV;
        this.thongBao = thongBao;
        this.nhatKy = nhatKy;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    // ================= Bác sĩ gửi, rút yêu cầu =================

    @Transactional
    public Integer gui(Integer maBS, Integer maCa, String loai, LocalDate ngayMoi, String caMoi, String lyDo) {
        String ld = lyDo == null ? "" : lyDo.strip();
        if (ld.isEmpty()) {
            throw new LoiNghiepVu("Vui lòng nhập lý do");
        }
        if (ld.length() > DO_DAI_LY_DO) {
            throw new LoiNghiepVu("Lý do tối đa " + DO_DAI_LY_DO + " ký tự");
        }
        if (!LOAI.contains(loai)) {
            throw new LoiNghiepVu("Chọn xin nghỉ hoặc xin đổi ca");
        }
        Map<String, Object> ca = lichLV.khoaCa(maCa);
        if (!ca.get("MaBS").equals(maBS)) {
            throw new LoiQuyen("Bạn chỉ gửi yêu cầu cho ca của mình");
        }
        if (!batDau((LocalDate) ca.get("NgayLam"), (String) ca.get("CaLam")).isAfter(dongHo.bayGio())) {
            throw new LoiNghiepVu("Ca đã bắt đầu, vui lòng liên hệ quản trị viên");
        }
        if (tv.dem("SELECT COUNT(*) FROM YeuCauDoiCa WHERE MaCa = ? AND TrangThai = 'CHO_DUYET'", maCa) > 0) {
            throw new LoiNghiepVu("Ca này đã có yêu cầu đang chờ duyệt");
        }
        if ("DOI".equals(loai)) {
            kiemTraCaMoi(maBS, ca, ngayMoi, caMoi);
        }
        boolean doi = "DOI".equals(loai);
        tv.capNhat("""
                INSERT INTO YeuCauDoiCa (MaBS, MaCa, Loai, NgayLamCu, CaLamCu, MaPhongCu, NgayLamMoi, CaLamMoi, LyDo, NgayTao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                maBS, maCa, loai, ca.get("NgayLam"), ca.get("CaLam"), ca.get("MaPhong"),
                doi ? ngayMoi : null, doi ? caMoi : null, ld, dongHo.bayGio());
        Integer maYC = ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
        thongBao.vaiTro("QUAN_TRI", "LICH_LAM_VIEC", doi ? "Yêu cầu đổi ca chờ duyệt" : "Yêu cầu nghỉ ca chờ duyệt",
                ca.get("BacSi") + " " + moTaYeuCau(loai, (LocalDate) ca.get("NgayLam"), (String) ca.get("CaLam"),
                        ngayMoi, caMoi) + ". Lý do: " + ld, "YEU_CAU_DOI_CA", maYC);
        return maYC;
    }

    /** Ca mới khi xin đổi: chưa bắt đầu, trong 62 ngày, không phải Chủ nhật, khác ca cũ, bác sĩ chưa có ca đó. */
    private void kiemTraCaMoi(Integer maBS, Map<String, Object> ca, LocalDate ngayMoi, String caMoi) {
        if (ngayMoi == null || !LichLamViecService.GIO_CA.containsKey(caMoi)) {
            throw new LoiNghiepVu("Chọn ngày và ca muốn đổi sang");
        }
        if (ngayMoi.getDayOfWeek() == DayOfWeek.SUNDAY) {
            throw new LoiNghiepVu("Chủ nhật phòng khám nghỉ");
        }
        if (!batDau(ngayMoi, caMoi).isAfter(dongHo.bayGio())
                || ngayMoi.isAfter(dongHo.homNay().plusDays(LichLamViecService.SO_NGAY_TOI_DA))) {
            throw new LoiNghiepVu("Ca mới phải chưa bắt đầu và trong " + LichLamViecService.SO_NGAY_TOI_DA + " ngày tới");
        }
        if (ngayMoi.equals(ca.get("NgayLam")) && caMoi.equals(ca.get("CaLam"))) {
            throw new LoiNghiepVu("Ca mới trùng ca hiện tại");
        }
        if (tv.dem("SELECT COUNT(*) FROM CaLamViec WHERE MaBS = ? AND NgayLam = ? AND CaLam = ?",
                maBS, ngayMoi, caMoi) > 0) {
            throw new LoiNghiepVu("Bạn đã có ca " + LichLamViecService.TEN_CA.get(caMoi) + " "
                    + DatLichService.ngay(ngayMoi));
        }
    }

    @Transactional
    public void rut(Integer maYC, Integer maBS) {
        int n = tv.capNhat("""
                UPDATE YeuCauDoiCa SET TrangThai = 'DA_HUY' WHERE MaYC = ? AND MaBS = ? AND TrangThai = 'CHO_DUYET'""",
                maYC, maBS);
        if (n == 0) {
            throw new LoiNghiepVu("Yêu cầu không còn ở trạng thái chờ duyệt");
        }
    }

    // ================= Danh sách =================

    /** Yêu cầu của một bác sĩ (maBS) hoặc của mọi bác sĩ; chờ duyệt xếp theo ngày ca gần nhất. */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> ds(Integer maBS, List<String> trangThai) {
        List<String> dk = new ArrayList<>(List.of("1 = 1"));
        List<Object> ts = new ArrayList<>();
        if (maBS != null) {
            dk.add("yc.MaBS = ?");
            ts.add(maBS);
        }
        if (trangThai != null && !trangThai.isEmpty()) {
            dk.add("yc.TrangThai IN (?)");
            ts.add(trangThai);
        }
        return tv.ds("""
                SELECT yc.MaYC, yc.MaBS, bs.HoTen AS BacSi,
                       COALESCE(ck.TenCK, CASE bs.Khoa WHEN 'XET_NGHIEM' THEN 'Xét nghiệm'
                           WHEN 'CHAN_DOAN_HINH_ANH' THEN 'Chẩn đoán hình ảnh' WHEN 'NOI_SOI' THEN 'Nội soi' END) AS TenCK,
                       yc.MaCa, yc.Loai, yc.NgayLamCu, yc.CaLamCu, p.MaSoPhong AS PhongCu, yc.NgayLamMoi, yc.CaLamMoi,
                       yc.LyDo, yc.TrangThai, yc.LyDoTuChoi, yc.KetQua, yc.MaCaMoi, pm.MaSoPhong AS PhongMoi,
                       nd.HoTen AS NguoiDuyet, yc.NgayDuyet, yc.NgayTao,
                       (SELECT COUNT(*) FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                        WHERE kg.MaCa = yc.MaCa AND lk.TrangThai IN ('CHO_XAC_NHAN','DA_XAC_NHAN')) AS SoLichHen
                FROM YeuCauDoiCa yc JOIN NhanVien bs ON bs.MaNV = yc.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK JOIN Phong p ON p.MaPhong = yc.MaPhongCu
                LEFT JOIN CaLamViec cm ON cm.MaCa = yc.MaCaMoi LEFT JOIN Phong pm ON pm.MaPhong = cm.MaPhong
                LEFT JOIN NhanVien nd ON nd.MaNV = yc.MaNguoiDuyet
                WHERE %s
                ORDER BY yc.TrangThai = 'CHO_DUYET' DESC,
                         CASE WHEN yc.TrangThai = 'CHO_DUYET' THEN yc.NgayLamCu END,
                         yc.NgayTao DESC, yc.MaYC DESC
                LIMIT 300""".formatted(String.join(" AND ", dk)), ts.toArray());
    }

    @Transactional(readOnly = true)
    public long soChoDuyet() {
        return tv.dem("SELECT COUNT(*) FROM YeuCauDoiCa WHERE TrangThai = 'CHO_DUYET' AND NgayLamCu >= ?",
                dongHo.homNay());
    }

    // ================= Quản trị viên duyệt, từ chối =================

    /** Duyệt: (đổi ca) tạo ca mới, chuyển lịch hẹn sang bác sĩ khác cùng chuyên khoa, hủy ca cũ. */
    @Transactional
    public Map<String, Object> duyet(Integer maYC, Integer maNVDuyet, Integer maTK) {
        Map<String, Object> yc = khoaYeuCau(maYC);
        if (yc.get("MaCa") == null) {
            throw new LoiNghiepVu("Ca của yêu cầu đã bị hủy, hãy từ chối yêu cầu này");
        }
        Integer maBS = (Integer) yc.get("MaBS");
        Map<String, Object> ca = lichLV.khoaCa((Integer) yc.get("MaCa"));
        lichLV.kiemTraChuaKetThuc(ca);
        lichLV.khoaBacSi(maBS);
        boolean doi = "DOI".equals(yc.get("Loai"));
        String lyDo = (String) yc.get("LyDo");

        Integer maCaMoi = null;
        String phongMoi = null;
        if (doi) {
            LocalDate ngayMoi = (LocalDate) yc.get("NgayLamMoi");
            String caMoi = (String) yc.get("CaLamMoi");
            Integer maPhong = chonPhong(maBS, (Integer) ca.get("MaPhong"), ngayMoi, caMoi);
            maCaMoi = lichLV.taoMotCa(maBS, ngayMoi, caMoi, maPhong, ((Number) ca.get("ThoiLuongKhungGio")).intValue(),
                    null)[0];
            phongMoi = tv.giaTri("SELECT MaSoPhong FROM Phong WHERE MaPhong = ?", maPhong);
        }
        int soChuyen = chuyenLichHen(ca);
        Map<String, Object> huy = lichLV.huyCa((Integer) ca.get("MaCa"),
                (doi ? "Bác sĩ đổi ca" : "Bác sĩ xin nghỉ") + ": " + lyDo, maTK);
        int soHuy = ((Number) huy.get("so_lich_huy")).intValue();

        String ketQua = "Chuyển " + soChuyen + " lịch hẹn sang bác sĩ khác, hủy " + soHuy + " lịch hẹn"
                + (doi ? "; ca mới " + LichLamViecService.TEN_CA.get(yc.get("CaLamMoi")) + " "
                + DatLichService.ngay((LocalDate) yc.get("NgayLamMoi")) + " phòng " + phongMoi : "");
        tv.capNhat("""
                UPDATE YeuCauDoiCa SET TrangThai = 'DA_DUYET', KetQua = ?, MaCaMoi = ?, MaNguoiDuyet = ?, NgayDuyet = ?
                WHERE MaYC = ?""", ketQua, maCaMoi, maNVDuyet, dongHo.bayGio(), maYC);
        String moTa = moTaYeuCau((String) yc.get("Loai"), (LocalDate) yc.get("NgayLamCu"), (String) yc.get("CaLamCu"),
                (LocalDate) yc.get("NgayLamMoi"), (String) yc.get("CaLamMoi"));
        thongBao.nhanVien(maBS, "LICH_LAM_VIEC", doi ? "Yêu cầu đổi ca đã được duyệt" : "Yêu cầu nghỉ ca đã được duyệt",
                "Yêu cầu " + moTa + " đã được duyệt. " + ketQua + ".", "CA_LAM_VIEC", maCaMoi);
        nhatKy.ghi(maTK, "DUYET_YEU_CAU_DOI_CA", "YeuCauDoiCa", maYC, ca.get("BacSi") + " " + moTa + ". " + ketQua);
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("so_chuyen", soChuyen);
        kq.put("so_huy", soHuy);
        kq.put("ma_ca_moi", maCaMoi);
        return kq;
    }

    @Transactional
    public void tuChoi(Integer maYC, String lyDo, Integer maNVDuyet, Integer maTK) {
        String ld = lyDo == null ? "" : lyDo.strip();
        if (ld.isEmpty()) {
            throw new LoiNghiepVu("Vui lòng nhập lý do từ chối");
        }
        Map<String, Object> yc = khoaYeuCau(maYC);
        tv.capNhat("""
                UPDATE YeuCauDoiCa SET TrangThai = 'TU_CHOI', LyDoTuChoi = ?, MaNguoiDuyet = ?, NgayDuyet = ?
                WHERE MaYC = ?""", ld, maNVDuyet, dongHo.bayGio(), maYC);
        String moTa = moTaYeuCau((String) yc.get("Loai"), (LocalDate) yc.get("NgayLamCu"), (String) yc.get("CaLamCu"),
                (LocalDate) yc.get("NgayLamMoi"), (String) yc.get("CaLamMoi"));
        thongBao.nhanVien((Integer) yc.get("MaBS"), "LICH_LAM_VIEC", "Yêu cầu đổi / nghỉ ca bị từ chối",
                "Yêu cầu " + moTa + " bị từ chối. Lý do: " + ld + ". Ca vẫn giữ nguyên.", "YEU_CAU_DOI_CA", maYC);
        nhatKy.ghi(maTK, "TU_CHOI_YEU_CAU_DOI_CA", "YeuCauDoiCa", maYC, moTa + ". Lý do: " + ld);
    }

    // ================= Hàm phụ =================

    /** Phòng cho ca mới: ưu tiên phòng của ca cũ, không thì phòng đúng loại còn trống ca đó. */
    private Integer chonPhong(Integer maBS, Integer maPhongCu, LocalDate ngay, String ca) {
        String loi = lichLV.lyDoKhongTaoDuoc(maBS, maPhongCu, ngay, ca);
        if (loi == null) {
            return maPhongCu;
        }
        if (loi.startsWith("Bác sĩ") || loi.startsWith("Ca đã") || loi.startsWith("Chủ nhật")) {
            throw new LoiNghiepVu(loi);
        }
        return lichLV.phongChoBacSi(maBS, ngay, ca).stream()
                .filter(p -> p.get("BacSiDangDung") == null)
                .map(p -> (Integer) p.get("MaPhong"))
                .findFirst()
                .orElseThrow(() -> new LoiNghiepVu("Không còn phòng trống cho ca " + LichLamViecService.TEN_CA.get(ca)
                        + " " + DatLichService.ngay(ngay) + ", hãy xếp lại phòng rồi duyệt"));
    }

    /**
     * Lịch hẹn chưa đến của ca chuyển sang bác sĩ khác cùng chuyên khoa có khung giờ trống đúng giờ đó (chọn ca
     * ít lịch nhất), giữ nguyên trạng thái lịch; báo bệnh nhân và bác sĩ nhận. Trả về số lịch đã chuyển.
     */
    private int chuyenLichHen(Map<String, Object> ca) {
        Integer maCK = (Integer) ca.get("MaCK");
        if (maCK == null) {
            return 0;
        }
        List<Map<String, Object>> dsLich = tv.ds("""
                SELECT lk.MaLK, lk.MaBN, lk.MaLichHen, lk.MaKG, kg.NgayKham, kg.GioBatDau
                FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG
                WHERE kg.MaCa = ? AND lk.TrangThai IN (?) ORDER BY kg.GioBatDau FOR UPDATE""",
                ca.get("MaCa"), LICH_CHUA_DEN);
        int n = 0;
        for (Map<String, Object> lk : dsLich) {
            Map<String, Object> thay = tv.mot("""
                    SELECT kg.MaKG, c.MaBS, nv.HoTen AS BacSi, p.MaSoPhong, p.TenPhong
                    FROM KhungGio kg JOIN CaLamViec c ON c.MaCa = kg.MaCa JOIN NhanVien nv ON nv.MaNV = c.MaBS
                    JOIN Phong p ON p.MaPhong = c.MaPhong
                    WHERE kg.NgayKham = ? AND kg.GioBatDau = ? AND kg.TrangThai = 'TRONG' AND nv.MaCK = ?
                      AND c.MaBS <> ? AND nv.TrangThai = 'HOAT_DONG'
                    ORDER BY (SELECT COUNT(*) FROM KhungGio k2 WHERE k2.MaCa = c.MaCa AND k2.TrangThai = 'DA_DAT'), kg.MaKG
                    LIMIT 1 FOR UPDATE""", lk.get("NgayKham"), lk.get("GioBatDau"), maCK, ca.get("MaBS"));
            if (thay == null) {
                continue;
            }
            tv.capNhat("UPDATE KhungGio SET TrangThai = 'DA_DAT' WHERE MaKG = ?", thay.get("MaKG"));
            tv.capNhat("UPDATE KhungGio SET TrangThai = 'TRONG' WHERE MaKG = ?", lk.get("MaKG"));
            tv.capNhat("UPDATE LuotKham SET MaKG = ?, MaBS = ?, DaNhacLich = FALSE WHERE MaLK = ?",
                    thay.get("MaKG"), thay.get("MaBS"), lk.get("MaLK"));
            String gio = LocalDateTime.of((LocalDate) lk.get("NgayKham"), LocalTime.parse((String) lk.get("GioBatDau")))
                    .format(GIO_NGAY);
            thongBao.benhNhan((Integer) lk.get("MaBN"), "LICH_HEN", "Lịch hẹn chuyển bác sĩ", "Bác sĩ "
                            + ca.get("BacSi") + " không làm ca này. Lịch hẹn " + lk.get("MaLichHen") + " lúc " + gio
                            + " được chuyển sang " + thay.get("BacSi") + ", phòng " + thay.get("MaSoPhong") + " – "
                            + thay.get("TenPhong") + ", giữ nguyên giờ khám. Nếu không đồng ý, bạn có thể đổi hoặc hủy lịch.",
                    "LUOT_KHAM", (Integer) lk.get("MaLK"));
            thongBao.nhanVien((Integer) thay.get("MaBS"), "LICH_HEN", "Nhận thêm lịch hẹn", "Lịch hẹn "
                    + lk.get("MaLichHen") + " lúc " + gio + " chuyển từ " + ca.get("BacSi") + " sang bạn.",
                    "LUOT_KHAM", (Integer) lk.get("MaLK"));
            n++;
        }
        return n;
    }

    private Map<String, Object> khoaYeuCau(Integer maYC) {
        Map<String, Object> yc = tv.mot("""
                SELECT MaYC, MaBS, MaCa, Loai, NgayLamCu, CaLamCu, NgayLamMoi, CaLamMoi, LyDo, TrangThai
                FROM YeuCauDoiCa WHERE MaYC = ? FOR UPDATE""", maYC);
        if (yc == null) {
            throw new KhongTimThay("Không tìm thấy yêu cầu");
        }
        if (!"CHO_DUYET".equals(yc.get("TrangThai"))) {
            throw new LoiNghiepVu("Yêu cầu đã được xử lý hoặc bác sĩ đã rút");
        }
        return yc;
    }

    private static LocalDateTime batDau(LocalDate ngay, String ca) {
        return LocalDateTime.of(ngay, LichLamViecService.GIO_CA.get(ca)[0]);
    }

    /** "xin nghỉ ca sáng 14/11/2026" hoặc "xin đổi ca sáng 14/11/2026 sang ca chiều 15/11/2026". */
    private static String moTaYeuCau(String loai, LocalDate ngayCu, String caCu, LocalDate ngayMoi, String caMoi) {
        String cu = "ca " + LichLamViecService.TEN_CA.get(caCu) + " " + DatLichService.ngay(ngayCu);
        return "DOI".equals(loai)
                ? "xin đổi " + cu + " sang ca " + LichLamViecService.TEN_CA.get(caMoi) + " " + DatLichService.ngay(ngayMoi)
                : "xin nghỉ " + cu;
    }
}
