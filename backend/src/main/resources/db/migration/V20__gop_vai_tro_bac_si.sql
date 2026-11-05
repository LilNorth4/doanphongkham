-- Gop 3 vai tro bac si can lam sang (BS_XET_NGHIEM, BS_CDHA, BS_NOI_SOI) vao vai tro BAC_SI; bac si chia theo khoa.
-- Khoa KHAM_BENH can chuyen khoa (MaCK); khoa can lam sang can phong phu trach dung loai (BR11).
-- Quyen thuc te = quyen cua vai tro BAC_SI loc theo khoa (XacThucService.QUYEN_THEO_KHOA).
ALTER TABLE NhanVien ADD COLUMN Khoa ENUM('KHAM_BENH','XET_NGHIEM','CHAN_DOAN_HINH_ANH','NOI_SOI') NULL AFTER LoaiNhanVien;

UPDATE NhanVien SET Khoa = CASE LoaiNhanVien
    WHEN 'BAC_SI' THEN 'KHAM_BENH'
    WHEN 'BS_XET_NGHIEM' THEN 'XET_NGHIEM'
    WHEN 'BS_CDHA' THEN 'CHAN_DOAN_HINH_ANH'
    WHEN 'BS_NOI_SOI' THEN 'NOI_SOI' END;

-- Bo hai CHECK cu tren LoaiNhanVien (ten tu sinh khac nhau tuy lower_case_table_names)
SET @bo_check = (
  SELECT CONCAT('ALTER TABLE NhanVien ', GROUP_CONCAT(CONCAT('DROP CHECK `', cc.CONSTRAINT_NAME, '`')))
  FROM information_schema.CHECK_CONSTRAINTS cc
  JOIN information_schema.TABLE_CONSTRAINTS tc
    ON tc.CONSTRAINT_SCHEMA = cc.CONSTRAINT_SCHEMA AND tc.CONSTRAINT_NAME = cc.CONSTRAINT_NAME
  WHERE cc.CONSTRAINT_SCHEMA = DATABASE() AND LOWER(tc.TABLE_NAME) = 'nhanvien'
    AND cc.CHECK_CLAUSE LIKE '%LoaiNhanVien%');
SET @bo_check = IFNULL(@bo_check, 'DO 0');
PREPARE lenh FROM @bo_check;
EXECUTE lenh;
DEALLOCATE PREPARE lenh;

UPDATE NhanVien SET LoaiNhanVien = 'BAC_SI' WHERE LoaiNhanVien IN ('BS_XET_NGHIEM','BS_CDHA','BS_NOI_SOI');
UPDATE TaiKhoan SET MaVaiTro = 3 WHERE MaVaiTro IN (4, 5, 6);

ALTER TABLE NhanVien
  MODIFY LoaiNhanVien ENUM('LE_TAN','BAC_SI','QUAN_TRI') NOT NULL,
  ADD CONSTRAINT chk_nv_khoa CHECK ((LoaiNhanVien = 'BAC_SI') = (Khoa IS NOT NULL)),
  ADD CONSTRAINT chk_nv_khoa_kham CHECK (Khoa IS NULL OR Khoa <> 'KHAM_BENH' OR MaCK IS NOT NULL),
  ADD CONSTRAINT chk_nv_khoa_cls CHECK (Khoa IS NULL OR Khoa = 'KHAM_BENH' OR MaPhongPhuTrach IS NOT NULL);

-- Vai tro BAC_SI nhan them quyen thuc hien can lam sang; vai tro cu xoa kem quyen, nhom chuc nang (ON DELETE CASCADE)
INSERT IGNORE INTO VaiTroQuyen (MaVaiTro, MaQuyen) SELECT 3, MaQuyen FROM Quyen WHERE MaCode = 'CLS.THUC_HIEN';
INSERT IGNORE INTO VaiTroNhomChucNang (MaVaiTro, NhomChucNang)
  SELECT 3, NhomChucNang FROM Quyen WHERE MaCode = 'CLS.THUC_HIEN';
DELETE FROM VaiTro WHERE MaVaiTro IN (4, 5, 6);
UPDATE VaiTro SET MoTa = 'Khám bệnh, chỉ định, kê đơn (khoa Khám bệnh); thực hiện, trả kết quả cận lâm sàng (khoa Xét nghiệm, Chẩn đoán hình ảnh, Nội soi)'
WHERE MaVaiTro = 3;
