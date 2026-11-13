package vn.vietbac.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.Period;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Pattern;

import org.springframework.stereotype.Service;

import tools.jackson.databind.ObjectMapper;
import vn.vietbac.phongkham.chung.KhongTimThay;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.Ollama;
import vn.vietbac.phongkham.chung.TroLyAI;
import vn.vietbac.phongkham.chung.TroLyLuat;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/**
 * UC14.2: bệnh nhân chọn "Hỏi AI về kết quả này" ở một lần khám đã hoàn tất. Hệ thống gom dữ liệu lượt khám đã bỏ định
 * danh (BR14: không họ tên, SĐT, địa chỉ, CCCD, số thẻ), nhờ Claude tóm tắt dễ hiểu theo ràng buộc BR13. Không có khóa
 * Claude: số liệu tóm tắt bằng mã nguồn (chính xác), mô hình trên máy (Ollama) viết thêm lời khuyên chăm sóc; không có
 * cả hai thì chỉ tóm tắt bằng luật. Câu hỏi tiếp theo đi qua trợ lý sức khỏe trong cùng hội thoại.
 */
@Service
public class TuVanSauKhamService {

    private static final DateTimeFormatter NGAY = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final String LUU_Y = "_Thông tin chỉ mang tính tham khảo, không thay thế chẩn đoán của bác sĩ. "
            + "Không tự đổi thuốc hay liều dùng; có thắc mắc về điều trị hãy hỏi trực tiếp bác sĩ hoặc đặt lịch tái khám._";

    private final TruyVan tv;
    private final NguoiThanService nguoiThan;
    private final TroLySucKhoeService troLy;
    private final TroLyAI ai;
    private final Ollama ollama;
    private final ObjectMapper json;

    public TuVanSauKhamService(TruyVan tv, NguoiThanService nguoiThan, TroLySucKhoeService troLy, TroLyAI ai,
                               Ollama ollama, ObjectMapper json) {
        this.tv = tv;
        this.nguoiThan = nguoiThan;
        this.troLy = troLy;
        this.ai = ai;
        this.ollama = ollama;
        this.json = json;
    }

    /** Giải thích kết quả lượt maLK (của bản thân hoặc người thân) và ghi vào hội thoại trợ lý của hồ sơ đó. */
    public Map<String, Object> giaiThich(NguoiDung nd, Integer maLK) {
        Map<String, Object> lk = tv.mot("""
                SELECT lk.MaLK, lk.MaBN, lk.NgayKham, lk.TrangThai, bs.MaCK, ck.TenCK
                FROM LuotKham lk JOIN NhanVien bs ON bs.MaNV = lk.MaBS LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
                WHERE lk.MaLK = ?""", maLK);
        if (lk == null || !nguoiThan.quanLy(nd).contains((Integer) lk.get("MaBN"))) {
            throw new KhongTimThay("Không tìm thấy hồ sơ khám");
        }
        if (!"HOAN_THANH".equals(lk.get("TrangThai"))) {
            throw new LoiNghiepVu("Lần khám chưa hoàn tất, chưa có kết quả để giải thích");
        }
        Map<String, Object> duLieu = duLieuLuot(lk);
        String cau = "Giải thích kết quả lần khám ngày " + ((LocalDate) lk.get("NgayKham")).format(NGAY);
        TroLyAI.GoiY goiY = goiY(duLieu, (Integer) lk.get("MaCK"));
        String yeuCau = cau + ". Dữ liệu lần khám (đã bỏ thông tin định danh):\n" + json.writeValueAsString(duLieu)
                + "\nHãy tóm tắt bằng ngôn ngữ dễ hiểu: chỉ số nào bình thường, chỉ số nào cần lưu ý và vì sao, kết luận "
                + "chẩn đoán hình ảnh, cách dùng thuốc theo đơn, lời dặn và ngày tái khám. Không đưa chẩn đoán mới, không đề "
                + "xuất đổi thuốc hay liều. Kết thúc bằng lưu ý thông tin chỉ mang tính tham khảo.";
        boolean llm = !ai.batAI() && ollama.sanSang();
        String nguon = ai.batAI() ? "AI" : llm ? "LLM" : "LUAT";
        return troLy.ghiHoiDap(nd, (Integer) lk.get("MaBN"), cau, lichSu -> ai.traLoi(lichSu, yeuCau, (ten, thamSo) -> "{}")
                .map(t -> new TroLyAI.TraLoi(t.noiDung(), goiY))
                .orElseGet(() -> new TroLyAI.TraLoi(llm ? kemLoiKhuyen(duLieu) : tomTatLuat(duLieu), goiY)), nguon);
    }

    private static final Pattern CHU_HAN = Pattern.compile("[\\u3040-\\u30ff\\u4e00-\\u9fff]");
    private static final String CAU_CUOI = "Bạn có thể hỏi tiếp về chế độ ăn uống, sinh hoạt phù hợp với kết quả này.";

    /**
     * Tóm tắt số liệu bằng mã nguồn (không để mô hình chép sai số), rồi nhờ mô hình trên máy viết mục lời khuyên chăm sóc
     * dựa trên chẩn đoán, chỉ số bất thường và lời dặn. Mô hình lỗi hoặc lẫn chữ Hán thì giữ bản tóm tắt bằng luật.
     */
    private String kemLoiKhuyen(Map<String, Object> duLieu) {
        String tomTat = tomTatLuat(duLieu);
        String yeuCau = "Tóm tắt kết quả lần khám (số liệu đã chính xác, đã hiển thị cho bệnh nhân):\n"
                + tomTat.replace(LUU_Y, "").replace(CAU_CUOI, "").strip()
                + "\n\nViết mục **Lời khuyên chăm sóc** gồm 3-6 ý ngắn (mỗi ý một dòng bắt đầu bằng \"- \") về ăn uống, sinh "
                + "hoạt, theo dõi tại nhà và dấu hiệu cần đi khám lại, dựa đúng vào chẩn đoán, chỉ số cần lưu ý và lời dặn ở "
                + "trên. Không nhắc lại số liệu, không đưa chẩn đoán mới, không nêu thuốc mới, không đổi liều thuốc đã kê. "
                + "Viết hoàn toàn bằng tiếng Việt, xưng \"mình\", gọi \"bạn\", chỉ dùng **in đậm** và gạch đầu dòng.";
        List<Map<String, String>> tin = List.of(Map.of("role", "system", "content",
                        "Bạn là trợ lý sức khỏe của Phòng khám Đa khoa Việt Bắc, giải thích kết quả khám cho bệnh nhân."),
                Map.of("role", "user", "content", yeuCau));
        Optional<String> loiKhuyen = ollama.troChuyen(tin).filter(t -> !CHU_HAN.matcher(t).find());
        if (loiKhuyen.isEmpty() || !tomTat.contains(CAU_CUOI)) {
            return tomTat;
        }
        String them = loiKhuyen.get().strip();
        if (!them.startsWith("**")) {
            them = "**Lời khuyên chăm sóc**\n" + them;
        }
        return tomTat.replace(CAU_CUOI, them + "\n\n" + CAU_CUOI);
    }

    /** Dữ liệu lượt khám không kèm định danh: tuổi, giới, chẩn đoán, sinh hiệu, chỉ số, CĐHA, đơn thuốc, lời dặn. */
    Map<String, Object> duLieuLuot(Map<String, Object> lk) {
        Integer maLK = (Integer) lk.get("MaLK");
        Map<String, Object> bn = tv.mot("SELECT NgaySinh, GioiTinh, DiUng FROM BenhNhan WHERE MaBN = ?", lk.get("MaBN"));
        Map<String, Object> hs = tv.mot("""
                SELECT hs.MaHSBA, hs.Mach, hs.HuyetAp, hs.NhietDo, hs.CanNang, hs.ChieuCao, hs.MaICD, icd.TenBenh,
                       hs.ChanDoan, hs.LoiDan, hs.NgayTaiKham
                FROM HoSoBenhAn hs LEFT JOIN BenhICD icd ON icd.MaICD = hs.MaICD WHERE hs.MaLK = ?""", maLK);
        Map<String, Object> d = new LinkedHashMap<>();
        LocalDate ngay = (LocalDate) lk.get("NgayKham");
        d.put("ngay_kham", ngay.format(NGAY));
        d.put("chuyen_khoa", lk.get("TenCK"));
        if (bn != null && bn.get("NgaySinh") instanceof LocalDate ns) {
            d.put("tuoi", Period.between(ns, ngay).getYears());
        }
        d.put("gioi_tinh", bn == null ? null : bn.get("GioiTinh"));
        d.put("di_ung", bn == null ? null : bn.get("DiUng"));
        if (hs != null) {
            d.put("chan_doan", hs.get("ChanDoan"));
            d.put("benh_icd", hs.get("MaICD") == null ? null : hs.get("MaICD") + " " + hs.get("TenBenh"));
            Map<String, Object> sinhHieu = new LinkedHashMap<>();
            for (String k : List.of("Mach", "HuyetAp", "NhietDo", "CanNang", "ChieuCao")) {
                if (hs.get(k) != null) {
                    sinhHieu.put(k, hs.get(k));
                }
            }
            d.put("sinh_hieu", sinhHieu);
            d.put("loi_dan", hs.get("LoiDan"));
            d.put("ngay_tai_kham", hs.get("NgayTaiKham") instanceof LocalDate t ? t.format(NGAY) : null);
            d.put("don_thuoc", tv.ds("""
                    SELECT t.TenThuoc AS ten, t.HamLuong AS ham_luong, ct.SoLuong AS so_luong, ct.LieuDung AS lieu_dung,
                           ct.CachDung AS cach_dung, ct.SoNgayDung AS so_ngay
                    FROM DonThuoc dt JOIN ChiTietDonThuoc ct ON ct.MaDon = dt.MaDon JOIN Thuoc t ON t.MaThuoc = ct.MaThuoc
                    WHERE dt.MaHSBA = ? ORDER BY t.TenThuoc""", hs.get("MaHSBA")));
        }
        d.put("chi_so", tv.ds("""
                SELECT ms.TenChiSo AS ten, k.GiaTri AS gia_tri, ms.DonVi AS don_vi, ms.GioiHanDuoi AS duoi,
                       ms.GioiHanTren AS tren, k.DanhGia AS danh_gia
                FROM PhieuChiDinh p JOIN KetQuaCLS kq ON kq.MaPCD = p.MaPCD JOIN KetQuaChiSo k ON k.MaKQ = kq.MaKQ
                JOIN MauChiSo ms ON ms.MaChiSo = k.MaChiSo
                WHERE p.MaLK = ? AND p.TrangThai = 'CO_KET_QUA' ORDER BY p.MaPCD, ms.ThuTu""", maLK));
        d.put("chan_doan_hinh_anh", tv.ds("""
                SELECT dv.TenDV AS dich_vu, kq.MoTa AS mo_ta, kq.KetLuan AS ket_luan
                FROM PhieuChiDinh p JOIN KetQuaCLS kq ON kq.MaPCD = p.MaPCD JOIN DichVu dv ON dv.MaDV = p.MaDV
                WHERE p.MaLK = ? AND p.TrangThai = 'CO_KET_QUA' AND dv.LoaiDV IN ('CDHA', 'NOI_SOI')""", maLK));
        return d;
    }

    /** Có chỉ số bất thường: nên khám lại sớm; có hẹn tái khám: gợi ý đặt lịch đúng chuyên khoa (UC14.2 6a). */
    private static TroLyAI.GoiY goiY(Map<String, Object> d, Integer maCK) {
        long batThuong = dsChiSo(d).stream().filter(c -> !"BINH_THUONG".equals(c.get("danh_gia"))).count();
        String lyDo = d.get("ngay_tai_kham") != null ? "Hẹn tái khám ngày " + d.get("ngay_tai_kham")
                : batThuong > 0 ? batThuong + " chỉ số ngoài khoảng bình thường" : "Kết quả lần khám";
        // TU_CHAM_SOC không hiện nút đặt lịch: có hẹn tái khám thì dùng THEO_DOI để bệnh nhân đặt lịch ngay
        String mucDo = batThuong > 0 ? "KHAM_SOM" : d.get("ngay_tai_kham") != null ? "THEO_DOI" : "TU_CHAM_SOC";
        return new TroLyAI.GoiY(mucDo, maCK, lyDo);
    }

    /** Tóm tắt bằng luật khi không có Claude: luôn trả lời được, không suy diễn ngoài dữ liệu. */
    static String tomTatLuat(Map<String, Object> d) {
        StringBuilder sb = new StringBuilder("**Kết quả lần khám ngày " + d.get("ngay_kham")
                + (d.get("chuyen_khoa") != null ? " – " + d.get("chuyen_khoa") : "") + "**\n\n");
        if (d.get("chan_doan") != null || d.get("benh_icd") != null) {
            sb.append("**Chẩn đoán của bác sĩ:** ").append(d.get("chan_doan") != null ? d.get("chan_doan") : d.get("benh_icd"))
                    .append("\n\n");
        }
        List<String> canLuuY = new ArrayList<>();
        List<String> binhThuong = new ArrayList<>();
        for (Map<String, Object> c : dsChiSo(d)) {
            String dg = (String) c.get("danh_gia");
            String giaTri = so(c.get("gia_tri")) + (c.get("don_vi") == null ? "" : " " + c.get("don_vi"));
            if ("BINH_THUONG".equals(dg)) {
                binhThuong.add(c.get("ten") + " " + giaTri);
            } else {
                canLuuY.add("**" + c.get("ten") + ": " + giaTri + "** (" + ("CAO".equals(dg) ? "cao" : "thấp")
                        + ", tham chiếu " + so(c.get("duoi")) + "–" + so(c.get("tren")) + ") – "
                        + TroLyLuat.giaiThich((String) c.get("ten"), dg));
            }
        }
        if (!canLuuY.isEmpty()) {
            sb.append("**Chỉ số cần lưu ý**\n").append(TroLyLuat.dong(canLuuY)).append('\n');
        }
        if (!binhThuong.isEmpty()) {
            sb.append("**Trong giới hạn bình thường:** ").append(String.join("; ", binhThuong)).append("\n\n");
        }
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> cdha = (List<Map<String, Object>>) d.getOrDefault("chan_doan_hinh_anh", List.of());
        if (!cdha.isEmpty()) {
            sb.append("**Chẩn đoán hình ảnh, nội soi**\n");
            cdha.forEach(c -> sb.append("- ").append(c.get("dich_vu")).append(": ")
                    .append(c.get("ket_luan") != null ? c.get("ket_luan") : c.get("mo_ta")).append('\n'));
            sb.append('\n');
        }
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> don = (List<Map<String, Object>>) d.getOrDefault("don_thuoc", List.of());
        if (!don.isEmpty()) {
            sb.append("**Thuốc bác sĩ kê** (dùng đúng theo đơn)\n");
            don.forEach(t -> sb.append("- ").append(t.get("ten")).append(t.get("ham_luong") != null ? " " + t.get("ham_luong") : "")
                    .append(": ").append(t.get("lieu_dung")).append(t.get("cach_dung") != null ? ", " + t.get("cach_dung") : "")
                    .append(t.get("so_ngay") != null ? " – " + t.get("so_ngay") + " ngày" : "").append('\n'));
            sb.append('\n');
        }
        if (d.get("loi_dan") != null) {
            sb.append("**Lời dặn của bác sĩ:** ").append(d.get("loi_dan")).append("\n\n");
        }
        if (d.get("ngay_tai_kham") != null) {
            sb.append("**Tái khám:** ngày ").append(d.get("ngay_tai_kham"))
                    .append(". Bạn có thể đặt lịch ngay bằng nút bên dưới.\n\n");
        }
        if (canLuuY.isEmpty() && binhThuong.isEmpty() && cdha.isEmpty() && don.isEmpty()) {
            sb.append("Lần khám này không có chỉ số xét nghiệm hay đơn thuốc để giải thích.\n\n");
        }
        sb.append("Bạn có thể hỏi tiếp về chế độ ăn uống, sinh hoạt phù hợp với kết quả này.\n\n").append(LUU_Y);
        return sb.toString();
    }

    @SuppressWarnings("unchecked")
    private static List<Map<String, Object>> dsChiSo(Map<String, Object> d) {
        return (List<Map<String, Object>>) d.getOrDefault("chi_so", List.of());
    }

    private static String so(Object o) {
        return o instanceof BigDecimal b ? b.stripTrailingZeros().toPlainString().replace('.', ',') : String.valueOf(o);
    }
}
