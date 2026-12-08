package vn.azumedica.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.Period;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Component;

import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.TroLyAI;
import vn.azumedica.phongkham.chung.TroLyLuat;
import vn.azumedica.phongkham.chung.TruyVan;

import static vn.azumedica.phongkham.dichvu.TroLySucKhoeService.LUU_Y;
import static vn.azumedica.phongkham.dichvu.TroLySucKhoeService.NGAY;

/**
 * Phần dữ liệu bệnh nhân của trợ lý sức khỏe (UC14.1): đọc và giải thích chỉ số, kết luận cận lâm sàng của hồ sơ theo
 * khoảng tham chiếu; chạy trên máy chủ phòng khám, không gửi hồ sơ ra dịch vụ AI bên ngoài.
 */
@Component
class TroLyHoSoBenhNhan {

    /** Câu trả lời đọc kết quả xét nghiệm kèm gợi ý mức khẩn, chuyên khoa. */
    record DocKetQua(String noiDung, TroLyAI.GoiY goiY) {
    }

    private final HoSoSucKhoeService hoSoSucKhoe;
    private final TruyVan tv;
    private final DongHo dongHo;

    TroLyHoSoBenhNhan(HoSoSucKhoeService hoSoSucKhoe, TruyVan tv, DongHo dongHo) {
        this.hoSoSucKhoe = hoSoSucKhoe;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    private List<Map<String, Object>> ketLuanCls(Integer maBN) {
        return tv.ds("""
                SELECT lk.NgayKham AS ngay_kham, dv.TenDV AS dich_vu, k.KetLuan AS ket_luan
                FROM KetQuaCLS k JOIN PhieuChiDinh p ON p.MaPCD = k.MaPCD JOIN DichVu dv ON dv.MaDV = p.MaDV
                JOIN LuotKham lk ON lk.MaLK = p.MaLK
                WHERE lk.MaBN = ? AND lk.TrangThai = 'HOAN_THANH' AND k.KetLuan IS NOT NULL AND k.KetLuan <> ''
                ORDER BY lk.NgayKham DESC LIMIT 5""", maBN);
    }

    /** Đọc chỉ số gần nhất của từng loại theo khoảng tham chiếu, kèm kết luận CĐHA, nội soi. */
    DocKetQua docKetQua(Integer maBN, TroLyLuat.KetLuan trieuChung) {
        List<Map<String, Object>> dsChiSo = hoSoSucKhoe.chiSoTheoLanKham(maBN);
        List<Map<String, Object>> cls = ketLuanCls(maBN);
        if (dsChiSo.isEmpty() && cls.isEmpty()) {
            return new DocKetQua("Hồ sơ này chưa có kết quả xét nghiệm hay chỉ số nào từ các lần khám đã hoàn tất tại phòng khám. "
                    + "Sau khi khám và có kết quả, bạn hỏi lại để mình giải thích nhé.", null);
        }
        List<String> batThuong = new ArrayList<>();
        List<String> binhThuong = new ArrayList<>();
        LocalDate moiNhat = null;
        for (Map<String, Object> d : dsChiSo) {
            @SuppressWarnings("unchecked")
            List<Map<String, Object>> diem = (List<Map<String, Object>>) d.get("Diem");
            Map<String, Object> p = diem.get(diem.size() - 1);
            LocalDate ngay = (LocalDate) p.get("NgayKham");
            moiNhat = moiNhat == null || ngay.isAfter(moiNhat) ? ngay : moiNhat;
            String dg = danhGia(d, p);
            String giaTri = (p.get("GiaTri2") == null ? so(p.get("GiaTri")) : so(p.get("GiaTri")) + "/" + so(p.get("GiaTri2")))
                    + (d.get("DonVi") == null ? "" : " " + d.get("DonVi"));
            String ten = (String) d.get("Ten");
            if ("BINH_THUONG".equals(dg) || dg == null) {
                binhThuong.add(ten + " " + giaTri);
            } else {
                String xuHuong = diem.size() > 1 ? xuHuong(diem) : "";
                batThuong.add("**" + ten + ": " + giaTri + "** (" + ("CAO".equals(dg) ? "cao" : "thấp") + ", tham chiếu "
                        + khoang(d) + ", ngày " + ngay.format(NGAY) + ")" + xuHuong + " – " + TroLyLuat.giaiThich(ten, dg));
            }
        }
        StringBuilder sb = new StringBuilder();
        if (!dsChiSo.isEmpty()) {
            sb.append("Mình đã đọc ").append(dsChiSo.size()).append(" loại chỉ số của hồ sơ (lần đo gần nhất")
                    .append(moiNhat == null ? "" : " đến ngày " + moiNhat.format(NGAY)).append(").\n\n");
        }
        if (!batThuong.isEmpty()) {
            sb.append("**Chỉ số ngoài khoảng bình thường**\n").append(TroLyLuat.dong(batThuong)).append('\n');
        } else if (!dsChiSo.isEmpty()) {
            sb.append("**Các chỉ số đều trong giới hạn bình thường.** Hãy duy trì ăn uống lành mạnh, vận động và khám sức khỏe định kỳ.\n\n");
        }
        if (!binhThuong.isEmpty()) {
            sb.append("**Bình thường**\n- ").append(String.join("; ", binhThuong)).append("\n\n");
        }
        if (!cls.isEmpty()) {
            sb.append("**Kết luận chẩn đoán hình ảnh, nội soi gần đây**\n");
            cls.stream().limit(3).forEach(c -> sb.append("- ").append(c.get("dich_vu")).append(" (")
                    .append(((LocalDate) c.get("ngay_kham")).format(NGAY)).append("): ").append(c.get("ket_luan")).append('\n'));
            sb.append('\n');
        }
        if (!batThuong.isEmpty()) {
            sb.append("**Hướng dẫn chung**\n").append(TroLyLuat.dong(List.of(
                    "Mang kết quả khi tái khám để bác sĩ đánh giá cùng triệu chứng; không tự mua thuốc điều trị.",
                    "Ăn uống cân bằng, ít muối, ít đường, ít mỡ; vận động 30 phút mỗi ngày; ngủ đủ giấc.",
                    "Một số chỉ số cần nhịn ăn hoặc làm lại mới kết luận được – làm theo hẹn tái khám của bác sĩ."))).append('\n');
        }
        sb.append(LUU_Y);
        String mucDo = trieuChung != null ? trieuChung.mucDo() : batThuong.isEmpty() ? "TU_CHAM_SOC" : "KHAM_SOM";
        Integer maCK = maCK(trieuChung != null ? trieuChung.chuyenKhoa() : batThuong.isEmpty() ? null : "Nội");
        return new DocKetQua(sb.toString(), new TroLyAI.GoiY(mucDo, maCK,
                batThuong.isEmpty() ? "Chỉ số trong giới hạn bình thường" : batThuong.size() + " chỉ số ngoài khoảng bình thường"));
    }

    /** Mã chuyên khoa đang hoạt động có tên chứa từ khóa (VD "Nội" → Nội tổng quát). */
    Integer maCK(String tuKhoa) {
        if (tuKhoa == null) {
            return null;
        }
        return tv.giaTri("""
                SELECT MaCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG' AND TenCK LIKE ? ORDER BY MaCK""",
                tuKhoa + "%");
    }

    Integer tuoi(Integer maBN) {
        Object ns = tv.giaTri("SELECT NgaySinh FROM BenhNhan WHERE MaBN = ?", maBN);
        return ns instanceof LocalDate d ? Period.between(d, dongHo.homNay()).getYears() : null;
    }

    private static String danhGia(Map<String, Object> d, Map<String, Object> p) {
        String a = soSanh(p.get("GiaTri"), d.get("Duoi"), d.get("Tren"));
        String b = p.get("GiaTri2") == null ? "BINH_THUONG" : soSanh(p.get("GiaTri2"), d.get("Duoi2"), d.get("Tren2"));
        if (a == null) {
            return null;
        }
        return "CAO".equals(a) || "CAO".equals(b) ? "CAO" : "THAP".equals(a) || "THAP".equals(b) ? "THAP" : "BINH_THUONG";
    }

    private static String soSanh(Object giaTri, Object duoi, Object tren) {
        if (!(giaTri instanceof Number g) || (duoi == null && tren == null)) {
            return null;
        }
        double v = g.doubleValue();
        if (tren instanceof Number t && v > t.doubleValue()) {
            return "CAO";
        }
        if (duoi instanceof Number u && v < u.doubleValue()) {
            return "THAP";
        }
        return "BINH_THUONG";
    }

    private static String khoang(Map<String, Object> d) {
        if (d.get("Duoi") == null && d.get("Tren") == null) {
            return "không có";
        }
        String k = so(d.get("Duoi")) + "–" + so(d.get("Tren"));
        return d.get("Duoi2") == null ? k : k + "/" + so(d.get("Duoi2")) + "–" + so(d.get("Tren2"));
    }

    private static String xuHuong(List<Map<String, Object>> diem) {
        if (!(diem.get(diem.size() - 1).get("GiaTri") instanceof Number moi)
                || !(diem.get(diem.size() - 2).get("GiaTri") instanceof Number cu)) {
            return "";
        }
        int ss = Double.compare(moi.doubleValue(), cu.doubleValue());
        return ss > 0 ? ", tăng so với lần trước (" + so(cu) + ")" : ss < 0 ? ", giảm so với lần trước (" + so(cu) + ")" : "";
    }

    private static String so(Object o) {
        if (o instanceof BigDecimal b) {
            return b.stripTrailingZeros().toPlainString().replace('.', ',');
        }
        if (o instanceof Number n) {
            double v = n.doubleValue();
            return (v == Math.rint(v) ? String.valueOf((long) v) : String.valueOf(v)).replace('.', ',');
        }
        return o == null ? "?" : o.toString();
    }
}
