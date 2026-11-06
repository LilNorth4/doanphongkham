-- =====================================================
-- V1: TAO BANG, VIEW, CHU THICH, DU LIEU DANH MUC (MySQL 8.0.16+)
-- Flyway chay tu dong khi backend khoi dong. Da chay roi thi KHONG sua file nay:
-- muon doi cau truc thi them file moi V4__..., V5__...
-- Ban gop (11/2026): V1 gom ca cac thay doi V4-V27 cu (MoMo, hoan tien, BHYT 15 ky tu, nguoi than,
-- danh gia tu do, tro ly suc khoe, gop vai tro bac si, goi so, dang nhap Google, Zalo/Messenger...).
-- Thiet ke theo tai lieu "He thong quan ly phong kham" (Chuong 2: 14 goi chuc nang, BR01-BR27)
-- =====================================================

-- #####################################################
-- PHAN 1. TAO BANG
-- #####################################################

-- =====================================================
-- 1. TAI KHOAN, VAI TRO, PHAN QUYEN (goi 1, 2)
-- =====================================================
CREATE TABLE VaiTro (
  MaVaiTro  INT AUTO_INCREMENT PRIMARY KEY,
  MaCode    VARCHAR(30)  NOT NULL UNIQUE,     -- BENH_NHAN, LE_TAN, BAC_SI, QUAN_TRI
  TenVaiTro VARCHAR(100) NOT NULL,
  MoTa      VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE Quyen (
  MaQuyen   INT AUTO_INCREMENT PRIMARY KEY,
  MaCode    VARCHAR(50)  NOT NULL UNIQUE,     -- VD: LICH_HEN.DUYET
  TenQuyen  VARCHAR(150) NOT NULL,
  NhomChucNang VARCHAR(100) NOT NULL          -- ten goi chuc nang
) ENGINE=InnoDB;

CREATE TABLE VaiTroQuyen (                    -- UC2.7 bang quyen theo vai tro
  MaVaiTro INT NOT NULL,
  MaQuyen  INT NOT NULL,
  PRIMARY KEY (MaVaiTro, MaQuyen),
  FOREIGN KEY (MaVaiTro) REFERENCES VaiTro(MaVaiTro) ON DELETE CASCADE,
  FOREIGN KEY (MaQuyen)  REFERENCES Quyen(MaQuyen)   ON DELETE CASCADE
) ENGINE=InnoDB;

-- Pham vi nhom chuc nang cua tung vai tro: vai tro chi duoc gan quyen thuoc cac nhom trong bang nay,
-- nhom khong co thi giao dien khong cho tich (UC2.7)
CREATE TABLE VaiTroNhomChucNang (
  MaVaiTro     INT          NOT NULL,
  NhomChucNang VARCHAR(100) NOT NULL,
  PRIMARY KEY (MaVaiTro, NhomChucNang),
  FOREIGN KEY (MaVaiTro) REFERENCES VaiTro(MaVaiTro) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE TaiKhoan (
  MaTK           INT AUTO_INCREMENT PRIMARY KEY,
  Email          VARCHAR(100) UNIQUE,         -- dang nhap bang email hoac SDT (UC1.3)
  SDT            VARCHAR(15)  UNIQUE,
  MatKhauHash    VARCHAR(255) NOT NULL,
  GoogleId       VARCHAR(64)  NULL UNIQUE,    -- truong "sub" trong ID token Google; van phai xac thuc email (UC1.2)
  MaVaiTro       INT NOT NULL,
  TrangThai      ENUM('CHUA_KICH_HOAT','HOAT_DONG','BI_KHOA') NOT NULL DEFAULT 'CHUA_KICH_HOAT',
  LyDoKhoa       VARCHAR(255),
  SoLanSai       TINYINT  NOT NULL DEFAULT 0, -- BR15: sai 5 lan -> khoa 15 phut
  KhoaDen        DATETIME NULL,
  PhaiDoiMatKhau BOOLEAN  NOT NULL DEFAULT FALSE,  -- mat khau tam thoi (UC2.2, UC2.5)
  LanDangNhapCuoi DATETIME NULL,
  NgayTao        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaVaiTro) REFERENCES VaiTro(MaVaiTro),
  CHECK (Email IS NOT NULL OR SDT IS NOT NULL)
) ENGINE=InnoDB;

-- Phan quyen rieng tung tai khoan: nhan quyen cua vai tro TRU cac quyen trong bang nay
-- (chi bot trong pham vi vai tro, khong cap them quyen ngoai vai tro)
CREATE TABLE TaiKhoanBoQuyen (
  MaTK    INT NOT NULL,
  MaQuyen INT NOT NULL,
  PRIMARY KEY (MaTK, MaQuyen),
  FOREIGN KEY (MaTK)    REFERENCES TaiKhoan(MaTK) ON DELETE CASCADE,
  FOREIGN KEY (MaQuyen) REFERENCES Quyen(MaQuyen)  ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE MaOTP (                           -- UC1.2 xac thuc email, UC1.4 khoi phuc mat khau
  MaOTP    INT AUTO_INCREMENT PRIMARY KEY,
  MaTK     INT NOT NULL,
  MaSo     CHAR(6) NOT NULL,
  MucDich  ENUM('XAC_THUC_EMAIL','KHOI_PHUC_MAT_KHAU') NOT NULL,
  HetHan   DATETIME NOT NULL,                  -- 5 phut
  SoLanSai TINYINT NOT NULL DEFAULT 0,         -- nhap sai 5 lan -> ma bi vo hieu
  DaDung   BOOLEAN NOT NULL DEFAULT FALSE,
  NgayTao  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK) ON DELETE CASCADE,
  INDEX idx_otp_tk (MaTK, MucDich, DaDung)
) ENGINE=InnoDB;

CREATE TABLE PhienDangNhap (                   -- de huy phien khi doi mat khau / khoa tai khoan
  MaPhien      BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaTK         INT NOT NULL,
  RefreshTokenHash CHAR(64) NOT NULL UNIQUE,
  ThietBi      VARCHAR(255),
  NgayTao      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  HetHan       DATETIME NOT NULL,
  DaThuHoi     BOOLEAN NOT NULL DEFAULT FALSE,
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE NhatKyThaoTac (                   -- UC2.6 gan vai tro, UC10.5 huy hoa don...
  MaNK       BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaTK       INT NULL,
  HanhDong   VARCHAR(100) NOT NULL,
  DoiTuong   VARCHAR(50),
  MaDoiTuong VARCHAR(50),
  ChiTiet    TEXT,
  ThoiGian   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK),
  INDEX idx_nk_tg (ThoiGian)
) ENGINE=InnoDB;

-- =====================================================
-- 2. DANH MUC (goi 3)
-- =====================================================
CREATE TABLE ThongTinPhongKham (               -- UC3.6, chi 1 dong
  Id          TINYINT PRIMARY KEY DEFAULT 1,
  TenPhongKham VARCHAR(150) NOT NULL,
  GioiThieu   TEXT,
  DiaChi      VARCHAR(255) NOT NULL,
  GioLamViec  VARCHAR(255) NOT NULL,
  Hotline     VARCHAR(15)  NOT NULL,
  Email       VARCHAR(100),
  LinkZalo    VARCHAR(255) NULL,               -- dat lich qua Zalo, Messenger (UC13.11)
  LinkMessenger VARCHAR(255) NULL,
  HinhAnh     VARCHAR(255),
  MaNganHang  VARCHAR(20),                     -- thong tin nhan VietQR (BR26)
  SoTaiKhoan  VARCHAR(30),
  TenTaiKhoan VARCHAR(100),
  CHECK (Id = 1)
) ENGINE=InnoDB;

CREATE TABLE ChuyenKhoa (
  MaCK         INT AUTO_INCREMENT PRIMARY KEY,
  TenCK        VARCHAR(100) NOT NULL UNIQUE,
  MoTa         VARCHAR(500),
  AnhDaiDien   VARCHAR(255),
  PhiKhamCoBan DECIMAL(12,0) NOT NULL DEFAULT 0,
  TrangThai    ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',  -- BR07
  CHECK (PhiKhamCoBan >= 0)
) ENGINE=InnoDB;

-- ---------- So do mat bang (UC3.9, BR22) ----------
CREATE TABLE Tang (
  MaTang     INT AUTO_INCREMENT PRIMARY KEY,
  SoTang     TINYINT NOT NULL UNIQUE,
  TenTang    VARCHAR(50) NOT NULL,
  AnhMatBang VARCHAR(255),
  TiLe       DECIMAL(8,4) NOT NULL DEFAULT 0.05   -- so met tren 1 pixel cua anh
) ENGINE=InnoDB;

CREATE TABLE Phong (
  MaPhong   INT AUTO_INCREMENT PRIMARY KEY,
  MaSoPhong VARCHAR(10)  NOT NULL UNIQUE,        -- VD: P101
  TenPhong  VARCHAR(100) NOT NULL,
  MaTang    INT NOT NULL,
  LoaiPhong ENUM('KHAM_BENH','XET_NGHIEM','X_QUANG','SIEU_AM','NOI_SOI') NOT NULL,
  MaCK      INT NULL,                            -- phong kham benh thuoc chuyen khoa
  TrangThai ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  FOREIGN KEY (MaTang) REFERENCES Tang(MaTang),
  FOREIGN KEY (MaCK)   REFERENCES ChuyenKhoa(MaCK),
  CHECK (LoaiPhong <> 'KHAM_BENH' OR MaCK IS NOT NULL)
) ENGINE=InnoDB;

CREATE TABLE DiemNut (                          -- dinh cua do thi duong di
  MaDiem   INT AUTO_INCREMENT PRIMARY KEY,
  MaTang   INT NOT NULL,
  TenDiem  VARCHAR(100) NOT NULL,
  LoaiDiem ENUM('PHONG','HANH_LANG','NGA_RE','CAU_THANG','THANG_MAY','QUAY_TIEP_DON','QUAY_THU_NGAN','SANH') NOT NULL,
  ToaDoX   INT NOT NULL,                        -- toa do pixel tren anh mat bang
  ToaDoY   INT NOT NULL,
  MaPhong  INT NULL UNIQUE,                     -- vi tri cua phong tren so do
  FOREIGN KEY (MaTang)  REFERENCES Tang(MaTang),
  FOREIGN KEY (MaPhong) REFERENCES Phong(MaPhong),
  CHECK ((LoaiDiem = 'PHONG') = (MaPhong IS NOT NULL))
) ENGINE=InnoDB;

CREATE TABLE DoanDuong (                        -- canh cua do thi (vo huong)
  MaDoan     INT AUTO_INCREMENT PRIMARY KEY,
  MaDiemDau  INT NOT NULL,
  MaDiemCuoi INT NOT NULL,
  LoaiDoan   ENUM('DI_BO','CAU_THANG','THANG_MAY') NOT NULL DEFAULT 'DI_BO',
  DoDai      DECIMAL(7,2) NOT NULL DEFAULT 0,   -- met (DI_BO); 1 m/giay
  SoTang     TINYINT NOT NULL DEFAULT 0,        -- so tang di qua: cau thang 30s/tang, thang may 60s
  FOREIGN KEY (MaDiemDau)  REFERENCES DiemNut(MaDiem),
  FOREIGN KEY (MaDiemCuoi) REFERENCES DiemNut(MaDiem),
  UNIQUE (MaDiemDau, MaDiemCuoi),
  CHECK (MaDiemDau <> MaDiemCuoi),
  CHECK (DoDai >= 0)
) ENGINE=InnoDB;

-- ---------- Dich vu (UC3.3) ----------
CREATE TABLE DichVu (
  MaDV        INT AUTO_INCREMENT PRIMARY KEY,
  TenDV       VARCHAR(150) NOT NULL,
  LoaiDV      ENUM('KHAM','XET_NGHIEM','CDHA','NOI_SOI') NOT NULL,
  MaCK        INT NULL,                         -- dich vu kham thuoc chuyen khoa
  MaPhong     INT NULL,                         -- phong thuc hien (dich vu CLS)
  GiaDichVu   DECIMAL(12,0) NOT NULL,
  GiaBHYT     DECIMAL(12,0) NULL,               -- NULL = khong thuoc danh muc BHYT (BR09)
  MauKetQua   TEXT,
  YeuCauNhinAn BOOLEAN NOT NULL DEFAULT FALSE,  -- BR18 muc 1
  ThoiGianThucHien  SMALLINT NULL,              -- phut, BR16/BR18
  ThoiGianTraKetQua SMALLINT NULL,              -- phut, BR18 muc 2
  TrangThai   ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  FOREIGN KEY (MaCK)    REFERENCES ChuyenKhoa(MaCK),
  FOREIGN KEY (MaPhong) REFERENCES Phong(MaPhong),
  CHECK (GiaDichVu >= 0),
  CHECK (GiaBHYT IS NULL OR GiaBHYT BETWEEN 0 AND GiaDichVu),
  CHECK (LoaiDV <> 'KHAM' OR MaCK IS NOT NULL),
  CHECK (LoaiDV = 'KHAM' OR MaPhong IS NOT NULL)
) ENGINE=InnoDB;

CREATE TABLE RangBuocDichVu (                   -- BR18: MaDVTruoc phai thuc hien truoc MaDV
  MaDV      INT NOT NULL,
  MaDVTruoc INT NOT NULL,
  PRIMARY KEY (MaDV, MaDVTruoc),
  FOREIGN KEY (MaDV)      REFERENCES DichVu(MaDV) ON DELETE CASCADE,
  FOREIGN KEY (MaDVTruoc) REFERENCES DichVu(MaDV) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE MauChiSo (                         -- UC3.7 mau chi so xet nghiem
  MaChiSo     INT AUTO_INCREMENT PRIMARY KEY,
  MaDV        INT NOT NULL,
  TenChiSo    VARCHAR(100) NOT NULL,
  DonVi       VARCHAR(30),
  GioiHanDuoi DECIMAL(10,3) NULL,
  GioiHanTren DECIMAL(10,3) NULL,
  BatBuoc     BOOLEAN NOT NULL DEFAULT TRUE,
  ThuTu       SMALLINT NOT NULL DEFAULT 0,
  TrangThai   ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  FOREIGN KEY (MaDV) REFERENCES DichVu(MaDV),
  UNIQUE (MaDV, TenChiSo),
  CHECK (GioiHanDuoi IS NULL OR GioiHanTren IS NULL OR GioiHanDuoi <= GioiHanTren)
) ENGINE=InnoDB;

CREATE TABLE Thuoc (                            -- UC3.4
  MaThuoc   INT AUTO_INCREMENT PRIMARY KEY,
  TenThuoc  VARCHAR(150) NOT NULL,
  HoatChat  VARCHAR(150),
  HamLuong  VARCHAR(50),
  DonViTinh VARCHAR(20) NOT NULL,
  DonGia    DECIMAL(12,0) NOT NULL,
  GiaBHYT   DECIMAL(12,0) NULL,                 -- NULL = thuoc ngoai danh muc BHYT
  TrangThai ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  CHECK (DonGia >= 0),
  CHECK (GiaBHYT IS NULL OR GiaBHYT BETWEEN 0 AND DonGia)
) ENGINE=InnoDB;

CREATE TABLE BenhICD (                          -- UC3.8 danh muc ICD-10
  MaICD     VARCHAR(10) PRIMARY KEY,
  TenBenh   VARCHAR(255) NOT NULL,
  TrangThai ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG'
) ENGINE=InnoDB;

CREATE TABLE CauHoiThuongGap (                  -- UC12.6 du lieu tri thuc chatbot
  MaCH       INT AUTO_INCREMENT PRIMARY KEY,
  ChuDe      VARCHAR(100),
  CauHoi     VARCHAR(500) NOT NULL,
  TraLoi     TEXT NOT NULL,
  TrangThai  ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  NgayCapNhat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =====================================================
-- 3. CON NGUOI
-- =====================================================
CREATE TABLE NhanVien (
  MaNV       INT AUTO_INCREMENT PRIMARY KEY,
  MaTK       INT NOT NULL UNIQUE,
  HoTen      VARCHAR(100) NOT NULL,
  NgaySinh   DATE,
  GioiTinh   ENUM('NAM','NU'),
  SDT        VARCHAR(15),
  Email      VARCHAR(100),
  DiaChi     VARCHAR(255),
  AnhDaiDien VARCHAR(255),
  LoaiNhanVien ENUM('LE_TAN','BAC_SI','QUAN_TRI') NOT NULL,
  -- Bac si chia theo khoa: KHAM_BENH can chuyen khoa (MaCK), khoa can lam sang can phong phu trach dung loai (BR11).
  -- Quyen thuc te = quyen cua vai tro BAC_SI loc theo khoa (XacThucService.QUYEN_THEO_KHOA)
  Khoa       ENUM('KHAM_BENH','XET_NGHIEM','CHAN_DOAN_HINH_ANH','NOI_SOI') NULL,
  -- Thong tin bac si lam sang (UC3.2)
  MaCK       INT NULL,
  HocHamHocVi VARCHAR(50),
  SoNamKinhNghiem TINYINT,
  GioiThieu  TEXT,
  DiemDanhGiaTB DECIMAL(3,2) NULL,              -- cap nhat khi co danh gia (UC9.5)
  SoLuotDanhGia INT NOT NULL DEFAULT 0,
  -- Bac si can lam sang duoc phan cong phong (UC2.2, BR11)
  MaPhongPhuTrach INT NULL,
  TrangThai  ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaCK) REFERENCES ChuyenKhoa(MaCK),
  FOREIGN KEY (MaPhongPhuTrach) REFERENCES Phong(MaPhong),
  CONSTRAINT chk_nv_khoa      CHECK ((LoaiNhanVien = 'BAC_SI') = (Khoa IS NOT NULL)),
  CONSTRAINT chk_nv_khoa_kham CHECK (Khoa IS NULL OR Khoa <> 'KHAM_BENH' OR MaCK IS NOT NULL),
  CONSTRAINT chk_nv_khoa_cls  CHECK (Khoa IS NULL OR Khoa = 'KHAM_BENH' OR MaPhongPhuTrach IS NOT NULL)
) ENGINE=InnoDB;

CREATE TABLE BenhNhan (
  MaBN       INT AUTO_INCREMENT PRIMARY KEY,
  MaTK       INT NULL UNIQUE,                   -- NULL: ho so do le tan tao theo SDT (BR23)
  HoTen      VARCHAR(100) NOT NULL,
  NgaySinh   DATE,
  GioiTinh   ENUM('NAM','NU'),
  SDT        VARCHAR(15),
  CCCD       VARCHAR(12) UNIQUE,
  Email      VARCHAR(100),
  DiaChi     VARCHAR(255),
  AnhDaiDien VARCHAR(255),
  NguoiLienHe    VARCHAR(100),
  SDTNguoiLienHe VARCHAR(15),
  DiUng      TEXT,                               -- di ung da ghi nhan, dung cho tom tat tien su
  NgayTao    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK),
  INDEX idx_bn_sdt (SDT),
  INDEX idx_bn_hoten (HoTen)
) ENGINE=InnoDB;

-- Ho so nguoi than do tai khoan benh nhan quan ly (UC1.7, BR34): toi da 5 ho so de dat lich, theo doi luot kham.
-- Ho so da co tai phong kham chi lien ket khi nhap dung OTP gui toi SDT cua ho so (5a)
-- hoac le tan xac nhan truc tiep khi ho so khong co SDT (5b). Huy lien ket thi xoa dong, lich su kham giu nguyen.
CREATE TABLE NguoiThan (
  MaTK        INT NOT NULL,                      -- tai khoan quan ly
  MaBN        INT NOT NULL,                      -- ho so nguoi than
  QuanHe      VARCHAR(30) NOT NULL,              -- VD: Con, Bo, Me, Vo, Chong
  TrangThai   ENUM('CHO_OTP','CHO_LE_TAN','DA_LIEN_KET') NOT NULL,
  MaOTP       CHAR(6) NULL,                      -- OTP gui toi SDT cua ho so (giai doan CHO_OTP)
  HetHanOTP   DATETIME NULL,
  SoLanSai    TINYINT NOT NULL DEFAULT 0,
  NgayTao     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  NgayLienKet DATETIME NULL,
  MaTKXacNhan INT NULL,                          -- le tan xac nhan (5b)
  PRIMARY KEY (MaTK, MaBN),
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  FOREIGN KEY (MaTKXacNhan) REFERENCES TaiKhoan(MaTK),
  INDEX idx_nt_bn (MaBN),
  CHECK (TrangThai <> 'DA_LIEN_KET' OR NgayLienKet IS NOT NULL),
  CHECK (TrangThai <> 'CHO_OTP' OR (MaOTP IS NOT NULL AND HetHanOTP IS NOT NULL))
) ENGINE=InnoDB COMMENT = 'Ho so nguoi than do tai khoan benh nhan quan ly (UC1.7, BR34)';

-- The BHYT do le tan nhap (UC7.6, BR08): so the 15 ky tu = ma doi tuong (2 chu) + ma muc huong (1-5)
-- + ma tinh phat hanh (01-99) + ma so BHXH (10 so). Cong giam dinh BHXH duoc gia lap bang bang nay.
-- Mot nguoi (mot ma so BHXH) co the co nhieu the qua cac nam / khi doi doi tuong.
CREATE TABLE TheBHYT (                           -- UC7.10, UC7.11
  MaThe      VARCHAR(15) PRIMARY KEY,           -- ma the 15 ky tu
  MaSoBHXH   CHAR(10),                          -- ma so BHXH 10 chu so = 10 ky tu cuoi cua so the
  MaDoiTuong CHAR(2) AS (LEFT(MaThe, 2)) STORED COMMENT 'O 1: ma doi tuong tham gia',
  MaMucHuong TINYINT AS (CAST(SUBSTRING(MaThe, 3, 1) AS UNSIGNED)) STORED COMMENT 'O 2: 1-5',
  MaTinh     CHAR(2) AS (SUBSTRING(MaThe, 4, 2)) STORED COMMENT 'O 3: tinh phat hanh',
  MaBN       INT NOT NULL,
  HoTenTrenThe   VARCHAR(100) NOT NULL,         -- doi chieu BR08
  NgaySinhTrenThe DATE NOT NULL,
  NoiDKKCB   VARCHAR(150),
  NgayBatDau DATE NOT NULL,
  NgayHetHan DATE NOT NULL,
  MucHuong   TINYINT NOT NULL,
  NgayDu5NamLienTuc DATE NULL COMMENT 'In tren the: thoi diem du 5 nam tham gia lien tuc',
  MienCungChiTraTu  DATE NULL COMMENT 'Giay mien cung chi tra trong nam: hieu luc tu ngay nay den 31/12',
  MaTKCapNhat INT NULL COMMENT 'Le tan nhap / sua the',
  NgayCapNhat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  CONSTRAINT fk_the_tk FOREIGN KEY (MaTKCapNhat) REFERENCES TaiKhoan(MaTK),
  INDEX idx_the_bhxh (MaSoBHXH),
  CHECK (NgayHetHan >= NgayBatDau),
  CHECK (MucHuong IN (80, 95, 100)),
  CONSTRAINT chk_the_dinh_dang CHECK (MaThe REGEXP '^[A-Z]{2}[1-5][0-9]{2}[0-9]{10}$' AND SUBSTRING(MaThe, 4, 2) <> '00'),
  CONSTRAINT chk_the_bhxh CHECK (MaSoBHXH = RIGHT(MaThe, 10)),
  CONSTRAINT chk_the_muc CHECK (MucHuong = CASE CAST(SUBSTRING(MaThe, 3, 1) AS UNSIGNED) WHEN 3 THEN 95 WHEN 4 THEN 80 ELSE 100 END)
) ENGINE=InnoDB;

-- =====================================================
-- 4. LICH LAM VIEC (goi 4)
-- =====================================================
CREATE TABLE DangKyCa (                          -- UC4.2, UC4.4
  MaDK       INT AUTO_INCREMENT PRIMARY KEY,
  MaBS       INT NOT NULL,
  NgayLam    DATE NOT NULL,
  CaLam      ENUM('SANG','CHIEU') NOT NULL,
  GhiChu     VARCHAR(255),
  TrangThai  ENUM('CHO_DUYET','DA_DUYET','TU_CHOI','DA_HUY') NOT NULL DEFAULT 'CHO_DUYET',
  LyDoTuChoi VARCHAR(255),
  MaNguoiDuyet INT NULL,
  NgayDuyet  DATETIME NULL,
  NgayTao    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaBS)         REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaNguoiDuyet) REFERENCES NhanVien(MaNV),
  INDEX idx_dkca_bs (MaBS, NgayLam, CaLam),
  INDEX idx_dkca_duyet (TrangThai, NgayLam)
) ENGINE=InnoDB;

CREATE TABLE CaLamViec (                         -- UC4.1: SANG 7h-11h30, CHIEU 13h30-17h
  MaCa       INT AUTO_INCREMENT PRIMARY KEY,
  MaBS       INT NOT NULL,
  NgayLam    DATE NOT NULL,
  CaLam      ENUM('SANG','CHIEU') NOT NULL,
  MaPhong    INT NOT NULL,
  ThoiLuongKhungGio TINYINT NOT NULL DEFAULT 15,  -- phut
  MaDK       INT NULL UNIQUE,                   -- ca duoc tao tu dang ky
  NgayTao    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaBS)    REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaPhong) REFERENCES Phong(MaPhong),
  FOREIGN KEY (MaDK)    REFERENCES DangKyCa(MaDK),
  UNIQUE (MaBS, NgayLam, CaLam),                -- bac si khong trung ca
  UNIQUE (MaPhong, NgayLam, CaLam),             -- phong khong phan cho 2 bac si cung ca
  CHECK (ThoiLuongKhungGio BETWEEN 5 AND 60)
) ENGINE=InnoDB;

CREATE TABLE KhungGio (                          -- UC4.3 sinh khung gio
  MaKG       INT AUTO_INCREMENT PRIMARY KEY,
  MaCa       INT NOT NULL,
  NgayKham   DATE NOT NULL,
  GioBatDau  TIME NOT NULL,
  GioKetThuc TIME NOT NULL,
  TrangThai  ENUM('TRONG','DA_DAT','DANG_GIU_CHO','DA_KHOA') NOT NULL DEFAULT 'TRONG',
  LyDoKhoa   VARCHAR(255),
  MaNguoiKhoa INT NULL,
  FOREIGN KEY (MaCa) REFERENCES CaLamViec(MaCa) ON DELETE CASCADE,
  FOREIGN KEY (MaNguoiKhoa) REFERENCES TaiKhoan(MaTK),
  UNIQUE (MaCa, GioBatDau),
  INDEX idx_kg_trong (NgayKham, TrangThai),
  CHECK (GioKetThuc > GioBatDau)
) ENGINE=InnoDB;

-- =====================================================
-- 5. LUOT KHAM = LICH HEN (goi 6, 7, 8)
-- Vong doi: CHO_XAC_NHAN -> DA_XAC_NHAN -> DA_CHECK_IN -> DANG_KHAM -> CHO_CLS
--           -> DA_CO_KET_QUA -> HOAN_THANH ; ket thuc khac: DA_HUY, VANG_MAT
-- =====================================================
CREATE TABLE LuotKham (
  MaLK        INT AUTO_INCREMENT PRIMARY KEY,
  MaLichHen   VARCHAR(20) NOT NULL UNIQUE,      -- ma doc cho benh nhan, VD: LH2610090001
  MaBN        INT NOT NULL,
  MaBS        INT NOT NULL,
  MaKG        INT NOT NULL,
  NgayKham    DATE NOT NULL,                    -- = KhungGio.NgayKham, de loc nhanh
  KenhDat     ENUM('UNG_DUNG','WEB','DIEN_THOAI','TIN_NHAN','TAI_QUAY') NOT NULL,  -- BR23
  LyDoKham    VARCHAR(500),
  TrieuChungSoBo VARCHAR(500),
  TrangThai   ENUM('CHO_XAC_NHAN','DA_XAC_NHAN','DA_CHECK_IN','DANG_KHAM','CHO_CLS',
                   'DA_CO_KET_QUA','HOAN_THANH','DA_HUY','VANG_MAT') NOT NULL DEFAULT 'CHO_XAC_NHAN',
  SoLanDoi    TINYINT NOT NULL DEFAULT 0,        -- BR04: toi da 2 lan
  MaNguoiTao  INT NULL,                          -- tai khoan tao (benh nhan hoac le tan)
  MaNguoiDuyet INT NULL,
  ThoiDiemDuyet DATETIME NULL,
  LyDoHuy     VARCHAR(255),
  MaNguoiHuy  INT NULL,
  ThoiDiemHuy DATETIME NULL,
  DaNhacLich  BOOLEAN NOT NULL DEFAULT FALSE,    -- UC13.2
  -- Tiep don, BHYT (UC7.5, UC7.10)
  ThoiDiemCheckIn DATETIME NULL,
  MaLeTanCheckIn  INT NULL,
  TuCheckIn   BOOLEAN NOT NULL DEFAULT FALSE,    -- UC6.7: benh nhan tu check-in bang QR tai sanh (BR37)
  SoThuTu     SMALLINT NULL,                     -- so in tren phieu kham
  ThuTuHangCho DECIMAL(16,3) NULL,               -- khoa sap xep hang cho: bo qua -> cuoi, quay lai sau CLS -> dau
  MaThe       VARCHAR(15) NULL,
  -- BR27: the chua tra duoc tren cong giam dinh luc check-in; luu so the de xac minh sau (MaThe la khoa ngoai)
  SoTheChoXacMinh VARCHAR(15) NULL,
  TrangThaiBHYT ENUM('KHONG_CO','HOP_LE','KHONG_HOP_LE','CHO_XAC_MINH') NOT NULL DEFAULT 'KHONG_CO',
  MucHuong    TINYINT NULL,                      -- muc huong tai thoi diem kham
  MaMucHuong  TINYINT NULL COMMENT 'O 2 cua the luc check-in',
  MienCungChiTra BOOLEAN NOT NULL DEFAULT FALSE COMMENT 'Co giay mien cung chi tra: muc 3, 4 huong 100%',
  -- Thoi gian cho (UC13.4, UC13.5)
  ThoiGianChoDuKien SMALLINT NULL,               -- phut
  GioDuKienVaoKham  DATETIME NULL,
  DaThongBaoSapDenLuot BOOLEAN NOT NULL DEFAULT FALSE,
  SoLanBoQua  TINYINT NOT NULL DEFAULT 0,        -- UC6.6 2a: bi chuyen xuong cuoi hang cho
  ThoiDiemBatDauKham  DATETIME NULL,             -- BR16 thoi luong thuc te
  ThoiDiemKetThucKham DATETIME NULL,
  DaGuiLoiMoiDanhGia  BOOLEAN NOT NULL DEFAULT FALSE,  -- UC13.12
  NgayTao     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  -- BR01: lich da huy khong con giu khung gio
  KGHieuLuc   INT AS (IF(TrangThai = 'DA_HUY', NULL, MaKG)) STORED,
  FOREIGN KEY (MaBN)  REFERENCES BenhNhan(MaBN),
  FOREIGN KEY (MaBS)  REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaKG)  REFERENCES KhungGio(MaKG),
  FOREIGN KEY (MaNguoiTao)   REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaNguoiDuyet) REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaNguoiHuy)   REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaLeTanCheckIn) REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaThe)  REFERENCES TheBHYT(MaThe),
  UNIQUE (KGHieuLuc),
  UNIQUE (MaBS, NgayKham, SoThuTu),
  INDEX idx_lk_bn (MaBN, TrangThai),
  INDEX idx_lk_ngay (NgayKham, TrangThai),
  INDEX idx_lk_hangcho (MaBS, NgayKham, TrangThai, ThuTuHangCho),
  INDEX idx_lk_tacvu (TrangThai, DaNhacLich),                -- tac vu dinh ky: nhac lich, tu dong vang mat
  CHECK (SoLanDoi BETWEEN 0 AND 2),
  CHECK (TrangThaiBHYT <> 'HOP_LE' OR MucHuong IS NOT NULL)
) ENGINE=InnoDB;

-- UC7.9: moi lan bac si goi kham (UC8.1) hoac phong CLS goi benh nhan (UC9.1) ghi mot dong de man hinh goi so
-- lam noi bat, phat chuong va doc lan luot theo thoi diem goi. Chi luu so thu tu va ten viet tat (BR38).
CREATE TABLE LuotGoiSo (
  MaGoi      BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaPhong    INT NOT NULL,
  MaLK       INT NOT NULL,
  SoThuTu    SMALLINT NULL,
  TenVietTat VARCHAR(20) NOT NULL,
  ThoiDiem   DATETIME NOT NULL,
  FOREIGN KEY (MaPhong) REFERENCES Phong(MaPhong),
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  INDEX idx_goi_phong_tg (MaPhong, ThoiDiem)
) ENGINE=InnoDB COMMENT = 'Lượt gọi số cho màn hình gọi số (UC7.9)';

CREATE TABLE HoSoBenhAn (                        -- UC8.3; BR06: hoan tat thi khong sua
  MaHSBA     INT AUTO_INCREMENT PRIMARY KEY,
  MaLK       INT NOT NULL UNIQUE,
  Mach       SMALLINT,                           -- lan/phut
  HuyetAp    VARCHAR(10),                        -- VD 120/80
  NhietDo    DECIMAL(3,1),
  CanNang    DECIMAL(5,1),
  ChieuCao   DECIMAL(4,1),
  TrieuChung TEXT,
  KhamLamSang TEXT,
  MaICD      VARCHAR(10) NULL,
  ChanDoan   TEXT,
  LoiDan     TEXT,
  NgayTaiKham DATE NULL,
  TrangThai  ENUM('NHAP','HOAN_TAT') NOT NULL DEFAULT 'NHAP',   -- NHAP = luu tam (UC8.9)
  NgayTao    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  NgayHoanTat DATETIME NULL,
  ThoiDiemXacNhanCls DATETIME NULL,              -- bac si xac nhan da xem du ket qua CLS truoc khi ke don, hoan tat
  FOREIGN KEY (MaLK)  REFERENCES LuotKham(MaLK),
  FOREIGN KEY (MaICD) REFERENCES BenhICD(MaICD),
  CHECK (TrangThai <> 'HOAN_TAT' OR (ChanDoan IS NOT NULL AND NgayHoanTat IS NOT NULL))
) ENGINE=InnoDB;

CREATE TABLE GhiChuHoSo (                        -- UC8.11 bo sung ghi chu sau khi hoan tat
  MaGC     INT AUTO_INCREMENT PRIMARY KEY,
  MaHSBA   INT NOT NULL,
  MaBS     INT NOT NULL,
  NoiDung  TEXT NOT NULL,
  ThoiGian DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaHSBA) REFERENCES HoSoBenhAn(MaHSBA),
  FOREIGN KEY (MaBS)   REFERENCES NhanVien(MaNV)
) ENGINE=InnoDB;

CREATE TABLE NhatKyTruyCapHoSo (                 -- UC2.8
  MaNK     BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaTK     INT NOT NULL,
  MaHSBA   INT NOT NULL,
  ThaoTac  ENUM('XEM','TAO','CAP_NHAT','BO_SUNG_GHI_CHU','TAI_TEP','IN') NOT NULL,
  ThoiGian DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaTK)   REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaHSBA) REFERENCES HoSoBenhAn(MaHSBA),
  INDEX idx_nktc_tg (ThoiGian)
) ENGINE=InnoDB;

CREATE TABLE TomTatTienSu (                      -- UC13.7, UC8.15, BR19
  MaTT       INT AUTO_INCREMENT PRIMARY KEY,
  MaLK       INT NOT NULL UNIQUE,
  TrangThai  ENUM('DA_TAO','KHAM_LAN_DAU','CHUA_CO_TOM_TAT') NOT NULL,
  NoiDung    JSON NULL,                          -- cac muc co cau truc, moi muc kem ngay luot kham nguon
  ThoiDiemTao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PhanHoiBS  ENUM('HUU_ICH','CHUA_CHINH_XAC') NULL,
  ThoiDiemPhanHoi DATETIME NULL,
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK)
) ENGINE=InnoDB;

CREATE TABLE DonThuoc (                          -- UC8.7
  MaDon  INT AUTO_INCREMENT PRIMARY KEY,
  MaHSBA INT NOT NULL UNIQUE,
  NgayKe DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaHSBA) REFERENCES HoSoBenhAn(MaHSBA)
) ENGINE=InnoDB;

CREATE TABLE ChiTietDonThuoc (
  MaDon      INT NOT NULL,
  MaThuoc    INT NOT NULL,
  SoLuong    INT NOT NULL,
  LieuDung   VARCHAR(100),                        -- VD: 1 vien/lan
  CachDung   VARCHAR(255),
  SoNgayDung SMALLINT,
  LyDoBoQuaCanhBao VARCHAR(255) NULL COMMENT 'BR35: lý do vẫn kê thuốc trùng dị ứng đã ghi nhận',
  DonGia     DECIMAL(12,0) NOT NULL,              -- gia tai thoi diem ke
  GiaBHYT    DECIMAL(12,0) NULL,
  PRIMARY KEY (MaDon, MaThuoc),                   -- khong trung thuoc trong don
  FOREIGN KEY (MaDon)   REFERENCES DonThuoc(MaDon) ON DELETE CASCADE,
  FOREIGN KEY (MaThuoc) REFERENCES Thuoc(MaThuoc),
  CHECK (SoLuong > 0)
) ENGINE=InnoDB;

-- =====================================================
-- 6. THANH TOAN (goi 10) - bien lai tam thu tao truoc vi phieu chi dinh tham chieu
-- =====================================================
CREATE TABLE BienLaiTamThu (                     -- UC10.7
  MaBL        INT AUTO_INCREMENT PRIMARY KEY,
  MaSoBienLai VARCHAR(20) NOT NULL UNIQUE,       -- noi dung chuyen khoan VietQR (BR26)
  MaLK        INT NOT NULL,
  MaThuNgan   INT NOT NULL,
  TongTien    DECIMAL(12,0) NOT NULL,
  HinhThuc    ENUM('TIEN_MAT','CHUYEN_KHOAN') NOT NULL,
  TienKhachDua DECIMAL(12,0) NULL,
  TienThua    DECIMAL(12,0) AS (IF(HinhThuc = 'TIEN_MAT', TienKhachDua - TongTien, NULL)) STORED,
  ThoiDiemThu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  TrangThai   ENUM('DA_THU','DA_HUY') NOT NULL DEFAULT 'DA_THU',
  FOREIGN KEY (MaLK)      REFERENCES LuotKham(MaLK),
  FOREIGN KEY (MaThuNgan) REFERENCES NhanVien(MaNV),
  CHECK (TongTien >= 0),
  CHECK (HinhThuc <> 'TIEN_MAT' OR TienKhachDua >= TongTien)
) ENGINE=InnoDB;

-- =====================================================
-- 7. CAN LAM SANG (goi 8, 14)
-- =====================================================
CREATE TABLE PhieuChiDinh (                      -- moi dich vu 1 phieu (UC8.5)
  MaPCD        INT AUTO_INCREMENT PRIMARY KEY,
  MaLK         INT NOT NULL,
  MaDV         INT NOT NULL,
  MaPhong      INT NOT NULL,
  MaBSChiDinh  INT NOT NULL,
  ChanDoanSoBo VARCHAR(500),
  YeuCau       VARCHAR(500),
  -- Chi phi tai thoi diem chi dinh (BR09)
  GiaDichVu    DECIMAL(12,0) NOT NULL,
  GiaBHYT      DECIMAL(12,0) NULL,
  BHYTChiTra   DECIMAL(12,0) NOT NULL DEFAULT 0,
  BenhNhanTra  DECIMAL(12,0) AS (GiaDichVu - BHYTChiTra) STORED,
  TrangThai    ENUM('CHO_THANH_TOAN','CHO_THUC_HIEN','DANG_THUC_HIEN','CO_KET_QUA','DA_HUY')
               NOT NULL DEFAULT 'CHO_THANH_TOAN',
  LyDoHuy      VARCHAR(255),
  MaBL         INT NULL,                          -- bien lai tam thu (du lieu cu; nay thu tien CLS mot lan cuoi buoi)
  ThoiDiemChiDinh  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ThoiDiemVaoHangCho DATETIME NULL,               -- phieu vao thang hang cho phong CLS; hang cho sap theo cot nay (UC14.1)
  ThuTuGoiY    TINYINT NULL,                      -- lo trinh goi y (UC13.6, BR18)
  ThoiGianChoDuKien SMALLINT NULL,                -- phut, hang cho phong CLS (UC13.4)
  DaThongBaoSapDenLuot BOOLEAN NOT NULL DEFAULT FALSE,  -- UC13.5 1a
  SoLanBoQua   TINYINT NOT NULL DEFAULT 0,
  MaBSThucHien INT NULL,
  ThoiDiemBatDau   DATETIME NULL,
  ThoiDiemCoKetQua DATETIME NULL,
  GhiChu       VARCHAR(255),                      -- VD: hoan noi soi vi chua nhin an
  FOREIGN KEY (MaLK)         REFERENCES LuotKham(MaLK),
  FOREIGN KEY (MaDV)         REFERENCES DichVu(MaDV),
  FOREIGN KEY (MaPhong)      REFERENCES Phong(MaPhong),
  FOREIGN KEY (MaBSChiDinh)  REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaBL)         REFERENCES BienLaiTamThu(MaBL),
  FOREIGN KEY (MaBSThucHien) REFERENCES NhanVien(MaNV),
  INDEX idx_pcd_hangcho (MaPhong, TrangThai, ThoiDiemVaoHangCho),
  CHECK (GiaDichVu >= 0),
  CHECK (BHYTChiTra BETWEEN 0 AND GiaDichVu),
  CHECK (TrangThai <> 'DA_HUY' OR LyDoHuy IS NOT NULL)
) ENGINE=InnoDB;

CREATE TABLE KetQuaCLS (                         -- UC14.4, UC14.5, UC14.9
  MaKQ         INT AUTO_INCREMENT PRIMARY KEY,
  MaPCD        INT NOT NULL UNIQUE,
  MaBSThucHien INT NOT NULL,
  MoTa         TEXT,                             -- mo ta (CDHA, noi soi)
  KetLuan      TEXT,
  NhanXet      TEXT,                             -- nhan xet xet nghiem
  -- Noi soi
  DaNhinAn     BOOLEAN NULL,
  DaKyDongY    BOOLEAN NULL,
  CoSinhThiet  BOOLEAN NULL,
  SoMauSinhThiet TINYINT NULL,
  ViTriSinhThiet VARCHAR(255),
  PhienBan     SMALLINT NOT NULL DEFAULT 1,      -- UC14.7 tang khi cap nhat
  ThoiGianTra  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  NgayCapNhat  DATETIME NULL,
  FOREIGN KEY (MaPCD)        REFERENCES PhieuChiDinh(MaPCD),
  FOREIGN KEY (MaBSThucHien) REFERENCES NhanVien(MaNV),
  CHECK (CoSinhThiet IS NOT TRUE OR SoMauSinhThiet > 0)
) ENGINE=InnoDB;

CREATE TABLE KetQuaChiSo (                       -- gia tri tung chi so xet nghiem
  MaKQ    INT NOT NULL,
  MaChiSo INT NOT NULL,
  GiaTri  DECIMAL(10,3) NOT NULL,
  DanhGia ENUM('BINH_THUONG','CAO','THAP') NOT NULL,   -- so voi khoang tham chieu
  PRIMARY KEY (MaKQ, MaChiSo),
  FOREIGN KEY (MaKQ)    REFERENCES KetQuaCLS(MaKQ) ON DELETE CASCADE,
  FOREIGN KEY (MaChiSo) REFERENCES MauChiSo(MaChiSo)
) ENGINE=InnoDB;

CREATE TABLE LichSuKetQua (                      -- UC14.7 giu phien ban cu
  MaLS       INT AUTO_INCREMENT PRIMARY KEY,
  MaKQ       INT NOT NULL,
  PhienBan   SMALLINT NOT NULL,
  NoiDungCu  JSON NOT NULL,
  LyDoDieuChinh VARCHAR(255) NOT NULL,
  MaNguoiSua INT NOT NULL,
  ThoiGian   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaKQ)       REFERENCES KetQuaCLS(MaKQ),
  FOREIGN KEY (MaNguoiSua) REFERENCES NhanVien(MaNV),
  UNIQUE (MaKQ, PhienBan)
) ENGINE=InnoDB;

-- Bac si CLS gui ket qua (kem anh, PDF da tai len phieu) cho bac si chi dinh, co the kem loi nhan va danh dau khan.
-- Moi lan tra ket qua tu ghi mot dong; ThoiDiemXem: luc bac si chi dinh mo man hinh kham co ket qua do.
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

-- =====================================================
-- 8. HOA DON (goi 10)
-- =====================================================
CREATE TABLE HoaDon (                            -- UC10.1-10.5, BR09, BR26, BR27
  MaHD         INT AUTO_INCREMENT PRIMARY KEY,
  MaSoHoaDon   VARCHAR(20) NOT NULL UNIQUE,
  MaLK         INT NOT NULL,
  NgayLap      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  TongTien     DECIMAL(12,0) NOT NULL DEFAULT 0,  -- tong gia dich vu
  BHYTChiTra   DECIMAL(12,0) NOT NULL DEFAULT 0,
  BenhNhanTra  DECIMAL(12,0) AS (TongTien - BHYTChiTra) STORED,
  DaTamThu     DECIMAL(12,0) NOT NULL DEFAULT 0,  -- tien CLS da tam thu
  ConPhaiThu   DECIMAL(12,0) AS (TongTien - BHYTChiTra - DaTamThu) STORED,
  ChoHoanBHYT  BOOLEAN NOT NULL DEFAULT FALSE,    -- BR27: the cho xac minh, tinh theo gia dich vu
  SoTienHoanBHYT DECIMAL(12,0) NULL,              -- BR27: phan BHYT hoan lai sau khi the duoc xac minh
  NgayHoanBHYT DATETIME NULL,
  GhiChuBHYT   VARCHAR(255) NULL,                 -- ly do BHYT tra 100% (duoi 15% luong co so, mien cung chi tra)
  TrangThai    ENUM('CHUA_THANH_TOAN','DA_THANH_TOAN','DA_HUY') NOT NULL DEFAULT 'CHUA_THANH_TOAN',
  MaThuNgan    INT NULL,                          -- NULL khi benh nhan tu thanh toan MoMo
  HinhThuc     ENUM('TIEN_MAT','CHUYEN_KHOAN','MOMO') NULL,
  TienKhachDua DECIMAL(12,0) NULL,
  NgayThanhToan DATETIME NULL,
  LyDoHuy      VARCHAR(255),
  MaNguoiHuy   INT NULL,
  MaHDGoc      INT NULL,                          -- hoa don thay the cho hoa don bi huy
  -- 1 luot kham chi co 1 hoa don con hieu luc; hoa don huy duoc giu de doi soat
  LKHieuLuc    INT AS (IF(TrangThai = 'DA_HUY', NULL, MaLK)) STORED,
  FOREIGN KEY (MaLK)       REFERENCES LuotKham(MaLK),
  FOREIGN KEY (MaThuNgan)  REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaNguoiHuy) REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaHDGoc)    REFERENCES HoaDon(MaHD),
  UNIQUE (LKHieuLuc),
  INDEX idx_hd_tt (TrangThai, NgayThanhToan),
  CHECK (TongTien >= 0),
  CHECK (BHYTChiTra BETWEEN 0 AND TongTien),
  CHECK (TrangThai <> 'DA_HUY' OR LyDoHuy IS NOT NULL),
  CHECK (SoTienHoanBHYT IS NULL OR (ChoHoanBHYT AND SoTienHoanBHYT BETWEEN 0 AND TongTien AND NgayHoanBHYT IS NOT NULL)),
  CONSTRAINT chk_hd_da_thanh_toan CHECK (TrangThai <> 'DA_THANH_TOAN'
    OR (HinhThuc IS NOT NULL AND NgayThanhToan IS NOT NULL AND (MaThuNgan IS NOT NULL OR HinhThuc = 'MOMO')))
) ENGINE=InnoDB;

CREATE TABLE ChiTietHoaDon (
  MaCTHD     INT AUTO_INCREMENT PRIMARY KEY,
  MaHD       INT NOT NULL,
  LoaiMuc    ENUM('KHAM','CLS','THUOC') NOT NULL,
  NoiDung    VARCHAR(255) NOT NULL,
  SoLuong    INT NOT NULL DEFAULT 1,
  GiaDichVu  DECIMAL(12,0) NOT NULL,
  GiaBHYT    DECIMAL(12,0) NULL,
  ThanhTien  DECIMAL(12,0) AS (SoLuong * GiaDichVu) STORED,
  BHYTChiTra DECIMAL(12,0) NOT NULL DEFAULT 0,
  BenhNhanTra DECIMAL(12,0) AS (SoLuong * GiaDichVu - BHYTChiTra) STORED,
  DaTamThu   BOOLEAN NOT NULL DEFAULT FALSE,
  MaPCD      INT NULL,
  MaThuoc    INT NULL,
  FOREIGN KEY (MaHD)    REFERENCES HoaDon(MaHD) ON DELETE CASCADE,
  FOREIGN KEY (MaPCD)   REFERENCES PhieuChiDinh(MaPCD),
  FOREIGN KEY (MaThuoc) REFERENCES Thuoc(MaThuoc),
  CHECK (SoLuong > 0),
  CHECK (GiaDichVu >= 0),
  CHECK (BHYTChiTra BETWEEN 0 AND SoLuong * GiaDichVu),
  CHECK ((LoaiMuc = 'CLS') = (MaPCD IS NOT NULL)),
  CHECK ((LoaiMuc = 'THUOC') = (MaThuoc IS NOT NULL))
) ENGINE=InnoDB;

-- UC10.2: moi lan gui sang MoMo la mot giao dich (ma don duy nhat); hoa don chi chuyen Da thanh toan khi thanh cong
CREATE TABLE GiaoDichMoMo (
  MaGD          INT AUTO_INCREMENT PRIMARY KEY,
  MaDonMoMo     VARCHAR(50)  NOT NULL UNIQUE,      -- orderId / requestId gui MoMo
  MaHD          INT          NOT NULL,
  SoTien        DECIMAL(12,0) NOT NULL,
  TrangThai     ENUM('CHO_THANH_TOAN','THANH_CONG','THAT_BAI') NOT NULL DEFAULT 'CHO_THANH_TOAN',
  DuongDanThanhToan VARCHAR(500),                  -- payUrl: trang thanh toan cua MoMo
  MaGiaoDichMoMo BIGINT NULL,                      -- transId MoMo tra ve khi thanh cong
  MaKetQua      INT NULL,                          -- resultCode cua MoMo (0 = thanh cong)
  ThongDiep     VARCHAR(255),
  MaNguoiTao    INT NULL,                          -- thu ngan hoac benh nhan bam thanh toan
  ThoiDiemTao   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ThoiDiemCapNhat DATETIME NULL,
  FOREIGN KEY (MaHD)       REFERENCES HoaDon(MaHD),
  FOREIGN KEY (MaNguoiTao) REFERENCES TaiKhoan(MaTK),
  INDEX idx_gd_hd (MaHD, TrangThai),
  CHECK (SoTien >= 1000)
) ENGINE=InnoDB;

-- UC10.4 hoan tien (BR31), UC10.5 huy hoa don va lap hoa don thay the
-- Vong doi phieu: Cho hoan -> Da hoan; phieu tren nguong (1.000.000 d) qua Cho duyet truoc; ket thuc khac: Tu choi
CREATE TABLE PhieuHoanTien (
  MaPHT        INT AUTO_INCREMENT PRIMARY KEY,
  MaSoPhieu    VARCHAR(20) NOT NULL UNIQUE,         -- HTyyMMdd####
  MaBL         INT NULL,                            -- chung tu goc: bien lai tam thu
  MaHD         INT NULL,                            --               hoac hoa don
  MaPCD        INT NULL,                            -- phieu chi dinh bi huy sau khi da thu
  LyDo         ENUM('HUY_PHIEU_CLS','BHYT_XAC_MINH','HOA_DON_THAY_THE','CHUYEN_KHOAN_THUA','KHAC') NOT NULL,
  GhiChu       VARCHAR(255),
  SoTien       DECIMAL(12,0) NOT NULL,
  TrangThai    ENUM('CHO_DUYET','CHO_HOAN','DA_HOAN','TU_CHOI') NOT NULL DEFAULT 'CHO_HOAN',
  MaNguoiLap   INT NULL,                            -- NULL = he thong tu tao (VD bac si huy phieu da thu)
  ThoiDiemLap  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  MaNguoiDuyet INT NULL,
  ThoiDiemDuyet DATETIME NULL,
  LyDoTuChoi   VARCHAR(255),
  HinhThuc     ENUM('TIEN_MAT','CHUYEN_KHOAN') NULL,
  NganHang     VARCHAR(100),
  SoTaiKhoan   VARCHAR(30),
  TenTaiKhoan  VARCHAR(100),
  MaThuNgan    INT NULL,                            -- nguoi chi tien
  ThoiDiemHoan DATETIME NULL,
  FOREIGN KEY (MaBL)         REFERENCES BienLaiTamThu(MaBL),
  FOREIGN KEY (MaHD)         REFERENCES HoaDon(MaHD),
  FOREIGN KEY (MaPCD)        REFERENCES PhieuChiDinh(MaPCD),
  FOREIGN KEY (MaNguoiLap)   REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaNguoiDuyet) REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaThuNgan)    REFERENCES NhanVien(MaNV),
  INDEX idx_pht_tt (TrangThai, ThoiDiemLap),
  INDEX idx_pht_hoan (TrangThai, ThoiDiemHoan),
  CHECK ((MaBL IS NULL) <> (MaHD IS NULL)),
  CHECK (SoTien > 0),
  CHECK (TrangThai <> 'DA_HOAN' OR (HinhThuc IS NOT NULL AND MaThuNgan IS NOT NULL AND ThoiDiemHoan IS NOT NULL)),
  CHECK (TrangThai <> 'TU_CHOI' OR LyDoTuChoi IS NOT NULL),
  CHECK (HinhThuc <> 'CHUYEN_KHOAN' OR (SoTaiKhoan IS NOT NULL AND NganHang IS NOT NULL))
) ENGINE=InnoDB;

-- =====================================================
-- 9. DANH SACH CHO (UC6.8-6.10, UC13.9, BR21)
-- =====================================================
CREATE TABLE DangKyCho (
  MaDKC      INT AUTO_INCREMENT PRIMARY KEY,
  MaBN       INT NOT NULL,
  MaCK       INT NOT NULL,
  MaBS       INT NULL,                           -- NULL = bac si bat ky trong chuyen khoa
  NgayMongMuon DATE NOT NULL,
  Buoi       ENUM('SANG','CHIEU','CA_NGAY') NOT NULL,
  LyDoKham   VARCHAR(500),
  ThoiDiemDangKy  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ThoiDiemXepHang DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,  -- bi chuyen xuong cuoi -> cap nhat
  TrangThai  ENUM('DANG_CHO','DANG_DUOC_MOI','DA_NHAN_CHO','HET_HAN','DA_HUY') NOT NULL DEFAULT 'DANG_CHO',
  MaKGDuocMoi INT NULL,
  HanGiuCho  DATETIME NULL,                      -- 15 phut
  MaLK       INT NULL UNIQUE,                    -- luot kham tao ra khi nhan cho
  FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  FOREIGN KEY (MaCK) REFERENCES ChuyenKhoa(MaCK),
  FOREIGN KEY (MaBS) REFERENCES NhanVien(MaNV),
  FOREIGN KEY (MaKGDuocMoi) REFERENCES KhungGio(MaKG),
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  INDEX idx_dkc_xep (TrangThai, NgayMongMuon, ThoiDiemXepHang),
  CHECK (TrangThai <> 'DANG_DUOC_MOI' OR (MaKGDuocMoi IS NOT NULL AND HanGiuCho IS NOT NULL))
) ENGINE=InnoDB;

-- =====================================================
-- 10. THONG BAO (UC13.1)
-- =====================================================
CREATE TABLE ThongBao (
  MaTB       BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaTKNhan   INT NULL,                           -- nguoi nhan co tai khoan (benh nhan / nhan vien)
  MaBN       INT NULL,                           -- benh nhan chua co tai khoan (BR23)
  LoaiSuKien ENUM('LICH_HEN','NHAC_LICH','SAP_DEN_LUOT','LO_TRINH_CLS','CHI_DINH_CLS','KET_QUA_CLS',
                  'HOAN_TAT_KHAM','HOA_DON','DANH_SACH_CHO','LICH_LAM_VIEC','MOI_DANH_GIA',
                  'GOP_Y','CANH_BAO','TAI_KHOAN','KHAC') NOT NULL,
  TieuDe     VARCHAR(200) NOT NULL,
  NoiDung    TEXT NOT NULL,
  LoaiDoiTuong VARCHAR(30),                      -- dieu huong khi bam (UC1.8): LUOT_KHAM, HOA_DON...
  MaDoiTuong INT NULL,
  DaDoc      BOOLEAN NOT NULL DEFAULT FALSE,
  ThoiGianTao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaTKNhan) REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaBN)     REFERENCES BenhNhan(MaBN),
  INDEX idx_tb_tk (MaTKNhan, DaDoc),
  INDEX idx_tb_moi (MaTKNhan, MaTB),
  INDEX idx_tb_bn (MaBN),
  CHECK (MaTKNhan IS NOT NULL OR MaBN IS NOT NULL)
) ENGINE=InnoDB;

CREATE TABLE GuiThongBao (                       -- gui qua Firebase / SMTP / nen tang nhan tin, thu lai toi da 3 lan
  MaGui     BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaTB      BIGINT NOT NULL,
  Kenh      ENUM('PUSH','EMAIL','TIN_NHAN') NOT NULL,
  TrangThai ENUM('CHO_GUI','DA_GUI','THAT_BAI') NOT NULL DEFAULT 'CHO_GUI',
  SoLanThu  TINYINT NOT NULL DEFAULT 0,
  LoiCuoi   VARCHAR(500),
  ThoiDiemGui DATETIME NULL,
  FOREIGN KEY (MaTB) REFERENCES ThongBao(MaTB) ON DELETE CASCADE,
  CHECK (SoLanThu BETWEEN 0 AND 3)
) ENGINE=InnoDB;

-- =====================================================
-- 11. DANH GIA, GOP Y (goi 9, 11; BR24, BR25)
-- =====================================================
-- Hai loai: danh gia sau kham (UC9.5 + UC9.9, BR24) va danh gia tu do (khong can sau kham: co so vat chat,
-- dich vu, cham tung nhan vien o DanhGiaNhanVien, viet gop y bat ky luc nao)
CREATE TABLE DanhGia (
  MaDG        INT AUTO_INCREMENT PRIMARY KEY,
  LoaiDanhGia ENUM('SAU_KHAM','TU_DO') NOT NULL DEFAULT 'SAU_KHAM',
  MaLK        INT NULL UNIQUE COMMENT 'NULL voi danh gia tu do',   -- moi luot kham danh gia 1 lan
  MaBN        INT NOT NULL,
  MaBS        INT NULL COMMENT 'Bac si cua luot kham; NULL voi danh gia tu do (diem tung nhan vien o DanhGiaNhanVien)',
  DiemBacSi   TINYINT NULL,
  NhanXetBacSi TEXT,
  -- 6 tieu chi dich vu (BR24), NULL = bo qua tieu chi
  DiemThoiGianCho   TINYINT NULL,
  DiemThuTucTiepDon TINYINT NULL,
  DiemThaiDoNhanVien TINYINT NULL,
  DiemCoSoVatChat   TINYINT NULL,
  DiemDichVuCLS     TINYINT NULL,
  DiemChiPhi        TINYINT NULL,
  NhanXetDichVu TEXT,
  ThoiGian    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  -- Phan tich AI (UC13.8)
  TrangThaiPhanTich ENUM('CHUA_PHAN_TICH','DA_PHAN_TICH') NOT NULL DEFAULT 'CHUA_PHAN_TICH',
  CamXuc      ENUM('TICH_CUC','TRUNG_TINH','TIEU_CUC') NULL,
  ChuDe       JSON NULL,                          -- VD ["THOI_GIAN_CHO","THAI_DO"]
  MucDoNghiemTrong ENUM('THAP','TRUNG_BINH','CAO') NULL,
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  FOREIGN KEY (MaBS) REFERENCES NhanVien(MaNV),
  CHECK (DiemBacSi BETWEEN 1 AND 5),
  CHECK (DiemThoiGianCho BETWEEN 1 AND 5),
  CHECK (DiemThuTucTiepDon BETWEEN 1 AND 5),
  CHECK (DiemThaiDoNhanVien BETWEEN 1 AND 5),
  CHECK (DiemCoSoVatChat BETWEEN 1 AND 5),
  CHECK (DiemDichVuCLS BETWEEN 1 AND 5),
  CHECK (DiemChiPhi BETWEEN 1 AND 5),
  INDEX idx_dg_bn_tg (MaBN, ThoiGian),
  CONSTRAINT chk_dg_sau_kham CHECK (LoaiDanhGia <> 'SAU_KHAM' OR (MaLK IS NOT NULL AND MaBS IS NOT NULL)),
  CONSTRAINT chk_dg_tu_do CHECK (LoaiDanhGia <> 'TU_DO' OR (MaLK IS NULL AND DiemBacSi IS NULL))
) ENGINE=InnoDB;

-- Diem tung nhan vien trong mot danh gia tu do; khong bat buoc cham het, cham ai thi co dong cua nguoi do
CREATE TABLE DanhGiaNhanVien (
  MaDG    INT NOT NULL,
  MaNV    INT NOT NULL,
  Diem    TINYINT NOT NULL,
  NhanXet VARCHAR(500) NULL,
  PRIMARY KEY (MaDG, MaNV),
  FOREIGN KEY (MaDG) REFERENCES DanhGia(MaDG) ON DELETE CASCADE,
  FOREIGN KEY (MaNV) REFERENCES NhanVien(MaNV),
  INDEX idx_dgnv_nv (MaNV),
  CHECK (Diem BETWEEN 1 AND 5)
) ENGINE=InnoDB COMMENT = 'Diem le tan, bac si trong danh gia tu do';

CREATE TABLE PhieuGopY (                         -- UC9.10, UC9.11, UC11.8
  MaPhieu    INT AUTO_INCREMENT PRIMARY KEY,
  MaSoPhieu  VARCHAR(20) NOT NULL UNIQUE,
  MaBN       INT NOT NULL,
  Loai       ENUM('GOP_Y','KHIEU_NAI') NOT NULL,
  ChuDe      VARCHAR(100) NOT NULL,
  MaLK       INT NULL,
  NoiDung    TEXT NOT NULL,
  TrangThai  ENUM('MOI','DANG_XU_LY','DA_PHAN_HOI','DA_DONG') NOT NULL DEFAULT 'MOI',
  ThoiDiemGui DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  HanPhanHoi DATETIME NOT NULL,                   -- BR25: 48 gio
  ThoiDiemPhanHoi DATETIME NULL,
  ThoiDiemDong DATETIME NULL,
  TrangThaiPhanTich ENUM('CHUA_PHAN_TICH','DA_PHAN_TICH') NOT NULL DEFAULT 'CHUA_PHAN_TICH',
  CamXuc     ENUM('TICH_CUC','TRUNG_TINH','TIEU_CUC') NULL,
  MucDoNghiemTrong ENUM('THAP','TRUNG_BINH','CAO') NULL,
  FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  INDEX idx_gy_tt (TrangThai, HanPhanHoi)
) ENGINE=InnoDB;

CREATE TABLE TraoDoiGopY (
  MaTD     INT AUTO_INCREMENT PRIMARY KEY,
  MaPhieu  INT NOT NULL,
  MaTK     INT NOT NULL,
  Loai     ENUM('PHAN_HOI','BO_SUNG','GHI_CHU_NOI_BO') NOT NULL,  -- ghi chu noi bo khong hien cho benh nhan
  NoiDung  TEXT NOT NULL,
  ThoiGian DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaPhieu) REFERENCES PhieuGopY(MaPhieu) ON DELETE CASCADE,
  FOREIGN KEY (MaTK)    REFERENCES TaiKhoan(MaTK)
) ENGINE=InnoDB;

-- ---------- Tep dinh kem dung chung (UC8.6, UC14.4/14.5/14.9, UC9.9, UC9.10) ----------
CREATE TABLE TepDinhKem (
  MaTep      INT AUTO_INCREMENT PRIMARY KEY,
  DuongDan   VARCHAR(500) NOT NULL,
  TenTep     VARCHAR(255) NOT NULL,
  LoaiTep    ENUM('JPG','PNG','PDF') NOT NULL,
  KichThuoc  INT NOT NULL,                        -- byte
  MoTa       VARCHAR(255),                        -- VD vi tri quan sat khi noi soi
  MaHSBA     INT NULL,
  MaKQ       INT NULL,                            -- du lieu cu; tep moi gan MaPCD
  -- Bac si CLS tai anh / PDF ngay khi dang thuc hien (UC9.3, UC9.4); CDHA, noi soi phai co anh moi tra duoc
  MaPCD      INT NULL COMMENT 'Phieu chi dinh CLS (tai len khi dang thuc hien)',
  MaDG       INT NULL,
  MaPhieu    INT NULL,
  MaNguoiTaiLen INT NOT NULL,
  ThoiGian   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaHSBA)  REFERENCES HoSoBenhAn(MaHSBA),
  FOREIGN KEY (MaKQ)    REFERENCES KetQuaCLS(MaKQ),
  FOREIGN KEY (MaDG)    REFERENCES DanhGia(MaDG),
  FOREIGN KEY (MaPhieu) REFERENCES PhieuGopY(MaPhieu),
  FOREIGN KEY (MaNguoiTaiLen) REFERENCES TaiKhoan(MaTK),
  CONSTRAINT fk_tep_pcd FOREIGN KEY (MaPCD) REFERENCES PhieuChiDinh(MaPCD),
  INDEX idx_tep_pcd (MaPCD),
  CHECK (KichThuoc BETWEEN 1 AND 20971520),       -- toi da 20 MB
  CONSTRAINT chk_tep_mot_chu CHECK (
    (MaHSBA IS NOT NULL) + (MaPCD IS NOT NULL) + (MaDG IS NOT NULL) + (MaPhieu IS NOT NULL) = 1),
  CONSTRAINT chk_tep_kq_pcd CHECK (MaKQ IS NULL OR MaPCD IS NOT NULL)
) ENGINE=InnoDB;

-- =====================================================
-- 12. TRO LY AI, NHAN TIN (goi 12, UC13.11)
-- =====================================================
CREATE TABLE HoiThoai (
  MaHT       INT AUTO_INCREMENT PRIMARY KEY,
  LoaiHoiThoai ENUM('CHATBOT','TU_VAN_SAU_KHAM','NHAN_TIN') NOT NULL,
  MaTK       INT NULL,                            -- NULL: khach chua dang nhap
  MaLK       INT NULL,                            -- hoi thoai tu van sau kham gan voi luot kham
  MaBN       INT NULL,                            -- UC14.1: ho so dang duoc hoi (cua minh hoac nguoi than, BR34)
  KenhNhanTin ENUM('MESSENGER','ZALO') NULL,
  MaNguoiDungNenTang VARCHAR(100) NULL,           -- PSID / Zalo user id
  TenHienThi VARCHAR(100),
  ThoiDiemBatDau DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CapNhatCuoi DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaTK) REFERENCES TaiKhoan(MaTK),
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  CONSTRAINT fk_ht_bn FOREIGN KEY (MaBN) REFERENCES BenhNhan(MaBN),
  UNIQUE (KenhNhanTin, MaNguoiDungNenTang),
  INDEX idx_ht_tk_loai (MaTK, LoaiHoiThoai, CapNhatCuoi),
  CHECK (LoaiHoiThoai <> 'TU_VAN_SAU_KHAM' OR MaLK IS NOT NULL),
  CHECK (LoaiHoiThoai <> 'NHAN_TIN' OR KenhNhanTin IS NOT NULL)
) ENGINE=InnoDB;

CREATE TABLE TinNhan (
  MaTN     BIGINT AUTO_INCREMENT PRIMARY KEY,
  MaHT     INT NOT NULL,
  NguoiGui ENUM('NGUOI_DUNG','TRO_LY','LE_TAN','HE_THONG') NOT NULL,
  NoiDung  TEXT NOT NULL,
  DuLieu   JSON NULL,                             -- tin TRO_LY: muc do khan cap, chuyen khoa goi y, nguon tra loi
  ThoiGian DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (MaHT) REFERENCES HoiThoai(MaHT) ON DELETE CASCADE,
  INDEX idx_tn_ht (MaHT, ThoiGian)
) ENGINE=InnoDB;

CREATE TABLE YeuCauDatLich (                     -- UC13.11 -> UC7.14 hop thu dat lich
  MaYC       INT AUTO_INCREMENT PRIMARY KEY,
  MaHT       INT NOT NULL,
  HoTen      VARCHAR(100),
  SDT        VARCHAR(15),
  MaCK       INT NULL,
  TrieuChung VARCHAR(500),
  NgayMongMuon DATE NULL,
  TrangThai  ENUM('CHO_XU_LY','DA_XU_LY') NOT NULL DEFAULT 'CHO_XU_LY',
  MaLK       INT NULL UNIQUE,
  MaLeTanXuLy INT NULL,
  ThoiDiemTao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ThoiDiemXuLy DATETIME NULL,
  GhiChuXuLy VARCHAR(255) NULL,                   -- ly do dong yeu cau ma khong dat lich
  FOREIGN KEY (MaHT) REFERENCES HoiThoai(MaHT),
  FOREIGN KEY (MaCK) REFERENCES ChuyenKhoa(MaCK),
  FOREIGN KEY (MaLK) REFERENCES LuotKham(MaLK),
  FOREIGN KEY (MaLeTanXuLy) REFERENCES NhanVien(MaNV),
  INDEX idx_yc_tt (TrangThai, ThoiDiemTao)
) ENGINE=InnoDB;

-- UC14.1, UC12.6: kho kien thuc cho tro ly suc khoe (RAG). Moi muc la mot doan kien thuc ngan; backend tinh vector
-- nhung (bge-m3 qua Ollama) luu vao Vector de tim theo nghia, khong co Ollama thi tim theo tu khoa.
CREATE TABLE KienThucYTe (
  MaKT        INT AUTO_INCREMENT PRIMARY KEY,
  ChuDe       ENUM('TRIEU_CHUNG','SO_CUU','BENH','XET_NGHIEM','CHAM_SOC','PHONG_KHAM') NOT NULL,
  TieuDe      VARCHAR(200) NOT NULL,
  NoiDung     TEXT NOT NULL,
  TuKhoa      VARCHAR(500) NULL,                 -- tu dong nghia, cach goi dan gian de tim theo tu khoa
  Nguon       VARCHAR(255) NULL,
  TrangThai   ENUM('HOAT_DONG','NGUNG_HOAT_DONG') NOT NULL DEFAULT 'HOAT_DONG',
  Vector      MEDIUMBLOB NULL,                   -- float32 little-endian
  MoHinhVector VARCHAR(60) NULL,                 -- mo hinh da tinh Vector; doi mo hinh thi tinh lai
  NgayCapNhat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  MaTKCapNhat INT NULL,
  FOREIGN KEY (MaTKCapNhat) REFERENCES TaiKhoan(MaTK),
  INDEX idx_kt_tt (TrangThai, ChuDe)
) ENGINE=InnoDB COMMENT = 'Kho kiến thức y tế cho trợ lý sức khỏe (RAG, UC14.1)';

-- =====================================================
-- VIEW
-- =====================================================
-- Lich trong (UC5.6, BR02: trong 30 ngay toi va truoc gio kham it nhat 2 gio)
CREATE VIEW v_LichTrong AS
SELECT kg.MaKG, kg.NgayKham, kg.GioBatDau, kg.GioKetThuc, ca.CaLam,
       bs.MaNV AS MaBS, bs.HoTen AS BacSi, ck.MaCK, ck.TenCK, p.MaSoPhong, p.TenPhong
FROM KhungGio kg
JOIN CaLamViec  ca ON ca.MaCa   = kg.MaCa
JOIN NhanVien   bs ON bs.MaNV   = ca.MaBS
JOIN ChuyenKhoa ck ON ck.MaCK   = bs.MaCK
JOIN Phong      p  ON p.MaPhong = ca.MaPhong
WHERE kg.TrangThai = 'TRONG' AND bs.TrangThai = 'HOAT_DONG'
  AND TIMESTAMP(kg.NgayKham, kg.GioBatDau) >= NOW() + INTERVAL 2 HOUR
  AND kg.NgayKham <= CURDATE() + INTERVAL 30 DAY;

-- Hang cho kham hom nay cua tung bac si (UC8.1, UC7.12)
CREATE VIEW v_HangDoiKham AS
SELECT lk.MaLK, lk.MaLichHen, lk.MaBS, bs.HoTen AS BacSi, p.MaSoPhong, lk.SoThuTu, lk.ThuTuHangCho,
       lk.TrangThai, lk.ThoiDiemCheckIn, lk.ThoiGianChoDuKien, lk.GioDuKienVaoKham,
       bn.MaBN, bn.HoTen, bn.NgaySinh, bn.GioiTinh, lk.TrangThaiBHYT
FROM LuotKham lk
JOIN BenhNhan  bn ON bn.MaBN = lk.MaBN
JOIN NhanVien  bs ON bs.MaNV = lk.MaBS
JOIN KhungGio  kg ON kg.MaKG = lk.MaKG
JOIN CaLamViec ca ON ca.MaCa = kg.MaCa
JOIN Phong     p  ON p.MaPhong = ca.MaPhong
WHERE lk.NgayKham = CURDATE()
  AND lk.TrangThai IN ('DA_CHECK_IN','DANG_KHAM','CHO_CLS','DA_CO_KET_QUA');

-- Hang cho cac phong can lam sang (UC14.1, BR11)
CREATE VIEW v_HangDoiCLS AS
SELECT pcd.MaPCD, pcd.MaPhong, p.MaSoPhong, p.TenPhong, dv.TenDV, pcd.TrangThai,
       pcd.ThoiDiemVaoHangCho, pcd.ThuTuGoiY, bn.HoTen, bn.NgaySinh, bn.GioiTinh,
       bs.HoTen AS BacSiChiDinh, pcd.ChanDoanSoBo, pcd.YeuCau
FROM PhieuChiDinh pcd
JOIN LuotKham lk ON lk.MaLK = pcd.MaLK
JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
JOIN DichVu   dv ON dv.MaDV = pcd.MaDV
JOIN Phong    p  ON p.MaPhong = pcd.MaPhong
JOIN NhanVien bs ON bs.MaNV = pcd.MaBSChiDinh
WHERE pcd.TrangThai IN ('CHO_THUC_HIEN','DANG_THUC_HIEN');

-- Doanh thu theo ngay (UC11.3): hoa don da thanh toan
CREATE VIEW v_DoanhThuNgay AS
SELECT DATE(NgayThanhToan) AS Ngay, COUNT(*) AS SoHoaDon,
       SUM(TongTien) AS TongTien, SUM(BHYTChiTra) AS BHYTChiTra,
       SUM(BenhNhanTra) AS BenhNhanTra, SUM(DaTamThu) AS DaTamThu, SUM(ConPhaiThu) AS ThuCuoiLuot
FROM HoaDon
WHERE TrangThai = 'DA_THANH_TOAN'
GROUP BY DATE(NgayThanhToan);

-- Ti le huy va vang mat theo ngay, kenh dat (UC11.4)
CREATE VIEW v_TiLeHuyVangMat AS
SELECT NgayKham, KenhDat, COUNT(*) AS TongLich,
       SUM(TrangThai = 'DA_HUY')   AS SoHuy,
       SUM(TrangThai = 'VANG_MAT') AS SoVangMat
FROM LuotKham
GROUP BY NgayKham, KenhDat;

-- Hieu suat bac si theo thang (UC11.5)
CREATE VIEW v_HieuSuatBacSi AS
SELECT DATE_FORMAT(lk.NgayKham, '%Y-%m') AS Thang, bs.MaNV AS MaBS, bs.HoTen AS BacSi, ck.TenCK,
       COUNT(*)                          AS TongLich,
       SUM(lk.TrangThai = 'HOAN_THANH')  AS SoLuotHoanThanh,
       SUM(lk.TrangThai = 'VANG_MAT')    AS SoVangMat,
       SUM(lk.TrangThai = 'DA_HUY')      AS SoHuy,
       ROUND(AVG(CASE WHEN lk.TrangThai = 'HOAN_THANH'
                      THEN TIMESTAMPDIFF(MINUTE, lk.ThoiDiemBatDauKham, lk.ThoiDiemKetThucKham) END), 1) AS PhutKhamTB,
       ROUND(AVG(dg.DiemBacSi), 2)       AS DiemDanhGiaTB,
       COUNT(dg.MaDG)                    AS SoDanhGia,
       COALESCE(SUM(hd.TongTien), 0)     AS DoanhThu
FROM LuotKham lk
JOIN NhanVien   bs ON bs.MaNV = lk.MaBS
JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
LEFT JOIN DanhGia dg ON dg.MaLK = lk.MaLK
LEFT JOIN HoaDon  hd ON hd.MaLK = lk.MaLK AND hd.TrangThai = 'DA_THANH_TOAN'
GROUP BY Thang, bs.MaNV, bs.HoTen, ck.TenCK;

-- Thong ke luot kham theo ngay, chuyen khoa, bac si, kenh dat (UC11.2)
CREATE VIEW v_ThongKeLuotKham AS
SELECT lk.NgayKham, ck.MaCK, ck.TenCK, lk.MaBS, bs.HoTen AS BacSi, lk.KenhDat,
       COUNT(*) AS TongLich,
       SUM(lk.TrangThai = 'HOAN_THANH') AS HoanThanh,
       SUM(lk.TrangThai IN ('DA_CHECK_IN','DANG_KHAM','CHO_CLS','DA_CO_KET_QUA')) AS DangXuLy,
       SUM(lk.TrangThai = 'DA_HUY')     AS DaHuy,
       SUM(lk.TrangThai = 'VANG_MAT')   AS VangMat,
       SUM(lk.TrangThaiBHYT = 'HOP_LE') AS CoBHYT
FROM LuotKham lk
JOIN NhanVien bs   ON bs.MaNV = lk.MaBS
JOIN ChuyenKhoa ck ON ck.MaCK = bs.MaCK
GROUP BY lk.NgayKham, ck.MaCK, ck.TenCK, lk.MaBS, bs.HoTen, lk.KenhDat;

-- Diem danh gia trung binh theo tieu chi va ti le cam xuc theo thang (UC11.7)
CREATE VIEW v_DanhGiaTheoThang AS
SELECT DATE_FORMAT(ThoiGian, '%Y-%m') AS Thang, COUNT(*) AS SoDanhGia,
       ROUND(AVG(DiemBacSi), 2)          AS BacSi,
       ROUND(AVG(DiemThoiGianCho), 2)    AS ThoiGianCho,
       ROUND(AVG(DiemThuTucTiepDon), 2)  AS ThuTucTiepDon,
       ROUND(AVG(DiemThaiDoNhanVien), 2) AS ThaiDoNhanVien,
       ROUND(AVG(DiemCoSoVatChat), 2)    AS CoSoVatChat,
       ROUND(AVG(DiemDichVuCLS), 2)      AS DichVuCLS,
       ROUND(AVG(DiemChiPhi), 2)         AS ChiPhi,
       SUM(CamXuc = 'TICH_CUC')   AS TichCuc,
       SUM(CamXuc = 'TRUNG_TINH') AS TrungTinh,
       SUM(CamXuc = 'TIEU_CUC')   AS TieuCuc
FROM DanhGia
GROUP BY Thang;

-- Phieu gop y qua han phan hoi 48 gio (BR25, UC11.8)
CREATE VIEW v_GopYQuaHan AS
SELECT g.MaPhieu, g.MaSoPhieu, g.Loai, g.ChuDe, g.TrangThai, g.ThoiDiemGui, g.HanPhanHoi,
       TIMESTAMPDIFF(HOUR, g.HanPhanHoi, NOW()) AS SoGioQuaHan, bn.HoTen, g.MucDoNghiemTrong
FROM PhieuGopY g JOIN BenhNhan bn ON bn.MaBN = g.MaBN
WHERE g.TrangThai IN ('MOI','DANG_XU_LY') AND g.HanPhanHoi < NOW();

-- Danh sach cho thanh toan tai quay (UC10.1, UC10.7)
CREATE VIEW v_ChoThanhToan AS
SELECT 'TAM_THU_CLS' AS LoaiThu, lk.MaLK, lk.MaLichHen, bn.HoTen, bn.SDT,
       SUM(p.BenhNhanTra) AS SoTienPhaiThu, MIN(p.ThoiDiemChiDinh) AS ThoiDiem
FROM PhieuChiDinh p JOIN LuotKham lk ON lk.MaLK = p.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
WHERE p.TrangThai = 'CHO_THANH_TOAN'
GROUP BY lk.MaLK, lk.MaLichHen, bn.HoTen, bn.SDT
UNION ALL
SELECT 'HOA_DON', lk.MaLK, lk.MaLichHen, bn.HoTen, bn.SDT, GREATEST(hd.ConPhaiThu, 0), hd.NgayLap
FROM HoaDon hd JOIN LuotKham lk ON lk.MaLK = hd.MaLK JOIN BenhNhan bn ON bn.MaBN = lk.MaBN
WHERE hd.TrangThai = 'CHUA_THANH_TOAN';

-- Chi so xet nghiem qua cac lan kham, chi lay luot da hoan tat (UC9.8, BR12)
CREATE VIEW v_ChiSoXetNghiem AS
SELECT lk.MaBN, lk.MaLK, lk.NgayKham, ms.MaChiSo, ms.TenChiSo, kq.GiaTri, ms.DonVi,
       ms.GioiHanDuoi, ms.GioiHanTren, kq.DanhGia
FROM KetQuaChiSo kq
JOIN MauChiSo     ms ON ms.MaChiSo = kq.MaChiSo
JOIN KetQuaCLS    k  ON k.MaKQ = kq.MaKQ
JOIN PhieuChiDinh p  ON p.MaPCD = k.MaPCD
JOIN LuotKham     lk ON lk.MaLK = p.MaLK
WHERE lk.TrangThai = 'HOAN_THANH';

-- =====================================================
-- CHU THICH BANG (hien trong Workbench / so do ER)
-- =====================================================
ALTER TABLE VaiTro            COMMENT = 'Vai trò người dùng (UC2.6, UC2.7)';
ALTER TABLE Quyen             COMMENT = 'Danh mục quyền theo chức năng';
ALTER TABLE VaiTroQuyen       COMMENT = 'Bảng quyền của từng vai trò (UC2.7)';
ALTER TABLE VaiTroNhomChucNang COMMENT = 'Nhóm chức năng mỗi vai trò được phép có quyền (UC2.7)';
ALTER TABLE TaiKhoanBoQuyen   COMMENT = 'Quyền bị bớt riêng cho từng tài khoản trong phạm vi vai trò (UC2.7)';
ALTER TABLE TaiKhoan          COMMENT = 'Tài khoản đăng nhập bằng email/SĐT; khóa 15 phút khi sai 5 lần (BR15)';
ALTER TABLE MaOTP             COMMENT = 'Mã OTP xác thực email, khôi phục mật khẩu; hết hạn sau 5 phút';
ALTER TABLE PhienDangNhap     COMMENT = 'Phiên đăng nhập (refresh token) để thu hồi khi đổi mật khẩu/khóa tài khoản';
ALTER TABLE NhatKyThaoTac     COMMENT = 'Nhật ký thao tác quản trị: gán vai trò, hủy hóa đơn...';
ALTER TABLE ThongTinPhongKham COMMENT = 'Thông tin phòng khám, tài khoản nhận VietQR (UC3.6) - 1 dòng';
ALTER TABLE ChuyenKhoa        COMMENT = 'Danh mục chuyên khoa (UC3.1)';
ALTER TABLE Tang              COMMENT = 'Tầng và ảnh mặt bằng (UC3.9)';
ALTER TABLE Phong             COMMENT = 'Phòng khám bệnh, xét nghiệm, X-quang, siêu âm, nội soi (UC3.5)';
ALTER TABLE DiemNut           COMMENT = 'Điểm nút đồ thị đường đi trên sơ đồ mặt bằng (BR22)';
ALTER TABLE DoanDuong         COMMENT = 'Đoạn đường nối 2 điểm nút; trọng số theo BR22 (Dijkstra)';
ALTER TABLE DichVu            COMMENT = 'Dịch vụ khám và cận lâm sàng, giá dịch vụ, giá BHYT (UC3.3, BR09, BR18)';
ALTER TABLE RangBuocDichVu    COMMENT = 'Dịch vụ phải thực hiện trước dịch vụ khác (BR18)';
ALTER TABLE MauChiSo          COMMENT = 'Mẫu chỉ số xét nghiệm và khoảng tham chiếu (UC3.7)';
ALTER TABLE Thuoc             COMMENT = 'Danh mục thuốc, giá BHYT (UC3.4)';
ALTER TABLE BenhICD           COMMENT = 'Danh mục mã bệnh ICD-10 (UC3.8)';
ALTER TABLE CauHoiThuongGap   COMMENT = 'Dữ liệu tri thức chatbot (UC12.6)';
ALTER TABLE NhanVien          COMMENT = 'Lễ tân, bác sĩ, bác sĩ cận lâm sàng, quản trị viên';
ALTER TABLE BenhNhan          COMMENT = 'Hồ sơ hành chính bệnh nhân; có thể chưa có tài khoản (BR23)';
ALTER TABLE TheBHYT           COMMENT = 'Thẻ BHYT, đối chiếu họ tên/ngày sinh theo BR08';
ALTER TABLE DangKyCa          COMMENT = 'Bác sĩ đăng ký ca làm việc chờ duyệt (UC4.2, UC4.4)';
ALTER TABLE CaLamViec         COMMENT = 'Ca làm việc của bác sĩ tại phòng (UC4.1)';
ALTER TABLE KhungGio          COMMENT = 'Khung giờ khám sinh từ ca làm việc (UC4.3, BR01)';
ALTER TABLE LuotKham          COMMENT = 'Lịch hẹn/lượt khám: từ đặt lịch đến hoàn thành, hủy, vắng mặt';
ALTER TABLE HoSoBenhAn        COMMENT = 'Hồ sơ bệnh án của lượt khám: sinh hiệu, chẩn đoán ICD-10 (UC8.3, BR06)';
ALTER TABLE GhiChuHoSo        COMMENT = 'Ghi chú bổ sung sau khi hồ sơ hoàn tất (UC8.11)';
ALTER TABLE NhatKyTruyCapHoSo COMMENT = 'Nhật ký truy cập hồ sơ bệnh án (UC2.8)';
ALTER TABLE TomTatTienSu      COMMENT = 'Tóm tắt tiền sử do AI tạo khi check-in (UC13.7, BR19)';
ALTER TABLE DonThuoc          COMMENT = 'Đơn thuốc của hồ sơ bệnh án (UC8.7)';
ALTER TABLE ChiTietDonThuoc   COMMENT = 'Thuốc trong đơn: số lượng, liều dùng, giá tại thời điểm kê';
ALTER TABLE BienLaiTamThu     COMMENT = 'Biên lai tạm thu chi phí cận lâm sàng (UC10.7)';
ALTER TABLE PhieuChiDinh      COMMENT = 'Phiếu chỉ định cận lâm sàng, mỗi dịch vụ 1 phiếu (UC8.5, BR09, BR10, BR18)';
ALTER TABLE KetQuaCLS         COMMENT = 'Kết quả xét nghiệm, chẩn đoán hình ảnh, nội soi (UC14.4, 14.5, 14.9)';
ALTER TABLE KetQuaChiSo       COMMENT = 'Giá trị từng chỉ số xét nghiệm, đánh dấu cao/thấp';
ALTER TABLE LichSuKetQua      COMMENT = 'Phiên bản cũ khi cập nhật kết quả (UC14.7)';
ALTER TABLE HoaDon            COMMENT = 'Hóa đơn cuối lượt khám, trừ BHYT và tạm thu (BR09, BR26, BR27)';
ALTER TABLE ChiTietHoaDon     COMMENT = 'Các khoản khám, CLS, thuốc của hóa đơn';
ALTER TABLE GiaoDichMoMo      COMMENT = 'Giao dịch thanh toán hóa đơn qua ví MoMo (UC10.2)';
ALTER TABLE PhieuHoanTien     COMMENT = 'Phiếu hoàn tiền gắn biên lai hoặc hóa đơn gốc (UC10.4, BR31)';
ALTER TABLE DangKyCho         COMMENT = 'Danh sách chờ khi hết khung giờ (UC6.8, BR21)';
ALTER TABLE ThongBao          COMMENT = 'Thông báo trong hệ thống (UC1.8, UC13.1)';
ALTER TABLE GuiThongBao       COMMENT = 'Trạng thái gửi push/email/tin nhắn, thử lại tối đa 3 lần';
ALTER TABLE DanhGia           COMMENT = 'Đánh giá bác sĩ và 6 tiêu chí dịch vụ, kết quả phân tích AI (UC9.9, BR24)';
ALTER TABLE PhieuGopY         COMMENT = 'Góp ý, khiếu nại; phản hồi trong 48 giờ (UC9.10, BR25)';
ALTER TABLE TraoDoiGopY       COMMENT = 'Phản hồi, bổ sung, ghi chú nội bộ của phiếu góp ý';
ALTER TABLE TepDinhKem        COMMENT = 'Tệp JPG/PNG/PDF gắn với hồ sơ, kết quả CLS, đánh giá, góp ý';
ALTER TABLE HoiThoai          COMMENT = 'Phiên hội thoại chatbot, tư vấn sau khám, nhắn tin Messenger/Zalo';
ALTER TABLE TinNhan           COMMENT = 'Tin nhắn trong hội thoại';
ALTER TABLE YeuCauDatLich     COMMENT = 'Yêu cầu đặt lịch qua tin nhắn chờ lễ tân xử lý (UC13.11, UC7.14)';

-- =====================================================
-- DU LIEU DANH MUC
-- =====================================================
INSERT INTO VaiTro (MaVaiTro, MaCode, TenVaiTro, MoTa) VALUES
  (1, 'BENH_NHAN',     'Bệnh nhân',                 'Đặt lịch, xem hồ sơ sức khỏe, đánh giá, AI tư vấn'),
  (2, 'LE_TAN',        'Lễ tân',                    'Duyệt lịch, tiếp đón, kiểm tra BHYT, thu tiền'),
  (3, 'BAC_SI',        'Bác sĩ',                    'Khám bệnh, chỉ định, kê đơn (khoa Khám bệnh); thực hiện, trả kết quả cận lâm sàng (khoa Xét nghiệm, Chẩn đoán hình ảnh, Nội soi)'),
  (7, 'QUAN_TRI',      'Quản trị viên',             'Quản lý danh mục, tài khoản, lịch làm việc, thống kê');

INSERT INTO Quyen (MaQuyen, MaCode, TenQuyen, NhomChucNang) VALUES
  (1,  'TAI_KHOAN.QUAN_LY',   'Quản lý tài khoản người dùng',  'Quản lý người dùng và phân quyền'),
  (2,  'VAI_TRO.QUAN_LY',     'Quản lý vai trò và quyền',      'Quản lý người dùng và phân quyền'),
  (3,  'NHAT_KY.XEM',         'Xem nhật ký truy cập hồ sơ',    'Quản lý người dùng và phân quyền'),
  (4,  'DANH_MUC.QUAN_LY',    'Quản lý danh mục',              'Quản lý danh mục'),
  (5,  'MAT_BANG.QUAN_LY',    'Quản lý sơ đồ mặt bằng',        'Quản lý danh mục'),
  (6,  'LICH_LV.QUAN_LY',     'Tạo, duyệt ca làm việc',        'Quản lý lịch làm việc'),
  (7,  'LICH_LV.DANG_KY',     'Đăng ký ca làm việc',           'Quản lý lịch làm việc'),
  (8,  'KHUNG_GIO.KHOA',      'Khóa, mở khung giờ',            'Quản lý lịch làm việc'),
  (9,  'LICH_LV.XEM',         'Xem lịch làm việc',             'Quản lý lịch làm việc'),
  (10, 'LICH_HEN.DAT',        'Đặt, hủy, đổi lịch của mình',   'Đặt lịch khám'),
  (11, 'LICH_HEN.DUYET',      'Duyệt, từ chối, hủy lịch hẹn',  'Tiếp đón và quản lý lịch hẹn'),
  (12, 'TIEP_DON.CHECK_IN',   'Check-in, kiểm tra BHYT',       'Tiếp đón và quản lý lịch hẹn'),
  (13, 'BENH_NHAN.QUAN_LY',   'Quản lý hồ sơ bệnh nhân',       'Tiếp đón và quản lý lịch hẹn'),
  (14, 'KHAM.THUC_HIEN',      'Khám, ghi hồ sơ bệnh án',       'Khám bệnh'),
  (15, 'KHAM.CHI_DINH',       'Chỉ định cận lâm sàng',         'Khám bệnh'),
  (16, 'KHAM.KE_DON',         'Kê đơn thuốc',                  'Khám bệnh'),
  (17, 'HO_SO.XEM_CUA_MINH',  'Xem hồ sơ sức khỏe cá nhân',    'Hồ sơ sức khỏe cá nhân'),
  (18, 'DANH_GIA.GUI',        'Đánh giá, gửi góp ý',           'Hồ sơ sức khỏe cá nhân'),
  (19, 'THANH_TOAN.THU',      'Thu tiền, thanh toán hóa đơn',  'Thanh toán'),
  (20, 'HOA_DON.HUY',         'Hủy hóa đơn',                   'Thanh toán'),
  (21, 'THONG_KE.XEM',        'Xem thống kê, xuất báo cáo',    'Thống kê báo cáo'),
  (22, 'GOP_Y.XU_LY',         'Xử lý góp ý, khiếu nại',        'Thống kê báo cáo'),
  (23, 'CHATBOT.TRI_THUC',    'Quản lý dữ liệu tri thức',      'Trợ lý AI'),
  (24, 'AI.TU_VAN',           'Trợ lý sức khỏe: triệu chứng, sơ cứu, đọc kết quả', 'Trợ lý AI'),
  (25, 'CLS.THUC_HIEN',       'Tiếp nhận, trả kết quả CLS',    'Cận lâm sàng'),
  -- Quan tri vien giam sat tiep don va kham benh o che do chi xem
  (26, 'LICH_HEN.XEM',        'Xem toàn bộ lịch hẹn',          'Giám sát'),
  (27, 'KHAM.XEM',            'Xem lịch khám của bác sĩ',      'Giám sát'),
  -- UC10.4 hoan tien: le tan lap va chi phieu, quan tri vien duyet phieu vuot nguong (BR31)
  (28, 'HOAN_TIEN.LAP',       'Lập và chi phiếu hoàn tiền',    'Thanh toán'),
  (29, 'HOAN_TIEN.DUYET',     'Duyệt phiếu hoàn tiền vượt ngưỡng', 'Thanh toán'),
  -- Nhan vien dat lich ho benh nhan; tach khoi LICH_HEN.DUYET (khong duoc duyet, huy lich, check-in thay le tan)
  (30, 'LICH_HEN.DAT_HO',     'Đặt lịch hộ bệnh nhân',         'Đặt lịch hộ');

INSERT INTO VaiTroQuyen (MaVaiTro, MaQuyen) VALUES
  (1,10),(1,17),(1,18),(1,24),
  (2,9),(2,11),(2,12),(2,13),(2,19),(2,28),(2,30),
  (3,7),(3,8),(3,9),(3,14),(3,15),(3,16),(3,25),(3,30);

INSERT INTO VaiTroNhomChucNang (MaVaiTro, NhomChucNang) VALUES
  (1, 'Đặt lịch khám'), (1, 'Hồ sơ sức khỏe cá nhân'), (1, 'Trợ lý AI'),
  (2, 'Quản lý lịch làm việc'), (2, 'Tiếp đón và quản lý lịch hẹn'), (2, 'Thanh toán'), (2, 'Đặt lịch hộ'),
  (3, 'Quản lý lịch làm việc'), (3, 'Khám bệnh'), (3, 'Cận lâm sàng'), (3, 'Đặt lịch hộ');

-- Quan tri vien co toan bo nhom chuc nang va toan bo quyen hien co.
-- Quyen them sau nay khong tu dong cap: bat trong trang Phan quyen hoac them migration.
INSERT INTO VaiTroNhomChucNang (MaVaiTro, NhomChucNang) SELECT DISTINCT 7, NhomChucNang FROM Quyen;
INSERT INTO VaiTroQuyen (MaVaiTro, MaQuyen) SELECT 7, MaQuyen FROM Quyen;

INSERT INTO ThongTinPhongKham (Id, TenPhongKham, GioiThieu, DiaChi, GioLamViec, Hotline, Email, MaNganHang, SoTaiKhoan, TenTaiKhoan) VALUES
  (1, 'Phòng khám Đa khoa Việt Bắc',
   'Phòng khám đa khoa với các chuyên khoa Nội, Nhi, Tai Mũi Họng, Da liễu, Tiêu hóa; có xét nghiệm, X-quang, siêu âm và nội soi.',
   '238 đường Việt Bắc, P. Phan Đình Phùng, TP. Thái Nguyên', 'Thứ 2 - Thứ 7: 7h00-11h30, 13h30-17h00',
   '19001234', 'lienhe@vietbac.vn', '970436', '0041000123456', 'PHONG KHAM DA KHOA VIET BAC');

-- Gia kham sat thuc te phong kham da khoa tu nhan o Thai Nguyen (benh nhan tu tra):
-- kham thuong 120.000 d, chuyen khoa can dung cu soi / chuyen sau 150.000 d.
INSERT INTO ChuyenKhoa (MaCK, TenCK, MoTa, PhiKhamCoBan) VALUES
  (1, 'Nội tổng quát', 'Khám và điều trị bệnh nội khoa: tim mạch, hô hấp, nội tiết', 120000),
  (2, 'Nhi',           'Khám trẻ em dưới 16 tuổi',                                    120000),
  (3, 'Tai Mũi Họng',  'Bệnh lý tai, mũi, họng',                                       150000),
  (4, 'Da liễu',       'Bệnh lý da, tóc, móng',                                        150000),
  (5, 'Tiêu hóa',      'Bệnh lý dạ dày, đại tràng, gan mật',                          150000);

INSERT INTO Tang (MaTang, SoTang, TenTang) VALUES
  (1, 1, 'Tầng 1'), (2, 2, 'Tầng 2');

INSERT INTO Phong (MaPhong, MaSoPhong, TenPhong, MaTang, LoaiPhong, MaCK) VALUES
  (1,  'P101', 'Phòng khám Nội 1',      1, 'KHAM_BENH',  1),
  (2,  'P102', 'Phòng khám Nhi',        1, 'KHAM_BENH',  2),
  (3,  'P103', 'Phòng xét nghiệm',      1, 'XET_NGHIEM', NULL),
  (4,  'P104', 'Phòng X-quang',         1, 'X_QUANG',    NULL),
  (5,  'P201', 'Phòng khám Tai Mũi Họng', 2, 'KHAM_BENH', 3),
  (6,  'P202', 'Phòng khám Da liễu',    2, 'KHAM_BENH',  4),
  (7,  'P203', 'Phòng siêu âm',         2, 'SIEU_AM',    NULL),
  (8,  'P204', 'Phòng nội soi',         2, 'NOI_SOI',    NULL),
  (9,  'P205', 'Phòng khám Tiêu hóa',   2, 'KHAM_BENH',  5),
  (10, 'P105', 'Phòng khám Nội 2',      1, 'KHAM_BENH',  1);

-- Do thi duong di: tang 1 hanh lang doc truc Y, tang 2 tuong tu; noi bang cau thang va thang may
INSERT INTO DiemNut (MaDiem, MaTang, TenDiem, LoaiDiem, ToaDoX, ToaDoY, MaPhong) VALUES
  (1,  1, 'Sảnh chính',           'SANH',          100, 500, NULL),
  (2,  1, 'Quầy tiếp đón',        'QUAY_TIEP_DON', 160, 480, NULL),
  (3,  1, 'Quầy thu ngân',        'QUAY_THU_NGAN', 160, 420, NULL),
  (4,  1, 'Hành lang T1 - A',     'HANH_LANG',     300, 450, NULL),
  (5,  1, 'Hành lang T1 - B',     'HANH_LANG',     300, 250, NULL),
  (6,  1, 'Cầu thang bộ T1',      'CAU_THANG',     300, 100, NULL),
  (7,  1, 'Thang máy T1',         'THANG_MAY',     360, 100, NULL),
  (8,  1, 'Cửa P101',             'PHONG',         400, 450, 1),
  (9,  1, 'Cửa P102',             'PHONG',         200, 350, 2),
  (10, 1, 'Cửa P103',             'PHONG',         400, 250, 3),
  (11, 1, 'Cửa P104',             'PHONG',         200, 200, 4),
  (12, 1, 'Cửa P105',             'PHONG',         400, 350, 10),
  (13, 2, 'Cầu thang bộ T2',      'CAU_THANG',     300, 100, NULL),
  (14, 2, 'Thang máy T2',         'THANG_MAY',     360, 100, NULL),
  (15, 2, 'Hành lang T2 - A',     'HANH_LANG',     300, 250, NULL),
  (16, 2, 'Hành lang T2 - B',     'HANH_LANG',     300, 450, NULL),
  (17, 2, 'Cửa P201',             'PHONG',         400, 250, 5),
  (18, 2, 'Cửa P202',             'PHONG',         200, 250, 6),
  (19, 2, 'Cửa P203',             'PHONG',         400, 450, 7),
  (20, 2, 'Cửa P204',             'PHONG',         200, 450, 8),
  (21, 2, 'Cửa P205',             'PHONG',         400, 350, 9);

INSERT INTO DoanDuong (MaDiemDau, MaDiemCuoi, LoaiDoan, DoDai, SoTang) VALUES
  (1, 2, 'DI_BO', 6, 0), (2, 3, 'DI_BO', 6, 0), (2, 4, 'DI_BO', 15, 0), (3, 4, 'DI_BO', 14, 0),
  (4, 8, 'DI_BO', 5, 0), (4, 12, 'DI_BO', 8, 0), (4, 5, 'DI_BO', 10, 0), (4, 9, 'DI_BO', 9, 0),
  (5, 10, 'DI_BO', 5, 0), (5, 11, 'DI_BO', 7, 0), (5, 6, 'DI_BO', 8, 0), (6, 7, 'DI_BO', 3, 0),
  (6, 13, 'CAU_THANG', 0, 1), (7, 14, 'THANG_MAY', 0, 1),
  (13, 14, 'DI_BO', 3, 0), (13, 15, 'DI_BO', 8, 0), (15, 17, 'DI_BO', 5, 0), (15, 18, 'DI_BO', 5, 0),
  (15, 16, 'DI_BO', 10, 0), (15, 21, 'DI_BO', 7, 0), (16, 19, 'DI_BO', 5, 0), (16, 20, 'DI_BO', 5, 0);

-- GiaBHYT: muc BHYT thanh toan theo QD 402/QD-BYT ngay 09/02/2026 (Phong kham da khoa Truong DH Y Duoc Thai Nguyen):
--   kham 36.500 d/lan; tong phan tich te bao mau (laser) 49.700, glucose 22.400, tong phan tich nuoc tieu 28.600,
--   X-quang nguc thang so hoa 73.300, sieu am o bung 58.600, HbA1c 105.300. Noi soi thuc quan - da day - ta trang
--   ong mem khong sinh thiet 244.000 (Phu luc III Thong tu 13/2019/TT-BYT).
-- GiaDichVu: gia benh nhan tu tra tham khao phong kham tu nhan tinh (khong thap hon gia BHYT); kham = PhiKhamCoBan.
-- Phieu, hoa don da lap giu gia luc chi dinh (BR09).
INSERT INTO DichVu (MaDV, TenDV, LoaiDV, MaCK, MaPhong, GiaDichVu, GiaBHYT, YeuCauNhinAn, ThoiGianThucHien, ThoiGianTraKetQua, MauKetQua) VALUES
  (1,  'Khám Nội tổng quát',              'KHAM',       1, NULL, 120000, 36500,  FALSE, 15, NULL, NULL),
  (2,  'Khám Nhi',                        'KHAM',       2, NULL, 120000, 36500,  FALSE, 15, NULL, NULL),
  (3,  'Khám Tai Mũi Họng',               'KHAM',       3, NULL, 150000, 36500,  FALSE, 15, NULL, NULL),
  (4,  'Khám Da liễu',                    'KHAM',       4, NULL, 150000, 36500,  FALSE, 15, NULL, NULL),
  (5,  'Khám Tiêu hóa',                   'KHAM',       5, NULL, 150000, 36500,  FALSE, 15, NULL, NULL),
  (6,  'Tổng phân tích tế bào máu',       'XET_NGHIEM', NULL, 3, 90000,  49700,  FALSE, 5,  60,   NULL),
  (7,  'Đường huyết lúc đói',             'XET_NGHIEM', NULL, 3, 35000,  22400,  TRUE,  5,  30,   NULL),
  (8,  'Tổng phân tích nước tiểu',        'XET_NGHIEM', NULL, 3, 50000,  28600,  FALSE, 5,  45,   NULL),
  (9,  'X-quang ngực thẳng',              'CDHA',       NULL, 4, 130000, 73300,  FALSE, 10, 30,   'Mô tả phim:\nKết luận:'),
  (10, 'Siêu âm ổ bụng tổng quát',        'CDHA',       NULL, 7, 180000, 58600,  TRUE,  20, 15,   'Gan:\nMật:\nTụy:\nLách:\nThận:\nKết luận:'),
  (11, 'Nội soi dạ dày tá tràng',         'NOI_SOI',    NULL, 8, 650000, 244000, TRUE,  30, 30,   'Thực quản:\nDạ dày:\nTá tràng:\nKết luận:'),
  (12, 'Xét nghiệm HbA1c',                'XET_NGHIEM', NULL, 3, 140000, 105300, FALSE, 5,  120,  NULL);

-- Nhin an: lam xet nghiem duong huyet truoc khi noi soi (BR18 muc 1)
INSERT INTO RangBuocDichVu (MaDV, MaDVTruoc) VALUES (11, 7), (11, 10);

INSERT INTO MauChiSo (MaDV, TenChiSo, DonVi, GioiHanDuoi, GioiHanTren, ThuTu) VALUES
  (6, 'WBC (Bạch cầu)',     'G/L',    4.0,   10.0,  1),
  (6, 'RBC (Hồng cầu)',     'T/L',    3.8,   5.5,   2),
  (6, 'HGB (Huyết sắc tố)', 'g/L',    120,   170,   3),
  (6, 'PLT (Tiểu cầu)',     'G/L',    150,   400,   4),
  (6, 'NEU% (Bạch cầu trung tính)', '%', 40, 75,    5),
  (7, 'Glucose lúc đói',    'mmol/L', 3.9,   6.4,   1),
  (8, 'pH',                 NULL,     5.0,   8.0,   1),
  (8, 'Tỷ trọng',           NULL,     1.005, 1.030, 2),
  (8, 'Glucose niệu',       'mmol/L', 0,     0.8,   3),
  (8, 'Protein niệu',       'g/L',    0,     0.15,  4),
  (12, 'HbA1c',             '%',      4.0,   6.4,   1);

-- Danh muc thuoc sat thuc te phong kham da khoa ngoai tru (Noi, Nhi, Tai Mui Hong, Da lieu, Tieu hoa).
-- Gia thuoc: gia ban le tham khao tai nha thuoc (d/don vi tinh); GiaBHYT: muc BHYT thanh toan cho thuoc generic
-- trong danh muc BHYT, NULL voi biet duoc / thuoc ngoai danh muc (thuc pham chuc nang, duoc lieu, my pham).
-- Hoat chat ghi ten chung (INN, cach ghi Duoc thu Viet Nam), nhieu hoat chat noi bang " + " de kiem tra BR35.
INSERT INTO Thuoc (MaThuoc, TenThuoc, HoatChat, HamLuong, DonViTinh, DonGia, GiaBHYT) VALUES
  (1,  'Hapacol 500',     'Paracetamol',         '500mg', 'Viên', 1000,  500),
  (2,  'Amoxicillin 500', 'Amoxicillin',         '500mg', 'Viên', 1500,  900),
  (3,  'Clarityne',       'Loratadin',           '10mg',  'Viên', 8500,  NULL),
  (4,  'Omeprazol 20',    'Omeprazol',           '20mg',  'Viên', 1000,  600),
  (5,  'Vitamin C 500',   'Acid ascorbic',       '500mg', 'Viên', 800,   NULL),
  (6,  'Zinnat 500',      'Cefuroxim',           '500mg', 'Viên', 22000, 12000),
  (7,  'Ibuprofen 400',   'Ibuprofen',           '400mg', 'Viên', 1200,  700),
  (8,  'Glucophage 850',  'Metformin',           '850mg', 'Viên', 3500,  2500),
  (9,  'Amlor 5',         'Amlodipin',           '5mg',   'Viên', 9000,  6000),
  (10, 'Hydrocortison 1%', 'Hydrocortison acetat', '1% - 15g', 'Tuýp', 25000, NULL),
  (11, 'Prospan',         'Cao lá thường xuân',  '100ml', 'Chai', 85000, NULL),
  (12, 'Gaviscon',        'Natri alginat + Natri bicarbonat + Calci carbonat', '500mg/267mg/160mg - 10ml', 'Gói', 6000, NULL);

-- Thuoc thuong ke ngoai tru
INSERT INTO Thuoc (TenThuoc, HoatChat, HamLuong, DonViTinh, DonGia, GiaBHYT) VALUES
  -- Ha sot, giam dau (dang tre em theo can nang)
  ('Hapacol 250',             'Paracetamol',                         '250mg',          'Gói',  2500,   1500),
  ('Hapacol 150',             'Paracetamol',                         '150mg',          'Gói',  2000,   1200),
  ('Efferalgan 500 sủi',      'Paracetamol',                         '500mg',          'Viên', 3500,   NULL),
  ('Alphachymotrypsin',       'Chymotrypsin',                        '4,2mg',          'Viên', 1200,   800),
  -- Khang sinh
  ('Klamentin 625',           'Amoxicillin + Acid clavulanic',       '500mg/125mg',    'Viên', 6000,   4500),
  ('Klamentin 250',           'Amoxicillin + Acid clavulanic',       '250mg/31,25mg',  'Gói',  5000,   3500),
  ('Zinnat 125',              'Cefuroxim',                           '125mg',          'Gói',  15000,  NULL),
  ('Azithromycin 500',        'Azithromycin',                        '500mg',          'Viên', 6000,   4000),
  ('Clarithromycin 500',      'Clarithromycin',                      '500mg',          'Viên', 8000,   5000),
  ('Metronidazol 250',        'Metronidazol',                        '250mg',          'Viên', 400,    250),
  ('Doxycyclin 100',          'Doxycyclin',                          '100mg',          'Viên', 1000,   600),
  -- Ho, long dom, chong di ung
  ('Acemuc 200',              'Acetylcystein',                       '200mg',          'Gói',  2500,   1500),
  ('Ambroxol 30',             'Ambroxol',                            '30mg',           'Viên', 800,    500),
  ('Cetirizin 10',            'Cetirizin',                           '10mg',           'Viên', 800,    500),
  ('Telfast 180',             'Fexofenadin',                         '180mg',          'Viên', 9000,   NULL),
  ('Aerius siro',             'Desloratadin',                        '0,5mg/ml - 60ml', 'Chai', 90000,  NULL),
  ('Medrol 16',               'Methylprednisolon',                   '16mg',           'Viên', 4500,   3000),
  -- Tai Mui Hong
  ('Avamys',                  'Fluticason furoat',                   '27,5mcg/liều - 120 liều', 'Lọ', 230000, NULL),
  ('Natri clorid 0,9%',       'Natri clorid',                        '0,9% - 10ml',    'Lọ',   3000,   2000),
  ('Otipax',                  'Phenazon + Lidocain',                 '4%/1% - 16g',    'Lọ',   85000,  NULL),
  -- Tim mach, noi tiet, chuyen hoa
  ('Losartan 50',             'Losartan',                            '50mg',           'Viên', 2000,   1200),
  ('Atorvastatin 20',         'Atorvastatin',                        '20mg',           'Viên', 2500,   1500),
  ('Diamicron MR 30',         'Gliclazid',                           '30mg',           'Viên', 4500,   3000),
  ('Allopurinol 300',         'Allopurinol',                         '300mg',          'Viên', 1500,   900),
  ('Colchicin 1',             'Colchicin',                           '1mg',            'Viên', 1000,   600),
  -- Tieu hoa
  ('Esomeprazol 40',          'Esomeprazol',                         '40mg',           'Viên', 4000,   2500),
  ('Domperidon 10',           'Domperidon',                          '10mg',           'Viên', 1500,   800),
  ('Buscopan 10',             'Hyoscin butylbromid',                 '10mg',           'Viên', 2500,   1500),
  ('Duspatalin 135',          'Mebeverin',                           '135mg',          'Viên', 5500,   3500),
  ('Smecta',                  'Diosmectit',                          '3g',             'Gói',  4000,   2500),
  ('Phosphalugel',            'Nhôm phosphat',                       '20% - 12,38g',   'Gói',  4500,   NULL),
  ('Oresol 245',              'Natri clorid + Kali clorid + Natri citrat + Glucose', '4,22g', 'Gói', 3000, 2000),
  ('Enterogermina',           'Bacillus clausii',                    '2 tỷ bào tử/5ml', 'Ống', 7000,   NULL),
  ('Duphalac',                'Lactulose',                           '10g/15ml',       'Gói',  5000,   3000),
  -- Da lieu
  ('Fucidin 2%',              'Acid fusidic',                        '2% - 15g',       'Tuýp', 95000,  NULL),
  ('Eumovate 0,05%',          'Clobetason butyrat',                  '0,05% - 5g',     'Tuýp', 30000,  NULL),
  ('Ketoconazol 2%',          'Ketoconazol',                         '2% - 15g',       'Tuýp', 40000,  25000),
  ('Aciclovir 800',           'Aciclovir',                           '800mg',          'Viên', 3500,   2000),
  ('Aciclovir 5%',            'Aciclovir',                           '5% - 5g',        'Tuýp', 15000,  10000),
  ('Klenzit-C',               'Adapalen + Clindamycin',              '0,1%/1% - 15g',  'Tuýp', 120000, NULL),
  ('Permethrin 5%',           'Permethrin',                          '5% - 30g',       'Tuýp', 45000,  NULL);

-- Ma ICD theo ICD-10 cua WHO, ten benh theo cach ghi tieng Viet trong bang ma ICD-10 Bo Y te dung.
INSERT INTO BenhICD (MaICD, TenBenh) VALUES
  -- Ho hap, Tai Mui Hong
  ('J00',   'Viêm mũi họng cấp [cảm thường]'),
  ('J01.9', 'Viêm xoang cấp, không đặc hiệu'),
  ('J02.9', 'Viêm họng cấp, không đặc hiệu'),
  ('J03.9', 'Viêm amidan cấp, không đặc hiệu'),
  ('J05.0', 'Viêm thanh quản cấp tắc nghẽn [croup]'),
  ('J06.9', 'Nhiễm trùng đường hô hấp trên cấp, không đặc hiệu'),
  ('J11.1', 'Cúm có biểu hiện hô hấp khác, virus không được định danh'),
  ('J18.9', 'Viêm phổi, không đặc hiệu'),
  ('J20.9', 'Viêm phế quản cấp, không đặc hiệu'),
  ('J30.4', 'Viêm mũi dị ứng, không đặc hiệu'),
  ('J31.0', 'Viêm mũi mạn'),
  ('J32.9', 'Viêm xoang mạn, không đặc hiệu'),
  ('J35.0', 'Viêm amidan mạn'),
  ('J45.9', 'Hen, không đặc hiệu'),
  ('H60.9', 'Viêm tai ngoài, không đặc hiệu'),
  ('H61.2', 'Nút ráy tai'),
  ('H66.9', 'Viêm tai giữa, không đặc hiệu'),
  -- Tim mach, noi tiet, chuyen hoa, co xuong khop
  ('I10',   'Tăng huyết áp vô căn (nguyên phát)'),
  ('I20.9', 'Cơn đau thắt ngực, không đặc hiệu'),
  ('E11.9', 'Bệnh đái tháo đường không phụ thuộc insulin, không có biến chứng'),
  ('E78.0', 'Tăng cholesterol máu đơn thuần'),
  ('E78.5', 'Tăng lipid máu, không đặc hiệu'),
  ('E79.0', 'Tăng acid uric máu không có dấu hiệu viêm khớp và bệnh hạt tô phi'),
  ('M10.9', 'Bệnh gút, không đặc hiệu'),
  ('M17.9', 'Thoái hóa khớp gối, không đặc hiệu'),
  ('M54.5', 'Đau vùng thắt lưng'),
  ('R51',   'Đau đầu'),
  ('R50.9', 'Sốt, không đặc hiệu'),
  -- Tieu hoa
  ('A09',   'Tiêu chảy và viêm dạ dày - ruột có nguồn gốc nhiễm trùng'),
  ('K21.0', 'Bệnh trào ngược dạ dày - thực quản có viêm thực quản'),
  ('K21.9', 'Bệnh trào ngược dạ dày - thực quản không có viêm thực quản'),
  ('K25.9', 'Loét dạ dày, không xác định cấp hay mạn, không chảy máu hoặc thủng'),
  ('K29.5', 'Viêm dạ dày mạn, không đặc hiệu'),
  ('K29.7', 'Viêm dạ dày, không đặc hiệu'),
  ('K30',   'Khó tiêu chức năng'),
  ('K58.9', 'Hội chứng ruột kích thích không có tiêu chảy'),
  ('K59.0', 'Táo bón'),
  ('K76.0', 'Thoái hóa mỡ ở gan, không phân loại ở phần khác'),
  -- Nhi, truyen nhiem thuong gap
  ('A08.4', 'Nhiễm virus đường ruột, không đặc hiệu'),
  ('B01.9', 'Thủy đậu không có biến chứng'),
  ('B08.4', 'Bệnh tay, chân, miệng do virus đường ruột có viêm miệng'),
  -- Da lieu
  ('B02.9', 'Bệnh zona không có biến chứng'),
  ('B35.4', 'Nấm thân'),
  ('B36.0', 'Lang ben'),
  ('B86',   'Bệnh ghẻ'),
  ('L01.0', 'Chốc'),
  ('L20.9', 'Viêm da cơ địa, không đặc hiệu'),
  ('L21.9', 'Viêm da dầu, không đặc hiệu'),
  ('L23.9', 'Viêm da tiếp xúc dị ứng, không xác định nguyên nhân'),
  ('L50.9', 'Mày đay, không đặc hiệu'),
  ('L70.0', 'Trứng cá thông thường');

INSERT INTO CauHoiThuongGap (ChuDe, CauHoi, TraLoi) VALUES
  ('Giờ làm việc', 'Phòng khám làm việc giờ nào?', 'Phòng khám làm việc từ thứ 2 đến thứ 7, sáng 7h00-11h30, chiều 13h30-17h00.'),
  ('BHYT', 'Phòng khám có nhận bảo hiểm y tế không?', 'Có. Vui lòng mang thẻ BHYT hoặc cung cấp mã số BHXH khi tiếp đón để được kiểm tra mức hưởng.'),
  ('Đặt lịch', 'Tôi có thể hủy lịch hẹn không?', 'Bạn có thể hủy hoặc đổi lịch trên ứng dụng trước giờ khám ít nhất 4 giờ; mỗi lịch hẹn được đổi tối đa 2 lần.'),
  ('Cận lâm sàng', 'Siêu âm ổ bụng có cần nhịn ăn không?', 'Có. Bạn nên nhịn ăn ít nhất 6 giờ trước khi siêu âm ổ bụng.'),
  ('Thanh toán', 'Phòng khám nhận những hình thức thanh toán nào?', 'Phòng khám nhận tiền mặt và chuyển khoản qua mã VietQR tại quầy thu ngân.');

-- Kho kien thuc tro ly suc khoe (UC14.1): noi dung bien soan noi bo cho do an, can bac si phong kham duyet
SET @nguon = 'Biên soạn nội bộ cho đồ án – cần bác sĩ phòng khám duyệt';

INSERT INTO KienThucYTe (ChuDe, TieuDe, NoiDung, TuKhoa, Nguon) VALUES
-- ---------- Sơ cứu ----------
('SO_CUU', 'Đau ngực nghi nhồi máu cơ tim',
 'Đau thắt, đè ép giữa ngực kéo dài trên vài phút, có thể lan lên cổ, hàm, vai hoặc tay trái, kèm vã mồ hôi, khó thở, buồn nôn là dấu hiệu nghi nhồi máu cơ tim. Cần gọi 115 ngay, cho người bệnh ngồi nghỉ ở tư thế nửa nằm nửa ngồi, nới lỏng quần áo, không để người bệnh tự đi lại hay tự lái xe. Không tự ý cho uống thuốc khi chưa có hướng dẫn của nhân viên y tế. Nếu người bệnh bất tỉnh và ngừng thở, bắt đầu ép tim ngoài lồng ngực ngay.',
 'đau ngực, tức ngực, thắt ngực, nhồi máu cơ tim, đau tim, đau lan tay trái', @nguon),
('SO_CUU', 'Nhận biết và xử trí đột quỵ (F.A.S.T)',
 'Dấu hiệu đột quỵ theo F.A.S.T: Face – mặt méo, miệng lệch; Arm – tay chân một bên yếu hoặc tê; Speech – nói khó, nói ngọng đột ngột; Time – gọi cấp cứu ngay. Ghi lại thời điểm bắt đầu triệu chứng vì điều trị càng sớm càng tốt (thời gian vàng khoảng 4,5 giờ đầu). Đặt người bệnh nằm nghiêng an toàn, không cho ăn uống, không cạo gió, không chích máu đầu ngón tay, không tự cho uống thuốc hạ áp.',
 'đột quỵ, tai biến, méo miệng, liệt nửa người, nói ngọng, yếu tay chân một bên', @nguon),
('SO_CUU', 'Ép tim ngoài lồng ngực khi ngừng tim',
 'Người bất tỉnh, gọi không đáp ứng, không thở hoặc chỉ thở ngáp: gọi 115 và ép tim ngay. Đặt gót bàn tay giữa ngực, hai tay chồng lên nhau, khuỷu tay thẳng, ấn sâu khoảng 5 cm với tốc độ 100–120 lần mỗi phút, để ngực nảy lên hoàn toàn giữa các lần ấn. Nếu được huấn luyện thì thổi ngạt 2 lần sau mỗi 30 lần ép. Tiếp tục tới khi nhân viên y tế đến hoặc người bệnh thở lại.',
 'ngừng tim, ngừng thở, bất tỉnh, hồi sức tim phổi, CPR, ép tim', @nguon),
('SO_CUU', 'Hóc dị vật đường thở',
 'Người bị hóc không nói, không ho được, ôm cổ, tím tái. Với người lớn và trẻ trên 1 tuổi: vỗ mạnh vào lưng giữa hai xương bả vai 5 lần, sau đó ép bụng (thủ thuật Heimlich) 5 lần, lặp lại tới khi dị vật bật ra. Với trẻ dưới 1 tuổi: đặt trẻ nằm sấp trên cẳng tay đầu thấp, vỗ lưng 5 lần, rồi lật ngửa ấn ngực 5 lần bằng hai ngón tay. Không móc họng mù. Nạn nhân bất tỉnh thì gọi 115 và ép tim.',
 'hóc, hóc dị vật, nghẹn, hóc xương, trẻ hóc, Heimlich', @nguon),
('SO_CUU', 'Co giật',
 'Khi người bệnh co giật: giữ bình tĩnh, đặt nằm nghiêng trên nền phẳng, dẹp vật cứng xung quanh, kê đầu bằng vật mềm, nới cổ áo. Tuyệt đối không nhét đồ vật vào miệng, không cố giữ chặt tay chân, không cho uống gì khi chưa tỉnh hẳn. Ghi lại thời gian cơn giật. Gọi 115 khi cơn kéo dài trên 5 phút, giật liên tiếp, bị thương, khó thở sau cơn, co giật lần đầu hoặc ở phụ nữ mang thai.',
 'co giật, động kinh, lên cơn, sùi bọt mép, giật tay chân, sốt cao co giật', @nguon),
('SO_CUU', 'Phản vệ – dị ứng nặng',
 'Phản vệ là dị ứng toàn thân nguy hiểm, xuất hiện vài phút đến vài giờ sau khi dùng thuốc, ăn thức ăn lạ hoặc bị côn trùng đốt: nổi mẩn khắp người, sưng môi, lưỡi, mặt, khó thở, khò khè, chóng mặt, tụt huyết áp. Gọi 115 ngay, ngừng tiếp xúc với thứ nghi gây dị ứng, cho nằm kê cao chân (khó thở thì để ngồi). Người đã được kê bút tiêm adrenalin thì tiêm vào mặt ngoài đùi. Sau phản vệ luôn cần được theo dõi tại cơ sở y tế.',
 'phản vệ, sốc phản vệ, dị ứng thuốc, sưng môi, sưng mặt, khó thở sau ăn, ong đốt', @nguon),
('SO_CUU', 'Bỏng nhiệt',
 'Ngay khi bị bỏng nước sôi, dầu, lửa: làm mát vùng bỏng dưới vòi nước mát sạch 15–20 phút (không dùng nước đá). Tháo nhẫn, đồng hồ, quần áo không dính vào vết bỏng trước khi sưng. Che vết bỏng bằng gạc sạch hoặc màng bọc thực phẩm. Không bôi kem đánh răng, nước mắm, mỡ, không chọc vỡ bọng nước. Cần đến cơ sở y tế khi bỏng rộng hơn lòng bàn tay, bỏng ở mặt, bàn tay, bộ phận sinh dục, bỏng sâu (da trắng bệch hoặc cháy đen), bỏng điện, bỏng hóa chất hoặc người bị bỏng là trẻ nhỏ, người già.',
 'bỏng, bỏng nước sôi, bỏng dầu, phỏng, bọng nước, bỏng lửa', @nguon),
('SO_CUU', 'Chảy máu cam',
 'Ngồi thẳng, hơi cúi người ra trước (không ngửa đầu ra sau để tránh nuốt máu), dùng ngón cái và ngón trỏ bóp chặt phần mềm của mũi liên tục 10–15 phút, thở bằng miệng. Có thể chườm lạnh sống mũi. Sau khi cầm máu tránh xì mũi, cúi người, mang vác nặng trong vài giờ. Đi khám khi chảy máu trên 20 phút không cầm, sau chấn thương đầu, chảy máu tái diễn nhiều lần hoặc kèm chảy máu chân răng, bầm tím dưới da.',
 'chảy máu cam, chảy máu mũi, máu mũi', @nguon),
('SO_CUU', 'Vết thương chảy máu, vết cắt',
 'Rửa tay, đeo găng nếu có. Ép trực tiếp lên vết thương bằng gạc hoặc vải sạch liên tục ít nhất 10 phút, kê cao phần bị thương. Khi đã cầm máu, rửa vết thương dưới vòi nước sạch, sát khuẩn, băng gạc và thay băng hằng ngày. Vết thương sâu, rộng, miệng vết thương há, chảy máu không cầm, vật đâm còn cắm trong vết thương (không tự rút ra) cần đến cơ sở y tế. Vết thương bẩn, do vật kim loại gỉ hoặc đất cát cần tiêm phòng uốn ván.',
 'vết thương, đứt tay, vết cắt, chảy máu, trầy xước, đinh đâm, uốn ván', @nguon),
('SO_CUU', 'Bong gân, va đập, nghi gãy xương',
 'Bong gân, va đập: áp dụng nghỉ ngơi – chườm lạnh (đá bọc khăn 15–20 phút mỗi 2–3 giờ trong 48 giờ đầu) – băng ép vừa phải – kê cao chi. Không xoa bóp, không chườm nóng, không đắp lá hay bó thuốc trong những ngày đầu. Nghi gãy xương khi chi biến dạng, đau chói tại một điểm, không cử động hoặc không chịu lực được: giữ nguyên tư thế, cố định bằng nẹp tạm qua hai khớp trên và dưới chỗ đau rồi đến cơ sở y tế.',
 'bong gân, trật khớp, lật cổ chân, ngã, va đập, gãy xương, sưng đau khớp', @nguon),
('SO_CUU', 'Chó, mèo cắn',
 'Rửa ngay vết cắn bằng xà phòng dưới vòi nước chảy liên tục khoảng 15 phút, sát khuẩn bằng cồn hoặc povidon iod, không khâu kín vết thương ngay. Đến cơ sở tiêm chủng càng sớm càng tốt để được tư vấn tiêm vắc xin phòng dại (và huyết thanh nếu cần), không chờ theo dõi con vật rồi mới tiêm khi vết cắn ở đầu mặt cổ, vết cắn sâu hoặc con vật có biểu hiện bất thường. Bệnh dại khi đã phát bệnh gần như luôn tử vong nên không được chủ quan.',
 'chó cắn, mèo cắn, mèo cào, bệnh dại, tiêm phòng dại', @nguon),
('SO_CUU', 'Ong đốt, côn trùng đốt',
 'Ong đốt: lấy ngòi bằng cách gạt ngang (không bóp nặn), rửa xà phòng và chườm lạnh. Kiến ba khoang: rửa ngay bằng nước sạch, không chà xát vì sẽ làm lan vết bỏng. Theo dõi trong vài giờ: bị đốt nhiều nốt, đốt vào miệng họng, hoặc xuất hiện sưng môi mặt, khó thở, chóng mặt, nổi mẩn toàn thân là dấu hiệu phản vệ – cần gọi 115.',
 'ong đốt, kiến ba khoang, côn trùng cắn, muỗi đốt, rết cắn', @nguon),
('SO_CUU', 'Rắn cắn',
 'Giữ người bị nạn nằm yên, bất động chi bị cắn bằng nẹp như khi gãy xương, để chi thấp hơn tim, tháo nhẫn vòng. Với rắn hổ có thể băng ép bằng băng thun từ dưới lên trên chi bị cắn. Không rạch, không hút nọc, không garo chặt, không đắp lá. Đưa ngay tới cơ sở y tế có huyết thanh kháng nọc, nếu được thì chụp ảnh con rắn để nhận dạng.',
 'rắn cắn, rắn độc, nọc rắn, rắn lục, rắn hổ', @nguon),
('SO_CUU', 'Say nắng, say nóng',
 'Dấu hiệu: da nóng, đỏ, đau đầu, chóng mặt, buồn nôn, mệt lả sau khi ở nơi nắng nóng hoặc lao động nặng. Đưa người bệnh vào chỗ mát, thoáng gió, cởi bớt quần áo, lau người bằng nước mát, quạt mát, cho uống nước hoặc oresol từng ngụm nếu tỉnh táo. Gọi 115 khi người bệnh lú lẫn, co giật, bất tỉnh hoặc thân nhiệt rất cao – đây là tình trạng đe dọa tính mạng.',
 'say nắng, say nóng, sốc nhiệt, cảm nắng, nắng nóng', @nguon),
('SO_CUU', 'Ngộ độc, uống nhầm hóa chất',
 'Gọi 115 hoặc đưa ngay tới cơ sở y tế, mang theo vỏ chai, hộp thuốc hoặc mẫu thức ăn nghi gây ngộ độc. Không tự gây nôn khi uống phải chất ăn mòn (axit, xút, chất tẩy rửa), xăng dầu hoặc khi người bệnh lơ mơ, co giật. Hóa chất dính da, mắt: rửa dưới vòi nước chảy liên tục ít nhất 15 phút. Cất giữ thuốc và hóa chất xa tầm tay trẻ em.',
 'ngộ độc, uống nhầm, uống thuốc trừ sâu, uống quá liều, hóa chất bắn vào mắt', @nguon),
('SO_CUU', 'Đuối nước, điện giật',
 'Điện giật: ngắt nguồn điện hoặc dùng vật khô không dẫn điện tách nạn nhân ra trước khi chạm vào. Đuối nước: đưa nạn nhân lên bờ, gọi 115, kiểm tra nhịp thở; không thở thì thổi ngạt và ép tim ngay, không dốc ngược người để xốc nước. Nạn nhân thở lại thì đặt nằm nghiêng, ủ ấm và vẫn đưa tới cơ sở y tế để theo dõi.',
 'đuối nước, chết đuối, điện giật, giật điện', @nguon),

-- ---------- Bệnh, triệu chứng thường gặp ----------
('BENH', 'Cảm lạnh, cúm mùa',
 'Cảm lạnh và cúm do virus gây ra: sổ mũi, nghẹt mũi, đau họng, ho, sốt, đau mỏi người. Đa số tự khỏi sau 5–7 ngày với nghỉ ngơi, uống nhiều nước, ăn đủ chất, hạ sốt bằng paracetamol đúng liều. Kháng sinh không có tác dụng với virus. Cần đi khám khi sốt cao trên 3 ngày, khó thở, đau ngực, ho ra đờm xanh vàng kéo dài, người già, phụ nữ mang thai hoặc người có bệnh mạn tính bị cúm.',
 'cảm, cúm, cảm cúm, sổ mũi, nghẹt mũi, ho, sốt, đau mỏi người', @nguon),
('BENH', 'Viêm họng cấp',
 'Đau rát họng, nuốt đau, có thể sốt, ho. Phần lớn do virus và tự khỏi trong khoảng một tuần. Chăm sóc: súc họng nước muối sinh lý, uống nước ấm, ăn thức ăn mềm, tránh đồ lạnh, khói thuốc. Viêm họng do liên cầu khuẩn (sốt cao, họng đỏ có mủ trắng, hạch cổ sưng đau, không ho) cần được bác sĩ khám và kê kháng sinh đủ liều để tránh biến chứng tim, thận. Khám Tai Mũi Họng nếu không đỡ sau 3–5 ngày.',
 'viêm họng, đau họng, rát họng, nuốt đau, amidan', @nguon),
('BENH', 'Viêm mũi dị ứng, viêm xoang',
 'Viêm mũi dị ứng: hắt hơi nhiều, ngứa mũi, chảy nước mũi trong, nghẹt mũi, thường theo mùa hoặc khi gặp bụi, lông thú, phấn hoa. Viêm xoang: nghẹt mũi kéo dài, dịch mũi đặc, đau nhức vùng trán, má, giảm ngửi. Rửa mũi nước muối sinh lý hằng ngày, tránh tác nhân dị ứng, đeo khẩu trang. Khám Tai Mũi Họng khi triệu chứng kéo dài trên 10 ngày, sốt, sưng đau quanh mắt.',
 'viêm mũi dị ứng, viêm xoang, hắt hơi, ngứa mũi, nghẹt mũi, đau nhức xoang', @nguon),
('BENH', 'Viêm tai giữa',
 'Thường gặp ở trẻ nhỏ sau cảm lạnh: đau tai, quấy khóc, kéo tai, sốt, có thể chảy dịch hoặc mủ tai, nghe kém. Không tự nhỏ thuốc, dầu hay ngoáy tai. Cần khám Tai Mũi Họng để được soi tai và điều trị đúng, vì viêm tai giữa không điều trị có thể gây thủng màng nhĩ, giảm thính lực.',
 'viêm tai giữa, đau tai, chảy mủ tai, ù tai, nghe kém, trẻ kéo tai', @nguon),
('BENH', 'Sốt xuất huyết',
 'Bệnh do muỗi vằn truyền: sốt cao đột ngột 2–7 ngày, đau đầu, đau hốc mắt, đau cơ khớp, có thể có chấm xuất huyết dưới da. Giai đoạn nguy hiểm thường vào ngày 3–7 khi hết sốt. Chỉ hạ sốt bằng paracetamol, tuyệt đối không dùng aspirin, ibuprofen. Uống nhiều nước, oresol. Đến bệnh viện ngay khi: đau bụng, nôn nhiều, chảy máu cam, chảy máu chân răng, đi ngoài phân đen, mệt lả, chân tay lạnh, li bì. Xét nghiệm tiểu cầu giúp theo dõi bệnh.',
 'sốt xuất huyết, muỗi vằn, chấm xuất huyết, tiểu cầu giảm, sốt cao đột ngột', @nguon),
('BENH', 'Tay chân miệng ở trẻ',
 'Bệnh do virus, hay gặp ở trẻ dưới 5 tuổi: sốt, loét miệng, nổi bóng nước ở lòng bàn tay, bàn chân, mông. Cho trẻ ăn thức ăn lỏng mát, uống đủ nước, vệ sinh tay, cách ly trẻ ở nhà. Đưa trẻ đi viện ngay khi: sốt cao trên 39 độ khó hạ, giật mình chới với, run chi, đi loạng choạng, nôn nhiều, li bì, thở nhanh – đây là dấu hiệu biến chứng thần kinh, tim mạch.',
 'tay chân miệng, loét miệng, bóng nước bàn tay, trẻ giật mình', @nguon),
('BENH', 'Thủy đậu',
 'Sốt nhẹ, mệt, sau đó nổi các nốt phỏng nước trên nền da đỏ, rải rác khắp người, rất ngứa. Bệnh lây qua đường hô hấp và tiếp xúc với dịch nốt phỏng, cần cách ly khoảng 7–10 ngày. Cắt móng tay, tắm nước ấm, không gãi, không chọc vỡ nốt phỏng, không kiêng nước. Khám khi sốt cao kéo dài, nốt phỏng sưng đỏ chảy mủ, ho khó thở, đau đầu nôn, hoặc người bệnh là phụ nữ mang thai, trẻ sơ sinh, người suy giảm miễn dịch. Có vắc xin phòng bệnh.',
 'thủy đậu, trái rạ, phỏng nước, nốt phỏng', @nguon),
('BENH', 'Tiêu chảy cấp, ngộ độc thực phẩm',
 'Đi ngoài phân lỏng từ 3 lần/ngày, có thể kèm nôn, đau bụng, sốt. Quan trọng nhất là bù nước: uống oresol pha đúng tỷ lệ trên gói, uống từng ngụm nhỏ sau mỗi lần đi ngoài; tiếp tục ăn cháo, súp, trẻ bú mẹ tiếp tục bú. Không tự dùng thuốc cầm tiêu chảy cho trẻ em. Đi khám khi có dấu hiệu mất nước (khát nhiều, môi khô, tiểu ít, mắt trũng, lừ đừ), phân có máu, sốt cao, nôn tất cả mọi thứ hoặc tiêu chảy trên 3 ngày.',
 'tiêu chảy, đi ngoài, ngộ độc thực phẩm, đau bụng, nôn, mất nước, oresol', @nguon),
('BENH', 'Viêm dạ dày, trào ngược dạ dày – thực quản',
 'Đau, nóng rát vùng thượng vị (trên rốn), ợ chua, ợ nóng, đầy bụng, buồn nôn, hay xuất hiện khi đói hoặc sau ăn. Ăn đúng bữa, chia nhỏ bữa, tránh rượu bia, cà phê, đồ cay chua, thuốc lá; không nằm ngay sau ăn, kê cao đầu giường. Hạn chế dùng thuốc giảm đau nhóm NSAID. Khám Tiêu hóa khi đau kéo dài, nuốt nghẹn, sút cân, nôn ra máu, phân đen – có thể cần nội soi dạ dày.',
 'viêm dạ dày, đau dạ dày, trào ngược, ợ chua, ợ nóng, đau thượng vị, đầy bụng', @nguon),
('BENH', 'Đau bụng cần đi khám ngay',
 'Đau bụng dữ dội, đau tăng dần không giảm, bụng cứng như gỗ; đau quanh rốn rồi khu trú xuống hố chậu phải (nghi viêm ruột thừa); đau kèm sốt cao, nôn nhiều, không trung tiện được; đau bụng ở phụ nữ chậm kinh (nghi chửa ngoài tử cung); đau kèm nôn ra máu hoặc đi ngoài phân đen – cần đến cơ sở y tế ngay, không tự dùng thuốc giảm đau vì có thể che lấp triệu chứng.',
 'đau bụng dữ dội, ruột thừa, hố chậu phải, bụng cứng, đau bụng cấp', @nguon),
('BENH', 'Tăng huyết áp',
 'Huyết áp từ 140/90 mmHg trở lên (đo nhiều lần, lúc nghỉ ngơi) là tăng huyết áp. Bệnh thường không có triệu chứng nhưng gây đột quỵ, nhồi máu cơ tim, suy thận. Điều chỉnh lối sống: ăn nhạt (dưới 5 g muối/ngày), nhiều rau quả, giảm cân nếu thừa cân, vận động 30 phút mỗi ngày, bỏ thuốc lá, hạn chế rượu bia. Người đã được kê thuốc cần uống đều đặn, không tự ý ngừng hay đổi liều. Huyết áp từ 180/120 kèm đau đầu dữ dội, đau ngực, khó thở, nhìn mờ, yếu liệt là cấp cứu.',
 'tăng huyết áp, cao huyết áp, huyết áp cao, đo huyết áp, thuốc hạ áp', @nguon),
('BENH', 'Đái tháo đường týp 2',
 'Bệnh rối loạn chuyển hóa đường, thường gặp ở người trên 40 tuổi, thừa cân, ít vận động. Triệu chứng: khát nhiều, tiểu nhiều, ăn nhiều nhưng sút cân, mệt mỏi, vết thương lâu lành, nhưng nhiều người không có triệu chứng. Chẩn đoán dựa vào đường huyết lúc đói từ 7,0 mmol/L (hai lần), HbA1c từ 6,5% hoặc đường huyết bất kỳ từ 11,1 mmol/L kèm triệu chứng. Điều trị gồm chế độ ăn, vận động, thuốc theo chỉ định và theo dõi định kỳ để phòng biến chứng mắt, thận, thần kinh, tim mạch.',
 'đái tháo đường, tiểu đường, đường huyết cao, khát nhiều, tiểu nhiều, HbA1c', @nguon),
('BENH', 'Hạ đường huyết',
 'Thường gặp ở người đái tháo đường dùng thuốc hoặc insulin, bỏ bữa, vận động quá sức: run tay, vã mồ hôi, đói cồn cào, hồi hộp, chóng mặt, lú lẫn. Nếu còn tỉnh: ăn hoặc uống ngay 15–20 g đường (nửa cốc nước ngọt, 3–4 viên kẹo, 1 thìa canh đường pha nước), sau 15 phút đo lại hoặc ăn thêm bữa nhẹ. Người lơ mơ, không nuốt được: không đổ nước vào miệng, gọi 115.',
 'hạ đường huyết, tụt đường, run tay vã mồ hôi, đói lả, tiểu đường dùng insulin', @nguon),
('BENH', 'Thiếu máu',
 'Biểu hiện: da xanh, niêm mạc nhợt, mệt mỏi, chóng mặt khi đứng dậy, hồi hộp, khó thở khi gắng sức. Thường do thiếu sắt (ăn thiếu, kinh nguyệt nhiều, mất máu kéo dài qua đường tiêu hóa) nhưng cũng có nhiều nguyên nhân khác, nên cần khám và xét nghiệm để tìm nguyên nhân trước khi bổ sung. Thực phẩm giàu sắt: thịt đỏ, gan, trứng, các loại đậu, rau xanh đậm; ăn kèm trái cây giàu vitamin C giúp hấp thu sắt.',
 'thiếu máu, da xanh, chóng mặt, thiếu sắt, huyết sắc tố thấp, hemoglobin thấp', @nguon),
('BENH', 'Mày đay, dị ứng da',
 'Nổi sẩn phù màu hồng, ngứa nhiều, thay đổi vị trí trong vài giờ, có thể do thức ăn, thuốc, côn trùng, thời tiết hoặc không rõ nguyên nhân. Tránh gãi, tắm nước mát, mặc đồ rộng, tránh thứ nghi gây dị ứng. Không tự dùng thuốc chứa corticoid kéo dài. Mày đay kèm sưng môi, mặt, khó thở, chóng mặt là phản vệ – gọi 115. Mày đay tái đi tái lại trên 6 tuần cần khám Da liễu.',
 'mày đay, mề đay, nổi mẩn, ngứa, dị ứng da, nổi sẩn', @nguon),
('BENH', 'Viêm da cơ địa (chàm)',
 'Da khô, ngứa nhiều, từng mảng đỏ, có thể rỉ dịch, hay ở mặt, nếp gấp khuỷu, khoeo; thường tái phát, gặp nhiều ở trẻ em và người có cơ địa dị ứng. Dưỡng ẩm hằng ngày ngay sau khi tắm, tắm nước ấm (không nóng) thời gian ngắn, dùng sữa tắm dịu nhẹ, tránh xà phòng mạnh, len, bụi. Khám Da liễu để được kê thuốc phù hợp khi đợt bùng phát nặng hoặc có dấu hiệu nhiễm trùng (chảy mủ, sốt).',
 'viêm da cơ địa, chàm, eczema, da khô ngứa, mảng đỏ', @nguon),
('BENH', 'Đau đầu thường gặp',
 'Đau đầu căng thẳng (như bó chặt quanh đầu) và đau nửa đầu (đau theo nhịp mạch một bên, sợ ánh sáng, buồn nôn) là thường gặp. Nghỉ ngơi nơi yên tĩnh, ngủ đủ, uống đủ nước, hạn chế cà phê và màn hình; có thể dùng paracetamol đúng liều, tránh lạm dụng thuốc giảm đau vì gây đau đầu dội ngược. Đi khám ngay khi đau đầu dữ dội đột ngột “như búa bổ”, kèm sốt cứng cổ, nôn vọt, yếu liệt, nói khó, nhìn mờ, hoặc sau chấn thương đầu.',
 'đau đầu, nhức đầu, đau nửa đầu, migraine, căng thẳng', @nguon),
('BENH', 'Chóng mặt, rối loạn tiền đình',
 'Chóng mặt quay cuồng khi đổi tư thế, buồn nôn, mất thăng bằng thường do rối loạn tiền đình; hoa mắt khi đứng dậy nhanh hay gặp do hạ huyết áp tư thế, thiếu máu, mất nước. Khi chóng mặt: ngồi hoặc nằm xuống ngay, tránh ngã, đứng dậy từ từ, uống đủ nước. Khám Nội khi chóng mặt tái diễn; gọi 115 nếu kèm méo miệng, yếu tay chân, nói khó, đau ngực hoặc ngất.',
 'chóng mặt, rối loạn tiền đình, hoa mắt, quay cuồng, mất thăng bằng', @nguon),
('BENH', 'Nhiễm khuẩn đường tiết niệu',
 'Tiểu buốt, tiểu rắt, tiểu nhiều lần, nước tiểu đục hoặc có mùi, đau tức bụng dưới; hay gặp ở phụ nữ. Uống nhiều nước, không nhịn tiểu, vệ sinh đúng cách. Cần khám để xét nghiệm nước tiểu và dùng kháng sinh theo chỉ định, không tự mua kháng sinh. Sốt, rét run, đau hông lưng gợi ý nhiễm khuẩn lên thận – cần khám ngay; phụ nữ mang thai có triệu chứng cũng cần khám sớm.',
 'tiểu buốt, tiểu rắt, viêm đường tiết niệu, viêm bàng quang, nước tiểu đục', @nguon),
('BENH', 'Gút (gout)',
 'Đau dữ dội, sưng nóng đỏ đột ngột ở một khớp, hay gặp ở ngón chân cái, thường sau bữa nhậu nhiều bia rượu, hải sản, nội tạng. Liên quan đến acid uric máu cao. Khi lên cơn: nghỉ ngơi, chườm lạnh, kê cao khớp, uống nhiều nước và khám để được điều trị đúng. Phòng tái phát: hạn chế bia rượu, nội tạng, hải sản, thịt đỏ, nước ngọt có đường, giảm cân, uống đủ nước.',
 'gút, gout, acid uric cao, sưng ngón chân cái, đau khớp đột ngột', @nguon),
('BENH', 'Hen phế quản',
 'Khó thở từng cơn, khò khè, nặng ngực, ho nhiều về đêm hoặc khi gắng sức, gặp lạnh, khói bụi. Người bệnh cần mang theo thuốc xịt cắt cơn bác sĩ đã kê, dùng đúng kỹ thuật, tránh tác nhân kích thích và tái khám định kỳ. Cơn hen nặng – khó thở nói không thành câu, tím môi, thuốc xịt không đỡ – cần gọi 115.',
 'hen, hen suyễn, khò khè, khó thở về đêm, thuốc xịt', @nguon),
('TRIEU_CHUNG', 'Sốt ở trẻ em',
 'Trẻ sốt khi nhiệt độ từ 38 độ C (đo ở nách). Cởi bớt quần áo, cho uống nhiều nước, bú mẹ nhiều hơn, chườm ấm nách bẹn. Hạ sốt bằng paracetamol theo cân nặng (thường 10–15 mg/kg mỗi lần, cách nhau 4–6 giờ, không quá 4 lần/ngày) khi trẻ sốt từ 38,5 độ hoặc quấy khóc. Đưa trẻ đi khám ngay khi: trẻ dưới 3 tháng tuổi sốt, sốt trên 39,5 độ khó hạ, co giật, li bì, nôn tất cả mọi thứ, bỏ bú, thở nhanh, phát ban, sốt quá 2 ngày.',
 'trẻ sốt, bé sốt, sốt ở trẻ, hạ sốt cho trẻ, paracetamol trẻ em', @nguon),
('TRIEU_CHUNG', 'Ho kéo dài',
 'Ho trên 3 tuần ở người lớn cần được khám để tìm nguyên nhân: viêm mũi xoang chảy dịch xuống họng, trào ngược dạ dày, hen, viêm phế quản mạn ở người hút thuốc, lao phổi, tác dụng phụ của một số thuốc huyết áp. Đi khám ngay khi ho ra máu, sụt cân, sốt về chiều, đổ mồ hôi đêm, khó thở. Bác sĩ có thể chỉ định chụp X-quang ngực.',
 'ho kéo dài, ho lâu ngày, ho mãi không khỏi, ho ra máu, lao', @nguon),

-- ---------- Xét nghiệm, chỉ số ----------
('XET_NGHIEM', 'Đường huyết lúc đói (Glucose)',
 'Đo sau nhịn ăn ít nhất 8 giờ. Bình thường khoảng 3,9–5,5 mmol/L (một số phòng xét nghiệm dùng ngưỡng trên 6,4). Từ 5,6–6,9 mmol/L: rối loạn đường huyết lúc đói (tiền đái tháo đường). Từ 7,0 mmol/L trở lên ở hai lần xét nghiệm: gợi ý đái tháo đường. Dưới 3,9 mmol/L: hạ đường huyết. Kết quả cần được bác sĩ đánh giá cùng HbA1c và triệu chứng.',
 'đường huyết, glucose, đường máu, đường huyết lúc đói, xét nghiệm tiểu đường', @nguon),
('XET_NGHIEM', 'HbA1c',
 'HbA1c phản ánh đường huyết trung bình 2–3 tháng gần nhất, không cần nhịn ăn. Dưới 5,7%: bình thường; 5,7–6,4%: tiền đái tháo đường; từ 6,5%: đái tháo đường. Với người đã điều trị đái tháo đường, mục tiêu thường dưới 7% (bác sĩ có thể đặt mục tiêu khác tùy tuổi và bệnh kèm). HbA1c càng cao nguy cơ biến chứng mắt, thận, thần kinh càng lớn.',
 'HbA1c, đường huyết trung bình, kiểm soát tiểu đường', @nguon),
('XET_NGHIEM', 'Công thức máu: bạch cầu (WBC, NEU%)',
 'Bạch cầu (WBC) bình thường khoảng 4–10 G/L. Tăng thường gặp khi nhiễm khuẩn, viêm, sau dùng corticoid; bạch cầu trung tính (NEU%) tăng gợi ý nhiễm khuẩn. Giảm có thể gặp khi nhiễm virus (cúm, sốt xuất huyết), do thuốc hoặc bệnh tủy xương. Thay đổi nhẹ thường không đáng lo nếu không có triệu chứng; bác sĩ sẽ đối chiếu với lâm sàng và có thể cho làm lại.',
 'bạch cầu, WBC, NEU, bạch cầu trung tính, công thức máu, nhiễm khuẩn', @nguon),
('XET_NGHIEM', 'Công thức máu: hồng cầu, huyết sắc tố (RBC, HGB)',
 'Huyết sắc tố (HGB) bình thường khoảng 120–160 g/L ở nữ và 130–170 g/L ở nam. HGB thấp là thiếu máu – cần khám để tìm nguyên nhân (thiếu sắt, mất máu, bệnh mạn tính). HGB, hồng cầu tăng có thể do mất nước, hút thuốc, sống vùng cao hoặc bệnh tăng hồng cầu. Kết hợp với các chỉ số MCV, MCH để phân loại thiếu máu.',
 'hồng cầu, huyết sắc tố, hemoglobin, HGB, RBC, thiếu máu', @nguon),
('XET_NGHIEM', 'Công thức máu: tiểu cầu (PLT)',
 'Tiểu cầu bình thường khoảng 150–400 G/L, giúp cầm máu. Giảm tiểu cầu gặp trong sốt xuất huyết, nhiễm virus, do thuốc, bệnh tủy xương: dễ chảy máu chân răng, chảy máu cam, bầm tím – tránh va chạm và không tự dùng aspirin, ibuprofen. Tiểu cầu dưới 50 G/L hoặc có chảy máu cần đến viện. Tiểu cầu tăng có thể gặp sau viêm nhiễm, thiếu sắt.',
 'tiểu cầu, PLT, giảm tiểu cầu, chảy máu chân răng, bầm tím', @nguon),
('XET_NGHIEM', 'Tổng phân tích nước tiểu',
 'Glucose niệu dương tính thường do đường huyết cao vượt ngưỡng thận. Protein niệu có thể tạm thời sau sốt, vận động nặng nhưng nếu kéo dài gợi ý bệnh thận (hay gặp ở người đái tháo đường, tăng huyết áp). Bạch cầu, nitrit dương tính gợi ý nhiễm khuẩn tiết niệu. Tỷ trọng cao thường do uống ít nước. Nên lấy nước tiểu giữa dòng buổi sáng và làm lại nếu bất thường.',
 'nước tiểu, tổng phân tích nước tiểu, protein niệu, glucose niệu, nitrit, tỷ trọng', @nguon),
('XET_NGHIEM', 'Mỡ máu (Cholesterol, Triglycerid, LDL, HDL)',
 'Mục tiêu chung ở người trưởng thành: cholesterol toàn phần dưới 5,2 mmol/L, LDL (mỡ xấu) dưới 3,4 mmol/L (thấp hơn ở người có bệnh tim mạch, đái tháo đường), triglycerid dưới 1,7 mmol/L, HDL (mỡ tốt) từ 1,0 mmol/L ở nam và 1,3 mmol/L ở nữ. Mỡ máu cao làm tăng nguy cơ xơ vữa mạch, nhồi máu cơ tim, đột quỵ. Giảm mỡ động vật, đồ chiên rán, đường, rượu bia; tăng rau, cá, vận động; dùng thuốc theo chỉ định.',
 'mỡ máu, cholesterol, triglycerid, LDL, HDL, máu nhiễm mỡ', @nguon),
('XET_NGHIEM', 'Men gan (ALT, AST, GGT)',
 'ALT, AST bình thường thường dưới khoảng 40 U/L. Tăng nhẹ hay gặp ở gan nhiễm mỡ, uống rượu bia, dùng một số thuốc hoặc thực phẩm chức năng; tăng cao gặp trong viêm gan virus, tổn thương gan do thuốc. GGT tăng thường liên quan rượu bia, tắc mật. Cần khám để tìm nguyên nhân (xét nghiệm viêm gan B, C, siêu âm gan); hạn chế rượu bia, không tự dùng thuốc.',
 'men gan, ALT, AST, GGT, SGOT, SGPT, gan nhiễm mỡ, viêm gan', @nguon),
('XET_NGHIEM', 'Chức năng thận (Creatinin, Ure)',
 'Creatinin và ure máu phản ánh chức năng lọc của thận; creatinin thường được dùng để tính mức lọc cầu thận (eGFR). Tăng có thể do mất nước, ăn nhiều đạm, dùng thuốc giảm đau kéo dài hoặc bệnh thận – hay gặp ở người đái tháo đường, tăng huyết áp. Cần làm lại và khám Nội; uống đủ nước, kiểm soát huyết áp, đường huyết, tránh tự dùng thuốc giảm đau, thuốc nam không rõ nguồn gốc.',
 'creatinin, ure, chức năng thận, suy thận, eGFR', @nguon),
('XET_NGHIEM', 'Huyết áp, mạch, BMI',
 'Huyết áp bình thường dưới 120/80 mmHg; 120–139/80–89 là bình thường cao; từ 140/90 là tăng huyết áp. Mạch lúc nghỉ bình thường 60–100 lần/phút. BMI = cân nặng (kg) chia bình phương chiều cao (m); với người châu Á: dưới 18,5 thiếu cân, 18,5–22,9 bình thường, 23–24,9 thừa cân, từ 25 béo phì. Vòng eo trên 90 cm ở nam, 80 cm ở nữ cũng là yếu tố nguy cơ tim mạch.',
 'huyết áp, mạch, BMI, chỉ số khối cơ thể, béo phì, thừa cân', @nguon),

-- ---------- Chăm sóc ----------
('CHAM_SOC', 'Dùng paracetamol an toàn',
 'Paracetamol hạ sốt, giảm đau thông dụng. Người lớn thường dùng 500 mg đến 1 g mỗi lần, cách nhau ít nhất 4–6 giờ, không quá 4 g mỗi ngày (người uống rượu nhiều, bệnh gan thì thấp hơn); trẻ em tính theo cân nặng. Kiểm tra thành phần các thuốc cảm cúm khác vì nhiều loại đã chứa paracetamol, dễ uống quá liều gây hại gan. Không dùng quá 3 ngày để hạ sốt mà không đi khám.',
 'paracetamol, hạ sốt, giảm đau, liều thuốc, quá liều', @nguon),
('CHAM_SOC', 'Không tự ý dùng kháng sinh',
 'Kháng sinh chỉ có tác dụng với vi khuẩn, không có tác dụng với virus gây cảm cúm, đa số viêm họng, tiêu chảy do virus. Tự dùng kháng sinh không đúng gây tác dụng phụ, dị ứng và làm vi khuẩn kháng thuốc. Chỉ dùng kháng sinh khi bác sĩ kê đơn, uống đủ liều đủ ngày, không tự ngưng khi thấy đỡ và không dùng lại đơn cũ hay cho người khác.',
 'kháng sinh, tự mua thuốc, kháng thuốc, amoxicillin', @nguon),
('CHAM_SOC', 'Bù nước bằng oresol',
 'Oresol bù nước và điện giải khi tiêu chảy, nôn, sốt cao, ra nhiều mồ hôi. Pha đúng lượng nước ghi trên gói (không pha đặc hơn hay loãng hơn), dùng trong 24 giờ. Uống từng ngụm nhỏ; trẻ nôn thì cho uống chậm bằng thìa. Không thay oresol bằng nước ngọt có ga, nước tăng lực vì nhiều đường có thể làm tiêu chảy nặng hơn.',
 'oresol, bù nước, mất nước, pha oresol, điện giải', @nguon),
('CHAM_SOC', 'Chế độ ăn cho người đái tháo đường',
 'Ăn đúng giờ, chia nhỏ bữa, không bỏ bữa. Ưu tiên rau xanh (nửa đĩa), đạm nạc (cá, thịt nạc, đậu phụ), tinh bột ít tinh chế (gạo lứt, ngũ cốc nguyên hạt) với lượng vừa phải. Hạn chế đồ ngọt, nước ngọt, bánh kẹo, trái cây quá ngọt, nước ép, đồ chiên rán. Vận động ít nhất 150 phút mỗi tuần, đo đường huyết theo hướng dẫn và mang sổ theo dõi khi tái khám.',
 'chế độ ăn tiểu đường, đái tháo đường ăn gì, kiêng gì, thực đơn tiểu đường', @nguon),
('CHAM_SOC', 'Ăn nhạt, sống lành mạnh với người tăng huyết áp',
 'Giảm muối dưới 5 g mỗi ngày (khoảng một thìa cà phê), hạn chế nước mắm, mì gói, đồ hộp, dưa muối. Ăn nhiều rau, trái cây, ngũ cốc nguyên hạt; giảm mỡ động vật. Giữ cân nặng hợp lý, đi bộ nhanh 30 phút mỗi ngày, bỏ thuốc lá, hạn chế rượu bia, ngủ đủ. Đo huyết áp tại nhà vào cùng giờ mỗi ngày và ghi lại để bác sĩ điều chỉnh thuốc.',
 'ăn nhạt, giảm muối, huyết áp cao ăn gì, lối sống lành mạnh', @nguon),
('CHAM_SOC', 'Chuẩn bị trước khi xét nghiệm, nội soi',
 'Xét nghiệm đường huyết lúc đói, mỡ máu: nhịn ăn 8–12 giờ (được uống nước lọc), không uống rượu bia hôm trước. Nội soi dạ dày, siêu âm ổ bụng: nhịn ăn ít nhất 6 giờ. HbA1c, công thức máu không cần nhịn ăn. Thuốc đang dùng hằng ngày nên hỏi bác sĩ có cần ngừng trước khi làm thủ thuật không; mang theo kết quả cũ để so sánh.',
 'nhịn ăn, chuẩn bị xét nghiệm, chuẩn bị nội soi, xét nghiệm máu có cần nhịn ăn', @nguon);
