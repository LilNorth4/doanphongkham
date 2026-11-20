package vn.azumedica.phongkham.dichvu;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.ToIntBiFunction;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Dich;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.Diem;
import vn.azumedica.phongkham.dichvu.ToiUuTuyenDi.KeHoach;

/** Thuật toán gợi ý tuyến đi (ToiUuTuyenDi) và câu hướng dẫn của LoTrinhClsService. */
class LoTrinhClsServiceTest {

    // Quầy là điểm 0; phòng cận lâm sàng ở điểm 10, 20, 30; phòng khám điểm 50, thu ngân điểm 60
    private static final ToIntBiFunction<Integer, Integer> DI_BO_BANG_NHAU = (tu, den) -> 60;

    private static Diem diem(int maPCD, int maDV, int diem, int nhom, int traKetQuaPhut) {
        return new Diem(maPCD, maDV, diem, nhom, 600, traKetQuaPhut * 60, 0);
    }

    private static ToiUuTuyenDi bo(Map<Integer, Set<Integer>> canTruoc, ToIntBiFunction<Integer, Integer> diBo) {
        return new ToiUuTuyenDi(0, 0, canTruoc, diBo, null, null);
    }

    private static List<Integer> ma(KeHoach k) {
        return k.buoc().stream().map(b -> b.diem().maPCD()).toList();
    }

    @Test
    @DisplayName("nhịn ăn hoặc phải làm trước lên đầu, phòng không có bác sĩ xuống cuối")
    void nhomUuTien() {
        var ds = List.of(diem(1, 1, 10, 1, 120), diem(2, 2, 20, 2, 120), diem(3, 3, 30, 0, 15));

        var kq = bo(Map.of(), DI_BO_BANG_NHAU).toiUu(ds, null);

        assertThat(ma(kq)).containsExactly(3, 1, 2);
    }

    @Test
    @DisplayName("trả kết quả lâu hơn làm trước để kết quả xử lý song song")
    void traKetQuaLauLenTruoc() {
        var ds = List.of(diem(1, 1, 10, 1, 30), diem(2, 2, 20, 1, 120), diem(3, 3, 30, 1, 60));

        var kq = bo(Map.of(), DI_BO_BANG_NHAU).toiUu(ds, null);

        assertThat(ma(kq)).containsExactly(2, 3, 1);
    }

    @Test
    @DisplayName("phòng đông người đi sau: hàng chờ vơi bớt trong lúc làm phòng khác")
    void phongDongDiSau() {
        // Từ quầy: phòng 10 xa (300 giây), phòng 20 gần (30 giây) nhưng đang có 10 phút người chờ; giữa hai phòng 20 giây
        ToIntBiFunction<Integer, Integer> diBo = (tu, den) -> tu == 0 ? (den == 10 ? 300 : 30) : 20;
        var ds = List.of(new Diem(1, 1, 10, 1, 600, 1800, 0), new Diem(2, 2, 20, 1, 600, 1800, 600));

        var kq = bo(Map.of(), diBo).toiUu(ds, null);

        assertThat(ma(kq)).containsExactly(1, 2);
        assertThat(kq.buoc().get(0).diChuyenGiay()).isEqualTo(300);
        assertThat(kq.buoc().get(1).diChuyenGiay()).isEqualTo(20);
        assertThat(kq.buoc().get(1).choGiay()).isZero();    // đến lúc 920 giây, hàng 600 giây đã hết
    }

    @Test
    @DisplayName("cùng tầng gần nhau đi liền, không đi lên xuống tầng hai lần")
    void gomTheoTang() {
        // Điểm 10, 11 ở tầng 1; 20, 21 ở tầng 2: cùng tầng 20 giây, khác tầng 120 giây
        ToIntBiFunction<Integer, Integer> diBo = (tu, den) -> (tu / 10 == den / 10) || tu == 0 && den / 10 == 1 ? 20 : 120;
        var ds = List.of(diem(1, 1, 10, 1, 0), diem(2, 2, 20, 1, 0), diem(3, 3, 11, 1, 0), diem(4, 4, 21, 1, 0));

        var kq = bo(Map.of(), diBo).toiUu(ds, null);

        assertThat(kq.tongDiBoGiay()).isEqualTo(20 + 20 + 120 + 20);
        assertThat(ma(kq).subList(0, 2)).containsExactlyInAnyOrder(1, 3);
    }

    @Test
    @DisplayName("ràng buộc làm trước luôn được giữ dù dịch vụ sau có ưu tiên cao hơn")
    void giuRangBuoc() {
        // Dịch vụ 11 (nội soi, nhịn ăn) phải làm sau dịch vụ 7 (đường huyết): 7 là dịch vụ phải làm trước nên cùng nhóm 0
        var ds = List.of(diem(1, 11, 30, 0, 120), diem(2, 7, 10, 0, 30));

        var kq = bo(Map.of(11, Set.of(7)), DI_BO_BANG_NHAU).toiUu(ds, null);

        assertThat(ma(kq)).containsExactly(2, 1);
    }

    @Test
    @DisplayName("ràng buộc vòng vẫn xếp đủ mọi phiếu")
    void rangBuocVong_khongBoSot() {
        var ds = List.of(diem(1, 1, 10, 1, 30), diem(2, 2, 20, 1, 30));

        var kq = bo(Map.of(1, Set.of(2), 2, Set.of(1)), DI_BO_BANG_NHAU).toiUu(ds, null);

        assertThat(ma(kq)).containsExactlyInAnyOrder(1, 2);
    }

    @Test
    @DisplayName("bệnh nhân chọn phòng đi trước: phòng đó đứng đầu, phần còn lại vẫn tối ưu; chọn sai ràng buộc thì null")
    void benhNhanChonPhongTiepTheo() {
        var ds = List.of(diem(1, 1, 10, 1, 120), diem(2, 2, 20, 1, 30), diem(3, 3, 30, 1, 60));
        var b = bo(Map.of(3, Set.of(1)), DI_BO_BANG_NHAU);

        var chon2 = b.toiUu(ds, 2);
        var tot = b.toiUu(ds, null);

        assertThat(ma(chon2)).containsExactly(2, 1, 3);
        assertThat(chon2.xongLucGiay()).isGreaterThanOrEqualTo(tot.xongLucGiay());
        assertThat(b.toiUu(ds, 3)).isNull();
        assertThat(b.lyDoKhongDiDau(ds, ds.get(2), Map.of(1, "Đường huyết"))).isEqualTo("Cần làm Đường huyết trước");
    }

    @Test
    @DisplayName("bệnh nhân được chọn đi phòng không nhịn ăn trước (chỉ lưu ý), phần còn lại vẫn giữ thứ tự nhóm")
    void chonSaiNhom_chiLuuY() {
        var ds = List.of(diem(1, 1, 10, 0, 30), diem(2, 2, 20, 1, 30), diem(3, 3, 30, 1, 30));
        var b = bo(Map.of(), DI_BO_BANG_NHAU);

        var kq = b.toiUu(ds, 3);

        assertThat(ma(kq)).containsExactly(3, 1, 2);
        assertThat(b.luuYDiDau(ds, ds.get(2))).isEqualTo("Nên làm các dịch vụ cần nhịn ăn trước");
        assertThat(b.luuYDiDau(ds, ds.get(0))).isNull();
    }

    @Test
    @DisplayName("về phòng khám phải chờ đủ kết quả, rồi khám, rồi ra thu ngân")
    void veKhamChoKetQuaRoiThuNgan() {
        var ds = List.of(diem(1, 1, 10, 1, 30));
        var b = new ToiUuTuyenDi(0, 0, Map.of(), DI_BO_BANG_NHAU, new Dich(50, 0, 300), new Dich(60, 120, 180));

        var kq = b.toiUu(ds, null);

        // đến phòng 60, làm xong 660, có kết quả 2460; về khám đến 720, chờ kết quả 1740, khám xong 2760
        assertThat(kq.denKhamLucGiay()).isEqualTo(720);
        assertThat(kq.choKetQuaGiay()).isEqualTo(1740);
        assertThat(kq.denThuNganLucGiay()).isEqualTo(2820);
        assertThat(kq.choThuNganGiay()).isZero();
        assertThat(kq.xongLucGiay()).isEqualTo(3000);
        assertThat(kq.tongDiBoGiay()).isEqualTo(180);
    }

    @Test
    @DisplayName("nhiều hơn 8 phòng dùng cách tham lam, vẫn đủ phiếu và giữ ràng buộc")
    void nhieuPhong_thamLam() {
        var ds = java.util.stream.IntStream.rangeClosed(1, 10).mapToObj(i -> diem(i, i, 10 + i, 1, i)).toList();

        var kq = bo(Map.of(1, Set.of(10)), DI_BO_BANG_NHAU).toiUu(ds, null);

        assertThat(ma(kq)).hasSize(10).containsExactlyInAnyOrderElementsOf(List.of(1, 2, 3, 4, 5, 6, 7, 8, 9, 10));
        assertThat(ma(kq).indexOf(10)).isLessThan(ma(kq).indexOf(1));
    }

    @Test
    @DisplayName("câu hướng dẫn nêu phòng tiếp theo, thời gian đi, chờ và các phòng sau")
    void moTa() {
        var loTrinh = List.<Map<String, Object>>of(
                Map.of("MaSoPhong", "P103", "TenDV", "Đường huyết", "DiChuyenGiay", 90, "ChoPhut", 5),
                Map.of("MaSoPhong", "P204", "TenDV", "Nội soi", "DiChuyenGiay", 0, "ChoPhut", 0));

        var s = LoTrinhClsService.moTa(loTrinh);

        assertThat(s).isEqualTo("Mời bạn đến phòng P103 (Đường huyết), đi khoảng 2 phút, chờ dự kiến 5 phút."
                + " Sau đó: P204 (Nội soi).");
    }
}
