package vn.vietbac.phongkham.dichvu;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.Period;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;

import tools.jackson.databind.ObjectMapper;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.LoiNghiepVu;
import vn.vietbac.phongkham.chung.Ollama;
import vn.vietbac.phongkham.chung.PhanTichCamXuc;
import vn.vietbac.phongkham.chung.TroLyAI;
import vn.vietbac.phongkham.chung.TroLyLuat;
import vn.vietbac.phongkham.chung.TruyVan;
import vn.vietbac.phongkham.xacthuc.NguoiDung;

/**
 * UC14.1 – trợ lý sức khỏe cho bệnh nhân: nhận biết triệu chứng, gợi ý sơ cứu, bệnh có thể gặp, chuyên khoa nên khám;
 * đọc kết quả xét nghiệm, chỉ số sinh hiệu của hồ sơ (bản thân hoặc người thân đã liên kết, BR34) và hướng dẫn chăm sóc.
 * Mỗi câu hỏi được tìm trong kho kiến thức (RAG). Người trả lời theo thứ tự: Claude (có khóa API) → mô hình mở chạy trên
 * máy chủ qua Ollama → luật kèm đoạn kiến thức tìm được. Dấu hiệu cấp cứu và chuyên khoa gợi ý luôn được kiểm tra bằng
 * luật để mức khẩn không bao giờ thấp hơn. Hội thoại lưu trong HoiThoai (CHATBOT) / TinNhan.
 */
@Service
public class TroLySucKhoeService {

    private static final int DO_DAI_TOI_DA = 2000;
    private static final int SO_TIN_LICH_SU = 20;
    private static final DateTimeFormatter NGAY = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final String LUU_Y = "_Thông tin chỉ mang tính tham khảo, không thay thế chẩn đoán của bác sĩ._";

    private final NguoiThanService nguoiThan;
    private final HoSoSucKhoeService hoSoSucKhoe;
    private final TroLyAI ai;
    private final TruyVan tv;
    private final DongHo dongHo;
    private final ObjectMapper json;
    private final TransactionTemplate giaoDich;
    private final KhoKienThucService kho;
    private final Ollama ollama;
    private final TroLyThongTinPhongKham thongTinPk;
    private final TroLyTraCuu traCuu;

    public TroLySucKhoeService(NguoiThanService nguoiThan, HoSoSucKhoeService hoSoSucKhoe, TroLyAI ai, TruyVan tv,
                               DongHo dongHo, ObjectMapper json, TransactionTemplate giaoDich, KhoKienThucService kho,
                               Ollama ollama, TroLyThongTinPhongKham thongTinPk, TroLyTraCuu traCuu) {
        this.thongTinPk = thongTinPk;
        this.traCuu = traCuu;
        this.kho = kho;
        this.ollama = ollama;
        this.nguoiThan = nguoiThan;
        this.hoSoSucKhoe = hoSoSucKhoe;
        this.ai = ai;
        this.tv = tv;
        this.dongHo = dongHo;
        this.json = json;
        this.giaoDich = giaoDich;
    }

    // ================= Hội thoại =================

    /** Hội thoại gần nhất của hồ sơ đang chọn (chưa có thì rỗng), danh sách hồ sơ được hỏi và chế độ trả lời. */
    @Transactional(readOnly = true)
    public Map<String, Object> hoiThoai(NguoiDung nd, Integer maBN) {
        Integer bn = nguoiThan.chon(nd, maBN);
        Integer maHT = hoiThoaiGanNhat(nd.maTK(), bn);
        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("MaHT", maHT);
        kq.put("MaBN", bn);
        kq.put("CheDo", ai.batAI() ? "AI" : ollama.sanSang() ? "LLM" : "LUAT");
        kq.put("MoHinh", ai.batAI() ? null : ollama.sanSang() ? ollama.moHinh() : null);
        kq.put("HoSo", dsHoSo(nd));
        kq.put("TinNhan", maHT == null ? List.of() : tinNhan(maHT));
        return kq;
    }

    /** Bắt đầu cuộc trò chuyện mới (cuộc cũ vẫn lưu). */
    @Transactional
    public Map<String, Object> moi(NguoiDung nd, Integer maBN) {
        Integer bn = nguoiThan.chon(nd, maBN);
        taoHoiThoai(nd.maTK(), bn);
        return hoiThoai(nd, bn);
    }

    private record ChuanBi(Integer maHT, List<TroLyAI.Luot> lichSu) {
    }

    /**
     * Không bọc cả hàm trong một giao dịch: lời gọi Claude có thể mất vài giây, nên lưu câu hỏi và lưu câu trả lời là hai
     * giao dịch ngắn riêng (LAST_INSERT_ID cần cùng kết nối với câu INSERT).
     */
    public Map<String, Object> gui(NguoiDung nd, Integer maBN, String noiDung) {
        String cau = noiDung == null ? "" : noiDung.strip();
        if (cau.isEmpty()) {
            throw new LoiNghiepVu("Vui lòng nhập câu hỏi");
        }
        if (cau.length() > DO_DAI_TOI_DA) {
            throw new LoiNghiepVu("Câu hỏi tối đa " + DO_DAI_TOI_DA + " ký tự");
        }
        Integer bn = nguoiThan.chon(nd, maBN);
        ChuanBi cb = giaoDich.execute(s -> {
            Integer ht = Optional.ofNullable(hoiThoaiGanNhat(nd.maTK(), bn)).orElseGet(() -> taoHoiThoai(nd.maTK(), bn));
            List<TroLyAI.Luot> ls = lichSu(ht);
            luu(ht, "NGUOI_DUNG", cau, null);
            return new ChuanBi(ht, ls);
        });
        Integer maHT = cb.maHT();
        List<TroLyAI.Luot> lichSu = cb.lichSu();

        Integer tuoi = tuoi(bn);
        Map<String, Object> duLieu = new LinkedHashMap<>();
        String traLoi;
        TroLyAI.GoiY goiY;
        String truoc = cauTruoc(lichSu);
        // Câu bổ sung ("3 ngày rồi") hoặc hỏi tiếp ("có nên uống thuốc gì?", "tại sao lại bị vậy?") không tự mang chủ đề:
        // tìm tài liệu kèm chủ đề đang nói để không lạc sang bệnh khác
        boolean hoiTiep = truoc != null && !laCauBoSung(cau) && laCauHoiTiep(cau);
        boolean noiTiep = truoc != null && (laCauBoSung(cau) || hoiTiep);
        // Hỏi địa chỉ, hotline, giờ làm việc, chuyên khoa của phòng khám: trả lời bằng dữ liệu đang lưu, không gọi mô hình
        Optional<String> thongTin = thongTinPk.traLoi(cau);
        // Hỏi lịch hẹn của mình, lịch còn trống, bác sĩ, giá: tra dữ liệu thật, kèm nút đặt lịch đúng chuyên khoa
        Optional<TroLyTraCuu.KetQua> traCuuKq = thongTin.isPresent() ? Optional.empty() : traCuu.traLoi(cau, bn, tuoi);
        if (thongTin.isPresent()) {
            traLoi = thongTin.get();
            goiY = null;
            duLieu.put("Nguon", "THONG_TIN");
        } else if (traCuuKq.isPresent()) {
            traLoi = traCuuKq.get().noiDung();
            goiY = traCuuKq.get().maCK() == null ? null : new TroLyAI.GoiY(null, traCuuKq.get().maCK(), null);
            duLieu.put("Nguon", "TRA_CUU");
        } else {
            // Hỏi giờ, ngày, thứ: trả lời bằng đồng hồ máy chủ, không tìm tài liệu, không gọi mô hình
            List<KhoKienThucService.KetQua> thamKhao = laHoiNgayGio(cau) ? List.of()
                    : kho.tim(noiTiep ? truoc + " " + cau : cau, 4);
            Optional<TroLyAI.TraLoi> tuAI = ai.traLoi(lichSu, kemTaiLieu(cau, thamKhao), (ten, thamSo) -> congCu(ten, thamSo, bn));
            TraLoiLuat luat = tuAI.isPresent() ? null : traLoiLuat(cau, truoc, bn, tuoi, thamKhao);
            String boSungCho = truoc != null && laCauBoSung(cau) ? truoc : null;
            Optional<String> tuLLM = tuAI.isPresent() || !ollama.sanSang() || !coCanCu(cau, luat, thamKhao) ? Optional.empty()
                    : traLoiLLM(lichSu, cau, boSungCho, hoiTiep ? truoc : null, bn, tuoi, thamKhao, luat);
            if (tuAI.isPresent()) {
                traLoi = tuAI.get().noiDung();
                goiY = tuAI.get().goiY();
                duLieu.put("Nguon", "AI");
            } else if (tuLLM.isPresent()) {
                traLoi = tuLLM.get();
                goiY = luat.goiY();
                duLieu.put("Nguon", "LLM");
            } else {
                traLoi = luat.noiDung();
                goiY = luat.goiY();
                duLieu.put("Nguon", "LUAT");
            }
            if (!thamKhao.isEmpty() && (tuAI.isPresent() || tuLLM.isPresent() || luat.dungTaiLieu())) {
                duLieu.put("ThamKhao", thamKhao.stream().map(k -> Map.of("MaKT", k.muc().maKT(), "TieuDe", k.muc().tieuDe())).toList());
            }
        }
        // Lưới an toàn: dấu hiệu cấp cứu nhận bằng luật thì mức khẩn luôn là CAP_CUU
        if (TroLyLuat.coDauHieuCapCuu(cau) && (goiY == null || !"CAP_CUU".equals(goiY.mucDo()))) {
            TroLyLuat.KetLuan kl = TroLyLuat.phanLoai(cau, tuoi);
            goiY = new TroLyAI.GoiY("CAP_CUU", goiY != null ? goiY.maCK() : maCK(kl == null ? null : kl.chuyenKhoa()),
                    "Có dấu hiệu cần cấp cứu");
        }
        if (goiY != null) {
            duLieu.put("MucDo", goiY.mucDo());
            duLieu.put("LyDo", goiY.lyDo());
            if (goiY.maCK() != null) {
                Map<String, Object> ck = tv.mot("SELECT MaCK, TenCK FROM ChuyenKhoa WHERE MaCK = ? AND TrangThai = 'HOAT_DONG'",
                        goiY.maCK());
                if (ck != null) {
                    duLieu.put("MaCK", ck.get("MaCK"));
                    duLieu.put("TenCK", ck.get("TenCK"));
                }
            }
        }
        String cauTraLoi = traLoi;
        return giaoDich.execute(s -> {
            long maTN = luu(maHT, "TRO_LY", cauTraLoi, duLieu);
            tv.capNhat("UPDATE HoiThoai SET CapNhatCuoi = ? WHERE MaHT = ?", dongHo.bayGio(), maHT);
            return Map.of("MaHT", maHT, "TinNhan", tinNhanTheoMa(maTN));
        });
    }

    /**
     * Ghi một câu hỏi và câu trả lời do traLoi tạo (nhận lịch sử hội thoại) vào hội thoại gần nhất của hồ sơ maBN; dùng
     * cho UC14.2 giải thích kết quả một lượt khám. Bệnh nhân hỏi tiếp trong cùng hội thoại qua gui().
     */
    Map<String, Object> ghiHoiDap(NguoiDung nd, Integer maBN, String cau,
                                 java.util.function.Function<List<TroLyAI.Luot>, TroLyAI.TraLoi> traLoi, String nguon) {
        ChuanBi cb = giaoDich.execute(s -> {
            Integer ht = Optional.ofNullable(hoiThoaiGanNhat(nd.maTK(), maBN)).orElseGet(() -> taoHoiThoai(nd.maTK(), maBN));
            List<TroLyAI.Luot> ls = lichSu(ht);
            luu(ht, "NGUOI_DUNG", cau, null);
            return new ChuanBi(ht, ls);
        });
        TroLyAI.TraLoi tl = traLoi.apply(cb.lichSu());
        Map<String, Object> duLieu = new LinkedHashMap<>();
        duLieu.put("Nguon", nguon);
        if (tl.goiY() != null) {
            duLieu.put("MucDo", tl.goiY().mucDo());
            duLieu.put("LyDo", tl.goiY().lyDo());
            Map<String, Object> ck = tl.goiY().maCK() == null ? null : tv.mot(
                    "SELECT MaCK, TenCK FROM ChuyenKhoa WHERE MaCK = ? AND TrangThai = 'HOAT_DONG'", tl.goiY().maCK());
            if (ck != null) {
                duLieu.putAll(ck);
            }
        }
        return giaoDich.execute(s -> {
            long maTN = luu(cb.maHT(), "TRO_LY", tl.noiDung(), duLieu);
            tv.capNhat("UPDATE HoiThoai SET CapNhatCuoi = ? WHERE MaHT = ?", dongHo.bayGio(), cb.maHT());
            return Map.of("MaHT", cb.maHT(), "TinNhan", tinNhanTheoMa(maTN));
        });
    }

    // ================= Ngữ cảnh RAG cho mô hình =================

    private static final Map<String, String> TEN_MUC_DO = Map.of("CAP_CUU", "CẦN CẤP CỨU", "KHAM_SOM", "nên khám sớm trong 1-2 ngày",
            "THEO_DOI", "theo dõi tại nhà, khám nếu không đỡ", "TU_CHAM_SOC", "chăm sóc tại nhà");

    private static final String HUONG_DAN_LLM = """
            Bạn là "Trợ lý sức khỏe" của Phòng khám Đa khoa Việt Bắc (Thái Nguyên). Xưng "mình", gọi người dùng là "bạn".
            Luôn trả lời HOÀN TOÀN bằng tiếng Việt có dấu, không dùng chữ Hán, tiếng Trung hay tiếng Anh.
            Nhiệm vụ: nhận biết triệu chứng, hướng dẫn sơ cứu và chăm sóc tại nhà, nêu các bệnh CÓ THỂ gặp (không khẳng định
            chẩn đoán), gợi ý chuyên khoa nên khám, giải thích kết quả xét nghiệm và hướng dẫn chăm sóc sức khỏe.
            Quy tắc an toàn:
            - Chỉ dựa vào TÀI LIỆU THAM KHẢO, số liệu hồ sơ và đánh giá sơ bộ được cung cấp; không bịa số liệu, không bịa
              tên thuốc. Không chắc thì khuyên đi khám.
            - Khi đánh giá sơ bộ là CẦN CẤP CỨU: câu đầu tiên phải bảo gọi 115 hoặc đến viện ngay.
            - Không kê đơn, không nêu kháng sinh hay thuốc kê đơn. Hỏi về thuốc: nói rõ cần bác sĩ hoặc dược sĩ tư vấn;
              chỉ nhắc paracetamol khi có sốt hoặc đau nhức, kèm "dùng đúng liều trên bao bì"; đau bụng, dạ dày thì không
              gợi ý thuốc giảm đau ibuprofen, aspirin.
            - Chỉ nêu chuyên khoa có trong ĐÁNH GIÁ SƠ BỘ CỦA HỆ THỐNG; không tự đặt tên khoa khác.
            - Chỉ trả lời CÂU HỎI mới nhất; các lượt trước chỉ để hiểu ngữ cảnh, không lặp lại nội dung cũ.
            - Mục **Có thể là** chỉ dùng khi người dùng kể triệu chứng bệnh; bỏ mục này với tai nạn, vết thương, sơ cứu.
            - Thiếu thông tin quan trọng (bao lâu, mức độ, tuổi) thì hỏi lại ngắn gọn ở cuối.
            - Câu hỏi ngoài phạm vi sức khỏe: từ chối nhẹ nhàng.
            Trình bày ngắn gọn (dưới 250 chữ): 1-2 câu mở đầu, sau đó các mục in đậm như **Sơ cứu / chăm sóc tại nhà**,
            **Có thể là**, **Khi nào cần đi khám ngay**, **Nên khám**; mỗi ý một dòng bắt đầu bằng "- ". Chỉ dùng **in đậm**
            và gạch đầu dòng. Kết thúc bằng câu: "Thông tin chỉ mang tính tham khảo, không thay thế chẩn đoán của bác sĩ."
            """;

    /** Tin nhắn cho mô hình trên máy: hướng dẫn, 2 lượt hỏi đáp gần nhất, rồi câu hỏi kèm hồ sơ, tài liệu, đánh giá của luật. */
    private List<Map<String, String>> tinNhanLLM(List<TroLyAI.Luot> lichSu, String cau, Integer maBN, Integer tuoi,
                                                 List<KhoKienThucService.KetQua> thamKhao, TraLoiLuat luat) {
        List<Map<String, String>> ds = new ArrayList<>();
        ds.add(Map.of("role", "system", "content", HUONG_DAN_LLM));
        // Mô hình nhỏ dễ lẫn nội dung các lượt cũ vào câu trả lời mới nên chỉ đưa 2 lượt hỏi đáp gần nhất
        lichSu.subList(Math.max(0, lichSu.size() - 4), lichSu.size()).forEach(l ->
                ds.add(Map.of("role", l.nguoiDung() ? "user" : "assistant", "content", l.noiDung())));
        Map<String, Object> bn = tv.mot("SELECT GioiTinh, DiUng FROM BenhNhan WHERE MaBN = ?", maBN);
        StringBuilder sb = new StringBuilder("HỒ SƠ ĐANG HỎI: ")
                .append(tuoi == null ? "chưa rõ tuổi" : tuoi + " tuổi")
                .append(bn == null || bn.get("GioiTinh") == null ? "" : "NAM".equals(bn.get("GioiTinh")) ? ", nam" : ", nữ")
                .append(", dị ứng: ").append(bn == null || bn.get("DiUng") == null ? "chưa ghi nhận" : bn.get("DiUng")).append("\n\n");
        if (TroLyLuat.hoiKetQua(cau)) {
            // Kết quả đã được so với khoảng tham chiếu bằng mã nguồn; mô hình chỉ diễn giải, không tự đánh giá số liệu
            sb.append("PHÂN TÍCH KẾT QUẢ XÉT NGHIỆM (đã đối chiếu khoảng tham chiếu):\n").append(luat.noiDung()).append("\n\n");
        }
        if (!thamKhao.isEmpty()) {
            sb.append("TÀI LIỆU THAM KHẢO (chỉ dùng phần liên quan):\n");
            for (int i = 0; i < thamKhao.size(); i++) {
                KhoKienThucService.Muc m = thamKhao.get(i).muc();
                sb.append('[').append(i + 1).append("] ").append(m.tieuDe()).append(": ").append(m.noiDung()).append('\n');
            }
            sb.append('\n');
        }
        if (luat.goiY() != null && luat.goiY().mucDo() != null) {
            sb.append("ĐÁNH GIÁ SƠ BỘ CỦA HỆ THỐNG: ").append(TEN_MUC_DO.get(luat.goiY().mucDo()));
            if (luat.goiY().maCK() != null) {
                sb.append("; chuyên khoa gợi ý: ").append((String) tv.giaTri("SELECT TenCK FROM ChuyenKhoa WHERE MaCK = ?",
                        luat.goiY().maCK()));
            }
            sb.append("\n\n");
        }
        sb.append("CÂU HỎI: ").append(cau);
        ds.add(Map.of("role", "user", "content", sb.toString()));
        return ds;
    }

    private static final java.util.regex.Pattern CHU_HAN = java.util.regex.Pattern.compile("[\u3040-\u30ff\u4e00-\u9fff]");

    /** Từ hay gặp trong câu bổ sung ngắn ("2 ngày rồi", "vẫn còn sốt", "từ tối qua"): thời gian, mức độ, có/không. */
    private static final Set<String> TU_BO_SUNG = Set.of("rồi", "nữa", "vẫn", "còn", "đã", "chưa", "có", "không", "ko", "k", "bị",
            "thêm", "hơn", "ít", "nhiều", "lắm", "quá", "ngày", "hôm", "tuần", "tháng", "năm", "giờ", "tiếng", "phút", "độ", "lần",
            "từ", "sáng", "trưa", "chiều", "tối", "đêm", "qua", "nay", "mai", "kia", "nhẹ", "nặng", "cao", "thấp", "đều", "cháu",
            "bé", "con", "em", "tôi", "mình", "ạ", "ơi", "vâng", "dạ", "khoảng", "gần", "trên", "dưới", "được", "rưỡi", "mấy",
            "hết", "đỡ", "vừa", "mới", "lại", "cả", "hay", "thì", "là", "và", "với", "kèm", "theo", "nó", "rất", "hơi", "bây",
            "khi", "lúc", "đến", "tới", "sau", "trước", "liền", "liên", "tục", "suốt", "cứ", "luôn", "thỉnh", "thoảng", "c");

    /**
     * Câu bổ sung cho câu trước: tối đa 6 từ và chỉ gồm số, từ về thời gian, mức độ, có/không (VD "3 ngày rồi", "vẫn
     * còn từ tối qua"), hoặc là một triệu chứng ("có sốt nhẹ nữa"). Câu ngắn khác chủ đề ("giá vàng hôm nay") không ghép.
     */
    private static boolean laCauBoSung(String cau) {
        String[] tu = cau.strip().toLowerCase(java.util.Locale.ROOT).replaceAll("[^\\p{L}\\p{N}\\s]", " ").strip().split("\\s+");
        if (tu.length > 6) {
            return false;
        }
        boolean chiTuBoSung = java.util.Arrays.stream(tu).allMatch(w -> w.matches("\\d+([.,]\\d+)?") || TU_BO_SUNG.contains(w));
        return chiTuBoSung || TroLyLuat.phanLoai(cau, null) != null;
    }

    /** Từ cho thấy câu hỏi dựa vào điều vừa nói ("bệnh này", "như vậy", "khoa nào", "thuốc gì"...), đã bỏ dấu. */
    private static final List<String> TU_HOI_TIEP = List.of("vay", "the", "nay", "do", "no", "nhu vay", "benh nay", "khoa nao",
            "thuoc gi", "thuoc nao", "uong thuoc", "an uong", "an gi", "kieng", "bao lau", "co sao khong", "tai sao", "vi sao",
            "nguyen nhan", "nen lam gi", "lam gi", "lam sao", "nguy hiem", "lay khong", "lay", "chua khoi", "dieu tri",
            "phong ngua", "phong tranh", "tai kham", "di kham", "can kham", "xet nghiem gi", "co can");

    /**
     * Câu hỏi tiếp về vấn đề đang nói: không tự kể triệu chứng, không hỏi kết quả, ngắn và có từ dựa vào ngữ cảnh
     * (VD "Có nên uống thuốc gì không?", "Tại sao lại bị như vậy?", "Nếu đi khám thì khám khoa nào?").
     */
    private static boolean laCauHoiTiep(String cau) {
        if (TroLyLuat.phanLoai(cau, null) != null || TroLyLuat.hoiKetQua(cau) || laChaoHoi(cau)) {
            return false;
        }
        String t = PhanTichCamXuc.boDau(cau);
        return t.strip().split("\\s+").length <= 14 && TroLyLuat.khop(t, TU_HOI_TIEP);
    }

    /**
     * Mô hình 7B chỉ được trả lời khi có căn cứ (và không phải cấp cứu): luật nhận ra triệu chứng, câu hỏi về kết quả, hoặc kho kiến thức có đoạn
     * liên quan. Không có căn cứ (chào hỏi, ngoài phạm vi, bệnh chưa có trong kho) thì dùng câu trả lời của luật, tránh bịa.
     */
    private static boolean coCanCu(String cau, TraLoiLuat luat, List<KhoKienThucService.KetQua> thamKhao) {
        // Cấp cứu luôn dùng hướng dẫn sơ cứu đã soạn sẵn (cố định, nhanh, đã duyệt), không để mô hình nhỏ tự viết
        if (luat.goiY() != null && "CAP_CUU".equals(luat.goiY().mucDo())) {
            return false;
        }
        return luat.goiY() != null || TroLyLuat.hoiKetQua(cau) || !thamKhao.isEmpty();
    }

    /**
     * Gọi mô hình trên máy. Câu hỏi về kết quả: phần phân tích chỉ số (số liệu chính xác) do mã nguồn viết, mô hình chỉ
     * viết lời khuyên. Câu trả lời lẫn chữ Hán (Qwen đôi khi chuyển sang tiếng Trung) thì hỏi lại một lần, vẫn lỗi thì bỏ.
     */
    private Optional<String> traLoiLLM(List<TroLyAI.Luot> lichSu, String cau, String boSungCho, String chuDe, Integer maBN,
                                       Integer tuoi, List<KhoKienThucService.KetQua> thamKhao, TraLoiLuat luat) {
        boolean ketQua = TroLyLuat.hoiKetQua(cau);
        // Câu bổ sung, câu hỏi tiếp: không đưa câu trả lời trước vào (mô hình 7B nhìn thấy là chép lại nguyên văn), chỉ ghép
        // câu hỏi với chủ đề đang nói
        String cauGui = boSungCho != null ? "Lúc trước mình đã hỏi: \"" + boSungCho + "\". Bổ sung thêm: \"" + cau
                + "\". Với thông tin bổ sung này thì nên làm gì, đã cần đi khám chưa?"
                : chuDe != null ? "Lúc trước mình đã kể: \"" + chuDe + "\" và bạn đã tư vấn chung. Giờ mình hỏi thêm: \"" + cau + "\""
                : cau;
        List<Map<String, String>> tin = tinNhanLLM(boSungCho == null && chuDe == null ? lichSu : List.of(), cauGui, maBN,
                tuoi, thamKhao, luat);
        if (chuDe != null) {
            tin.add(Map.of("role", "system", "content", "Đây là câu hỏi TIẾP THEO về cùng vấn đề. Trả lời THẲNG vào câu hỏi "
                    + "này (dưới 150 chữ): 1 câu trả lời chính rồi 3-5 ý gạch đầu dòng. KHÔNG viết lại các mục Sơ cứu, "
                    + "Có thể là, Khi nào cần đi khám ngay, Nên khám trừ khi câu hỏi hỏi đúng điều đó. Không chuyển sang bệnh khác."));
        }
        if (boSungCho != null) {
            // Mô hình nhỏ hay chép lại nguyên câu trả lời trước khi người dùng chỉ bổ sung "2 ngày rồi"
            tin.add(Map.of("role", "system", "content", "Người dùng chỉ BỔ SUNG thông tin cho câu trước. Trả lời ngắn "
                    + "(dưới 120 chữ): thông tin mới thay đổi điều gì (VD đã sốt nhiều ngày thì có cần đi khám chưa, cần "
                    + "theo dõi thêm gì). KHÔNG chép lại các hướng dẫn đã nói ở câu trả lời trước."));
        }
        if (ketQua) {
            tin.add(Map.of("role", "system", "content", "Phần số liệu đã được hiển thị cho người dùng. Chỉ viết mục "
                    + "**Lời khuyên chăm sóc** gồm tối đa 6 ý về ăn uống, sinh hoạt, theo dõi, tái khám dựa trên các chỉ số "
                    + "bất thường; không nhắc lại số liệu, không thêm câu lưu ý cuối."));
        }
        Optional<String> kq = ollama.troChuyen(tin);
        if (kq.isPresent() && CHU_HAN.matcher(kq.get()).find()) {
            tin.add(Map.of("role", "system", "content", "Câu trả lời trước có chữ tiếng Trung. Viết lại HOÀN TOÀN bằng tiếng Việt."));
            kq = ollama.troChuyen(tin).filter(t -> !CHU_HAN.matcher(t).find());
        }
        if (kq.isEmpty() || !ketQua) {
            // Mô hình đôi khi quên câu lưu ý cuối: luôn có
            // Câu hỏi tiếp không nói về nơi khám thì không chèn thêm mục Nên khám
            return kq.map(t -> chuDe != null && !t.contains("Nên khám") ? t : nenKhamTheoHeThong(t, luat))
                    .map(t -> boLuuY(t) + "\n\n" + LUU_Y);
        }
        String phanTich = luat.noiDung().replace(LUU_Y, "").strip();
        return Optional.of(phanTich + "\n\n" + kq.get().strip() + "\n\n" + LUU_Y);
    }

    /** Bỏ câu lưu ý mô hình tự viết (có khi đặt ở đầu hoặc giữa) để luôn chỉ có một câu lưu ý ở cuối. */
    private static String boLuuY(String vanBan) {
        return java.util.Arrays.stream(vanBan.split("\n", -1))
                .filter(d -> !d.contains("mang tính tham khảo"))
                .collect(java.util.stream.Collectors.joining("\n"))
                .replaceAll("\n{3,}", "\n\n").strip();
    }

    /**
     * Thay mục **Nên khám** mô hình viết bằng chuyên khoa hệ thống đã chọn (có thật ở phòng khám, kèm thời hạn theo mức
     * khẩn); hệ thống không chọn chuyên khoa thì giữ nguyên câu của mô hình.
     */
    private String nenKhamTheoHeThong(String vanBan, TraLoiLuat luat) {
        if (luat.goiY() == null || luat.goiY().maCK() == null) {
            return vanBan;
        }
        String tenCK = tv.giaTri("SELECT TenCK FROM ChuyenKhoa WHERE MaCK = ?", luat.goiY().maCK());
        if (tenCK == null) {
            return vanBan;
        }
        List<String> dong = new ArrayList<>(List.of(vanBan.split("\n", -1)));
        // Bỏ mọi mục "Nên khám" mô hình tự viết (in đậm hay không), nhớ vị trí mục đầu tiên để chèn mục của hệ thống
        int dau = -1;
        for (int i = 0; i < dong.size(); i++) {
            String d = dong.get(i).strip().replaceFirst("^[-*\\s]+", "");
            if (!d.startsWith("Nên khám")) {
                continue;
            }
            int cuoi = i + 1;
            // Mục kéo dài tới dòng trống, mục in đậm kế tiếp hoặc câu lưu ý cuối
            for (; cuoi < dong.size(); cuoi++) {
                String k = dong.get(cuoi).strip();
                if (k.isEmpty() || k.startsWith("**") || k.startsWith("Thông tin chỉ mang tính") || k.startsWith("_Thông tin")) {
                    break;
                }
            }
            dong.subList(i, cuoi).clear();
            // Không để lại hai dòng trống liền nhau
            while (i > 0 && i < dong.size() && dong.get(i).isBlank() && dong.get(i - 1).isBlank()) {
                dong.remove(i);
            }
            dau = dau < 0 ? i : dau;
            i--;
        }
        String muc = "**Nên khám:** chuyên khoa " + tenCK + ("KHAM_SOM".equals(luat.goiY().mucDo())
                ? " trong 1-2 ngày tới." : " nếu triệu chứng không đỡ sau 2-3 ngày.");
        int chen = dau >= 0 ? dau : dong.size();
        for (int i = 0; i < dong.size(); i++) {
            String d = dong.get(i).strip();
            if (dau < 0 && (d.startsWith("Thông tin chỉ mang tính") || d.startsWith("_Thông tin"))) {
                chen = i;
                break;
            }
        }
        dong.add(chen, muc);
        if (chen + 1 < dong.size() && !dong.get(chen + 1).isBlank()) {
            dong.add(chen + 1, "");
        }
        return String.join("\n", dong).strip();
    }

    /** Câu hỏi gửi Claude kèm các đoạn kiến thức tìm được (chỉ cho lượt hiện tại, lịch sử vẫn lưu câu gốc). */
    private static String kemTaiLieu(String cau, List<KhoKienThucService.KetQua> thamKhao) {
        if (thamKhao.isEmpty()) {
            return cau;
        }
        StringBuilder sb = new StringBuilder(cau).append("\n\n<tai_lieu_phong_kham>\n");
        thamKhao.forEach(k -> sb.append("- ").append(k.muc().tieuDe()).append(": ").append(k.muc().noiDung()).append('\n'));
        return sb.append("</tai_lieu_phong_kham>\n(Kiến thức của phòng khám, dùng nếu liên quan.)").toString();
    }

    // ================= Công cụ cho Claude (không gửi họ tên, mã, SĐT – BR20) =================

    private String congCu(String ten, Map<String, Object> thamSo, Integer maBN) {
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

    // ================= Trả lời bằng luật =================

    /** dungTaiLieu: câu trả lời lấy từ kho kiến thức (để hiện nguồn tham khảo). */
    private record TraLoiLuat(String noiDung, TroLyAI.GoiY goiY, boolean dungTaiLieu) {
        TraLoiLuat(String noiDung, TroLyAI.GoiY goiY) {
            this(noiDung, goiY, false);
        }
    }

    private TraLoiLuat traLoiLuat(String cau, String cauTruoc, Integer maBN, Integer tuoi,
                                  List<KhoKienThucService.KetQua> thamKhao) {
        TraLoiLuat r = traLoiLuat(cau, cauTruoc, maBN, tuoi);
        if (r.goiY() != null || thamKhao.isEmpty() || cauHoiThuongGap(cau) != null) {
            return r;
        }
        // Luật không nhận ra triệu chứng nhưng kho kiến thức có đoạn liên quan: trích tối đa 2 đoạn
        StringBuilder sb = new StringBuilder("Mình tìm được thông tin liên quan trong kho kiến thức của phòng khám:\n\n");
        thamKhao.stream().limit(2).forEach(k -> sb.append("**").append(k.muc().tieuDe()).append("**\n")
                .append(k.muc().noiDung()).append("\n\n"));
        sb.append("Bạn có thể kể rõ hơn triệu chứng (bị gì, bao lâu, mức độ) để mình hướng dẫn cụ thể hơn.\n\n").append(LUU_Y);
        return new TraLoiLuat(sb.toString(), null, true);
    }

    private TraLoiLuat traLoiLuat(String cau, String cauTruoc, Integer maBN, Integer tuoi) {
        TroLyLuat.KetLuan kl = TroLyLuat.phanLoai(cau, tuoi);
        if (TroLyLuat.hoiKetQua(cau)) {
            return docKetQua(maBN, kl);
        }
        if (cauTruoc != null && (laCauBoSung(cau) || laCauHoiTiep(cau))) {
            // Câu bổ sung ngắn ("3 ngày rồi", "vẫn còn sốt 39 độ") hoặc câu hỏi tiếp: ghép với chủ đề đang nói để giữ ngữ
            // cảnh (VD "con tôi" → Nhi, "có nên uống thuốc gì" vẫn là đau dạ dày)
            TroLyLuat.KetLuan gop = TroLyLuat.phanLoai(cauTruoc + " " + cau, tuoi);
            kl = gop != null ? gop : kl;
        }
        if (kl != null) {
            return trieuChung(kl);
        }
        if (laHoiNgayGio(cau)) {
            return new TraLoiLuat(traLoiNgayGio(), null);
        }
        String hoiDap = cauHoiThuongGap(cau);
        if (hoiDap != null) {
            return new TraLoiLuat(hoiDap, null);
        }
        String moDau = laChaoHoi(cau) ? "Chào bạn, mình là trợ lý sức khỏe của Phòng khám Đa khoa Việt Bắc."
                : "Mình chưa nhận ra triệu chứng hay câu hỏi sức khỏe trong tin nhắn này. Mình chỉ hỗ trợ các vấn đề sức khỏe.";
        return new TraLoiLuat(moDau + """
                 Mình có thể giúp:
                - Nhận biết triệu chứng và hướng dẫn sơ cứu, chăm sóc tại nhà
                - Gợi ý bệnh có thể gặp và chuyên khoa nên khám
                - Đọc, giải thích kết quả xét nghiệm, chỉ số đã đo tại phòng khám

                Bạn hãy mô tả triệu chứng (bị gì, bao lâu, mức độ), ví dụ: "Con mình sốt 38,5 độ từ tối qua, ho nhiều", \
                hoặc gõ "Đọc kết quả xét nghiệm của tôi".""", null);
    }

    private TraLoiLuat trieuChung(TroLyLuat.KetLuan kl) {
        StringBuilder sb = new StringBuilder();
        boolean capCuu = "CAP_CUU".equals(kl.mucDo());
        List<TroLyLuat.Nhom> nhom = kl.nhom();
        if (capCuu) {
            sb.append("**Đây có thể là tình huống cấp cứu: hãy gọi 115 hoặc đến cơ sở y tế gần nhất ngay.**\n\n");
            for (TroLyLuat.Nhom nh : nhom.stream().filter(x -> "CAP_CUU".equals(x.mucDo())).toList()) {
                sb.append("**").append(nh.ten()).append(" – làm ngay trong lúc chờ**\n").append(TroLyLuat.dong(nh.soCuu()));
                if (!nh.coTheLa().isEmpty()) {
                    sb.append("Có thể là: ").append(String.join(", ", nh.coTheLa())).append(".\n");
                }
                sb.append('\n');
            }
        } else {
            sb.append(nhom.size() > 1 ? "Triệu chứng bạn kể thuộc các nhóm: " : "Triệu chứng bạn kể thuộc nhóm: ").append(String.join("; ",
                    nhom.stream().map(x -> x.ten().toLowerCase()).toList())).append(".\n\n");
            sb.append("**Sơ cứu / chăm sóc tại nhà**\n").append(TroLyLuat.dong(gop(nhom, TroLyLuat.Nhom::soCuu, 7))).append('\n');
            sb.append("**Có thể là**\n").append(TroLyLuat.dong(gop(nhom, TroLyLuat.Nhom::coTheLa, 6))).append('\n');
            List<String> nguyHiem = gop(nhom, TroLyLuat.Nhom::diKhamNgay, 6);
            if (!nguyHiem.isEmpty()) {
                sb.append("**Khi nào cần đi khám ngay**\n").append(TroLyLuat.dong(nguyHiem)).append('\n');
            }
        }
        Integer maCK = maCK(kl.chuyenKhoa());
        String tenCK = maCK == null ? null : tv.giaTri("SELECT TenCK FROM ChuyenKhoa WHERE MaCK = ?", maCK);
        if (tenCK != null && !capCuu) {
            sb.append("**Nên khám**\n- Chuyên khoa ").append(tenCK)
                    .append("KHAM_SOM".equals(kl.mucDo()) ? " trong 1-2 ngày tới." : " nếu triệu chứng không đỡ sau 2-3 ngày.")
                    .append('\n').append('\n');
        }
        sb.append(LUU_Y);
        return new TraLoiLuat(sb.toString(), new TroLyAI.GoiY(kl.mucDo(), maCK, nhom.get(0).ten()));
    }

    /** Đọc chỉ số gần nhất của từng loại theo khoảng tham chiếu, kèm kết luận CĐHA, nội soi. */
    private TraLoiLuat docKetQua(Integer maBN, TroLyLuat.KetLuan trieuChung) {
        List<Map<String, Object>> dsChiSo = hoSoSucKhoe.chiSoTheoLanKham(maBN);
        List<Map<String, Object>> cls = ketLuanCls(maBN);
        if (dsChiSo.isEmpty() && cls.isEmpty()) {
            return new TraLoiLuat("Hồ sơ này chưa có kết quả xét nghiệm hay chỉ số nào từ các lần khám đã hoàn tất tại phòng khám. "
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
        return new TraLoiLuat(sb.toString(), new TroLyAI.GoiY(mucDo, maCK,
                batThuong.isEmpty() ? "Chỉ số trong giới hạn bình thường" : batThuong.size() + " chỉ số ngoài khoảng bình thường"));
    }

    private static final List<String> HOI_NGAY_GIO = List.of("may gio", "gio may", "bay gio la", "thu may", "thu bao nhieu",
            "ngay bao nhieu", "ngay may", "mung may", "la ngay gi", "ngay gi", "thang may", "nam bao nhieu", "nam nay la nam");
    /** Câu hỏi về giờ mở cửa, lịch khám thuộc câu hỏi thường gặp, không phải hỏi giờ hiện tại. */
    private static final List<String> HOI_LICH_PHONG_KHAM = List.of("mo cua", "dong cua", "lam viec", "nghi", "kham", "dat lich",
            "lich hen", "tai kham", "uong thuoc", "bac si");

    /** "Bây giờ là mấy giờ?", "Hôm nay thứ mấy?", "Hôm nay ngày bao nhiêu?" (không phải hỏi giờ làm việc của phòng khám). */
    private static boolean laHoiNgayGio(String cau) {
        String t = PhanTichCamXuc.boDau(cau);
        return TroLyLuat.khop(t, HOI_NGAY_GIO) && !TroLyLuat.khop(t, HOI_LICH_PHONG_KHAM)
                && TroLyLuat.phanLoai(cau, null) == null;
    }

    private static final String[] TEN_THU = {"thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"};

    /** Giờ, thứ, ngày theo đồng hồ máy chủ (giờ Việt Nam), kèm lời mời hỏi về sức khỏe. */
    private String traLoiNgayGio() {
        LocalDateTime bayGio = dongHo.bayGio();
        return "Bây giờ là **" + bayGio.format(DateTimeFormatter.ofPattern("HH:mm")) + "**, "
                + TEN_THU[bayGio.getDayOfWeek().getValue() - 1] + ", ngày " + bayGio.format(NGAY) + ".\n\n"
                + "Bạn cần mình hỗ trợ gì về sức khỏe không? Ví dụ mô tả triệu chứng, hỏi chuyên khoa nên khám, "
                + "hoặc gõ \"Đọc kết quả xét nghiệm của tôi\".";
    }

    private static boolean laChaoHoi(String cau) {
        return TroLyLuat.khop(PhanTichCamXuc.boDau(cau), List.of("xin chao", "chao", "hello", "hi", "alo", "chao ban",
                "ban oi", "tro ly oi", "ban la ai", "cam on"));
    }

    /**
     * Câu hỏi thường gặp (bảo hiểm, hủy lịch...) khớp với câu hỏi: trùng ít nhất 2 từ có nghĩa VÀ phủ ít nhất một nửa
     * số từ có nghĩa của câu hỏi mẫu. Từ chung chung như "phòng", "khám" không tính, để "địa chỉ phòng khám ở đâu"
     * không bị nhận nhầm thành "Phòng khám làm việc giờ nào?".
     */
    private String cauHoiThuongGap(String cau) {
        Set<String> tu = tuCoNghia(cau);
        String tot = null;
        double diemTot = 0;
        for (Map<String, Object> r : tv.ds("SELECT CauHoi, TraLoi FROM CauHoiThuongGap WHERE TrangThai = 'HOAT_DONG'")) {
            Set<String> mau = tuCoNghia((String) r.get("CauHoi"));
            Set<String> chung = new LinkedHashSet<>(mau);
            chung.retainAll(tu);
            double phu = mau.isEmpty() ? 0 : (double) chung.size() / mau.size();
            if (chung.size() >= 2 && phu >= 0.5 && phu > diemTot) {
                diemTot = phu;
                tot = (String) r.get("TraLoi");
            }
        }
        return tot;
    }

    /** Từ hư và từ quá chung trong ngữ cảnh phòng khám, không dùng để ghép câu hỏi thường gặp. */
    private static final Set<String> TU_CHUNG = Set.of("toi", "cho", "bao", "khong", "nhung", "cua", "the", "nao", "duoc", "co",
            "phong", "kham", "minh", "ban", "muon", "hoi", "vay", "nhe", "oi", "can", "biet", "xin", "giup", "thi", "nay");

    private static Set<String> tuCoNghia(String s) {
        Set<String> kq = new LinkedHashSet<>();
        for (String w : PhanTichCamXuc.boDau(s).strip().split(" ")) {
            if (w.length() > 2 && !TU_CHUNG.contains(w)) {
                kq.add(w);
            }
        }
        return kq;
    }

    // ================= Hỗ trợ =================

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

    private static List<String> gop(List<TroLyLuat.Nhom> nhom, java.util.function.Function<TroLyLuat.Nhom, List<String>> lay,
                                    int toiDa) {
        Set<String> kq = new LinkedHashSet<>();
        nhom.forEach(n -> kq.addAll(lay.apply(n)));
        return kq.stream().limit(toiDa).toList();
    }

    /** Mã chuyên khoa đang hoạt động có tên chứa từ khóa (VD "Nội" → Nội tổng quát). */
    private Integer maCK(String tuKhoa) {
        if (tuKhoa == null) {
            return null;
        }
        return tv.giaTri("""
                SELECT MaCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG' AND TenCK LIKE ? ORDER BY MaCK""",
                tuKhoa + "%");
    }

    private Integer tuoi(Integer maBN) {
        Object ns = tv.giaTri("SELECT NgaySinh FROM BenhNhan WHERE MaBN = ?", maBN);
        return ns instanceof LocalDate d ? Period.between(d, dongHo.homNay()).getYears() : null;
    }

    private List<Map<String, Object>> dsHoSo(NguoiDung nd) {
        List<Map<String, Object>> ds = new ArrayList<>();
        ds.add(Map.of("MaBN", nd.maBN(), "Ten", "Bản thân"));
        for (Map<String, Object> r : nguoiThan.ds(nd.maTK())) {
            if ("DA_LIEN_KET".equals(r.get("TrangThai"))) {
                ds.add(Map.of("MaBN", r.get("MaBN"), "Ten", r.get("HoTen") + " (" + r.get("QuanHe") + ")"));
            }
        }
        return ds;
    }

    private Integer hoiThoaiGanNhat(Integer maTK, Integer maBN) {
        return tv.giaTri("""
                SELECT MaHT FROM HoiThoai WHERE MaTK = ? AND MaBN = ? AND LoaiHoiThoai = 'CHATBOT'
                ORDER BY CapNhatCuoi DESC, MaHT DESC""", maTK, maBN);
    }

    private Integer taoHoiThoai(Integer maTK, Integer maBN) {
        LocalDateTime bayGio = dongHo.bayGio();
        tv.capNhat("""
                INSERT INTO HoiThoai (LoaiHoiThoai, MaTK, MaBN, TenHienThi, ThoiDiemBatDau, CapNhatCuoi)
                VALUES ('CHATBOT', ?, ?, 'Trợ lý sức khỏe', ?, ?)""", maTK, maBN, bayGio, bayGio);
        return ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).intValue();
    }

    private long luu(Integer maHT, String nguoiGui, String noiDung, Map<String, Object> duLieu) {
        tv.capNhat("INSERT INTO TinNhan (MaHT, NguoiGui, NoiDung, DuLieu, ThoiGian) VALUES (?, ?, ?, CAST(? AS JSON), ?)",
                maHT, nguoiGui, noiDung, duLieu == null ? null : json.writeValueAsString(duLieu), dongHo.bayGio());
        return ((Number) tv.giaTri("SELECT LAST_INSERT_ID()")).longValue();
    }

    /** Lịch sử gần nhất gửi kèm cho Claude: bắt đầu bằng lượt người dùng, xen kẽ hai bên. */
    private List<TroLyAI.Luot> lichSu(Integer maHT) {
        List<Map<String, Object>> ds = tv.ds("""
                SELECT * FROM (SELECT MaTN, NguoiGui, NoiDung FROM TinNhan WHERE MaHT = ? ORDER BY MaTN DESC LIMIT ?) t
                ORDER BY MaTN""", maHT, SO_TIN_LICH_SU);
        List<TroLyAI.Luot> kq = new ArrayList<>();
        for (Map<String, Object> r : ds) {
            boolean nguoiDung = "NGUOI_DUNG".equals(r.get("NguoiGui"));
            if (kq.isEmpty() && !nguoiDung) {
                continue;
            }
            if (!kq.isEmpty() && kq.get(kq.size() - 1).nguoiDung() == nguoiDung) {
                kq.remove(kq.size() - 1);
            }
            kq.add(new TroLyAI.Luot(nguoiDung, (String) r.get("NoiDung")));
        }
        // Lượt cuối phải là của trợ lý để câu hỏi mới nối tiếp đúng thứ tự
        if (!kq.isEmpty() && kq.get(kq.size() - 1).nguoiDung()) {
            kq.remove(kq.size() - 1);
        }
        return kq;
    }

    /**
     * Ngữ cảnh của câu đang hỏi: câu hỏi gốc gần nhất của người dùng cùng các câu bổ sung sau nó (VD "Con tôi 5 tuổi sốt"
     * + "2 ngày rồi"), để câu bổ sung tiếp theo ("vẫn còn sốt 39 độ") vẫn biết là trẻ 5 tuổi; bỏ qua các câu hỏi tiếp
     * ("có nên uống thuốc gì") vì chúng không mang chủ đề. Tối đa 4 câu.
     */
    private static String cauTruoc(List<TroLyAI.Luot> lichSu) {
        java.util.Deque<String> ds = new java.util.ArrayDeque<>();
        for (int i = lichSu.size() - 1; i >= 0 && ds.size() < 4; i--) {
            if (!lichSu.get(i).nguoiDung()) {
                continue;
            }
            String c = lichSu.get(i).noiDung();
            if (laCauHoiTiep(c)) {
                continue;               // câu hỏi tiếp không mang chủ đề, tìm tiếp câu kể triệu chứng phía trước
            }
            ds.addFirst(c);
            if (!laCauBoSung(c)) {
                break;
            }
        }
        return ds.isEmpty() ? null : String.join(". ", ds);
    }

    private List<Map<String, Object>> tinNhan(Integer maHT) {
        List<Map<String, Object>> ds = tv.ds(
                "SELECT MaTN, NguoiGui, NoiDung, DuLieu, ThoiGian FROM TinNhan WHERE MaHT = ? ORDER BY MaTN", maHT);
        ds.forEach(this::docDuLieu);
        return ds;
    }

    private Map<String, Object> tinNhanTheoMa(long maTN) {
        Map<String, Object> m = tv.mot("SELECT MaTN, NguoiGui, NoiDung, DuLieu, ThoiGian FROM TinNhan WHERE MaTN = ?", maTN);
        docDuLieu(m);
        return m;
    }

    private void docDuLieu(Map<String, Object> m) {
        Object d = m.get("DuLieu");
        m.put("DuLieu", d == null ? null : json.readValue(d.toString(), Map.class));
    }
}
