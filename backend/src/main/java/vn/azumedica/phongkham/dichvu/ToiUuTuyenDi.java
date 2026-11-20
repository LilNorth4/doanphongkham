package vn.azumedica.phongkham.dichvu;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.ToIntBiFunction;

/**
 * Tối ưu tuyến đi của bệnh nhân trong ngày khám (UC15.5, BR18, BR22): làm hết các phòng cận lâm sàng rồi quay lại
 * phòng khám nhận kết quả, sau cùng ra quầy thu ngân. Không phụ thuộc CSDL để kiểm thử riêng.
 *
 * <p>Mô phỏng một thứ tự: tại mỗi phòng, đến lúc t thì chờ max(0, hàng chờ hiện tại − t) vì những người đứng trước
 * vẫn được làm trong lúc bệnh nhân đang đi phòng khác (người đến sau xếp sau nên không làm hàng của mình dài thêm).
 * Kết quả có sau khi làm xong + thời gian trả kết quả; về phòng khám sớm hơn thì phải chờ kết quả. Mục tiêu nhỏ nhất:
 * (1) thời điểm xong cả tuyến + phạt nhịn ăn, (2) tổng thời gian đi bộ, (3) phòng trả kết quả lâu làm trước, (4) mã phiếu.
 * Phạt nhịn ăn: dịch vụ yêu cầu nhịn ăn (nhóm 0) bắt đầu muộn bao nhiêu thì cộng một nửa chừng ấy (bệnh nhân đang nhịn
 * đói nên làm sớm), nhưng vẫn cho làm tiện đường một dịch vụ cùng phòng / cùng tầng trước nếu tiết kiệm được thời gian.
 *
 * <p>Ràng buộc cứng: dịch vụ phải làm trước (RangBuocDichVu) giữ đúng thứ tự; phòng không có bác sĩ phụ trách (nhóm 2)
 * xuống cuối. Ràng buộc mâu thuẫn (vòng) thì bỏ ràng buộc làm trước để vẫn xếp đủ phiếu.
 */
final class ToiUuTuyenDi {

    /** Tối đa số phòng tìm vét cạn (8! = 40 320 thứ tự, có cắt nhánh); nhiều hơn thì xếp tham lam. */
    static final int TOI_DA_VET_CAN = 8;
    /** Mỗi giây trì hoãn dịch vụ nhịn ăn tính thêm bấy nhiêu giây vào mục tiêu. */
    static final double HE_SO_PHAT_NHIN_AN = 0.5;

    /** Một phòng cận lâm sàng cần đến; diem: điểm cửa phòng trên sơ đồ (null nếu chưa vẽ). */
    record Diem(int maPCD, int maDV, Integer diem, int nhom, int thucHienGiay, int traKetQuaGiay, int choGiay) {
    }

    /** Đích cố định sau phần cận lâm sàng (phòng khám, quầy thu ngân); diem null là không cần đi. */
    record Dich(Integer diem, int choGiay, int phucVuGiay) {
    }

    /** Một bước của tuyến: đi, chờ, đến lúc (giây tính từ bây giờ), xong lúc. */
    record Buoc(Diem diem, int diChuyenGiay, int choGiay, int denLucGiay, int xongLucGiay) {
    }

    /**
     * Kết quả: các bước cận lâm sàng, thời điểm về tới phòng khám, chờ kết quả ở phòng khám, đi + chờ ở phòng khám,
     * đi + chờ ở thu ngân, thời điểm xong cả tuyến, tổng đi bộ.
     */
    record KeHoach(List<Buoc> buoc, int diVeKhamGiay, int denKhamLucGiay, int choKetQuaGiay, int choKhamGiay,
                   int diThuNganGiay, int denThuNganLucGiay, int choThuNganGiay, int xongLucGiay, int tongDiBoGiay,
                   int phatGiay) {
        /** Giá trị mục tiêu: xong cả tuyến + phạt nhịn ăn. */
        int chiPhi() {
            return xongLucGiay + phatGiay;
        }
    }

    private final Integer xuatPhat;
    private final int batDauLuc;
    private final Map<Integer, Set<Integer>> canTruoc;
    private final ToIntBiFunction<Integer, Integer> diChuyen;
    private final Dich kham;
    private final Dich thuNgan;

    /**
     * @param xuatPhat  điểm đang đứng (null: chưa biết, bỏ qua thời gian đi chặng đầu)
     * @param batDauLuc bắt đầu phần cận lâm sàng sau bây giờ bao nhiêu giây (VD phải ra thu ngân tạm thu trước)
     * @param canTruoc  dịch vụ → các dịch vụ (cùng lượt) phải làm xong trước
     * @param diChuyen  thời gian đi (giây) giữa hai điểm; điểm null thì trả 0
     */
    ToiUuTuyenDi(Integer xuatPhat, int batDauLuc, Map<Integer, Set<Integer>> canTruoc, ToIntBiFunction<Integer, Integer> diChuyen,
                 Dich kham, Dich thuNgan) {
        this.xuatPhat = xuatPhat;
        this.batDauLuc = batDauLuc;
        this.canTruoc = canTruoc;
        this.diChuyen = (a, b) -> a == null || b == null || a.equals(b) ? 0 : diChuyen.applyAsInt(a, b);
        this.kham = kham;
        this.thuNgan = thuNgan;
    }

    /** Tuyến tốt nhất; batDau khác null thì bắt buộc phòng đó đi đầu (bệnh nhân tự chọn). Null nếu batDau không hợp lệ. */
    KeHoach toiUu(List<Diem> ds, Integer batDau) {
        KeHoach kq = timTot(ds, batDau, true);
        if (kq == null && batDau == null) {
            kq = timTot(ds, null, false);                     // ràng buộc vòng: bỏ ràng buộc làm trước
        }
        return kq;
    }

    /** Lý do không thể đi đầu vì ràng buộc làm trước (BR18); null nếu đi được. */
    String lyDoKhongDiDau(List<Diem> ds, Diem d, Map<Integer, String> tenDV) {
        for (Integer t : canTruoc.getOrDefault(d.maDV(), Set.of())) {
            if (ds.stream().anyMatch(x -> x.maDV() == t)) {
                return "Cần làm " + tenDV.getOrDefault(t, "dịch vụ khác") + " trước";
            }
        }
        return null;
    }

    /** Lưu ý khi đi phòng này đầu tiên dù vẫn được phép (sai thứ tự nhóm ưu tiên); null nếu không có. */
    String luuYDiDau(List<Diem> ds, Diem d) {
        int nhoNhat = ds.stream().mapToInt(Diem::nhom).min().orElse(d.nhom());
        if (d.nhom() > nhoNhat) {
            return nhoNhat == 0 ? "Nên làm các dịch vụ cần nhịn ăn trước" : "Phòng hiện chưa có bác sĩ, để sau cùng";
        }
        return null;
    }

    private KeHoach timTot(List<Diem> ds, Integer batDau, boolean giuRangBuoc) {
        List<Diem> sx = new ArrayList<>(ds);
        sx.sort(Comparator.comparingInt(Diem::maPCD));
        TrangThai tt = new TrangThai();
        tt.t = batDauLuc;
        if (batDau != null) {
            Diem dau = sx.stream().filter(d -> d.maPCD() == batDau).findFirst().orElse(null);
            // Bệnh nhân tự chọn: chỉ chặn ràng buộc làm trước, thứ tự nhóm (nhịn ăn, phòng chưa có bác sĩ) chỉ là lưu ý
            if (dau == null || !sanSang(dau, sx, Set.of(), giuRangBuoc, false)) {
                return null;
            }
            tt.toiPhong(dau, xuatPhat, diChuyen);
        }
        if (sx.size() <= TOI_DA_VET_CAN) {
            vetCan(sx, tt, giuRangBuoc);
        } else {
            thamLam(sx, tt, giuRangBuoc);
        }
        return tt.tot;
    }

    /** Tìm vét cạn mọi thứ tự hợp lệ, cắt nhánh khi thời điểm hiện tại đã không tốt hơn tuyến tốt nhất. */
    private void vetCan(List<Diem> ds, TrangThai tt, boolean giuRangBuoc) {
        if (tt.daDi.size() == ds.size()) {
            tt.ghiNhan(ketThuc(tt));
            return;
        }
        if (tt.tot != null && tt.t + tt.phat > tt.tot.chiPhi()) {
            return;
        }
        for (Diem d : ds) {
            if (!tt.daDi.contains(d) && sanSang(d, ds, tt.daDiDV(), giuRangBuoc)) {
                tt.toiPhong(d, tt.viTri(xuatPhat), diChuyen);
                vetCan(ds, tt, giuRangBuoc);
                tt.luiLai();
            }
        }
    }

    /** Nhiều phòng: mỗi bước chọn một phòng hợp lệ theo thứ tự ưu tiên bên dưới. */
    private void thamLam(List<Diem> ds, TrangThai tt, boolean giuRangBuoc) {
        while (tt.daDi.size() < ds.size()) {
            Integer tu = tt.viTri(xuatPhat);
            int t = tt.t;
            List<Diem> chon = ds.stream().filter(d -> !tt.daDi.contains(d) && sanSang(d, ds, tt.daDiDV(), giuRangBuoc))
                    .toList();
            if (chon.isEmpty()) {
                chon = ds.stream().filter(d -> !tt.daDi.contains(d)).toList();
            }
            // Tham lam: dịch vụ nhịn ăn trước, rồi phòng xong sớm nhất (đi + chờ + làm), hòa thì trả kết quả lâu trước
            Diem tot = chon.stream().min(Comparator.<Diem>comparingInt(d -> d.nhom() == 0 ? 0 : 1)
                    .thenComparingInt(d -> {
                        int den = t + diChuyen.applyAsInt(tu, d.diem());
                        return den + Math.max(0, d.choGiay() - den) + d.thucHienGiay();
                    })
                    .thenComparing(Comparator.comparingInt(Diem::traKetQuaGiay).reversed())).orElseThrow();
            tt.toiPhong(tot, tu, diChuyen);
        }
        tt.ghiNhan(ketThuc(tt));
    }

    private boolean sanSang(Diem d, List<Diem> ds, Set<Integer> daDiDV, boolean giuRangBuoc) {
        return sanSang(d, ds, daDiDV, giuRangBuoc, true);
    }

    private boolean sanSang(Diem d, List<Diem> ds, Set<Integer> daDiDV, boolean giuRangBuoc, boolean xetNhom) {
        for (Diem x : ds) {
            if (xetNhom && d.nhom() == 2 && x.nhom() < 2 && !daDiDV.contains(x.maDV())) {
                return false;                                  // phòng chưa có bác sĩ: đi sau mọi phòng khác
            }
        }
        if (!giuRangBuoc) {
            return true;
        }
        for (Integer t : canTruoc.getOrDefault(d.maDV(), Set.of())) {
            if (!daDiDV.contains(t) && ds.stream().anyMatch(x -> x.maDV() == t)) {
                return false;
            }
        }
        return true;
    }

    /** Từ phòng cận lâm sàng cuối: về phòng khám (chờ đủ kết quả, chờ bác sĩ, khám), rồi ra thu ngân. */
    private KeHoach ketThuc(TrangThai tt) {
        Integer tu = tt.viTri(xuatPhat);
        int t = tt.t;
        int diBo = tt.diBo;
        int diKham = 0;
        int denKham = t;
        int choKQ = 0;
        int choKham = 0;
        if (kham != null && kham.diem() != null) {
            diKham = diChuyen.applyAsInt(tu, kham.diem());
            denKham = t + diKham;
            choKQ = Math.max(0, tt.coKetQuaLuc - denKham);
            choKham = Math.max(0, kham.choGiay() - denKham - choKQ);
            t = denKham + choKQ + choKham + kham.phucVuGiay();
            diBo += diKham;
            tu = kham.diem();
        } else if (kham != null) {
            t = Math.max(t, tt.coKetQuaLuc) + kham.phucVuGiay();
        }
        int diTN = 0;
        int denTN = t;
        int choTN = 0;
        if (thuNgan != null) {
            diTN = diChuyen.applyAsInt(tu, thuNgan.diem());
            denTN = t + diTN;
            choTN = Math.max(0, thuNgan.choGiay() - denTN);
            t = denTN + choTN + thuNgan.phucVuGiay();
            diBo += diTN;
        }
        return new KeHoach(List.copyOf(tt.buoc), diKham, denKham, choKQ, choKham, diTN, denTN, choTN, t, diBo, tt.phat);
    }

    /** Trạng thái khi duyệt: các bước đã đi, thời điểm hiện tại, tổng đi bộ, lúc có đủ kết quả. */
    private static final class TrangThai {
        final List<Buoc> buoc = new ArrayList<>();
        final List<int[]> luu = new ArrayList<>();             // [t, diBo, coKetQuaLuc, phat] trước mỗi bước để lùi lại
        final Set<Diem> daDi = new HashSet<>();
        int t;
        int diBo;
        int coKetQuaLuc;
        int phat;
        KeHoach tot;

        Integer viTri(Integer xuatPhat) {
            for (int i = buoc.size() - 1; i >= 0; i--) {
                if (buoc.get(i).diem().diem() != null) {
                    return buoc.get(i).diem().diem();
                }
            }
            return xuatPhat;
        }

        Set<Integer> daDiDV() {
            Set<Integer> s = new HashSet<>();
            daDi.forEach(d -> s.add(d.maDV()));
            return s;
        }

        void toiPhong(Diem d, Integer tu, ToIntBiFunction<Integer, Integer> diChuyen) {
            luu.add(new int[] {t, diBo, coKetQuaLuc, phat});
            int di = diChuyen.applyAsInt(tu, d.diem());
            int den = t + di;
            int cho = Math.max(0, d.choGiay() - den);
            int xong = den + cho + d.thucHienGiay();
            buoc.add(new Buoc(d, di, cho, den, xong));
            daDi.add(d);
            t = xong;
            diBo += di;
            coKetQuaLuc = Math.max(coKetQuaLuc, xong + d.traKetQuaGiay());
            if (d.nhom() == 0) {
                phat += (int) Math.round((den + cho) * HE_SO_PHAT_NHIN_AN);
            }
        }

        void luiLai() {
            Buoc b = buoc.remove(buoc.size() - 1);
            daDi.remove(b.diem());
            int[] s = luu.remove(luu.size() - 1);
            t = s[0];
            diBo = s[1];
            coKetQuaLuc = s[2];
            phat = s[3];
        }

        void ghiNhan(KeHoach k) {
            if (tot == null || SO_SANH.compare(k, tot) < 0) {
                tot = k;
            }
        }
    }

    /** Chi phí (xong + phạt nhịn ăn) nhỏ hơn, đi bộ ít hơn, rồi phòng trả kết quả lâu làm trước, rồi mã phiếu nhỏ trước. */
    static final Comparator<KeHoach> SO_SANH = Comparator.comparingInt(KeHoach::chiPhi)
            .thenComparingInt(KeHoach::tongDiBoGiay)
            .thenComparing((a, b) -> {
                for (int i = 0; i < Math.min(a.buoc().size(), b.buoc().size()); i++) {
                    int c = Integer.compare(b.buoc().get(i).diem().traKetQuaGiay(), a.buoc().get(i).diem().traKetQuaGiay());
                    if (c != 0) {
                        return c;
                    }
                }
                return 0;
            })
            .thenComparing((a, b) -> {
                for (int i = 0; i < Math.min(a.buoc().size(), b.buoc().size()); i++) {
                    int c = Integer.compare(a.buoc().get(i).diem().maPCD(), b.buoc().get(i).diem().maPCD());
                    if (c != 0) {
                        return c;
                    }
                }
                return 0;
            });
}
