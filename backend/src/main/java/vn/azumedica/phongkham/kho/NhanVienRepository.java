package vn.azumedica.phongkham.kho;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import vn.azumedica.phongkham.thucthe.NhanVien;

public interface NhanVienRepository extends JpaRepository<NhanVien, Integer> {
    Optional<NhanVien> findByMaTK(Integer maTK);
}
