-- UC7.9: moi lan bac si goi kham (UC8.1) hoac phong can lam sang goi benh nhan (UC9.1) ghi mot dong de man hinh goi so
-- lam noi bat, phat chuong va doc lan luot theo thoi diem goi. Chi luu so thu tu va ten viet tat (BR38).
CREATE TABLE LuotGoiSo (
  MaGoi      BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaPhong    INT NOT NULL,
  MaLK       INT NOT NULL,
  SoThuTu    SMALLINT NULL,
  TenVietTat VARCHAR(20) NOT NULL,
  ThoiDiem   DATETIME NOT NULL,
  FOREIGN KEY (MaPhong) REFERENCES Phong(MaPhong),
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  INDEX idx_goi_phong_tg (MaPhong, ThoiDiem)
) ENGINE=InnoDB COMMENT = 'Lượt gọi số cho màn hình gọi số (UC7.9)';

-- UC6.7: benh nhan tu check-in bang ma QR tai sanh (BR37); MaLeTanCheckIn de trong
ALTER TABLE LuotKham ADD COLUMN TuCheckIn BOOLEAN NOT NULL DEFAULT FALSE AFTER MaLeTanCheckIn;
