-- Quan tri vien (MaVaiTro = 7) co toan bo nhom chuc nang va toan bo quyen hien co.
-- Quyen them sau nay khong tu dong cap: bat trong trang Phan quyen hoac them migration.
INSERT IGNORE INTO VaiTroNhomChucNang (MaVaiTro, NhomChucNang)
  SELECT DISTINCT 7, NhomChucNang FROM Quyen;

INSERT IGNORE INTO VaiTroQuyen (MaVaiTro, MaQuyen)
  SELECT 7, MaQuyen FROM Quyen;
