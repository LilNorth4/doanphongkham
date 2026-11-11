-- UC10.2 mở rộng: thanh toán hóa đơn qua cổng VNPay (thẻ ATM, QR ngân hàng, thẻ quốc tế), song song với ví MoMo.
-- Luồng: tạo URL có chữ ký HMAC-SHA512 -> người dùng trả trên trang VNPay -> VNPay gọi IPN (server-server) và đưa
-- trình duyệt về trang kết quả. Chỉ IPN hoặc tra cứu querydr (server-server) mới ghi nhận đã thanh toán.

CREATE TABLE GiaoDichVNPay (
  MaGD            INT AUTO_INCREMENT PRIMARY KEY,
  MaThamChieu     VARCHAR(50)   NOT NULL UNIQUE,      -- vnp_TxnRef gửi VNPay, duy nhất để IPN gọi lại nhiều lần vẫn an toàn
  MaHD            INT           NOT NULL,
  SoTien          DECIMAL(12,0) NOT NULL,             -- VND (VNPay nhận vnp_Amount = SoTien x 100)
  TrangThai       ENUM('CHO_THANH_TOAN','THANH_CONG','THAT_BAI') NOT NULL DEFAULT 'CHO_THANH_TOAN',
  DuongDanThanhToan VARCHAR(2000),                    -- URL trang thanh toán VNPay (đã ký)
  NgayTaoVNPay    CHAR(14)      NOT NULL,             -- vnp_CreateDate yyyyMMddHHmmss (GMT+7), dùng lại khi tra cứu querydr
  HetHan          DATETIME      NOT NULL,             -- vnp_ExpireDate
  MaGiaoDichVNPay VARCHAR(20)   NULL,                 -- vnp_TransactionNo để đối soát
  MaNganHang      VARCHAR(20)   NULL,                 -- vnp_BankCode
  MaPhanHoi       VARCHAR(4)    NULL,                 -- vnp_ResponseCode
  TrangThaiVNPay  VARCHAR(4)    NULL,                 -- vnp_TransactionStatus (00 = thành công)
  ThongDiep       VARCHAR(255),
  MaNguoiTao      INT NULL,                           -- thu ngân hoặc bệnh nhân bấm thanh toán
  ThoiDiemTao     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ThoiDiemCapNhat DATETIME      NULL,
  FOREIGN KEY (MaHD)       REFERENCES HoaDon(MaHD),
  FOREIGN KEY (MaNguoiTao) REFERENCES TaiKhoan(MaTK),
  INDEX idx_gdvnp_hd (MaHD, TrangThai),
  CHECK (SoTien >= 5000)
) ENGINE=InnoDB;

-- Hóa đơn trả qua VNPay không có thu ngân (giống MoMo)
ALTER TABLE HoaDon MODIFY HinhThuc ENUM('TIEN_MAT','CHUYEN_KHOAN','MOMO','VNPAY') NULL;
ALTER TABLE HoaDon DROP CHECK chk_hd_da_thanh_toan;
ALTER TABLE HoaDon ADD CONSTRAINT chk_hd_da_thanh_toan CHECK (TrangThai <> 'DA_THANH_TOAN'
    OR (HinhThuc IS NOT NULL AND NgayThanhToan IS NOT NULL AND (MaThuNgan IS NOT NULL OR HinhThuc IN ('MOMO', 'VNPAY'))));
