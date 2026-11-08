-- Hotline thật của phòng khám thay cho số mẫu 1900 1234 (hiện ở trang giới thiệu, chân trang, menu Đặt lịch,
-- hóa đơn, biên lai, phiếu khám). Sau này đổi ở Quản trị → Danh mục → Thông tin phòng khám.
UPDATE ThongTinPhongKham SET Hotline = '0867871340' WHERE Id = 1 AND Hotline = '19001234';
