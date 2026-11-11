// Kiểu dữ liệu API: tài khoản, người dùng, hồ sơ cá nhân, chuyên khoa.
import type { TheBHYT } from './kieu-dat-lich'

export type VaiTro = 'BENH_NHAN' | 'LE_TAN' | 'BAC_SI' | 'QUAN_TRI'
export type VaiTroNhanVien = Exclude<VaiTro, 'BENH_NHAN'>
/** Bác sĩ chung vai trò BAC_SI, chia theo khoa (KhoaBacSi ở backend) */
export type KhoaBacSi = 'KHAM_BENH' | 'XET_NGHIEM' | 'CHAN_DOAN_HINH_ANH' | 'NOI_SOI'
export type TrangThaiTaiKhoan = 'CHUA_KICH_HOAT' | 'HOAT_DONG' | 'BI_KHOA'

export interface NguoiDung {
  MaTK: number
  Email: string | null
  SDT: string | null
  PhaiDoiMatKhau: boolean
  VaiTro: VaiTro
  TenVaiTro: string
  MaNV: number | null
  MaBN: number | null
  HoTen: string
  AnhDaiDien: string | null
  Quyen: string[]
  Khoa: KhoaBacSi | null
  TenKhoa: string | null
}

export interface TaiKhoan {
  MaTK: number
  Email: string | null
  SDT: string | null
  VaiTro: VaiTro
  TenVaiTro: string
  TrangThai: TrangThaiTaiKhoan
  LyDoKhoa: string | null
  KhoaDen: string | null
  LanDangNhapCuoi: string | null
  NgayTao: string
  MaNV: number | null
  MaBN: number | null
  HoTen: string | null
  Khoa: KhoaBacSi | null
}

export interface DangKyBenhNhan {
  ho_ten: string
  ngay_sinh: string // YYYY-MM-DD
  gioi_tinh: 'NAM' | 'NU'
  sdt: string
  email: string
  mat_khau: string
  cccd?: string
  dia_chi?: string
}

/** Đăng ký bằng Google: email lấy từ tài khoản Google, không đặt mật khẩu */
/** Tài khoản Google mới hoặc chưa xác thực email: máy chủ đã gửi OTP tới email này */
export interface KetQuaGoogleCanXacThuc {
  can_xac_thuc: true
  email: string
}

export interface NhanVienMoi {
  ho_ten: string
  email: string
  sdt: string
  loai_nhan_vien: VaiTroNhanVien
  ngay_sinh?: string
  gioi_tinh?: 'NAM' | 'NU'
  ma_ck?: number
  hoc_ham_hoc_vi?: string
  so_nam_kinh_nghiem?: number
  ma_phong_phu_trach?: number
  khoa?: KhoaBacSi
}

// ---------- Hồ sơ cá nhân ----------
/** Chung cho bệnh nhân và nhân viên; trường không thuộc vai trò thì không có trong JSON. */
export interface HoSo {
  MaBN?: number
  MaNV?: number
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  DiaChi: string | null
  AnhDaiDien: string | null
  Email: string | null
  SDT: string | null
  TenVaiTro: string
  NgayTao: string
  LanDangNhapCuoi: string | null
  // Bệnh nhân
  CCCD?: string | null
  NguoiLienHe?: string | null
  SDTNguoiLienHe?: string | null
  DiUng?: string | null
  /** Thẻ BHYT do lễ tân hoặc bệnh nhân tự nhập */
  TheBHYT?: TheBHYT[]
  // Nhân viên
  LoaiNhanVien?: VaiTroNhanVien
  Khoa?: KhoaBacSi | null
  HocHamHocVi?: string | null
  SoNamKinhNghiem?: number | null
  GioiThieu?: string | null
  DiemDanhGiaTB?: string | null
  SoLuotDanhGia?: number
  TenCK?: string | null
  MaSoPhong?: string | null
  TenPhong?: string | null
}

export interface CapNhatHoSo {
  ho_ten: string
  ngay_sinh?: string | null
  gioi_tinh?: 'NAM' | 'NU' | null
  dia_chi?: string | null
  cccd?: string | null
  nguoi_lien_he?: string | null
  sdt_nguoi_lien_he?: string | null
  gioi_thieu?: string | null
  // Chỉ bệnh nhân
  sdt?: string | null
  di_ung?: string | null
}

export interface ChuyenKhoa { MaCK: number; TenCK: string; MoTa: string | null; AnhDaiDien?: string | null; PhiKhamCoBan: string }
