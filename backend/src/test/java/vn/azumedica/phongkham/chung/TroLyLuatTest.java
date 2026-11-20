package vn.azumedica.phongkham.chung;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class TroLyLuatTest {

    @ParameterizedTest
    @ValueSource(strings = {
            "Bố tôi đau ngực dữ dội, vã mồ hôi",
            "bo toi dau nguc lan ra tay trai",
            "Mẹ tôi tự nhiên méo miệng, nói ngọng",
            "Con tôi đang co giật",
            "Ăn tôm xong bị sưng môi, khó thở",
            "toi muon chet"})
    @DisplayName("dấu hiệu cấp cứu được nhận ra kể cả khi gõ không dấu")
    void capCuu_nhanRa(String cau) {
        assertThat(TroLyLuat.coDauHieuCapCuu(cau)).isTrue();
        assertThat(TroLyLuat.phanLoai(cau, 40).mucDo()).isEqualTo("CAP_CUU");
    }

    @Test
    @DisplayName("triệu chứng thường gặp không bị xếp nhầm là cấp cứu")
    void thuongGap_khongCapCuu() {
        TroLyLuat.KetLuan kl = TroLyLuat.phanLoai("Mình bị ho khan và đau họng 2 ngày nay", 30);

        assertThat(TroLyLuat.coDauHieuCapCuu("Mình bị ho khan và đau họng 2 ngày nay")).isFalse();
        assertThat(kl.mucDo()).isEqualTo("TU_CHAM_SOC");
        assertThat(kl.chuyenKhoa()).isEqualTo("Tai Mũi Họng");
    }

    @Test
    @DisplayName("từ ngắn không dấu dễ nhầm (họ, non, bóng) không bị nhận là triệu chứng")
    void tuNganKhongDau_khongNhanNham() {
        assertThat(TroLyLuat.phanLoai("Họ nói phòng khám mở cửa lúc mấy giờ?", 30)).isNull();
        assertThat(TroLyLuat.phanLoai("Con tôi còn non tháng, đá bóng được không", 30)).isNull();
    }

    @Test
    @DisplayName("trẻ em (theo tuổi hồ sơ hoặc cách nói) được gợi ý khám Nhi")
    void treEm_goiYNhi() {
        assertThat(TroLyLuat.phanLoai("bị sốt 38,5 độ từ tối qua", 5).chuyenKhoa()).isEqualTo("Nhi");
        assertThat(TroLyLuat.phanLoai("Em bé nhà mình bị tiêu chảy", null).chuyenKhoa()).isEqualTo("Nhi");
        assertThat(TroLyLuat.phanLoai("bị sốt 38,5 độ từ tối qua", 35).chuyenKhoa()).isEqualTo("Nội");
    }

    @Test
    @DisplayName("nhiều nhóm triệu chứng thì mức khẩn là mức nặng nhất")
    void nhieuNhom_layMucNangNhat() {
        TroLyLuat.KetLuan kl = TroLyLuat.phanLoai("Sốt cao, nổi mẩn ngứa khắp người và tiểu buốt", 30);

        assertThat(kl.nhom()).hasSizeGreaterThanOrEqualTo(3);
        assertThat(kl.mucDo()).isEqualTo("KHAM_SOM");
    }

    @Test
    @DisplayName("câu không có triệu chứng thì không phân loại")
    void khongTrieuChung_null() {
        assertThat(TroLyLuat.phanLoai("Xin chào", 30)).isNull();
    }

    @Test
    @DisplayName("nhận ra câu hỏi đọc kết quả xét nghiệm")
    void hoiKetQua() {
        assertThat(TroLyLuat.hoiKetQua("Đọc kết quả xét nghiệm của tôi")).isTrue();
        assertThat(TroLyLuat.hoiKetQua("doc ket qua xet nghiem")).isTrue();
        assertThat(TroLyLuat.hoiKetQua("Tôi bị đau bụng")).isFalse();
    }

    @Test
    @DisplayName("giải thích chỉ số theo tên và hướng cao/thấp")
    void giaiThichChiSo() {
        assertThat(TroLyLuat.giaiThich("Glucose lúc đói", "CAO")).contains("7,0 mmol/L");
        assertThat(TroLyLuat.giaiThich("Glucose niệu", "CAO")).contains("nước tiểu");
        assertThat(TroLyLuat.giaiThich("HGB (Huyết sắc tố)", "THAP")).contains("thiếu máu");
        assertThat(TroLyLuat.giaiThich("PLT (Tiểu cầu)", "THAP")).contains("sốt xuất huyết");
        assertThat(TroLyLuat.giaiThich("HbA1c", "BINH_THUONG")).contains("bình thường");
        assertThat(TroLyLuat.giaiThich("Chỉ số lạ", "CAO")).contains("khoảng tham chiếu");
    }
}
