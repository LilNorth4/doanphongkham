-- UC8.3, UC8.5, UC8.10: tach chan doan so bo (chu tu do, ghi luc kham / truoc khi chi dinh CLS) khoi chan doan xac dinh.
-- Chan doan xac dinh (ChanDoan + MaICD) chi chon o buoc ket luan: sau khi co du ket qua CLS va bac si xac nhan,
-- ma ICD bat buoc khi hoan tat kham (kiem tra o KhamBenhService.hoanTat).
ALTER TABLE HoSoBenhAn
    ADD COLUMN ChanDoanSoBo TEXT NULL COMMENT 'Chan doan so bo, chu tu do, khong can ma ICD (UC8.3)' AFTER KhamLamSang;

-- Ho so nhap dang mo: chan doan dang ghi chinh la chan doan so bo. Ho so da hoan tat giu nguyen (BR06, trigger chan sua)
UPDATE HoSoBenhAn SET ChanDoanSoBo = ChanDoan WHERE TrangThai = 'NHAP' AND ChanDoanSoBo IS NULL AND ChanDoan IS NOT NULL;

-- UC3.8: bo sung ma ICD-10 cho truong hop nhe hay gap ngoai tru (xay xuoc, bong gan, trieu chung chua ro benh,
-- kham / tu van khong co benh) de bac si luon ket luan duoc ma ICD
INSERT IGNORE INTO BenhICD (MaICD, TenBenh) VALUES
    ('S00.9', 'Tổn thương nông của đầu (trầy xước, bầm tím), phần không xác định'),
    ('S10.9', 'Tổn thương nông của cổ, phần không xác định'),
    ('S20.8', 'Tổn thương nông của phần khác và không xác định của ngực'),
    ('S30.9', 'Tổn thương nông của bụng, lưng dưới và chậu, phần không xác định'),
    ('S40.9', 'Tổn thương nông của vai và cánh tay, không xác định'),
    ('S50.9', 'Tổn thương nông của cẳng tay, không xác định'),
    ('S60.9', 'Tổn thương nông của cổ tay và bàn tay, không xác định'),
    ('S70.9', 'Tổn thương nông của háng và đùi, không xác định'),
    ('S80.9', 'Tổn thương nông của cẳng chân, không xác định'),
    ('S90.9', 'Tổn thương nông của cổ chân và bàn chân, không xác định'),
    ('S93.4', 'Bong gân và căng dây chằng cổ chân'),
    ('T14.0', 'Tổn thương nông (trầy xước, bầm tím) vùng cơ thể không xác định'),
    ('T14.1', 'Vết thương hở vùng cơ thể không xác định'),
    ('T14.3', 'Sai khớp, bong gân, căng dây chằng vùng cơ thể không xác định'),
    ('T30.1', 'Bỏng độ một, vùng cơ thể không xác định'),
    ('T78.4', 'Dị ứng, không đặc hiệu'),
    ('B34.9', 'Nhiễm virus, không đặc hiệu'),
    ('H10.9', 'Viêm kết mạc, không đặc hiệu'),
    ('K12.0', 'Loét áp-tơ miệng tái phát'),
    ('G47.0', 'Mất ngủ'),
    ('R05', 'Ho'),
    ('R10.4', 'Đau bụng khác và không xác định'),
    ('R11', 'Buồn nôn và nôn'),
    ('R21', 'Ban và phát ban da không đặc hiệu'),
    ('R42', 'Chóng mặt'),
    ('R53', 'Khó ở và mệt mỏi'),
    ('R63.0', 'Chán ăn'),
    ('Z00.0', 'Khám sức khỏe tổng quát'),
    ('Z03.9', 'Theo dõi nghi ngờ bệnh, không xác định'),
    ('Z09.9', 'Khám theo dõi sau điều trị, không xác định'),
    ('Z71.1', 'Người lo lắng về sức khỏe nhưng không có bệnh được chẩn đoán'),
    ('Z71.9', 'Tư vấn, không đặc hiệu');
