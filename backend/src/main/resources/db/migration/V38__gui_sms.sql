-- Gui SMS that cho nguoi dung: OTP lien ket ho so nguoi than (UC1.7), nhac lich kham (UC13.2), thong bao lich hen cho
-- benh nhan chua co tai khoan (BR23, le tan dat ho). Dung chung hang cho GuiThongBao voi email; so dien thoai lay luc
-- xep hang. Che do thu (CHE_DO_THU=1) chi gia lap: tin danh dau GiaLap, xem o hop thu SMS gia lap, khong gui that.
ALTER TABLE GuiThongBao
  MODIFY Kenh ENUM('EMAIL','SMS') NOT NULL,
  ADD COLUMN SDTNhan VARCHAR(15) NULL COMMENT 'So dien thoai nhan (kenh SMS), lay tai thoi diem xep hang',
  ADD COLUMN GiaLap BOOLEAN NOT NULL DEFAULT FALSE COMMENT 'Che do thu: tin chi ghi nhan, khong gui qua nha cung cap',
  ADD CONSTRAINT chk_guithongbao_sms_co_sdt CHECK (Kenh <> 'SMS' OR SDTNhan IS NOT NULL),
  COMMENT = 'Hàng chờ gửi thông báo qua email (SMTP) và SMS, thử lại tối đa 3 lần';
