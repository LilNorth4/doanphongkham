package vn.azumedica.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.Period;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Component;

import tools.jackson.databind.ObjectMapper;
import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.TroLyAI;
import vn.azumedica.phongkham.chung.TroLyLuat;
import vn.azumedica.phongkham.chung.TruyVan;

import static vn.azumedica.phongkham.dichvu.TroLySucKhoeService.LUU_Y;
import static vn.azumedica.phongkham.dichvu.TroLySucKhoeService.NGAY;

/**
 * Phần dữ liệu bệnh nhân của trợ lý sức khỏe (UC14.1): công cụ cho Claude đọc hồ sơ, kết quả xét nghiệm, lịch hẹn;
 * đọc và giải thích chỉ số theo khoảng tham chiếu khi trả lời bằng luật.
 */
@Component
class TroLyHoSoBenhNhan {

    /** Câu trả lời đọc kết quả xét nghiệm kèm gợi ý mức khẩn, chuyên khoa. */
    record DocKetQua(String noiDung, TroLyAI.GoiY goiY) {
    }

    private final HoSoSucKhoeService hoSoSucKhoe;
    private final TroLyTraCuu traCuu;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final ObjectMapper json;

    TroLyHoSoBenhNhan(HoSoSucKhoeService hoSoSucKhoe, TroLyTraCuu traCuu, TruyVan tv, DongHo dongHo, ObjectMapper json) {
        this.hoSoSucKhoe = hoSoSucKhoe;
        this.traCuu = traCuu;
        this.tv = tv;
        this.dongHo = dongHo;
        this.json = json;
    }


    /** Công cụ Claude gọi khi trả lời (không gửi họ tên, mã, SĐT – BR20); kết quả dạng JSON. */
    String congCu(String ten, Map<String, Object> thamSo, Integer maBN) {
        Integer maCK = thamSo.get("ma_ck") instanceof Number n ? n.intValue() : null;
        Object kq = switch (ten) {
            case "xem_ho_so_suc_khoe" -> hoSo(maBN);
            case "xem_ket_qua_xet_nghiem" -> ketQua(maBN);
            case "danh_sach_chuyen_khoa" -> tv.ds("SELECT MaCK, TenCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG' ORDER BY MaCK");
            case "lich_hen_sap_toi" -> traCuu.lichHenSapToi(maBN);
            case "tra_lich_trong" -> traCuu.lichTrongDuLieu(maCK,
                    thamSo.get("ngay") instanceof String s && !s.isBlank() ? LocalDate.parse(s.strip()) : null);
            case "danh_sach_bac_si" -> traCuu.bacSiDuLieu(maCK);
            case "tra_gia_dich_vu" -> traCuu.giaDuLieu(thamSo.get("tu_khoa") instanceof String s ? s : null);
            default -> Map.of("loi", "Không có công cụ " + ten);
        };
        return json.writeValueAsString(kq);
    }

    private Map<String, Object> hoSo(Integer maBN) {
        Map<String, Object> bn = tv.mot("SELECT NgaySinh, GioiTinh, DiUng FROM BenhNhan WHERE MaBN = ?", maBN);
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("tuoi", tuoi(maBN));
        kq.put("gioi_tinh", bn == null ? null : bn.get("GioiTinh"));
        kq.put("di_ung", bn == null || bn.get("DiUng") == null ? "Chưa ghi nhận" : bn.get("DiUng"));
        kq.put("chan_doan_gan_day", tv.ds("""
                SELECT lk.NgayKham AS ngay_kham, ck.TenCK AS chuyen_khoa, hs.ChanDoan AS chan_doan, icd.TenBenh AS benh_icd
                FROM LuotKham lk JOIN HoSoBenhAn hs ON hs.MaLK = lk.MaLK JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK LEFT JOIN BenhICD icd ON icd.MaICD = hs.MaICD
                WHERE lk.MaBN = ? AND lk.TrangThai = 'HOAN_THANH' AND hs.TrangThai = 'HOAN_TAT'
                ORDER BY lk.NgayKham DESC LIMIT 5""", maBN));
        return kq;
    }

    /** Chỉ số theo từng loại: tối đa 3 lần đo gần nhất kèm đánh giá; kết luận CĐHA, nội soi gần đây. */
    private Map<String, Object> ketQua(Integer maBN) {
        List<Map<String, Object>> chiSo = new ArrayList<>();
        for (Map<String, Object> d : hoSoSucKhoe.chiSoTheoLanKham(maBN)) {
            @SuppressWarnings("unchecked")
            List<Map<String, Object>> diem = (List<Map<String, Object>>) d.get("Diem");
            List<Map<String, Object>> gan = new ArrayList<>();
            for (Map<String, Object> p : diem.subList(Math.max(0, diem.size() - 3), diem.size())) {
                Map<String, Object> x = new LinkedHashMap<>();
                x.put("ngay", p.get("NgayKham"));
                x.put("gia_tri", p.get("GiaTri2") == null ? p.get("GiaTri") : p.get("GiaTri") + "/" + p.get("GiaTri2"));
                x.put("danh_gia", danhGia(d, p));
                gan.add(x);
            }
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("chi_so", d.get("Ten"));
            m.put("nhom", d.get("Nhom"));
            m.put("don_vi", d.get("DonVi"));
            m.put("khoang_tham_chieu", khoang(d));
            m.put("cac_lan_do", gan);
            chiSo.add(m);
        }
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("chi_so", chiSo);
        kq.put("ket_luan_cls", ketLuanCls(maBN));
        if (chiSo.isEmpty()) {
            kq.put("ghi_chu", "Hồ sơ chưa có kết quả xét nghiệm, chỉ số nào từ các lần khám đã hoàn tất tại phòng khám");
        }
        return kq;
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
