package vn.vietbac.phongkham.dichvu;

import java.util.ArrayList;
import java.util.Comparator;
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

import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.TruyVan;

/**
 * UC15.5: gợi ý thứ tự làm cận lâm sàng của một lượt khám theo BR18 và lưu vào PhieuChiDinh.ThuTuGoiY.
 * Mỗi bước chọn trong các phiếu đã làm xong dịch vụ phải làm trước:
 * (1) nhịn ăn hoặc là dịch vụ phải làm trước dịch vụ khác lên trước, phòng không có bác sĩ phụ trách xuống cuối;
 * (2) thời gian trả kết quả dài lên trước để kết quả xử lý song song;
 * (3) tổng thời gian đi từ vị trí hiện tại (BR22), chờ ở phòng và thực hiện nhỏ hơn lên trước.
 * Thứ tự chỉ là gợi ý: phòng cận lâm sàng vẫn nhận bệnh nhân đến khác thứ tự (sau đó tính lại cho phần còn lại).
 */
@Service
public class LoTrinhClsService {

    /** Dịch vụ chưa khai thời gian thực hiện coi như 10 phút. */
    static final int PHUT_THUC_HIEN_MAC_DINH = 10;
    static final List<String> CHUA_LAM = List.of("CHO_THANH_TOAN", "CHO_THUC_HIEN");

    /** Một phiếu chưa làm; nhom: 0 ưu tiên, 1 bình thường, 2 phòng không có bác sĩ phụ trách. */
    record Phieu(int maPCD, int maDV, int maPhong, int nhom, int traKetQuaPhut, int thucHienGiay) {
    }

    /** Kết quả một bước: phiếu, thời gian đi từ vị trí trước (giây), chờ dự kiến ở phòng (giây). */
    record Buoc(Phieu phieu, int diChuyenGiay, int choGiay) {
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
        List<Map<String, Object>> hang = tv.ds("""
                SELECT p.MaPCD, p.MaDV, p.MaPhong, p.TrangThai, dv.TenDV, dv.YeuCauNhinAn, dv.ThoiGianThucHien,
                       dv.ThoiGianTraKetQua, ph.MaSoPhong,
                       EXISTS (SELECT 1 FROM NhanVien nv WHERE nv.MaPhongPhuTrach = p.MaPhong
                               AND nv.TrangThai = 'HOAT_DONG') AS CoBacSi
                FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV JOIN Phong ph ON ph.MaPhong = p.MaPhong
                WHERE p.MaLK = ? AND p.TrangThai IN (?) ORDER BY p.MaPCD""", maLK, CHUA_LAM);
        if (hang.isEmpty()) {
            return List.of();
        }
        Set<Integer> dsDV = new HashSet<>();
        hang.forEach(h -> dsDV.add((Integer) h.get("MaDV")));
        Map<Integer, Set<Integer>> canTruoc = new HashMap<>();   // dịch vụ -> dịch vụ (chưa làm) phải xong trước
        Set<Integer> laTruoc = new HashSet<>();                  // dịch vụ phải làm trước một dịch vụ khác
        for (Map<String, Object> r : tv.ds(
                "SELECT MaDV, MaDVTruoc FROM RangBuocDichVu WHERE MaDV IN (?) AND MaDVTruoc IN (?)", dsDV, dsDV)) {
            canTruoc.computeIfAbsent((Integer) r.get("MaDV"), k -> new HashSet<>()).add((Integer) r.get("MaDVTruoc"));
            laTruoc.add((Integer) r.get("MaDVTruoc"));
        }
        List<Phieu> ds = new ArrayList<>();
        Map<Integer, Map<String, Object>> theoMa = new HashMap<>();
        for (Map<String, Object> h : hang) {
            int maDV = (Integer) h.get("MaDV");
            boolean uuTien = Boolean.TRUE.equals(h.get("YeuCauNhinAn")) || laTruoc.contains(maDV);
            int nhom = so(h.get("CoBacSi"), 0) == 0 ? 2 : uuTien ? 0 : 1;
            Phieu p = new Phieu((Integer) h.get("MaPCD"), maDV, (Integer) h.get("MaPhong"), nhom,
                    so(h.get("ThoiGianTraKetQua"), 0), 60 * so(h.get("ThoiGianThucHien"), PHUT_THUC_HIEN_MAC_DINH));
            ds.add(p);
            theoMa.put(p.maPCD(), h);
        }
        Map<Integer, Integer> choGiay = choCuaPhong(maLK, ds);
        Map<Integer, Integer> diemPhong = new HashMap<>();
        tv.ds("SELECT MaDiem, MaPhong FROM DiemNut WHERE MaPhong IS NOT NULL")
                .forEach(d -> diemPhong.putIfAbsent((Integer) d.get("MaPhong"), (Integer) d.get("MaDiem")));
        Map<Integer, Map<Integer, Integer>> boNho = new HashMap<>();
        ToIntBiFunction<Integer, Integer> diChuyen = (tuDiem, maPhong) -> {
            Integer den = diemPhong.get(maPhong);
            if (tuDiem == null || den == null) {
                return 0;                                          // chưa vẽ trên sơ đồ: bỏ qua thời gian đi
            }
            return boNho.computeIfAbsent(tuDiem, matBang::thoiGianTu).getOrDefault(den, 0);
        };

        List<Buoc> thuTu = thuTu(ds, canTruoc, diemXuatPhat(maLK, hang), diemPhong, choGiay, diChuyen);
        List<Map<String, Object>> kq = new ArrayList<>();
        for (int i = 0; i < thuTu.size(); i++) {
            Buoc b = thuTu.get(i);
            tv.capNhat("UPDATE PhieuChiDinh SET ThuTuGoiY = ?, ThoiGianChoDuKien = ? WHERE MaPCD = ?",
                    i + 1, (b.choGiay() + 59) / 60, b.phieu().maPCD());
            Map<String, Object> h = theoMa.get(b.phieu().maPCD());
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("MaPCD", b.phieu().maPCD());
            m.put("TenDV", h.get("TenDV"));
            m.put("MaSoPhong", h.get("MaSoPhong"));
            m.put("TrangThai", h.get("TrangThai"));
            m.put("DiChuyenGiay", b.diChuyenGiay());
            m.put("ChoPhut", (b.choGiay() + 59) / 60);
            m.put("PhongKhongHoatDong", b.phieu().nhom() == 2);
            kq.add(m);
        }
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

    /**
     * Sắp xếp tham lam theo BR18 (tách riêng để kiểm thử): mỗi bước chọn phiếu tốt nhất trong các phiếu đã xong dịch vụ
     * phải làm trước, rồi coi bệnh nhân đang ở phòng đó. Ràng buộc bị vòng (không xảy ra vì danh mục chặn) thì lấy tiếp
     * theo thứ tự ưu tiên để không bỏ sót phiếu.
     */
    static List<Buoc> thuTu(List<Phieu> ds, Map<Integer, Set<Integer>> canTruoc, Integer diemXuatPhat,
                            Map<Integer, Integer> diemPhong, Map<Integer, Integer> choGiay,
                            ToIntBiFunction<Integer, Integer> diChuyen) {
        List<Phieu> con = new ArrayList<>(ds);
        Set<Integer> daXep = new HashSet<>();
        List<Buoc> kq = new ArrayList<>();
        Integer viTri = diemXuatPhat;
        while (!con.isEmpty()) {
            Set<Integer> dvCon = new HashSet<>();
            con.forEach(p -> dvCon.add(p.maDV()));
            List<Phieu> sanSang = con.stream().filter(p -> canTruoc.getOrDefault(p.maDV(), Set.of()).stream()
                    .noneMatch(t -> dvCon.contains(t) && !daXep.contains(t))).toList();
            List<Phieu> chon = sanSang.isEmpty() ? con : sanSang;
            Integer tu = viTri;
            Comparator<Phieu> uuTien = Comparator.comparingInt(Phieu::nhom)
                    .thenComparing(Comparator.comparingInt(Phieu::traKetQuaPhut).reversed())
                    .thenComparingInt(p -> diChuyen.applyAsInt(tu, p.maPhong())
                            + choGiay.getOrDefault(p.maPhong(), 0) + p.thucHienGiay())
                    .thenComparingInt(Phieu::maPCD);
            Phieu tot = chon.stream().min(uuTien).orElseThrow();
            kq.add(new Buoc(tot, diChuyen.applyAsInt(tu, tot.maPhong()), choGiay.getOrDefault(tot.maPhong(), 0)));
            con.remove(tot);
            daXep.add(tot.maDV());
            viTri = diemPhong.getOrDefault(tot.maPhong(), viTri);
        }
        return kq;
    }

    /** Chờ dự kiến (giây) ở từng phòng: tổng thời gian thực hiện các phiếu của người khác đang chờ, đang làm hôm nay. */
    private Map<Integer, Integer> choCuaPhong(Integer maLK, List<Phieu> ds) {
        Set<Integer> phong = new HashSet<>();
        ds.forEach(p -> phong.add(p.maPhong()));
        Map<Integer, Integer> kq = new HashMap<>();
        for (Map<String, Object> r : tv.ds("""
                SELECT p.MaPhong, SUM(COALESCE(dv.ThoiGianThucHien, ?)) AS Phut
                FROM PhieuChiDinh p JOIN DichVu dv ON dv.MaDV = p.MaDV
                WHERE p.MaPhong IN (?) AND p.MaLK <> ? AND p.TrangThai IN ('CHO_THUC_HIEN', 'DANG_THUC_HIEN')
                  AND p.ThoiDiemChiDinh >= ?
                GROUP BY p.MaPhong""", PHUT_THUC_HIEN_MAC_DINH, phong, maLK, dongHo.homNay().atStartOfDay())) {
            kq.put((Integer) r.get("MaPhong"), 60 * so(r.get("Phut"), 0));
        }
        return kq;
    }

    /**
     * BR22: vị trí gần nhất hệ thống biết. Còn phiếu chờ thanh toán: quầy thu ngân; đã làm phòng cận lâm sàng: phòng vừa
     * xong; đã tạm thu: quầy thu ngân; còn lại: quầy tiếp đón.
     */
    private Integer diemXuatPhat(Integer maLK, List<Map<String, Object>> chuaLam) {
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

    private Integer diemLoai(String loai) {
        return tv.giaTri("SELECT MIN(MaDiem) FROM DiemNut WHERE LoaiDiem = ?", loai);
    }

    /** Số nguyên từ cột SQL (Number; Boolean là 1/0); null thì macDinh. */
    private static int so(Object v, int macDinh) {
        if (v instanceof Boolean b) {
            return b ? 1 : 0;
        }
        return v instanceof Number n ? n.intValue() : macDinh;
    }
}
