-- Dang nhap / dang ky bang Google: luu ma dinh danh Google (truong "sub" trong ID token) cua tai khoan.
-- Tai khoan tao qua Google van phai xac thuc email bang OTP truoc khi dang nhap (UC1.2).
ALTER TABLE TaiKhoan ADD COLUMN GoogleId VARCHAR(64) NULL UNIQUE AFTER MatKhauHash;
