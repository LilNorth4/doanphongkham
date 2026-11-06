-- Don bot phan CSDL khong co chuc nang nao dung:
-- 1. Cac view thong ke / hang cho cu: backend tu viet truy van cho tung man hinh, chi con dung v_GopYQuaHan.
--    v_ChoThanhToan con loc phieu CLS 'CHO_THANH_TOAN' da bo tu khi thu tien CLS mot lan cuoi buoi.
-- 2. Kenh PUSH (Firebase) va TIN_NHAN cua hang cho GuiThongBao: khong co bo gui nao, dong chi nam mai o CHO_GUI.
--    Thong bao trong ung dung doc thang bang ThongBao; tra loi khach Zalo / Messenger di qua HoiThoai / TinNhan.
DROP VIEW IF EXISTS v_LichTrong;
DROP VIEW IF EXISTS v_HangDoiKham;
DROP VIEW IF EXISTS v_HangDoiCLS;
DROP VIEW IF EXISTS v_DoanhThuNgay;
DROP VIEW IF EXISTS v_TiLeHuyVangMat;
DROP VIEW IF EXISTS v_HieuSuatBacSi;
DROP VIEW IF EXISTS v_ThongKeLuotKham;
DROP VIEW IF EXISTS v_DanhGiaTheoThang;
DROP VIEW IF EXISTS v_ChoThanhToan;
DROP VIEW IF EXISTS v_ChiSoXetNghiem;

DELETE FROM GuiThongBao WHERE Kenh <> 'EMAIL';
ALTER TABLE GuiThongBao
  MODIFY Kenh ENUM('EMAIL') NOT NULL,
  COMMENT = 'Hàng chờ gửi email thông báo qua SMTP, thử lại tối đa 3 lần';
