-- Moi tac nhan deu co muc "Dat lich" tren thanh menu: benh nhan dat cho minh (LICH_HEN.DAT),
-- nhan vien (le tan, bac si, quan tri vien) dat ho benh nhan qua quy trinh dat lich ho.
-- Tach rieng khoi LICH_HEN.DUYET: duoc dat lich ho nhung khong duoc duyet, huy lich hay check-in thay le tan.
INSERT INTO Quyen (MaQuyen, MaCode, TenQuyen, NhomChucNang) VALUES
  (30, 'LICH_HEN.DAT_HO', 'Đặt lịch hộ bệnh nhân', 'Đặt lịch hộ');

-- Vai tro 4-6 da gop vao BAC_SI (V20) nhung van giu dong de khong vo khoa ngoai
INSERT INTO VaiTroNhomChucNang (MaVaiTro, NhomChucNang) VALUES
  (2, 'Đặt lịch hộ'), (3, 'Đặt lịch hộ'), (7, 'Đặt lịch hộ');

INSERT INTO VaiTroQuyen (MaVaiTro, MaQuyen) VALUES (2, 30), (3, 30), (7, 30);
