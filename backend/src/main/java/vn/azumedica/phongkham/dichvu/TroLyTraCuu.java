package vn.azumedica.phongkham.dichvu;

import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.PhanTichCamXuc;
import vn.azumedica.phongkham.chung.TroLyLuat;
import vn.azumedica.phongkham.chung.TruyVan;

/**
 * Trợ lý sức khỏe (UC14.1) tra cứu dữ liệu thật của phòng khám thay vì để mô hình tự bịa: lịch hẹn sắp tới của hồ sơ
 * đang hỏi, lịch còn trống theo chuyên khoa / ngày, bác sĩ theo chuyên khoa, giá dịch vụ. Nhận ý định bằng cụm từ
 * (đã bỏ dấu) nên chạy được với mọi người trả lời (Claude, mô hình trên máy chủ, luật); khi có khóa Claude, các hàm
 * này cũng là công cụ để Claude tự gọi trong câu hỏi phức tạp hơn. Chuyên khoa lấy theo tên trong câu, không có thì suy
 * ra từ triệu chứng (TroLyLuat); câu trả lời kèm mã chuyên khoa để giao diện hiện nút đặt lịch.
 */
@Service
public class TroLyTraCuu {

    /** hoaDon: hóa đơn chưa thanh toán (MaHD, MaSoHoaDon, ConPhaiThu) để giao diện hiện nút "Thanh toán" ngay trong khung chat. */
    public record KetQua(String noiDung, Integer maCK, List<Map<String, Object>> hoaDon) {
        public KetQua(String noiDung, Integer maCK) {
            this(noiDung, maCK, List.of());
        }
    }

    /** Hỏi về hóa đơn / khoản phải trả của chính hồ sơ: xét trước GIA vì "phải trả bao nhiêu tiền" là hỏi nợ, không hỏi giá. */
    private static final List<String> HOA_DON = List.of("hoa don", "chua thanh toan", "chua tra tien", "con no",
            "toi phai tra", "minh phai tra", "can thanh toan", "da thanh toan chua", "tra tien chua", "tien kham cua toi",
            "tien kham cua minh", "thanh toan online", "thanh toan truc tuyen", "tra qua momo", "tra qua vnpay");

    private static final List<String> LICH_CUA_TOI = List.of("lich hen cua toi", "lich kham cua toi", "lich cua toi",
            "toi co lich", "toi da dat", "lich da dat", "lich hen sap toi", "lich kham sap toi", "bao gio toi kham",
            "khi nao toi kham", "toi kham luc may gio", "lich hen cua con", "lich cua con", "lich cua be", "lich hen cua minh",
            "lich kham cua minh");
    private static final List<String> GIA = List.of("gia kham", "gia dich vu", "bang gia", "gia xet nghiem", "gia sieu am",
            "gia noi soi", "gia x quang", "gia chup", "gia bao nhieu", "bao nhieu tien", "het bao nhieu", "mat bao nhieu",
            "chi phi", "phi kham", "tien kham", "gia la bao nhieu", "gia ca");
    private static final List<String> LICH_TRONG = List.of("lich trong", "con lich", "con cho", "con slot", "khung gio",
            "dat lich duoc", "kham duoc khong", "co kham khong", "lam viec khong", "ngay nao kham", "khi nao kham duoc",
            "con trong", "con suat", "co lich kham", "lich kham ngay", "kham vao ngay", "co the dat", "dat duoc khong",
            "con kham khong", "con nhan kham");
    private static final List<String> BAC_SI = List.of("bac si nao", "nhung bac si", "danh sach bac si", "co bac si",
            "bac si gioi", "bac si khoa", "bac si chuyen khoa", "bs nao", "bac si o day", "bac si phong kham", "doi ngu bac si");
    /** Tên gọi khác của chuyên khoa (đã bỏ dấu) -> từ đầu tên chuyên khoa trong CSDL. */
    private static final Map<String, String> BI_DANH = Map.ofEntries(
            Map.entry("khoa noi", "Nội"), Map.entry("noi khoa", "Nội"), Map.entry("noi tong quat", "Nội"),
            Map.entry("tre em", "Nhi"), Map.entry("khoa nhi", "Nhi"), Map.entry("bac si nhi", "Nhi"),
            Map.entry("tmh", "Tai"), Map.entry("tai mui hong", "Tai"), Map.entry("da lieu", "Da"),
            Map.entry("khoa da", "Da"), Map.entry("tieu hoa", "Tiêu"), Map.entry("da day", "Tiêu"));
    private static final Pattern NGAY_THANG = Pattern.compile("\\b(\\d{1,2})[/-](\\d{1,2})(?:[/-](\\d{4}))?\\b");
    private static final Pattern THU = Pattern.compile("\\bthu (2|3|4|5|6|7|hai|ba|tu|nam|sau|bay)\\b");
    private static final DateTimeFormatter NGAY = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final String[] TEN_THU = {"", "Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"};
    private static final int SO_NGAY_GOI_Y = 3;
    private static final int SO_GIO_GOI_Y = 4;
    private static final int SO_DICH_VU = 8;

    private final DatLichService datLich;
    private final TruyVan tv;
    private final DongHo dongHo;

    public TroLyTraCuu(DatLichService datLich, TruyVan tv, DongHo dongHo) {
        this.datLich = datLich;
        this.tv = tv;
        this.dongHo = dongHo;
    }

    /** Câu trả lời bằng dữ liệu thật nếu câu hỏi là tra cứu lịch, bác sĩ, giá; ngược lại rỗng để trợ lý xử lý tiếp. */
    @Transactional(readOnly = true)
    public Optional<KetQua> traLoi(String cau, Integer maBN, Integer tuoi) {
        String c = " " + PhanTichCamXuc.boDau(cau).toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9/\\- ]", " ")
                .replaceAll("\\s+", " ") + " ";
        if (coCum(c, LICH_CUA_TOI)) {
            return Optional.of(lichCuaToi(maBN));
        }
        if (coCum(c, HOA_DON)) {
            return Optional.of(hoaDon(maBN));
        }
        Integer maCK = chuyenKhoa(c, cau, tuoi);
        if (coCum(c, GIA)) {
            return Optional.of(gia(c, maCK));
        }
        if (coCum(c, LICH_TRONG)) {
            return Optional.of(lichTrong(maCK, ngayTrongCau(c), maBN));
        }
        if (coCum(c, BAC_SI)) {
            return Optional.of(bacSi(maCK));
        }
        return Optional.empty();
    }

    // ================= Dữ liệu cho công cụ của Claude =================

    /** Lịch hẹn chưa khám xong của hồ sơ (ngày, giờ, bác sĩ, chuyên khoa, phòng, trạng thái). */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> lichHenSapToi(Integer maBN) {
        return tv.ds("""
                SELECT lk.MaLichHen, lk.NgayKham, kg.GioBatDau, lk.TrangThai, bs.HoTen AS BacSi, ck.TenCK, p.MaSoPhong
                FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG JOIN NhanVien bs ON bs.MaNV = lk.MaBS
                LEFT JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK JOIN CaLamViec ca ON ca.MaCa = kg.MaCa
                JOIN Phong p ON p.MaPhong = ca.MaPhong
                WHERE lk.MaBN = ? AND lk.NgayKham >= ? AND lk.TrangThai IN (?)
                ORDER BY lk.NgayKham, kg.GioBatDau LIMIT 10""",
                maBN, dongHo.homNay(), DatLichService.TRANG_THAI_CON_HIEU_LUC);
    }

    /** Ngày gần nhất còn khung trống (maCK, ngay có thể null) và các giờ trống của ngày đó theo bác sĩ. */
    @Transactional(readOnly = true)
    public Map<String, Object> lichTrongDuLieu(Integer maCK, LocalDate ngay) {
        Map<String, Object> kq = new LinkedHashMap<>();
        List<LocalDate> ngays = ngay != null ? List.of(ngay) : datLich.ngayConTrong(maCK, null).stream()
                .filter(r -> ((Number) r.get("SoKhungTrong")).intValue() > 0)
                .map(r -> (LocalDate) r.get("Ngay")).limit(SO_NGAY_GOI_Y).toList();
        List<Map<String, Object>> dsNgay = new ArrayList<>();
        for (LocalDate d : ngays) {
            List<Map<String, Object>> khung = datLich.lichTrong(d, null, maCK, false, null, null, false);
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("Ngay", d.toString());
            m.put("SoKhungTrong", khung.size());
            // Gộp theo giờ: "07:00 (BS. A, BS. B)" thay vì lặp mỗi bác sĩ một dòng
            Map<String, List<String>> theoGio = new LinkedHashMap<>();
            khung.forEach(k -> theoGio.computeIfAbsent(gio(k.get("GioBatDau")), x -> new ArrayList<>())
                    .add(String.valueOf(k.get("BacSi"))));
            m.put("GioTrong", theoGio.entrySet().stream().limit(SO_GIO_GOI_Y)
                    .map(e -> e.getKey() + " (" + String.join(", ", e.getValue()) + ")").toList());
            dsNgay.add(m);
        }
        kq.put("CacNgay", dsNgay);
        return kq;
    }

    @Transactional(readOnly = true)
    public List<Map<String, Object>> bacSiDuLieu(Integer maCK) {
        return datLich.dsBacSi(maCK).stream().map(b -> {
            Map<String, Object> m = new LinkedHashMap<>();
            for (String k : List.of("HoTen", "HocHamHocVi", "SoNamKinhNghiem", "GioiThieu", "TenCK", "DiemDanhGiaTB")) {
                m.put(k, b.get(k));
            }
            return m;
        }).toList();
    }

    /** Dịch vụ đang hoạt động khớp từ khóa (bỏ dấu); không có từ khóa thì trả phí khám các chuyên khoa. */
    @Transactional(readOnly = true)
    public List<Map<String, Object>> giaDuLieu(String tuKhoa) {
        List<Map<String, Object>> ds = tv.ds("""
                SELECT TenDV, LoaiDV, GiaDichVu, GiaBHYT FROM DichVu WHERE TrangThai = 'HOAT_DONG' ORDER BY LoaiDV <> 'KHAM', MaDV""");
        String tk = tuKhoa == null ? "" : PhanTichCamXuc.boDau(tuKhoa).toLowerCase(Locale.ROOT).strip();
        if (tk.isEmpty()) {
            return ds.stream().filter(d -> "KHAM".equals(d.get("LoaiDV"))).toList();
        }
        List<String> tu = List.of(tk.split("\\s+"));
        return ds.stream().filter(d -> {
            String ten = PhanTichCamXuc.boDau((String) d.get("TenDV")).toLowerCase(Locale.ROOT);
            return tu.stream().filter(t -> t.length() > 1).allMatch(ten::contains);
        }).limit(SO_DICH_VU).toList();
    }

    // ================= Câu trả lời =================

    /** Hóa đơn chưa thanh toán của hồ sơ (kèm nút trả qua MoMo / VNPay); không còn thì báo lần thanh toán gần nhất. */
    private KetQua hoaDon(Integer maBN) {
        List<Map<String, Object>> chua = tv.ds("""
                SELECT hd.MaHD, hd.MaSoHoaDon, hd.ConPhaiThu, lk.NgayKham, lk.MaLichHen
                FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                WHERE lk.MaBN = ? AND hd.TrangThai = 'CHUA_THANH_TOAN' AND hd.ConPhaiThu > 0
                ORDER BY hd.NgayLap DESC LIMIT 5""", maBN);
        if (chua.isEmpty()) {
            Map<String, Object> gan = tv.mot("""
                    SELECT hd.MaSoHoaDon, hd.ConPhaiThu, hd.NgayThanhToan FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK
                    WHERE lk.MaBN = ? AND hd.TrangThai = 'DA_THANH_TOAN' ORDER BY hd.NgayThanhToan DESC LIMIT 1""", maBN);
            return new KetQua("Hồ sơ này **không còn hóa đơn nào chờ thanh toán**." + (gan == null ? ""
                    : " Lần thanh toán gần nhất: hóa đơn " + gan.get("MaSoHoaDon") + " ngày "
                            + ((LocalDateTime) gan.get("NgayThanhToan")).format(NGAY) + "."), null);
        }
        StringBuilder sb = new StringBuilder("Hồ sơ này còn **" + chua.size() + " hóa đơn** chờ thanh toán:\n");
        for (Map<String, Object> h : chua) {
            sb.append("- ").append(h.get("MaSoHoaDon")).append(" (lượt khám ").append(h.get("MaLichHen")).append(" ngày ")
                    .append(((LocalDate) h.get("NgayKham")).format(NGAY)).append("): **").append(tien(h.get("ConPhaiThu")))
                    .append("**\n");
        }
        sb.append("Bạn bấm **Thanh toán** bên dưới để trả qua MoMo hoặc VNPay, hoặc trả tại quầy thu ngân.");
        List<Map<String, Object>> nut = chua.stream().map(h -> Map.of("MaHD", h.get("MaHD"), "MaSoHoaDon", h.get("MaSoHoaDon"),
                "ConPhaiThu", h.get("ConPhaiThu"))).toList();
        return new KetQua(sb.toString(), null, nut);
    }

    private KetQua lichCuaToi(Integer maBN) {
        List<Map<String, Object>> ds = lichHenSapToi(maBN);
        if (ds.isEmpty()) {
            return new KetQua("Hồ sơ này hiện **chưa có lịch hẹn** nào sắp tới. Bạn có thể đặt lịch ở mục **Đặt lịch khám**, "
                    + "hoặc kể triệu chứng để mình gợi ý chuyên khoa phù hợp.", null);
        }
        StringBuilder sb = new StringBuilder("**Lịch hẹn sắp tới của hồ sơ này:**\n");
        for (Map<String, Object> l : ds) {
            LocalDate d = (LocalDate) l.get("NgayKham");
            sb.append("- ").append(TEN_THU[d.getDayOfWeek().getValue()]).append(' ').append(d.format(NGAY)).append(" lúc ")
                    .append(gio(l.get("GioBatDau"))).append(" · ").append(l.get("BacSi"))
                    .append(l.get("TenCK") == null ? "" : " (" + l.get("TenCK") + ")").append(" · phòng ")
                    .append(l.get("MaSoPhong")).append(" · ").append(tenTrangThai((String) l.get("TrangThai")))
                    .append(" · mã ").append(l.get("MaLichHen")).append('\n');
        }
        sb.append("\nNhớ đến quầy lễ tân check-in trước giờ khám 15 phút, mang theo CCCD và thẻ BHYT nếu có.");
        return new KetQua(sb.toString(), null);
    }

    private KetQua lichTrong(Integer maCK, LocalDate ngay, Integer maBN) {
        String tenCk = tenChuyenKhoa(maCK);
        LocalDate homNay = dongHo.homNay();
        if (ngay != null && (ngay.isBefore(homNay) || ngay.isAfter(homNay.plusDays(30)))) {
            return new KetQua("Phòng khám chỉ nhận đặt lịch trong **30 ngày tới** (từ hôm nay đến "
                    + homNay.plusDays(30).format(NGAY) + "). Bạn chọn một ngày trong khoảng này nhé.", maCK);
        }
        if (ngay != null && ngay.getDayOfWeek() == DayOfWeek.SUNDAY) {
            // Ngày nghỉ: báo nghỉ rồi gợi ý luôn các ngày gần nhất còn trống thay vì để người hỏi tự hỏi lại
            KetQua ganNhat = lichTrong(maCK, null, maBN);
            return new KetQua(TEN_THU[7] + " " + ngay.format(NGAY) + " phòng khám **nghỉ** (làm việc thứ 2 đến thứ 7, sáng "
                    + "7h-11h30, chiều 13h30-17h).\n\n" + ganNhat.noiDung(), maCK);
        }
        Map<String, Object> dl = lichTrongDuLieu(maCK, ngay);
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> cacNgay = (List<Map<String, Object>>) dl.get("CacNgay");
        String pham = tenCk == null ? "" : " khoa **" + tenCk + "**";
        if (cacNgay.isEmpty() || cacNgay.stream().allMatch(m -> ((Number) m.get("SoKhungTrong")).intValue() == 0)) {
            return new KetQua((ngay == null ? "30 ngày tới" : TEN_THU[ngay.getDayOfWeek().getValue()] + " " + ngay.format(NGAY))
                    + pham + " **không còn khung giờ trống**. Bạn thử ngày khác, hoặc vào **Đặt lịch khám** để đăng ký "
                    + "danh sách chờ, có chỗ trống hệ thống sẽ báo ngay.", maCK);
        }
        StringBuilder sb = new StringBuilder("**Lịch còn trống").append(pham).append(":**\n");
        for (Map<String, Object> m : cacNgay) {
            LocalDate d = LocalDate.parse((String) m.get("Ngay"));
            sb.append("- **").append(TEN_THU[d.getDayOfWeek().getValue()]).append(' ').append(d.format(NGAY)).append("**: ")
                    .append(m.get("SoKhungTrong")).append(" khung trống");
            @SuppressWarnings("unchecked")
            List<String> gio = (List<String>) m.get("GioTrong");
            if (!gio.isEmpty()) {
                sb.append(", sớm nhất ").append(String.join("; ", gio.stream().map(g -> g.replaceFirst("^(\\d\\d:\\d\\d)(:\\d\\d)?", "$1")).toList()));
            }
            sb.append('\n');
        }
        sb.append("\nBấm **Đặt lịch khám** bên dưới để chọn giờ; lịch đặt trên web cần lễ tân xác nhận.");
        if (tenCk == null) {
            sb.append(" Bạn cho mình biết chuyên khoa (hoặc triệu chứng) để mình lọc đúng bác sĩ nhé.");
        }
        return new KetQua(sb.toString(), maCK);
    }

    private KetQua bacSi(Integer maCK) {
        List<Map<String, Object>> ds = bacSiDuLieu(maCK);
        String tenCk = tenChuyenKhoa(maCK);
        if (ds.isEmpty()) {
            return new KetQua("Hiện chưa có bác sĩ" + (tenCk == null ? "" : " khoa " + tenCk) + " nhận lịch.", maCK);
        }
        StringBuilder sb = new StringBuilder("**Bác sĩ").append(tenCk == null ? " tại phòng khám" : " khoa " + tenCk)
                .append(":**\n");
        for (Map<String, Object> b : ds) {
            sb.append("- ").append(b.get("HoTen"));
            if (b.get("HocHamHocVi") != null) {
                sb.append(" (").append(b.get("HocHamHocVi")).append(')');
            }
            if (tenCk == null && b.get("TenCK") != null) {
                sb.append(" · ").append(b.get("TenCK"));
            }
            if (b.get("SoNamKinhNghiem") != null) {
                sb.append(" · ").append(b.get("SoNamKinhNghiem")).append(" năm kinh nghiệm");
            }
            if (b.get("GioiThieu") != null) {
                sb.append(" · ").append(b.get("GioiThieu"));
            }
            sb.append('\n');
        }
        sb.append("\nKhi đặt lịch bạn có thể chọn bác sĩ cụ thể hoặc \"Bác sĩ bất kỳ\" để có giờ sớm nhất.");
        return new KetQua(sb.toString(), maCK);
    }

    private KetQua gia(String c, Integer maCK) {
        List<String> tuKhoa = new ArrayList<>();
        for (String dv : List.of("xet nghiem", "sieu am", "x quang", "noi soi", "mau", "nuoc tieu", "duong huyet",
                "hba1c", "nguc", "o bung", "da day", "tai mui hong")) {
            if (c.contains(" " + dv + " ") || c.contains(" " + dv)) {
                tuKhoa.add(dv);
            }
        }
        List<Map<String, Object>> ds = new ArrayList<>();
        for (String tk : tuKhoa) {
            giaDuLieu(tk).stream().filter(d -> !ds.contains(d)).forEach(ds::add);
        }
        boolean chiPhiKham = ds.isEmpty();
        if (chiPhiKham) {
            ds.addAll(giaDuLieu(null).stream()
                    .filter(d -> maCK == null || tenChuyenKhoa(maCK) == null
                            || String.valueOf(d.get("TenDV")).contains(tenChuyenKhoa(maCK))).toList());
        }
        StringBuilder sb = new StringBuilder(chiPhiKham ? "**Phí khám:**\n" : "**Giá dịch vụ:**\n");
        for (Map<String, Object> d : ds.stream().limit(SO_DICH_VU).toList()) {
            sb.append("- ").append(d.get("TenDV")).append(": **").append(tien(d.get("GiaDichVu"))).append("**");
            if (d.get("GiaBHYT") != null) {
                sb.append(" (giá BHYT ").append(tien(d.get("GiaBHYT"))).append(')');
            }
            sb.append('\n');
        }
        sb.append("\nCó thẻ BHYT hợp lệ thì quỹ BHYT chi trả theo mức hưởng trên thẻ; cận lâm sàng do bác sĩ chỉ định khi "
                + "khám và thanh toán một lần cuối buổi.");
        return new KetQua(sb.toString(), maCK);
    }

    // ================= Hỗ trợ =================

    private static boolean coCum(String c, List<String> cum) {
        return cum.stream().anyMatch(x -> c.contains(" " + x + " ") || c.contains(" " + x));
    }

    /** Chuyên khoa nêu trong câu (tên hoặc bí danh); không có thì suy ra từ triệu chứng bằng luật. */
    private Integer chuyenKhoa(String c, String cau, Integer tuoi) {
        for (Map<String, Object> ck : tv.ds("SELECT MaCK, TenCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG'")) {
            String ten = PhanTichCamXuc.boDau((String) ck.get("TenCK")).toLowerCase(Locale.ROOT);
            if (c.contains(" " + ten + " ") || (ten.equals("nhi") && c.matches(".*\\bnhi\\b.*"))) {
                return (Integer) ck.get("MaCK");
            }
        }
        for (Map.Entry<String, String> e : BI_DANH.entrySet()) {
            if (c.contains(" " + e.getKey() + " ")) {
                return maCK(e.getValue());
            }
        }
        TroLyLuat.KetLuan kl = TroLyLuat.phanLoai(cau, tuoi);
        return kl == null ? null : maCK(kl.chuyenKhoa());
    }

    private Integer maCK(String tuKhoa) {
        return tuKhoa == null ? null : tv.giaTri("""
                SELECT MaCK FROM ChuyenKhoa WHERE TrangThai = 'HOAT_DONG' AND TenCK LIKE ? ORDER BY MaCK""", tuKhoa + "%");
    }

    private String tenChuyenKhoa(Integer maCK) {
        return maCK == null ? null : tv.giaTri("SELECT TenCK FROM ChuyenKhoa WHERE MaCK = ?", maCK);
    }

    /** "hôm nay", "mai", "ngày kia", "thứ 3", "20/11" -> ngày; không nêu thì null (tìm ngày gần nhất còn trống). */
    LocalDate ngayTrongCau(String c) {
        LocalDate homNay = dongHo.homNay();
        if (c.contains(" hom nay ") || c.contains(" chieu nay ") || c.contains(" sang nay ")) {
            return homNay;
        }
        if (c.contains(" ngay kia ")) {
            return homNay.plusDays(2);
        }
        if (c.contains(" mai ")) {
            return homNay.plusDays(1);
        }
        Matcher m = NGAY_THANG.matcher(c);
        if (m.find()) {
            try {
                int nam = m.group(3) != null ? Integer.parseInt(m.group(3)) : homNay.getYear();
                LocalDate d = LocalDate.of(nam, Integer.parseInt(m.group(2)), Integer.parseInt(m.group(1)));
                return m.group(3) == null && d.isBefore(homNay) ? d.plusYears(1) : d;
            } catch (RuntimeException e) {
                return null;
            }
        }
        if (c.contains(" chu nhat ")) {
            return homNay.with(java.time.temporal.TemporalAdjusters.nextOrSame(DayOfWeek.SUNDAY));
        }
        Matcher t = THU.matcher(c);
        if (t.find()) {
            int thu = switch (t.group(1)) {
                case "2", "hai" -> 1;
                case "3", "ba" -> 2;
                case "4", "tu" -> 3;
                case "5", "nam" -> 4;
                case "6", "sau" -> 5;
                default -> 6;
            };
            return homNay.with(java.time.temporal.TemporalAdjusters.nextOrSame(DayOfWeek.of(thu)));
        }
        return null;
    }

    private static String gio(Object g) {
        String s = String.valueOf(g);
        return s.length() >= 5 ? s.substring(0, 5) : s;
    }

    private static String tien(Object v) {
        return String.format(Locale.forLanguageTag("vi-VN"), "%,d đ", ((Number) v).longValue()).replace(',', '.');
    }

    private static String tenTrangThai(String tt) {
        return switch (tt) {
            case "CHO_XAC_NHAN" -> "chờ lễ tân xác nhận";
            case "DA_XAC_NHAN" -> "đã xác nhận";
            case "DA_CHECK_IN" -> "đã check-in";
            case "DANG_KHAM" -> "đang khám";
            case "CHO_CLS" -> "đang làm cận lâm sàng";
            case "DA_CO_KET_QUA" -> "đã có kết quả";
            default -> tt;
        };
    }
}
