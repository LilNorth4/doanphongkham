-- UC4.5: bac si (kham benh va can lam sang) gui yeu cau xin nghi hoac doi mot ca da xep; quan tri vien duyet.
-- Duyet nghi: lich hen chua den chuyen sang bac si cung chuyen khoa con trong dung gio, khong ai trong thi huy va bao
-- benh nhan; sau do huy ca. Duyet doi: tao ca moi (ngay, ca moi) roi xu ly ca cu nhu xin nghi.
-- Ca cu co the bi xoa khi huy (ca chua tung co lich hen) nen luu kem ngay, ca cu va dat MaCa = NULL khi xoa.
CREATE TABLE YeuCauDoiCa (
  MaYC          INT AUTO_INCREMENT PRIMARY KEY,
  MaBS          INT NOT NULL,
  MaCa          INT NULL COMMENT 'Ca xin nghi / doi; NULL khi ca da bi xoa sau khi duyet',
  Loai          ENUM('NGHI','DOI') NOT NULL,
  NgayLamCu     DATE NOT NULL,
  CaLamCu       ENUM('SANG','CHIEU') NOT NULL,
  MaPhongCu     INT NOT NULL,
  NgayLamMoi    DATE NULL COMMENT 'Chi co khi Loai = DOI',
  CaLamMoi      ENUM('SANG','CHIEU') NULL,
  LyDo          VARCHAR(255) NOT NULL,
  TrangThai     ENUM('CHO_DUYET','DA_DUYET','TU_CHOI','DA_HUY') NOT NULL DEFAULT 'CHO_DUYET',
  LyDoTuChoi    VARCHAR(255) NULL,
  KetQua        VARCHAR(500) NULL COMMENT 'Tom tat khi duyet: so lich hen chuyen bac si, so lich hen huy, ca moi',
  MaCaMoi       INT NULL COMMENT 'Ca tao ra khi duyet yeu cau doi ca',
  MaNguoiDuyet  INT NULL,
  NgayDuyet     DATETIME NULL,
  NgayTao       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_yeucaudoica_mabs FOREIGN KEY (MaBS) REFERENCES NhanVien (MaNV),
  CONSTRAINT fk_yeucaudoica_maca FOREIGN KEY (MaCa) REFERENCES CaLamViec (MaCa) ON DELETE SET NULL,
  CONSTRAINT fk_yeucaudoica_maphongcu FOREIGN KEY (MaPhongCu) REFERENCES Phong (MaPhong),
  CONSTRAINT fk_yeucaudoica_macamoi FOREIGN KEY (MaCaMoi) REFERENCES CaLamViec (MaCa) ON DELETE SET NULL,
  CONSTRAINT fk_yeucaudoica_manguoiduyet FOREIGN KEY (MaNguoiDuyet) REFERENCES NhanVien (MaNV),
  CONSTRAINT chk_yeucaudoica_doi_co_ca_moi CHECK (Loai = 'NGHI' OR (NgayLamMoi IS NOT NULL AND CaLamMoi IS NOT NULL)),
  CONSTRAINT chk_yeucaudoica_tu_choi_co_ly_do CHECK (TrangThai <> 'TU_CHOI' OR LyDoTuChoi IS NOT NULL),
  INDEX idx_yeucaudoica_trangthai (TrangThai, NgayLamCu),
  INDEX idx_yeucaudoica_mabs (MaBS, NgayTao)
) ENGINE = InnoDB COMMENT = 'Yêu cầu xin nghỉ / đổi ca làm việc của bác sĩ (UC4.5)';
