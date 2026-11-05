-- UC13.11 -> UC7.14: yeu cau dat lich qua tin nhan (Zalo, Messenger) cho le tan xu ly. Le tan co the dong yeu cau ma
-- khong dat lich (khach doi y, so khong lien lac duoc...): ghi ly do. Loc hop thu theo trang thai, moi nhat truoc.
ALTER TABLE YeuCauDatLich
  ADD COLUMN GhiChuXuLy VARCHAR(255) NULL AFTER ThoiDiemXuLy,
  ADD INDEX idx_yc_tt (TrangThai, ThoiDiemTao);
