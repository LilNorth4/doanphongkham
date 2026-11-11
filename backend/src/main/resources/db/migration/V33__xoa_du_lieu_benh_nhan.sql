-- Quản trị viên xóa tài khoản bệnh nhân kèm toàn bộ dữ liệu khám (XoaDuLieuBenhNhanService): trigger BR06 chặn xóa
-- đơn thuốc của hồ sơ đã hoàn tất, nên cho phép khi phiên đang chạy đúng thao tác xóa đó (biến phiên @xoa_du_lieu_benh_nhan = 1).
-- Mọi thao tác khác (sửa, xóa đơn thuốc khi khám) vẫn bị chặn như cũ.
DROP TRIGGER IF EXISTS trg_DonThuoc_bd;

DELIMITER $$

CREATE TRIGGER trg_DonThuoc_bd BEFORE DELETE ON DonThuoc FOR EACH ROW
BEGIN
  IF @xoa_du_lieu_benh_nhan IS NULL
     AND (SELECT TrangThai FROM HoSoBenhAn WHERE MaHSBA = OLD.MaHSBA) = 'HOAN_TAT' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'BR06: khong sua don thuoc cua ho so da hoan tat';
  END IF;
END$$

DELIMITER ;
