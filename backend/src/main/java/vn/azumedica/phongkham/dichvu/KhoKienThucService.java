package vn.azumedica.phongkham.dichvu;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicBoolean;

import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;
import org.springframework.transaction.support.TransactionTemplate;

import lombok.extern.slf4j.Slf4j;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.Ollama;
import vn.azumedica.phongkham.chung.PhanTichCamXuc;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * Kho kiến thức y tế cho trợ lý sức khỏe (RAG, UC14.1): tìm các đoạn kiến thức liên quan câu hỏi để mô hình ngôn ngữ trả
 * lời bám theo, hoặc hiện thẳng cho bệnh nhân khi không có mô hình. Tìm theo nghĩa bằng vector nhúng (bge-m3 qua Ollama),
 * cộng điểm trùng từ khóa; Ollama không chạy thì chỉ tìm theo từ khóa (từ đơn và cặp từ, đã bỏ dấu).
 * Quản trị viên thêm, sửa, ngừng các mục (quyền CHATBOT.TRI_THUC); vector được tính lại tự động.
 */
@Slf4j
@Service
public class KhoKienThucService {

    public static final List<String> CHU_DE = List.of("TRIEU_CHUNG", "SO_CUU", "BENH", "XET_NGHIEM", "CHAM_SOC", "PHONG_KHAM");
    private static final double THUONG_TU_KHOA = 0.15;
    private static final double NGUONG_VECTOR = 0.62;
    /** Chỉ giữ các mục cách mục tốt nhất không quá ngần này (bỏ đuôi ít liên quan). */
    private static final double CACH_TOT_NHAT = 0.12;
    private static final double NGUONG_TU_KHOA = 3;
    /** Từ không mang nghĩa, viết CÓ dấu: so trước khi bỏ dấu để "chó", "cắn" không bị nhầm với "cho", "cần". */
    private static final Set<String> TU_BO_QUA = Set.of("tôi", "mình", "bạn", "bị", "là", "và", "có", "không", "thì", "nào",
            "gì", "thế", "cho", "của", "như", "làm", "được", "cần", "nên", "hay", "với", "đã", "đang", "rất", "quá", "còn",
            "em", "anh", "chị", "ơi", "ạ", "nhé", "vậy", "sao", "khi", "nếu", "một", "các", "những", "này", "đó", "ở",
            "phải", "giúp", "hỏi", "muốn", "biết", "nhà", "ra", "vào", "lên", "xuống", "rồi", "đi");

    public record Muc(int maKT, String chuDe, String tieuDe, String noiDung, String tuKhoa, float[] vector) {
    }

    public record KetQua(Muc muc, double diem) {
    }

    public record MucNhap(String chuDe, String tieuDe, String noiDung, String tuKhoa, String nguon) {
    }

    private final Ollama ollama;
    private final TruyVan tv;
    private final TransactionTemplate giaoDich;
    private volatile List<Muc> boNho;
    private final AtomicBoolean dangDongBoNen = new AtomicBoolean();

    public KhoKienThucService(Ollama ollama, TruyVan tv, TransactionTemplate giaoDich) {
        this.ollama = ollama;
        this.tv = tv;
        this.giaoDich = giaoDich;
    }

    // ================= Tìm kiếm =================

    /** Tối đa k mục liên quan nhất (đã lọc theo ngưỡng), điểm cao trước. */
    public List<KetQua> tim(String cau, int k) {
        List<Muc> ds = danhSach();
        if (ds.isEmpty() || cau == null || cau.isBlank()) {
            return List.of();
        }
        Set<String> tuHoi = tu(cau);
        boolean coVector = ds.stream().allMatch(m -> m.vector() != null) && ollama.sanSang();
        Optional<float[]> vHoi = coVector ? ollama.nhung(List.of(cau)).map(v -> v.get(0)) : Optional.empty();
        double[] tuKhoa = ds.stream().mapToDouble(m -> diemTuKhoa(tuHoi, m)).toArray();
        double maxTuKhoa = java.util.Arrays.stream(tuKhoa).max().orElse(0);
        List<KetQua> kq = new ArrayList<>();
        for (int i = 0; i < ds.size(); i++) {
            Muc m = ds.get(i);
            // Độ gần nghĩa cộng thưởng từ khóa (tối đa 0,15 cho mục khớp từ khóa nhất): sửa thứ tự khi các mục gần nghĩa
            // sát nhau, nhưng mục đúng nghĩa mà khác từ (VD không dấu) vẫn không bị trừ điểm
            double diem = vHoi.isPresent()
                    ? cosin(vHoi.get(), m.vector()) + THUONG_TU_KHOA * (maxTuKhoa > 0 ? tuKhoa[i] / maxTuKhoa : 0)
                    : tuKhoa[i];
            if (diem >= (vHoi.isPresent() ? NGUONG_VECTOR : NGUONG_TU_KHOA)) {
                kq.add(new KetQua(m, diem));
            }
        }
        kq.sort(Comparator.comparingDouble(KetQua::diem).reversed());
        if (vHoi.isPresent() && !kq.isEmpty()) {
            double tot = kq.get(0).diem();
            kq.removeIf(x -> x.diem() < tot - CACH_TOT_NHAT);
        }
        return kq.stream().limit(k).toList();
    }

    /** Điểm trùng từ khóa: cặp từ (VD "dau nguc") 3 điểm, từ đơn 1 điểm; trùng ở tiêu đề, từ khóa nhân đôi. */
    static double diemTuKhoa(Set<String> tuHoi, Muc m) {
        Set<String> dau = tu(m.tieuDe() + " " + (m.tuKhoa() == null ? "" : m.tuKhoa()));
        Set<String> than = tu(m.noiDung());
        double d = 0;
        for (String t : tuHoi) {
            double trongSo = t.contains(" ") ? 3 : 1;
            if (dau.contains(t)) {
                d += 2 * trongSo;
            } else if (than.contains(t)) {
                d += trongSo;
            }
        }
        return d;
    }

    /** Từ đơn có nghĩa và cặp từ liền nhau, đã bỏ dấu. */
    static Set<String> tu(String s) {
        String[] goc = s == null ? new String[0] : s.toLowerCase(java.util.Locale.ROOT).split("[^\\p{L}\\p{N}]+");
        String[] w = new String[goc.length];
        for (int i = 0; i < goc.length; i++) {
            w[i] = PhanTichCamXuc.boDau(goc[i]).strip();
        }
        Set<String> kq = new HashSet<>();
        for (int i = 0; i < w.length; i++) {
            if (w[i].isEmpty()) {
                continue;
            }
            if (!TU_BO_QUA.contains(goc[i]) && w[i].length() > 1) {
                kq.add(w[i]);
            }
            if (i + 1 < w.length && !w[i + 1].isEmpty()) {
                kq.add(w[i] + " " + w[i + 1]);
            }
        }
        return kq;
    }

    static double cosin(float[] a, float[] b) {
        if (a.length != b.length) {
            return 0;
        }
        double tich = 0, na = 0, nb = 0;
        for (int i = 0; i < a.length; i++) {
            tich += a[i] * b[i];
            na += a[i] * a[i];
            nb += b[i] * b[i];
        }
        return na == 0 || nb == 0 ? 0 : tich / Math.sqrt(na * nb);
    }

    // ================= Đồng bộ vector =================

    /** Mỗi 5 phút: tính vector cho mục còn thiếu và giữ mô hình trả lời nằm sẵn trong card đồ họa. */
    @Scheduled(initialDelay = 20_000, fixedDelay = 300_000)
    public void dinhKy() {
        try {
            dongBoVector();
            ollama.napSan();
        } catch (RuntimeException e) {
            log.warn("Đồng bộ kho kiến thức lỗi: {}", e.getMessage());
        }
    }

    /** Tính vector cho mục mới, đã sửa hoặc tính bằng mô hình khác; xong nạp lại bộ nhớ. Ollama chưa sẵn sàng thì bỏ qua. */
    public int dongBoVector() {
        if (!ollama.sanSang()) {
            return 0;
        }
        List<Map<String, Object>> can = tv.ds("""
                SELECT MaKT, TieuDe, NoiDung, TuKhoa FROM KienThucYTe
                WHERE TrangThai = 'HOAT_DONG' AND (Vector IS NULL OR MoHinhVector IS NULL OR MoHinhVector <> ?)""",
                ollama.moHinhNhung());
        int da = 0;
        for (int i = 0; i < can.size(); i += 16) {
            List<Map<String, Object>> lo = can.subList(i, Math.min(i + 16, can.size()));
            Optional<List<float[]>> v = ollama.nhung(lo.stream().map(KhoKienThucService::vanBanNhung).toList());
            if (v.isEmpty()) {
                break;
            }
            for (int j = 0; j < lo.size(); j++) {
                luuVector((Integer) lo.get(j).get("MaKT"), v.get().get(j));
                da++;
            }
        }
        if (da > 0) {
            log.info("Kho kiến thức: đã tính vector cho {} mục", da);
            boNho = null;
        }
        return da;
    }

    /**
     * Thêm, sửa, bật lại một mục thì tính vector ngay sau khi giao dịch ghi xong (chạy nền, không bắt quản trị viên chờ),
     * thay vì đợi lượt đồng bộ 5 phút: trong lúc còn mục thiếu vector, tìm kiếm phải lùi về chỉ so từ khóa.
     */
    private void dongBoSauGiaoDich() {
        if (!TransactionSynchronizationManager.isSynchronizationActive()) {
            dongBoNen();
            return;
        }
        TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
            @Override
            public void afterCommit() {
                dongBoNen();
            }
        });
    }

    private void dongBoNen() {
        if (!dangDongBoNen.compareAndSet(false, true)) {
            return;                     // đang có lượt chạy nền; mục nó bỏ sót sẽ được lượt định kỳ 5 phút tính
        }
        CompletableFuture.runAsync(() -> {
            try {
                dongBoVector();
            } catch (RuntimeException e) {
                log.warn("Tính vector ngay sau khi lưu kiến thức lỗi, đợi lượt định kỳ: {}", e.getMessage());
            } finally {
                dangDongBoNen.set(false);
            }
        });
    }

    /** Gọi từ trong lớp (không qua proxy) nên tự mở giao dịch. */
    private void luuVector(Integer maKT, float[] v) {
        giaoDich.executeWithoutResult(s -> tv.capNhat("UPDATE KienThucYTe SET Vector = ?, MoHinhVector = ? WHERE MaKT = ?",
                sangByte(v), ollama.moHinhNhung(), maKT));
    }

    private static String vanBanNhung(Map<String, Object> r) {
        return r.get("TieuDe") + ". " + (r.get("TuKhoa") == null ? "" : r.get("TuKhoa") + ". ") + r.get("NoiDung");
    }

    private List<Muc> danhSach() {
        List<Muc> ds = boNho;
        if (ds == null) {
            String moHinh = ollama.moHinhNhung();
            ds = tv.ds("""
                    SELECT MaKT, ChuDe, TieuDe, NoiDung, TuKhoa, Vector, MoHinhVector FROM KienThucYTe
                    WHERE TrangThai = 'HOAT_DONG' ORDER BY MaKT""").stream()
                    .map(r -> new Muc((Integer) r.get("MaKT"), (String) r.get("ChuDe"), (String) r.get("TieuDe"),
                            (String) r.get("NoiDung"), (String) r.get("TuKhoa"),
                            moHinh.equals(r.get("MoHinhVector")) && r.get("Vector") instanceof byte[] b ? sangFloat(b) : null))
                    .toList();
            boNho = ds;
        }
        return ds;
    }

    static byte[] sangByte(float[] v) {
        ByteBuffer b = ByteBuffer.allocate(v.length * 4).order(ByteOrder.LITTLE_ENDIAN);
        for (float f : v) {
            b.putFloat(f);
        }
        return b.array();
    }

    static float[] sangFloat(byte[] b) {
        ByteBuffer bb = ByteBuffer.wrap(b).order(ByteOrder.LITTLE_ENDIAN);
        float[] v = new float[b.length / 4];
        for (int i = 0; i < v.length; i++) {
            v[i] = bb.getFloat();
        }
        return v;
    }

    // ================= Quản trị (UC12.6) =================

    @Transactional(readOnly = true)
    public List<Map<String, Object>> ds(String chuDe, String tuKhoa) {
        List<Object> ts = new ArrayList<>();
        StringBuilder dk = new StringBuilder("1 = 1");
        if (chuDe != null && !chuDe.isBlank()) {
            dk.append(" AND ChuDe = ?");
            ts.add(chuDe);
        }
        if (tuKhoa != null && !tuKhoa.isBlank()) {
            dk.append(" AND (TieuDe LIKE ? OR NoiDung LIKE ? OR TuKhoa LIKE ?)");
            String k = "%" + tuKhoa.strip() + "%";
            ts.addAll(List.of(k, k, k));
        }
        return tv.ds("""
                SELECT MaKT, ChuDe, TieuDe, NoiDung, TuKhoa, Nguon, TrangThai, NgayCapNhat,
                       (Vector IS NOT NULL AND MoHinhVector = ?) AS CoVector
                FROM KienThucYTe WHERE\s""" + dk + " ORDER BY FIELD(TrangThai, 'HOAT_DONG', 'NGUNG_HOAT_DONG'), ChuDe, TieuDe",
                prepend(ollama.moHinhNhung(), ts));
    }

    @Transactional
    public Integer luu(Integer maKT, MucNhap b, Integer maTK) {
        if (b == null || !CHU_DE.contains(b.chuDe())) {
            throw new LoiNghiepVu("Chọn chủ đề hợp lệ");
        }
        String tieuDe = b.tieuDe() == null ? "" : b.tieuDe().strip();
        String noiDung = b.noiDung() == null ? "" : b.noiDung().strip();
        if (tieuDe.isEmpty() || tieuDe.length() > 200) {
            throw new LoiNghiepVu("Tiêu đề không được trống, tối đa 200 ký tự");
        }
        if (noiDung.length() < 30 || noiDung.length() > 5000) {
            throw new LoiNghiepVu("Nội dung từ 30 đến 5000 ký tự");
        }
        String tuKhoa = rong(b.tuKhoa(), 500, "Từ khóa");
        String nguon = rong(b.nguon(), 255, "Nguồn");
        if (maKT == null) {
            tv.capNhat("""
                    INSERT INTO KienThucYTe (ChuDe, TieuDe, NoiDung, TuKhoa, Nguon, MaTKCapNhat) VALUES (?, ?, ?, ?, ?, ?)""",
                    b.chuDe(), tieuDe, noiDung, tuKhoa, nguon, maTK);
            maKT = ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
        } else if (tv.capNhat("""
                UPDATE KienThucYTe SET ChuDe = ?, TieuDe = ?, NoiDung = ?, TuKhoa = ?, Nguon = ?, MaTKCapNhat = ?,
                       Vector = NULL, MoHinhVector = NULL
                WHERE MaKT = ?""", b.chuDe(), tieuDe, noiDung, tuKhoa, nguon, maTK, maKT) == 0) {
            throw new KhongTimThay("Không tìm thấy mục kiến thức");
        }
        boNho = null;
        dongBoSauGiaoDich();
        return maKT;
    }

    @Transactional
    public void doiTrangThai(Integer maKT, boolean hoatDong, Integer maTK) {
        if (tv.capNhat("UPDATE KienThucYTe SET TrangThai = ?, MaTKCapNhat = ? WHERE MaKT = ?",
                hoatDong ? "HOAT_DONG" : "NGUNG_HOAT_DONG", maTK, maKT) == 0) {
            throw new KhongTimThay("Không tìm thấy mục kiến thức");
        }
        boNho = null;
        dongBoSauGiaoDich();
    }

    public boolean timTheoNghia() {
        return ollama.sanSang() && danhSach().stream().allMatch(m -> m.vector() != null);
    }

    private static String rong(String s, int toiDa, String ten) {
        String t = s == null || s.isBlank() ? null : s.strip();
        if (t != null && t.length() > toiDa) {
            throw new LoiNghiepVu(ten + " tối đa " + toiDa + " ký tự");
        }
        return t;
    }

    private static Object[] prepend(Object dau, List<Object> ds) {
        List<Object> kq = new ArrayList<>(ds.size() + 1);
        kq.add(dau);
        kq.addAll(ds);
        return kq.toArray();
    }
}
