package vn.azumedica.phongkham.chung;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class MatKhauTest {

    @Test
    void bamMoiDung600000VongVaKiemTraDuoc() {
        String hash = MatKhau.bam("Matkhau123");
        assertTrue(hash.startsWith("pbkdf2_sha256$600000$"));
        assertTrue(MatKhau.kiemTra("Matkhau123", hash));
        assertFalse(MatKhau.kiemTra("Matkhau124", hash));
        assertFalse(MatKhau.canBamLai(hash));
    }

    @Test
    void hashCu100000VongVanKiemTraDuocVaCanBamLai() {
        // Hash 100.000 vòng như dữ liệu đã có trong CSDL trước khi tăng số vòng
        String salt = "0123456789abcdef0123456789abcdef";
        String hashCu = "pbkdf2_sha256$100000$" + salt + "$" + MatKhau.bamVoiSoVong("Matkhau123", salt, 100_000);
        assertTrue(MatKhau.kiemTra("Matkhau123", hashCu));
        assertTrue(MatKhau.canBamLai(hashCu));
    }

    @Test
    void hashSaiDinhDangThiCanBamLai() {
        assertTrue(MatKhau.canBamLai(null));
        assertTrue(MatKhau.canBamLai("md5$abc"));
        assertTrue(MatKhau.canBamLai("pbkdf2_sha256$abc$s$h"));
    }
}
