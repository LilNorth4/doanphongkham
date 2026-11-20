package vn.azumedica.phongkham.dichvu;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.ToIntBiFunction;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import vn.azumedica.phongkham.chung.DongHo;
import vn.azumedica.phongkham.chung.KhongTimThay;
import vn.azumedica.phongkham.chung.LoiNghiepVu;
import vn.azumedica.phongkham.chung.TruyVan;
import vn.azumedica.phongkham.dichvu.LoTrinhClsService.DichCoTen;
import vn.azumedica.phongkham.dichvu.LoTrinhClsService.DuLieuCls;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Diem;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.KeHoach;
import vn.azumedica.phongkham.xacthuc.NguoiDung;

/**
 * Gợi ý tuyến đi trong ngày khám cho bệnh nhân (UC15.5, BR18, BR22): từ vị trí hiện tại, lần lượt các phòng cận lâm
 * sàng còn phải làm, quay lại phòng khám nhận kết quả rồi ra quầy thu ngân. Bệnh nhân được chọn phòng muốn đến tiếp
 * theo; hệ thống xếp phần còn lại cho xong sớm nhất và so sánh với tuyến tốt nhất. Mỗi chặng kèm đường đi ngắn nhất
 * trên sơ đồ mặt bằng. Chỉ xem, không đổi thứ tự gợi ý đã lưu.
 */
@Service
public class TuyenDiService {

    private final TruyVan tv;
    private final DongHo dongHo;
    private final NguoiThanService nguoiThan;
    private final LoTrinhClsService loTrinh;
    private final MatBangService matBang;

    public TuyenDiService(TruyVan tv, DongHo dongHo, NguoiThanService nguoiThan, LoTrinhClsService loTrinh,
                          MatBangService matBang) {
        this.tv = tv;
        this.dongHo = dongHo;
        this.nguoiThan = nguoiThan;
        this.loTrinh = loTrinh;
        this.matBang = matBang;
    }

    /**
     * @param tiepTheo      MaPCD bệnh nhân muốn đến tiếp theo (null: theo gợi ý)
     * @param tuDiem        điểm bệnh nhân đang đứng (null: vị trí gần nhất hệ thống biết, BR22)
     * @param tranhCauThang người đi lại khó khăn: không đi cầu thang bộ
     */
    @Transactional(readOnly = true)
    public Map<String, Object> tuyenDi(NguoiDung nd, Integer maLK, Integer tiepTheo, Integer tuDiem, boolean tranhCauThang) {
        Map<String, Object> lk = tv.mot("""
                SELECT MaLK, TrangThai FROM LuotKham WHERE MaLK = ? AND MaBN IN (?) AND NgayKham = ?""",
                maLK, nguoiThan.quanLy(nd), dongHo.homNay());
        if (lk == null) {
            throw new KhongTimThay("Không tìm thấy lượt khám hôm nay");
        }
        if (tuDiem != null && tv.dem("SELECT COUNT(*) FROM DiemNut WHERE MaDiem = ?", tuDiem) == 0) {
            throw new LoiNghiepVu("Vị trí hiện tại không có trên sơ đồ");
        }
        String trangThai = (String) lk.get("TrangThai");
        DuLieuCls dl = "CHO_CLS".equals(trangThai) ? loTrinh.napCls(maLK) : null;
        List<Map<String, Object>> chuaLam = dl == null ? List.of() : dl.hang();
        Integer xuatPhat = tuDiem != null ? tuDiem : loTrinh.diemXuatPhat(maLK, chuaLam);
        ToIntBiFunction<Integer, Integer> diChuyen = loTrinh.diChuyen(tranhCauThang);

        Map<String, Object> kq = new LinkedHashMap<>();
        kq.put("MaLK", maLK);
        kq.put("TrangThai", trangThai);
        kq.put("XuatPhat", xuatPhat);
        kq.put("TranhCauThang", tranhCauThang);
        kq.put("SoDo", matBang.soDo());
        if (!List.of("DA_CHECK_IN", "CHO_CLS", "DA_CO_KET_QUA").contains(trangThai)) {
            kq.put("ThongBao", "DANG_KHAM".equals(trangThai) ? "Bạn đang được khám, chưa cần di chuyển."
                    : "Lượt khám không còn điểm cần đến.");
            kq.put("Buoc", List.of());
            kq.put("LuaChon", List.of());
            return kq;
        }
        DichCoTen kham = loTrinh.dichKham(maLK, !"DA_CHECK_IN".equals(trangThai));
        DichCoTen thuNgan = "DA_CHECK_IN".equals(trangThai) ? null : loTrinh.dichThuNgan(maLK);
        boolean phaiTamThu = chuaLam.stream().anyMatch(h -> "CHO_THANH_TOAN".equals(h.get("TrangThai")));
        List<Map<String, Object>> buoc = new ArrayList<>();
        Integer viTri = xuatPhat;
        int t = 0;
        if (phaiTamThu) {                                      // phải tạm thu xong mới làm cận lâm sàng (BR09)
            DichCoTen tn = loTrinh.dichThuNgan(maLK);
            int di = diChuyen.applyAsInt(viTri, tn.dich().diem());
            int cho = Math.max(0, tn.dich().choGiay() - di);
            buoc.add(buoc("TAM_THU", "Tạm thu tiền cận lâm sàng", null, tn.tenPhong(), tn.dich().diem(), di, cho,
                    tn.dich().phucVuGiay(), t + di, tn.soNguoiCho(), null));
            t += di + cho + tn.dich().phucVuGiay();
            viTri = tn.dich().diem() != null ? tn.dich().diem() : viTri;
        }
        ToiUuTuyenDi bo = new ToiUuTuyenDi(viTri, t, dl == null ? Map.of() : dl.canTruoc(), diChuyen,
                kham == null ? null : kham.dich(), thuNgan == null ? null : thuNgan.dich());
        List<Diem> dsCls = dl == null ? List.of() : dl.diem();
        KeHoach tot = bo.toiUu(dsCls, null);
        KeHoach chon = tot;
        if (tiepTheo != null) {
            chon = bo.toiUu(dsCls, tiepTheo);
            if (chon == null) {
                Diem d = dsCls.stream().filter(x -> x.maPCD() == tiepTheo).findFirst()
                        .orElseThrow(() -> new LoiNghiepVu("Phòng đã chọn không còn trong lộ trình"));
                String lyDo = bo.lyDoKhongDiDau(dsCls, d, tenDichVu(dl));
                throw new LoiNghiepVu(lyDo != null ? lyDo : "Chưa thể đến phòng này lúc này");
            }
        }
        themBuocCls(buoc, chon, dl);
        themBuocCuoi(buoc, chon, kham, thuNgan);
        noiDuong(buoc, xuatPhat, tranhCauThang);

        LocalDateTime bayGio = dongHo.bayGio();
        kq.put("BayGio", bayGio);
        kq.put("TongGiay", chon.xongLucGiay());
        kq.put("TongDiBoGiay", chon.tongDiBoGiay() + (phaiTamThu ? (Integer) buoc.get(0).get("DiChuyenGiay") : 0));
        kq.put("ChoKetQuaGiay", chon.choKetQuaGiay());
        kq.put("GioDuKienXong", bayGio.plusSeconds(chon.xongLucGiay()));
        kq.put("GoiY", tot.buoc().isEmpty() ? null : tot.buoc().get(0).diem().maPCD());
        kq.put("DaChon", tiepTheo);
        kq.put("ChamHonGiay", chon.xongLucGiay() - tot.xongLucGiay());
        for (Map<String, Object> b : buoc) {
            b.put("DenLuc", bayGio.plusSeconds((Integer) b.remove("DenGiay")));
        }
        kq.put("Buoc", buoc);
        kq.put("LuaChon", luaChon(bo, dsCls, dl, tot));
        return kq;
    }

    /** Mỗi phòng cận lâm sàng có thể đi tiếp theo: tuyến tốt nhất nếu đi phòng đó trước, chậm hơn gợi ý bao lâu. */
    private List<Map<String, Object>> luaChon(ToiUuTuyenDi bo, List<Diem> ds, DuLieuCls dl, KeHoach tot) {
        if (dl == null) {
            return List.of();
        }
        Map<Integer, Map<String, Object>> theoMa = theoMa(dl);
        Map<Integer, String> ten = tenDichVu(dl);
        List<Map<String, Object>> kq = new ArrayList<>();
        for (Diem d : ds) {
            Map<String, Object> h = theoMa.get(d.maPCD());
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("MaPCD", d.maPCD());
            m.put("TenDV", h.get("TenDV"));
            m.put("MaSoPhong", h.get("MaSoPhong"));
            m.put("SoNguoiCho", dl.soNguoiCho().getOrDefault((Integer) h.get("MaPhong"), 0));
            m.put("ChoGiay", d.choGiay());
            KeHoach k = bo.toiUu(ds, d.maPCD());
            m.put("HopLe", k != null);
            m.put("LyDo", k != null ? null : bo.lyDoKhongDiDau(ds, d, ten));
            boolean laGoiY = !tot.buoc().isEmpty() && tot.buoc().get(0).diem().maPCD() == d.maPCD();
            m.put("LuuY", k == null || laGoiY ? null : bo.luuYDiDau(ds, d));
            m.put("TongGiay", k == null ? null : k.xongLucGiay());
            m.put("ChamHonGiay", k == null ? null : k.xongLucGiay() - tot.xongLucGiay());
            kq.add(m);
        }
        kq.sort(Comparator.comparing((Map<String, Object> m) -> !(Boolean) m.get("HopLe"))
                .thenComparing(m -> m.get("TongGiay") == null ? Integer.MAX_VALUE : (Integer) m.get("TongGiay")));
        return kq;
    }

    private void themBuocCls(List<Map<String, Object>> buoc, KeHoach kh, DuLieuCls dl) {
        if (dl == null) {
            return;
        }
        Map<Integer, Map<String, Object>> theoMa = theoMa(dl);
        for (ToiUuTuyenDi.Buoc b : kh.buoc()) {
            Map<String, Object> h = theoMa.get(b.diem().maPCD());
            Map<String, Object> m = buoc("CLS", (String) h.get("TenDV"), (String) h.get("MaSoPhong"),
                    (String) h.get("TenPhong"), b.diem().diem(), b.diChuyenGiay(), b.choGiay(), b.diem().thucHienGiay(),
                    b.denLucGiay(), dl.soNguoiCho().getOrDefault((Integer) h.get("MaPhong"), 0), b.diem().maPCD());
            m.put("TraKetQuaGiay", b.diem().traKetQuaGiay());
            m.put("PhongKhongHoatDong", b.diem().nhom() == 2);
            buoc.add(m);
        }
    }

    private void themBuocCuoi(List<Map<String, Object>> buoc, KeHoach kh, DichCoTen kham, DichCoTen thuNgan) {
        if (kham != null) {
            Map<String, Object> m = buoc("KHAM", thuNgan == null ? "Khám bệnh" : "Quay lại phòng khám nhận kết quả",
                    kham.maSoPhong(), kham.tenPhong(), kham.dich().diem(), kh.diVeKhamGiay(),
                    kh.choKhamGiay(), kham.dich().phucVuGiay(), kh.denKhamLucGiay(), kham.soNguoiCho(), null);
            m.put("ChoKetQuaGiay", kh.choKetQuaGiay());
            buoc.add(m);
        }
        if (thuNgan != null) {
            buoc.add(buoc("THU_NGAN", "Thanh toán", null, thuNgan.tenPhong(), thuNgan.dich().diem(), kh.diThuNganGiay(),
                    kh.choThuNganGiay(), thuNgan.dich().phucVuGiay(), kh.denThuNganLucGiay(), thuNgan.soNguoiCho(), null));
        }
    }

    /** Gắn đường đi ngắn nhất trên sơ đồ cho từng chặng (null nếu một đầu chưa có trên sơ đồ hoặc không có đường). */
    private void noiDuong(List<Map<String, Object>> buoc, Integer xuatPhat, boolean tranhCauThang) {
        Integer tu = xuatPhat;
        for (Map<String, Object> b : buoc) {
            Integer den = (Integer) b.get("MaDiem");
            Map<String, Object> duong = null;
            if (tu != null && den != null && !tu.equals(den)) {
                try {
                    duong = matBang.chiDuong(tu, den, tranhCauThang);
                } catch (LoiNghiepVu e) {
                    duong = null;                              // hai điểm không nối với nhau: vẫn hiện bước, không vẽ
                }
            }
            b.put("Duong", duong);
            if (den != null) {
                tu = den;
            }
        }
    }

    private static Map<String, Object> buoc(String loai, String ten, String maSoPhong, String tenPhong, Integer maDiem,
                                            int di, int cho, int phucVu, int denGiay, int soNguoi, Integer maPCD) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("Loai", loai);
        m.put("Ten", ten);
        m.put("MaPCD", maPCD);
        m.put("MaSoPhong", maSoPhong);
        m.put("TenPhong", tenPhong);
        m.put("MaDiem", maDiem);
        m.put("DiChuyenGiay", di);
        m.put("ChoGiay", cho);
        m.put("ThucHienGiay", phucVu);
        m.put("SoNguoiCho", soNguoi);
        m.put("DenGiay", denGiay);
        return m;
    }

    private static Map<Integer, Map<String, Object>> theoMa(DuLieuCls dl) {
        Map<Integer, Map<String, Object>> m = new HashMap<>();
        dl.hang().forEach(h -> m.put((Integer) h.get("MaPCD"), h));
        return m;
    }

    private static Map<Integer, String> tenDichVu(DuLieuCls dl) {
        Map<Integer, String> m = new HashMap<>();
        if (dl != null) {
            dl.hang().forEach(h -> m.put((Integer) h.get("MaDV"), (String) h.get("TenDV")));
        }
        return m;
    }
}
