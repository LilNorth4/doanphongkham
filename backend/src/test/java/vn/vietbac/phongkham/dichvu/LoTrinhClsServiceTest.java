package vn.vietbac.phongkham.dichvu;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.ToIntBiFunction;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import vn.vietbac.phongkham.dichvu.LoTrinhClsService.Buoc;
import vn.vietbac.phongkham.dichvu.LoTrinhClsService.Phieu;

class LoTrinhClsServiceTest {

    // Phòng 1, 2, 3 ở điểm 10, 20, 30; quầy thu ngân là điểm 0
    private static final Map<Integer, Integer> DIEM_PHONG = Map.of(1, 10, 2, 20, 3, 30);
    private static final ToIntBiFunction<Integer, Integer> DI_BO_BANG_NHAU = (tu, phong) -> 60;

    private static Phieu phieu(int maPCD, int maDV, int phong, int nhom, int traKetQuaPhut) {
        return new Phieu(maPCD, maDV, phong, nhom, traKetQuaPhut, 600);
    }

    private static List<Integer> ma(List<Buoc> ds) {
        return ds.stream().map(b -> b.phieu().maPCD()).toList();
    }

    @Test
    @DisplayName("nhịn ăn hoặc phải làm trước lên đầu, phòng không có bác sĩ xuống cuối")
    void nhomUuTien() {
        var ds = List.of(phieu(1, 1, 1, 1, 120), phieu(2, 2, 2, 2, 120), phieu(3, 3, 3, 0, 15));

        var kq = LoTrinhClsService.thuTu(ds, Map.of(), 0, DIEM_PHONG, Map.of(), DI_BO_BANG_NHAU);

        assertThat(ma(kq)).containsExactly(3, 1, 2);
    }

    @Test
    @DisplayName("cùng nhóm: trả kết quả lâu hơn làm trước để xử lý song song")
    void traKetQuaLauLenTruoc() {
        var ds = List.of(phieu(1, 1, 1, 1, 30), phieu(2, 2, 2, 1, 120), phieu(3, 3, 3, 1, 60));

        var kq = LoTrinhClsService.thuTu(ds, Map.of(), 0, DIEM_PHONG, Map.of(), DI_BO_BANG_NHAU);

        assertThat(ma(kq)).containsExactly(2, 3, 1);
    }

    @Test
    @DisplayName("cùng nhóm, cùng thời gian trả kết quả: phòng đi + chờ + làm ít hơn trước, tính từ vị trí hiện tại")
    void chiPhiNhoHonTruoc() {
        // Từ quầy (0): phòng 1 xa (300 giây), phòng 2 gần (30 giây) nhưng đang có người chờ 10 phút
        ToIntBiFunction<Integer, Integer> diBo = (tu, phong) -> tu == 0 ? (phong == 1 ? 300 : 30) : 20;
        var ds = List.of(phieu(1, 1, 1, 1, 30), phieu(2, 2, 2, 1, 30));

        var kq = LoTrinhClsService.thuTu(ds, Map.of(), 0, DIEM_PHONG, Map.of(2, 600), diBo);

        assertThat(ma(kq)).containsExactly(1, 2);
        assertThat(kq.get(0).diChuyenGiay()).isEqualTo(300);
        assertThat(kq.get(1).diChuyenGiay()).isEqualTo(20);   // đi tiếp từ phòng 1
        assertThat(kq.get(1).choGiay()).isEqualTo(600);
    }

    @Test
    @DisplayName("ràng buộc làm trước luôn được giữ dù dịch vụ sau có ưu tiên cao hơn")
    void giuRangBuoc() {
        // Dịch vụ 11 (nội soi, nhịn ăn) phải làm sau dịch vụ 7 (đường huyết)
        var ds = List.of(phieu(1, 11, 3, 0, 120), phieu(2, 7, 1, 1, 30));

        var kq = LoTrinhClsService.thuTu(ds, Map.of(11, Set.of(7)), 0, DIEM_PHONG, Map.of(), DI_BO_BANG_NHAU);

        assertThat(ma(kq)).containsExactly(2, 1);
    }

    @Test
    @DisplayName("ràng buộc vòng vẫn xếp đủ mọi phiếu")
    void rangBuocVong_khongBoSot() {
        var ds = List.of(phieu(1, 1, 1, 1, 30), phieu(2, 2, 2, 1, 30));

        var kq = LoTrinhClsService.thuTu(ds, Map.of(1, Set.of(2), 2, Set.of(1)), 0, DIEM_PHONG, Map.of(),
                DI_BO_BANG_NHAU);

        assertThat(ma(kq)).containsExactlyInAnyOrder(1, 2);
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
