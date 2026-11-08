-- Nội soi tai mũi họng (trang giới thiệu quảng cáo "Nội soi tiêu hóa, tai mũi họng"): làm tại phòng nội soi P204,
-- không cần nhịn ăn, trả kết quả kèm ảnh nội soi. Giá dịch vụ, giá BHYT là mức tham khảo, sửa ở Quản trị → Danh mục → Dịch vụ.
INSERT INTO DichVu (TenDV, LoaiDV, MaCK, MaPhong, GiaDichVu, GiaBHYT, MauKetQua, YeuCauNhinAn,
                    ThoiGianThucHien, ThoiGianTraKetQua, TrangThai)
SELECT 'Nội soi tai mũi họng', 'NOI_SOI', NULL, p.MaPhong, 250000, 104000,
       'Tai phải:\nTai trái:\nHốc mũi, vách ngăn:\nVòm họng:\nHọng, thanh quản:\nKết luận:', FALSE, 15, 15, 'HOAT_DONG'
FROM Phong p
WHERE p.MaSoPhong = 'P204'
  AND NOT EXISTS (SELECT 1 FROM DichVu WHERE TenDV = 'Nội soi tai mũi họng');
