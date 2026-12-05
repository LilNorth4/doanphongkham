package vn.azumedica.phongkham.dichvu;

import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;
import tools.jackson.databind.ObjectMapper;
import vn.azumedica.phongkham.chung.PhanTichAI;
import vn.azumedica.phongkham.chung.PhanTichCamXuc;
import vn.azumedica.phongkham.chung.TruyVan;
import static vn.azumedica.phongkham.dichvu.DanhGiaService.*;

/**
 * UC13.3, UC15.8: phân tích nội dung đánh giá, góp ý (Claude, dự phòng luật từ khóa) và báo cáo đánh giá cho quản trị viên.
 * Tách khỏi DanhGiaService (bệnh nhân gửi đánh giá, lời mời đánh giá).
 */
@Service
public class BaoCaoDanhGiaService {

    private final ThongBaoService thongBao;
    private final TruyVan tv;
    private final ObjectMapper json;
    private final PhanTichAI ai;
    private final DanhGiaService danhGia;
    private final TransactionTemplate tx;

    public BaoCaoDanhGiaService(ThongBaoService thongBao, TruyVan tv, ObjectMapper json, PhanTichAI ai,
                                DanhGiaService danhGia, TransactionTemplate tx) {
        this.tx = tx;
        this.thongBao = thongBao;
        this.tv = tv;
        this.json = json;
        this.ai = ai;
        this.danhGia = danhGia;
    }

    /**
     * UC15.8: phân tích các đánh giá và phiếu góp ý chưa phân tích bằng AI (PhanTichAI: Claude hoặc mô hình trên máy
     * chủ); không có AI hoặc gọi lỗi thì dùng luật từ khóa (PhanTichCamXuc). Nội dung tiêu cực mức nghiêm trọng cao được báo cho quản trị viên.
     * Tác vụ nền mỗi giờ: phân tích hết, không giới hạn thời gian.
     */
    public int phanTich() {
        return phanTich(null).soLuong();
    }

    /** Bấm "Phân tích ngay": mỗi lần tối đa bấy nhiêu giây để người bấm không phải chờ, phần còn lại để tác vụ nền. */
    static final Duration NGAN_SACH_PHAN_TICH_NGAY = Duration.ofSeconds(20);

    public record KetQuaPhanTich(int soLuong, long conLai) {
    }

    /** Thời gian còn lại đến hạn (ít nhất 3 giây cho một lượt gọi AI); không có hạn thì null (chờ mặc định). */
    private static Duration conLai(LocalDateTime han) {
        if (han == null) {
            return null;
        }
        Duration d = Duration.between(LocalDateTime.now(), han);
        return d.compareTo(Duration.ofSeconds(3)) < 0 ? Duration.ofSeconds(3) : d;
    }

    /** Phân tích ngay theo yêu cầu của quản trị viên, mới nhất trước, trong giới hạn thời gian. */
    public KetQuaPhanTich phanTichNgay() {
        return phanTich(NGAN_SACH_PHAN_TICH_NGAY);
    }

    /**
     * Không dùng transaction chung: mỗi đánh giá, phiếu ghi kết quả ngay khi phân tích xong, không giữ khóa CSDL trong
     * lúc chờ AI (mỗi lượt gọi mô hình trên máy chủ có thể mất vài chục giây). nganSach null là không giới hạn.
     * AI lỗi hoặc quá hạn một lần (VD Ollama đang nạp mô hình) thì phần còn lại của lượt này dùng luật từ khóa luôn,
     * không chờ AI từng bản ghi: một lần treo không ngốn hết thời gian của cả lượt.
     */
    private KetQuaPhanTich phanTich(Duration nganSach) {
        LocalDateTime han = nganSach == null ? null : LocalDateTime.now().plus(nganSach);
        int n = 0;
        boolean aiHong = false;
        for (Map<String, Object> d : tv.ds("SELECT * FROM DanhGia WHERE TrangThaiPhanTich = 'CHUA_PHAN_TICH' ORDER BY ThoiGian DESC")) {
            if (han != null && LocalDateTime.now().isAfter(han)) {
                break;
            }
            List<Integer> sao = new ArrayList<>();
            if (d.get("DiemBacSi") != null) {
                sao.add(((Number) d.get("DiemBacSi")).intValue());
            }
            TIEU_CHI.keySet().forEach(c -> {
                if (d.get(c) != null) {
                    sao.add(((Number) d.get(c)).intValue());
                }
            });
            Double tb = sao.isEmpty() ? null : sao.stream().mapToInt(Integer::intValue).average().orElse(3);
            String vb = java.util.stream.Stream.of(chuoi(d.get("NhanXetBacSi")).strip(), chuoi(d.get("NhanXetDichVu")).strip())
                    .filter(s -> !s.isEmpty()).collect(java.util.stream.Collectors.joining(". "));
            // Chỉ chấm sao, không viết nhận xét: số sao đã đủ, không cần gọi AI
            Optional<PhanTichCamXuc.KetQua> tuAI = aiHong || vb.isEmpty() ? Optional.empty()
                    : ai.phanTich(d.get("MaLK") == null ? "Đánh giá tự do" : "Đánh giá sau khám", vb, tb, conLai(han));
            aiHong = aiHong || (!vb.isEmpty() && tuAI.isEmpty());
            PhanTichCamXuc.KetQua kq = tuAI.orElseGet(() -> PhanTichCamXuc.phanTich(vb, tb, null));
            List<String> chuDe = new ArrayList<>(kq.chuDe());
            // Tiêu chí bị chấm thấp (≤ 2) hoặc rất cao (5) cũng là chủ đề được nhắc tới
            themChuDeTheoDiem(d, chuDe);
            tx.executeWithoutResult(t -> luuDanhGia(d, kq, chuDe, vb));
            n++;
        }
        for (Map<String, Object> g : tv.ds(
                "SELECT * FROM PhieuGopY WHERE TrangThaiPhanTich = 'CHUA_PHAN_TICH' ORDER BY ThoiDiemGui DESC")) {
            if (han != null && LocalDateTime.now().isAfter(han)) {
                break;
            }
            String vb = g.get("ChuDe") + ". " + g.get("NoiDung");
            Optional<PhanTichCamXuc.KetQua> tuAI = aiHong ? Optional.empty()
                    : ai.phanTich("KHIEU_NAI".equals(g.get("Loai")) ? "Khiếu nại" : "Góp ý", vb, null, conLai(han));
            aiHong = aiHong || tuAI.isEmpty();
            PhanTichCamXuc.KetQua kq = tuAI.orElseGet(() -> PhanTichCamXuc.phanTich(vb, null, "KHIEU_NAI".equals(g.get("Loai")) ? "TIEU_CUC" : null));
            tx.executeWithoutResult(t -> luuGopY(g, kq));
            n++;
        }
        long conLai = tv.dem("""
                SELECT (SELECT COUNT(*) FROM DanhGia WHERE TrangThaiPhanTich = 'CHUA_PHAN_TICH')
                     + (SELECT COUNT(*) FROM PhieuGopY WHERE TrangThaiPhanTich = 'CHUA_PHAN_TICH')""");
        return new KetQuaPhanTich(n, conLai);
    }

    /** Ghi kết quả phân tích một đánh giá (transaction ngắn riêng); tiêu cực mức cao thì báo quản trị viên. */
    private void luuDanhGia(Map<String, Object> d, PhanTichCamXuc.KetQua kq, List<String> chuDe, String vb) {
        tv.capNhat("""
                UPDATE DanhGia SET TrangThaiPhanTich = 'DA_PHAN_TICH', CamXuc = ?, ChuDe = CAST(? AS JSON), MucDoNghiemTrong = ?
                WHERE MaDG = ?""", kq.camXuc(), viet(chuDe), kq.mucDo(), d.get("MaDG"));
        if ("CAO".equals(kq.mucDo())) {
            Map<String, Object> lk = d.get("MaLK") == null ? null : tv.mot("""
                    SELECT lk.MaLichHen, bs.HoTen FROM LuotKham lk JOIN NhanVien bs ON bs.MaNV = lk.MaBS WHERE lk.MaLK = ?""",
                    d.get("MaLK"));
            thongBao.vaiTro("QUAN_TRI", "CANH_BAO", "Đánh giá tiêu cực mức cao",
                    (lk == null ? "Đánh giá tự do" : "Lượt " + lk.get("MaLichHen") + " (" + lk.get("HoTen") + ")") + ": "
                            + tomTat(vb), "DANH_GIA_BAO_CAO", (Integer) d.get("MaDG"));
        }
    }

    /** Ghi kết quả phân tích một phiếu góp ý (transaction ngắn riêng); nghiêm trọng mức cao thì báo quản trị viên. */
    private void luuGopY(Map<String, Object> g, PhanTichCamXuc.KetQua kq) {
        tv.capNhat("""
                UPDATE PhieuGopY SET TrangThaiPhanTich = 'DA_PHAN_TICH', CamXuc = ?, MucDoNghiemTrong = ? WHERE MaPhieu = ?""",
                kq.camXuc(), kq.mucDo(), g.get("MaPhieu"));
        if ("CAO".equals(kq.mucDo())) {
            thongBao.vaiTro("QUAN_TRI", "CANH_BAO", "Phiếu " + g.get("MaSoPhieu") + " nghiêm trọng mức cao",
                    g.get("ChuDe") + ": " + tomTat(chuoi(g.get("NoiDung"))), "PHIEU_GOP_Y", (Integer) g.get("MaPhieu"));
        }
    }

    @Transactional(readOnly = true)
    public Map<String, Object> baoCao(LocalDate tu, LocalDate den, Integer maCK, Integer maBS) {
        List<Object> ts = new ArrayList<>();
        String dk = dieuKien(tu, den, maCK, maBS, ts);
        Map<String, Object> kq = new LinkedHashMap<>();
        Map<String, Object> tong = tv.mot("""
                SELECT COUNT(*) AS SoDanhGia, ROUND(AVG(dg.DiemBacSi), 2) AS DiemBacSi,
                       ROUND(AVG(dg.DiemThoiGianCho), 2) AS DiemThoiGianCho, ROUND(AVG(dg.DiemThuTucTiepDon), 2) AS DiemThuTucTiepDon,
                       ROUND(AVG(dg.DiemThaiDoNhanVien), 2) AS DiemThaiDoNhanVien, ROUND(AVG(dg.DiemCoSoVatChat), 2) AS DiemCoSoVatChat,
                       ROUND(AVG(dg.DiemDichVuCLS), 2) AS DiemDichVuCLS, ROUND(AVG(dg.DiemChiPhi), 2) AS DiemChiPhi,
                       COALESCE(SUM(dg.CamXuc = 'TICH_CUC'), 0) AS TichCuc, COALESCE(SUM(dg.CamXuc = 'TRUNG_TINH'), 0) AS TrungTinh,
                       COALESCE(SUM(dg.CamXuc = 'TIEU_CUC'), 0) AS TieuCuc,
                       COALESCE(SUM(dg.TrangThaiPhanTich = 'CHUA_PHAN_TICH'), 0) AS ChuaPhanTich
                FROM DanhGia dg LEFT JOIN NhanVien bs ON bs.MaNV = dg.MaBS WHERE\s""" + dk, ts.toArray());
        kq.put("TongQuan", tong);
        kq.put("TheoThang", tv.ds("""
                SELECT DATE_FORMAT(dg.ThoiGian, '%Y-%m') AS Thang, COUNT(*) AS SoDanhGia, ROUND(AVG(dg.DiemBacSi), 2) AS DiemBacSi,
                       ROUND(AVG((COALESCE(dg.DiemThoiGianCho, 0) + COALESCE(dg.DiemThuTucTiepDon, 0) + COALESCE(dg.DiemThaiDoNhanVien, 0)
                                  + COALESCE(dg.DiemCoSoVatChat, 0) + COALESCE(dg.DiemDichVuCLS, 0) + COALESCE(dg.DiemChiPhi, 0))
                                 / NULLIF((dg.DiemThoiGianCho IS NOT NULL) + (dg.DiemThuTucTiepDon IS NOT NULL)
                                  + (dg.DiemThaiDoNhanVien IS NOT NULL) + (dg.DiemCoSoVatChat IS NOT NULL)
                                  + (dg.DiemDichVuCLS IS NOT NULL) + (dg.DiemChiPhi IS NOT NULL), 0)), 2) AS DiemDichVu,
                       COALESCE(SUM(dg.CamXuc = 'TICH_CUC'), 0) AS TichCuc, COALESCE(SUM(dg.CamXuc = 'TIEU_CUC'), 0) AS TieuCuc
                FROM DanhGia dg LEFT JOIN NhanVien bs ON bs.MaNV = dg.MaBS WHERE\s""" + dk + " GROUP BY Thang ORDER BY Thang",
                ts.toArray()));
        // Cảm xúc của từng chủ đề lấy theo điểm tiêu chí tương ứng nếu có chấm (VD khen bác sĩ nhưng chê thời gian chờ),
        // không thì theo cảm xúc chung của đánh giá
        String diem = "(CASE jt.Ma WHEN 'THOI_GIAN_CHO' THEN dg.DiemThoiGianCho WHEN 'THU_TUC' THEN dg.DiemThuTucTiepDon"
                + " WHEN 'THAI_DO' THEN dg.DiemThaiDoNhanVien WHEN 'CO_SO_VAT_CHAT' THEN dg.DiemCoSoVatChat"
                + " WHEN 'CHI_PHI' THEN dg.DiemChiPhi WHEN 'CHUYEN_MON' THEN dg.DiemBacSi END)";
        List<Map<String, Object>> chuDe = tv.ds("""
                SELECT t.ChuDe, COALESCE(SUM(t.CamXuc = 'TICH_CUC'), 0) AS TichCuc,
                       COALESCE(SUM(t.CamXuc = 'TRUNG_TINH'), 0) AS TrungTinh, COALESCE(SUM(t.CamXuc = 'TIEU_CUC'), 0) AS TieuCuc
                FROM (SELECT jt.Ma AS ChuDe, CASE WHEN\s""" + diem + " IS NULL THEN dg.CamXuc WHEN " + diem
                + " <= 2 THEN 'TIEU_CUC' WHEN " + diem + " = 3 THEN 'TRUNG_TINH' ELSE 'TICH_CUC' END AS CamXuc"
                + " FROM DanhGia dg JOIN JSON_TABLE(dg.ChuDe, '$[*]' COLUMNS (Ma VARCHAR(30) PATH '$')) jt"
                + " LEFT JOIN NhanVien bs ON bs.MaNV = dg.MaBS WHERE " + dk + ") t GROUP BY t.ChuDe ORDER BY COUNT(*) DESC",
                ts.toArray());
        kq.put("ChuDe", chuDe);
        kq.put("PhanTichAI", ai.batAI());
        kq.put("PhanTichNguon", ai.nguon());
        // Xếp hạng nhân viên: điểm bác sĩ của đánh giá sau khám và điểm từng lễ tân, bác sĩ trong đánh giá tự do
        List<Object> tsNV = new ArrayList<>(List.of(tu.atStartOfDay(), den.plusDays(1).atStartOfDay()));
        StringBuilder dkNV = new StringBuilder();
        if (maCK != null) {
            dkNV.append(" AND nv.MaCK = ?");
            tsNV.add(maCK);
        }
        if (maBS != null) {
            dkNV.append(" AND nv.MaNV = ?");
            tsNV.add(maBS);
        }
        kq.put("BacSi", tv.ds("""
                SELECT nv.MaNV, nv.HoTen, nv.LoaiNhanVien, nv.Khoa, ck.TenCK, COUNT(*) AS SoDanhGia, ROUND(AVG(x.Diem), 2) AS DiemBacSi,
                       COALESCE(SUM(x.TieuCuc), 0) AS TieuCuc
                FROM (SELECT dg.MaBS AS MaNV, dg.DiemBacSi AS Diem, dg.CamXuc = 'TIEU_CUC' AS TieuCuc, dg.ThoiGian
                      FROM DanhGia dg WHERE dg.DiemBacSi IS NOT NULL
                      UNION ALL
                      SELECT d.MaNV, d.Diem, d.Diem <= 2, dg.ThoiGian FROM DanhGiaNhanVien d JOIN DanhGia dg ON dg.MaDG = d.MaDG) x
                JOIN NhanVien nv ON nv.MaNV = x.MaNV LEFT JOIN ChuyenKhoa ck ON ck.MaCK = nv.MaCK
                WHERE x.ThoiGian >= ? AND x.ThoiGian < ?""" + dkNV
                + " GROUP BY nv.MaNV, nv.HoTen, nv.LoaiNhanVien, nv.Khoa, ck.TenCK ORDER BY DiemBacSi DESC, SoDanhGia DESC",
                tsNV.toArray()));
        kq.put("TongHop", tongHop(tong, chuDe));
        return kq;
    }

    /** Danh sách đánh giá theo bộ lọc của báo cáo, thêm chủ đề và cảm xúc (UC13.3 bước 5). */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> ds(LocalDate tu, LocalDate den, Integer maCK, Integer maBS, String chuDe, String camXuc) {
        List<Object> ts = new ArrayList<>();
        StringBuilder dk = new StringBuilder(dieuKien(tu, den, maCK, maBS, ts));
        if (chuDe != null && !chuDe.isBlank()) {
            dk.append(" AND JSON_CONTAINS(dg.ChuDe, JSON_QUOTE(?))");
            ts.add(chuDe);
        }
        if (camXuc != null && !camXuc.isBlank()) {
            dk.append(" AND dg.CamXuc = ?");
            ts.add(camXuc);
        }
        List<Map<String, Object>> ds = tv.ds("""
                SELECT dg.*, lk.MaLichHen, lk.NgayKham, bs.HoTen AS BacSi, ck.TenCK, bn.HoTen AS BenhNhan, bn.MaTK AS MaTKBenhNhan
                FROM DanhGia dg LEFT JOIN LuotKham lk ON lk.MaLK = dg.MaLK LEFT JOIN NhanVien bs ON bs.MaNV = dg.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK JOIN BenhNhan bn ON bn.MaBN = dg.MaBN
                WHERE\s""" + dk + " ORDER BY dg.ThoiGian DESC LIMIT 500", ts.toArray());
        ds.forEach(danhGia::kemAnh);
        return ds;
    }

    private static void themChuDeTheoDiem(Map<String, Object> d, List<String> chuDe) {
        Map<String, String> theoCot = Map.of("DiemThoiGianCho", "THOI_GIAN_CHO", "DiemThuTucTiepDon", "THU_TUC",
                "DiemThaiDoNhanVien", "THAI_DO", "DiemCoSoVatChat", "CO_SO_VAT_CHAT", "DiemChiPhi", "CHI_PHI");
        theoCot.forEach((cot, ma) -> {
            Object v = d.get(cot);
            if (v != null && ((Number) v).intValue() <= 2 && !chuDe.contains(ma)) {
                chuDe.add(ma);
            }
        });
        Object bs = d.get("DiemBacSi");
        if (bs != null && ((Number) bs).intValue() <= 2 && !chuDe.contains("CHUYEN_MON")) {
            chuDe.add("CHUYEN_MON");
        }
    }

    private static String dieuKien(LocalDate tu, LocalDate den, Integer maCK, Integer maBS, List<Object> ts) {
        StringBuilder dk = new StringBuilder("dg.ThoiGian >= ? AND dg.ThoiGian < ?");
        ts.add(tu.atStartOfDay());
        ts.add(den.plusDays(1).atStartOfDay());
        // Lọc theo chuyên khoa / bác sĩ: bác sĩ của lượt khám, hoặc nhân viên được chấm trong đánh giá tự do
        if (maCK != null) {
            dk.append(" AND (bs.MaCK = ? OR EXISTS (SELECT 1 FROM DanhGiaNhanVien x JOIN NhanVien n ON n.MaNV = x.MaNV"
                    + " WHERE x.MaDG = dg.MaDG AND n.MaCK = ?))");
            ts.add(maCK);
            ts.add(maCK);
        }
        if (maBS != null) {
            dk.append(" AND (dg.MaBS = ? OR EXISTS (SELECT 1 FROM DanhGiaNhanVien x WHERE x.MaDG = dg.MaDG AND x.MaNV = ?))");
            ts.add(maBS);
            ts.add(maBS);
        }
        return dk.toString();
    }

    /**
     * Đoạn tổng hợp điểm mạnh và vấn đề cần cải thiện (UC13.3 bước 4) dựng từ số liệu đã phân tích;
     * dưới 5 đánh giá trong kỳ thì không tổng hợp (4a).
     */
    private Map<String, Object> tongHop(Map<String, Object> tong, List<Map<String, Object>> chuDe) {
        long so = ((Number) tong.get("SoDanhGia")).longValue();
        if (so < TOI_THIEU_TONG_HOP) {
            return Map.of("CoTongHop", false, "LyDo", "Cần ít nhất " + TOI_THIEU_TONG_HOP + " đánh giá trong kỳ để tổng hợp");
        }
        Map<String, Double> diem = new LinkedHashMap<>();
        if (tong.get("DiemBacSi") != null) {
            diem.put("Chuyên môn và thái độ của bác sĩ", ((Number) tong.get("DiemBacSi")).doubleValue());
        }
        TIEU_CHI.forEach((cot, ten) -> {
            if (tong.get(cot) != null) {
                diem.put(ten, ((Number) tong.get(cot)).doubleValue());
            }
        });
        List<String> manh = new ArrayList<>(), yeu = new ArrayList<>();
        diem.entrySet().stream().filter(e -> e.getValue() >= 4.0)
                .sorted(Map.Entry.<String, Double>comparingByValue().reversed()).limit(3)
                .forEach(e -> manh.add(e.getKey() + " được chấm cao (" + so1(e.getValue()) + "/5)"));
        diem.entrySet().stream().filter(e -> e.getValue() < 3.5).sorted(Map.Entry.comparingByValue()).limit(3)
                .forEach(e -> yeu.add(e.getKey() + " còn thấp (" + so1(e.getValue()) + "/5)"));
        Comparator<Map<String, Object>> theo = Comparator.comparingLong(m -> ((Number) m.get("TichCuc")).longValue());
        chuDe.stream().filter(m -> ((Number) m.get("TichCuc")).longValue() > ((Number) m.get("TieuCuc")).longValue())
                .sorted(theo.reversed()).limit(2)
                .forEach(m -> manh.add("Bệnh nhân khen về " + TEN_CHU_DE.getOrDefault(m.get("ChuDe"), chuoi(m.get("ChuDe")))
                        + " (" + m.get("TichCuc") + " lượt tích cực)"));
        chuDe.stream().filter(m -> ((Number) m.get("TieuCuc")).longValue() > 0)
                .sorted(Comparator.comparingLong((Map<String, Object> m) -> ((Number) m.get("TieuCuc")).longValue()).reversed())
                .limit(2)
                .forEach(m -> yeu.add("Phàn nàn về " + TEN_CHU_DE.getOrDefault(m.get("ChuDe"), chuoi(m.get("ChuDe")))
                        + " (" + m.get("TieuCuc") + " lượt tiêu cực)"));
        long tc = ((Number) tong.get("TichCuc")).longValue(), tieu = ((Number) tong.get("TieuCuc")).longValue();
        String moDau = "Trong kỳ có " + so + " đánh giá, " + Math.round(tc * 100.0 / so) + "% tích cực và "
                + Math.round(tieu * 100.0 / so) + "% tiêu cực.";
        return Map.of("CoTongHop", true, "MoDau", moDau, "DiemManh", manh, "CanCaiThien", yeu);
    }

    private String viet(List<String> ds) {
        try {
            return json.writeValueAsString(ds);
        } catch (Exception e) {
            return "[]";
        }
    }
}
