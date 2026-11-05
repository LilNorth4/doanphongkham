-- UC14.1: tro ly suc khoe (chatbot) cho benh nhan: nhan biet trieu chung, goi y so cuu, benh co the gap, doc ket qua
-- xet nghiem. Hoi thoai CHATBOT gan voi ho so dang duoc hoi (cua chinh minh hoac nguoi than da lien ket, BR34).
-- DuLieu cua tin nhan TRO_LY: muc do khan cap, chuyen khoa goi y, nguon tra loi (Claude hay luat) de giao dien hien nut.
ALTER TABLE HoiThoai
  ADD COLUMN MaBN INT NULL AFTER MaLK,
  ADD CONSTRAINT fk_ht_bn FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  ADD INDEX idx_ht_tk_loai (MaTK, LoaiHoiThoai, CapNhatCuoi);

ALTER TABLE TinNhan
  ADD COLUMN DuLieu JSON NULL AFTER NoiDung;

UPDATE Quyen SET TenQuyen = 'Trợ lý sức khỏe: triệu chứng, sơ cứu, đọc kết quả' WHERE MaCode = 'AI.TU_VAN';
