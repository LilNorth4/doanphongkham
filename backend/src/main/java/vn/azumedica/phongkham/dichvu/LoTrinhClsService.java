package vn.azumedica.phongkham.dichvu;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.ToIntBiFunction;
import java.util.stream.Collectors;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Dich;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Diem;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.KeHoach;

/**
 * UC15.5: gợi ý thứ tự làm cận lâm sàng của một lượt khám theo BR18 và lưu vào PhieuChiDinh.ThuTuGoiY.
 * Thứ tự là tuyến xong sớm nhất (ToiUuTuyenDi): đi qua mọi phòng cận lâm sàng rồi về phòng khám nhận kết quả và ra
 * quầy thu ngân, tính thời gian đi bộ trên sơ đồ (BR22), số người đang chờ ở từng phòng, thời gian làm và trả kết quả.
 * Thứ tự chỉ là gợi ý: phòng cận lâm sàng vẫn nhận bệnh nhân đến khác thứ tự (sau đó tính lại cho phần còn lại).
 */
@Service
public class LoTrinhClsService {

    /** Dịch vụ chưa khai thời gian thực hiện coi như 10 phút. */
    static final int PHUT_THUC_HIEN_MAC_DINH = 10;
    /** Thời gian thu ngân phục vụ một người (phút). */
    static final int PHUT_THU_NGAN = 3;
    /** Bác sĩ chưa có ca hôm nay: coi mỗi lượt khám 15 phút. */
    static final int PHUT_KHAM_MAC_DINH = 15;
    static final List<String> CHUA_LAM = List.of("CHO_THANH_TOAN", "CHO_THUC_HIEN");
    private static final List<String> CHO_BAC_SI = List.of("DA_CHECK_IN", "DANG_KHAM", "DA_CO_KET_QUA");

    /** Phiếu chưa làm của lượt khám và dữ liệu để tối ưu tuyến. */
    record DuLieuCls(List<Map<String, Object>> hang, List<Diem> diem, Map<Integer, Set<Integer>> canTruoc,
                     Map<Integer, Integer> soNguoiCho) {
    }

    /** Một đích cố định (phòng khám, quầy thu ngân) kèm thông tin hiển thị. */
    record DichCoTen(Dich dich, String maSoPhong, String tenPhong, int soNguoiCho) {
    }

    private final TruyVan tv;
    private final MatBangService matBang;
    private final DongHo dongHo;

    public LoTrinhClsService(TruyVan tv, MatBangService matBang, DongHo dongHo) {
        this.tv = tv;
        this.matBang = matBang;
        this.dongHo = dongHo;
    }

    /**
     * Tính lại thứ tự các phiếu chưa làm của lượt khám, lưu ThuTuGoiY và thời gian chờ dự kiến; trả về các bước theo thứ
     * tự (MaPCD, TenDV, MaSoPhong, DiChuyenGiay, ChoPhut). Không còn phiếu chưa làm thì trả danh sách rỗng.
     */
    @Transactional
    public List<Map<String, Object>> sapXep(Integer maLK) {
        DuLieuCls dl = napCls(maLK);
        if (dl == null) {
            return List.of();
        }
        DichCoTen kham = dichKham(maLK, true);
        DichCoTen thuNgan = dichThuNgan(maLK);
        ToiUuTuyenDi bo = new ToiUuTuyenDi(diemXuatPhat(maLK, dl.hang()), 0, dl.canTruoc(), diChuyen(false),
                kham == null ? null : kham.dich(), thuNgan == null ? null : thuNgan.dich());
        KeHoach kh = bo.toiUu(dl.diem(), null);
        Map<Integer, Map<String, Object>> theoMa = new HashMap<>();
        dl.hang().forEach(h -> theoMa.put((Integer) h.get("MaPCD"), h));
        List<Map<String, Object>> kq = new ArrayList<>();
        List<Object[]> ghi = new ArrayList<>();
        for (int i = 0; i < kh.buoc().size(); i++) {
            ToiUuTuyenDi.Buoc b = kh.buoc().get(i);
            int choPhut = (b.choGiay() + 59) / 60;
            ghi.add(new Object[] {b.diem().maPCD(), i + 1, choPhut});
            Map<String, Object> h = theoMa.get(b.diem().maPCD());
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("MaPCD", b.diem().maPCD());
            m.put("TenDV", h.get("TenDV"));
            m.put("MaSoPhong", h.get("MaSoPhong"));
            m.put("TrangThai", h.get("TrangThai"));
            m.put("DiChuyenGiay", b.diChuyenGiay());
            m.put("ChoPhut", choPhut);
            m.put("PhongKhongHoatDong", b.diem().nhom() == 2);
            kq.add(m);
        }
        tv.capNhatHangLoat("PhieuChiDinh", "MaPCD", List.of("ThuTuGoiY", "ThoiGianChoDuKien"), ghi);
        return kq;
    }

    /** Câu hướng dẫn cho bệnh nhân: phòng tiếp theo (đi bộ, chờ dự kiến) rồi các phòng sau. */
    static String moTa(List<Map<String, Object>> loTrinh) {
        Map<String, Object> dau = loTrinh.get(0);
        StringBuilder sb = new StringBuilder("Mời bạn đến phòng " + dau.get("MaSoPhong") + " (" + dau.get("TenDV") + ")");
        int diBo = (Integer) dau.get("DiChuyenGiay");
        if (diBo > 0) {
            sb.append(", đi khoảng ").append(Math.max(1, (diBo + 30) / 60)).append(" phút");
        }
        int cho = (Integer) dau.get("ChoPhut");
        sb.append(cho > 0 ? ", chờ dự kiến " + cho + " phút" : ", hiện không phải chờ");
        if (loTrinh.size() > 1) {
            sb.append(". Sau đó: ").append(loTrinh.stream().skip(1)
                    .map(b -> b.get("MaSoPhong") + " (" + b.get("TenDV") + ")").collect(Collectors.joining(" → ")));
        }
        return sb.append('.').toString();
    }

    // ================= Dữ liệu dùng chung với TuyenDiService =================

    /** Phiếu chưa làm (chờ tạm thu, chờ thực hiện) của lượt khám kèm dữ liệu tối ưu; null nếu không còn phiếu nào. */
    DuLieuCls napCls(Integer maLK) {
        List<Map<String, Object>> hang = tv.ds("""
                SELECT p.MaPCD, p.MaDV, p.MaPhong, p.TrangThai, dv.TenDV, dv.YeuCauNhinAn, dv.ThoiGianThucHien,
                       dv.ThoiGianTraKetQua, ph.MaSoPhong, ph.TenPhong,
                       EXISTS (SELECT 1 FROM NhanVien nv WHERE nv.MaPhongPhuTrach = p.MaPhong
                               AND nv.TrangThai = 'HOAT_DONG') AS CoBacSi
                FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV JOIN Phong ph ON ph.MaPhong = p.MaPhong
                WHERE p.MaLK = ? AND p.TrangThai IN (?) ORDER BY p.MaPCD""", maLK, CHUA_LAM);
        if (hang.isEmpty()) {
            return null;
        }
        Set<Integer> dsDV = new HashSet<>();
        hang.forEach(h -> dsDV.add((Integer) h.get("MaDV")));
        Map<Integer, Set<Integer>> canTruoc = new HashMap<>();   // dịch vụ -> dịch vụ (chưa làm) phải xong trước
        for (Map<String, Object> r : tv.ds(
                "SELECT MaDV, MaDVTruoc FROM RangBuocDichVu WHERE MaDV IN (?) AND MaDVTruoc IN (?)", dsDV, dsDV)) {
            canTruoc.computeIfAbsent((Integer) r.get("MaDV"), k -> new HashSet<>()).add((Integer) r.get("MaDVTruoc"));
        }
        Set<Integer> phong = new HashSet<>();
        hang.forEach(h -> phong.add((Integer) h.get("MaPhong")));
        Map<Integer, int[]> hangCho = hangChoCls(maLK, phong);   // phòng -> [giây chờ, số người]
        Map<Integer, Integer> diemPhong = diemCuaPhong();
        List<Diem> ds = new ArrayList<>();
        Map<Integer, Integer> soNguoi = new HashMap<>();
        for (Map<String, Object> h : hang) {
            int maDV = (Integer) h.get("MaDV");
            int maPhong = (Integer) h.get("MaPhong");
            boolean nhinAn = so(h.get("YeuCauNhinAn"), 0) == 1;
            int nhom = so(h.get("CoBacSi"), 0) == 0 ? 2 : nhinAn ? 0 : 1;
            int[] cho = hangCho.getOrDefault(maPhong, new int[] {0, 0});
            ds.add(new Diem((Integer) h.get("MaPCD"), maDV, diemPhong.get(maPhong), nhom,
                    60 * so(h.get("ThoiGianThucHien"), PHUT_THUC_HIEN_MAC_DINH),
                    60 * so(h.get("ThoiGianTraKetQua"), 0), cho[0]));
            soNguoi.put(maPhong, cho[1]);
        }
        return new DuLieuCls(hang, ds, canTruoc, soNguoi);
    }

    /** Thời gian đi nhanh nhất (giây) giữa hai điểm, có nhớ kết quả Dijkstra theo điểm xuất phát. */
    ToIntBiFunction<Integer, Integer> diChuyen(boolean tranhCauThang) {
        Map<Integer, Map<Integer, Integer>> boNho = new HashMap<>();
        return (tu, den) -> {
            if (tu == null || den == null) {
                return 0;                                          // chưa vẽ trên sơ đồ: bỏ qua thời gian đi
            }
            return boNho.computeIfAbsent(tu, t -> matBang.thoiGianTu(t, tranhCauThang)).getOrDefault(den, 0);
        };
    }

    /**
     * Phòng khám của lượt (theo ca): chờ = số người đang chờ bác sĩ × thời lượng khung giờ; quayLai = đã có kết quả
     * quay lại (BR16: được xếp ưu tiên, đọc kết quả mất khoảng nửa lượt khám) nên tính một nửa.
     */
    DichCoTen dichKham(Integer maLK, boolean quayLai) {
        Map<String, Object> p = tv.mot("""
                SELECT lk.MaBS, lk.NgayKham, ph.MaPhong, ph.MaSoPhong, ph.TenPhong, ca.ThoiLuongKhungGio
                FROM LuotKham lk JOIN KhungGio kg ON kg.MaKG = lk.MaKG JOIN CaLamViec ca ON ca.MaCa = kg.MaCa
                JOIN Phong ph ON ph.MaPhong = ca.MaPhong WHERE lk.MaLK = ?""", maLK);
        if (p == null) {
            return null;
        }
        int phut = so(p.get("ThoiLuongKhungGio"), PHUT_KHAM_MAC_DINH);
        int soNguoi = (int) tv.dem("""
                SELECT COUNT(*) FROM LuotKham WHERE MaBS = ? AND NgayKham = ? AND MaLK <> ? AND TrangThai IN (?)""",
                p.get("MaBS"), p.get("NgayKham"), maLK, CHO_BAC_SI);
        double heSo = quayLai ? 0.5 : 1;
        Dich d = new Dich(diemCuaPhong().get((Integer) p.get("MaPhong")), (int) (soNguoi * phut * 60 * heSo),
                (int) (phut * 60 * heSo));
        return new DichCoTen(d, (String) p.get("MaSoPhong"), (String) p.get("TenPhong"), soNguoi);
    }

    /** Quầy thu ngân: chờ = số hóa đơn hôm nay của người khác chưa thanh toán × 3 phút. */
    DichCoTen dichThuNgan(Integer maLK) {
        Integer diem = diemLoai("QUAY_THU_NGAN");
        int soNguoi = (int) tv.dem("""
                SELECT COUNT(*) FROM HoaDon WHERE TrangThai = 'CHUA_THANH_TOAN' AND MaLK <> ? AND NgayLap >= ?""",
                maLK, dongHo.homNay().atStartOfDay());
        Dich d = new Dich(diem, soNguoi * PHUT_THU_NGAN * 60, PHUT_THU_NGAN * 60);
        return new DichCoTen(d, null, "Quầy thu ngân", soNguoi);
    }

    /**
     * BR22: vị trí gần nhất hệ thống biết. Đang làm ở phòng cận lâm sàng: phòng đó; còn phiếu chờ thanh toán: quầy thu
     * ngân; đã làm phòng cận lâm sàng: phòng vừa xong; đã tạm thu: quầy thu ngân; còn lại: quầy tiếp đón.
     */
    Integer diemXuatPhat(Integer maLK, List<Map<String, Object>> chuaLam) {
        Integer dangLam = tv.giaTri("""
                SELECT MIN(d.MaDiem) FROM PhieuChiDinh p JOIN DiemNut d ON d.MaPhong = p.MaPhong
                WHERE p.MaLK = ? AND p.TrangThai = 'DANG_THUC_HIEN'""", maLK);
        if (dangLam != null) {
            return dangLam;
        }
        if (chuaLam.stream().anyMatch(h -> "CHO_THANH_TOAN".equals(h.get("TrangThai")))) {
            return diemLoai("QUAY_THU_NGAN");
        }
        Integer vuaXong = tv.giaTri("""
                SELECT d.MaDiem FROM PhieuChiDinh p JOIN DiemNut d ON d.MaPhong = p.MaPhong
                WHERE p.MaLK = ? AND p.TrangThai = 'CO_KET_QUA' ORDER BY p.ThoiDiemCoKetQua DESC, d.MaDiem""", maLK);
        if (vuaXong != null) {
            return vuaXong;
        }
        boolean daTamThu = tv.dem("SELECT COUNT(*) FROM PhieuChiDinh WHERE MaLK = ? AND MaBL IS NOT NULL", maLK) > 0;
        return diemLoai(daTamThu ? "QUAY_THU_NGAN" : "QUAY_TIEP_DON");
    }

    Integer diemLoai(String loai) {
        return tv.giaTri("SELECT MIN(MaDiem) FROM DiemNut WHERE LoaiDiem = ?", loai);
    }

    private Map<Integer, Integer> diemCuaPhong() {
        Map<Integer, Integer> kq = new HashMap<>();
        tv.ds("SELECT MaDiem, MaPhong FROM DiemNut WHERE MaPhong IS NOT NULL")
                .forEach(d -> kq.putIfAbsent((Integer) d.get("MaPhong"), (Integer) d.get("MaDiem")));
        return kq;
    }

    /**
     * Hàng chờ hôm nay ở từng phòng cận lâm sàng: [tổng thời gian thực hiện (giây) các phiếu của người khác đang chờ,
     * đang làm; số người].
     */
    private Map<Integer, int[]> hangChoCls(Integer maLK, Set<Integer> phong) {
        Map<Integer, int[]> kq = new HashMap<>();
        for (Map<String, Object> r : tv.ds("""
                SELECT p.MaPhong, SUM(COALESCE(dv.ThoiGianThucHien, ?)) AS Phut, COUNT(DISTINCT p.MaLK) AS SoNguoi
                FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV
                WHERE p.MaPhong IN (?) AND p.MaLK <> ? AND p.TrangThai IN ('CHO_THUC_HIEN', 'DANG_THUC_HIEN')
                  AND p.ThoiDiemChiDinh >= ?
                GROUP BY p.MaPhong""", PHUT_THUC_HIEN_MAC_DINH, phong, maLK, dongHo.homNay().atStartOfDay())) {
            kq.put((Integer) r.get("MaPhong"), new int[] {60 * so(r.get("Phut"), 0), so(r.get("SoNguoi"), 0)});
        }
        return kq;
    }

    /** Số nguyên từ cột SQL (Number; Boolean là 1/0); null thì macDinh. */
    static int so(Object v, int macDinh) {
        if (v instanceof Boolean b) {
            return b ? 1 : 0;
        }
        return v instanceof Number n ? n.intValue() : macDinh;
    }
}
