-- =====================================================
-- V4: Gỡ tính năng đặt lịch qua tin nhắn Zalo / Messenger (UC13.11, UC7.14 hộp thư đặt lịch)
-- CSDL mới (V1 đã không còn các bảng, cột này): mọi lệnh dưới đây là no-op.
-- CSDL cũ (baseline ở V3 sau khi gộp migration): xóa hội thoại NHAN_TIN (TinNhan xóa theo CASCADE),
-- bảng YeuCauDatLich, cột KenhNhanTin, MaNguoiDungNenTang và ràng buộc đi kèm.
-- Bệnh nhân vẫn nhắn cho phòng khám qua link Zalo / Messenger (ThongTinPhongKham.LinkZalo), lễ tân dùng Đặt lịch hộ.
-- =====================================================

DROP TABLE IF EXISTS YeuCauDatLich;

-- Chạy một câu lệnh khi điều kiện đúng (MySQL không có DROP COLUMN / CHECK IF EXISTS)
DROP PROCEDURE IF EXISTS v4_chay_neu;
DELIMITER $$
CREATE PROCEDURE v4_chay_neu(IN dieuKien BOOLEAN, IN cauLenh TEXT)
BEGIN
  IF dieuKien THEN
    SET @v4_sql = cauLenh;
    PREPARE lenh FROM @v4_sql;
    EXECUTE lenh;
    DEALLOCATE PREPARE lenh;
  END IF;
END$$
DELIMITER ;

-- Ràng buộc CHECK nhắc tới NHAN_TIN / KenhNhanTin (tên tự sinh, VD hoithoai_chk_2)
SET @v4_chk = (SELECT CONSTRAINT_NAME FROM information_schema.CHECK_CONSTRAINTS
               WHERE CONSTRAINT_SCHEMA = DATABASE() AND CHECK_CLAUSE LIKE '%KenhNhanTin%' LIMIT 1);
CALL v4_chay_neu(@v4_chk IS NOT NULL, CONCAT('ALTER TABLE HoiThoai DROP CHECK `', IFNULL(@v4_chk, ''), '`'));

CALL v4_chay_neu(EXISTS (SELECT 1 FROM information_schema.STATISTICS
                         WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'HoiThoai' AND INDEX_NAME = 'KenhNhanTin'),
                 'ALTER TABLE HoiThoai DROP INDEX KenhNhanTin');

CALL v4_chay_neu(EXISTS (SELECT 1 FROM information_schema.COLUMNS
                         WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'HoiThoai' AND COLUMN_NAME = 'KenhNhanTin'),
                 'ALTER TABLE HoiThoai DROP COLUMN KenhNhanTin');

CALL v4_chay_neu(EXISTS (SELECT 1 FROM information_schema.COLUMNS
                         WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'HoiThoai' AND COLUMN_NAME = 'MaNguoiDungNenTang'),
                 'ALTER TABLE HoiThoai DROP COLUMN MaNguoiDungNenTang');

CALL v4_chay_neu(EXISTS (SELECT 1 FROM information_schema.COLUMNS
                         WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'HoiThoai' AND COLUMN_NAME = 'LoaiHoiThoai'
                           AND COLUMN_TYPE LIKE '%NHAN_TIN%'),
                 'DELETE FROM HoiThoai WHERE LoaiHoiThoai = ''NHAN_TIN''');

CALL v4_chay_neu(EXISTS (SELECT 1 FROM information_schema.COLUMNS
                         WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'HoiThoai' AND COLUMN_NAME = 'LoaiHoiThoai'
                           AND COLUMN_TYPE LIKE '%NHAN_TIN%'),
                 'ALTER TABLE HoiThoai MODIFY LoaiHoiThoai ENUM(''CHATBOT'',''TU_VAN_SAU_KHAM'') NOT NULL');

ALTER TABLE HoiThoai COMMENT = 'Phiên hội thoại chatbot, tư vấn sau khám';

DROP PROCEDURE v4_chay_neu;
