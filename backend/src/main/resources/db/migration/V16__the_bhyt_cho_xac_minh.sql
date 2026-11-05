-- BR27: the BHYT chua tra duoc tren cong giam dinh luc check-in (VD the moi cap chua dong bo) -> luot kham o trang thai
-- CHO_XAC_MINH, hoa don tinh theo gia dich vu (HoaDon.ChoHoanBHYT). So the luu lai de xac minh sau, khi hop le thi hoan
-- phan BHYT cho benh nhan. LuotKham.MaThe la khoa ngoai toi TheBHYT nen khong dung de luu the chua co tren cong.
ALTER TABLE LuotKham ADD COLUMN SoTheChoXacMinh VARCHAR(15) NULL AFTER MaThe;
