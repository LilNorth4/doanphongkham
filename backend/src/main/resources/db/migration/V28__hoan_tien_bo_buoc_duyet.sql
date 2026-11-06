-- Hoàn tiền bỏ bước quản trị viên duyệt: mọi phiếu lập ra đều ở "Chờ hoàn" (tab Cần xử lý),
-- lễ tân / thu ngân hoàn tiền hoặc từ chối ngay. Phiếu đang chờ duyệt chuyển sang chờ hoàn.
UPDATE PhieuHoanTien SET TrangThai = 'CHO_HOAN' WHERE TrangThai = 'CHO_DUYET';
