-- Bac si can lam sang gui ket qua (kem anh, PDF da tai len phieu) cho bac si chi dinh, co the kem loi nhan va danh dau
-- khan. Moi lan tra ket qua tu ghi mot dong (loi nhan neu co); bam "Gui cho bac si chi dinh" de gui them.
-- ThoiDiemXem: luc bac si nhan mo man hinh kham co ket qua do; bac si can lam sang thay da xem hay chua.
CREATE TABLE GuiKetQuaCLS (
  MaGui       INT AUTO_INCREMENT PRIMARY KEY,
  MaPCD       INT NOT NULL,
  MaNguoiGui  INT NOT NULL,
  MaBSNhan    INT NOT NULL,
  LoiNhan     VARCHAR(1000) NULL,
  KhanCap     BOOLEAN NOT NULL DEFAULT FALSE,
  ThoiDiemGui DATETIME NOT NULL,
  ThoiDiemXem DATETIME NULL,
  FOREIGN KEY (MaPCD) REFERENCES PhieuChiDinh(MaPCD),
  FOREIGN KEY (MaNguoiGui) REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaBSNhan) REFERENCES NhanVien(MaNV),
  INDEX idx_gui_pcd (MaPCD),
  INDEX idx_gui_chua_xem (MaBSNhan, ThoiDiemXem)
) ENGINE=InnoDB COMMENT = 'Gửi kết quả cận lâm sàng cho bác sĩ chỉ định kèm lời nhắn, trạng thái đã xem';

-- Ket qua da tra truoc khi co bang: coi nhu da gui, da xem (khong hien "chua xem" cho du lieu cu)
INSERT INTO GuiKetQuaCLS (MaPCD, MaNguoiGui, MaBSNhan, ThoiDiemGui, ThoiDiemXem)
SELECT p.MaPCD, kq.MaBSThucHien, p.MaBSChiDinh, kq.ThoiGianTra, kq.ThoiGianTra
FROM PhieuChiDinh p JOIN KetQuaCLS kq ON kq.MaPCD = p.MaPCD;
