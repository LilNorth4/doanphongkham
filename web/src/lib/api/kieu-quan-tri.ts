// Kiểu dữ liệu API: phân quyền, nhật ký, danh mục, sơ đồ mặt bằng.
import type { ChuyenKhoa, KhoaBacSi, TrangThaiTaiKhoan, VaiTro } from './kieu-chung'
import type { BenhNhan, TrangThaiLichHen } from './kieu-dat-lich'
import type { ThuocDanhMuc } from './kieu-kham'

// ---------- Phân quyền, nhật ký (gói 2) ----------
export interface VaiTroDong { MaVaiTro: number; MaCode: VaiTro; TenVaiTro: string; MoTa: string | null; SoTaiKhoan: number }
export interface QuyenDong { MaQuyen: number; MaCode: string; TenQuyen: string; NhomChucNang: string }
export interface BangPhanQuyen {
  vai_tro: VaiTroDong[]
  quyen: QuyenDong[]
  gan: Record<string, string[]>
  /** Vai trò -> các nhóm chức năng được phép có quyền (ngoài nhóm này là "không có quyền") */
  nhom_vai_tro: Record<string, string[]>
  /** MaTK -> quyền của vai trò bị bỏ riêng với tài khoản đó */
  bo_rieng: Record<number, string[]>
}

export interface NhatKyThaoTac {
  MaNK: number
  ThoiGian: string
  HanhDong: string
  DoiTuong: string | null
  MaDoiTuong: string | null
  ChiTiet: string | null
  MaTK: number | null
  NguoiThucHien: string | null
  VaiTroNguoiThucHien: VaiTro | null
  TenDoiTuong: string | null
}

export interface NhatKyTruyCap {
  MaNK: number
  ThoiGian: string
  ThaoTac: 'XEM' | 'TAO' | 'CAP_NHAT' | 'BO_SUNG_GHI_CHU' | 'TAI_TEP' | 'IN'
  MaTK: number
  NguoiTruyCap: string
  VaiTro: VaiTro
  MaHSBA: number
  MaLK: number
  MaLichHen: string
  NgayKham: string
  MaBN: number
  BenhNhan: string
  BacSiDieuTri: string
  LaBacSiDieuTri: number
  LaChinhBenhNhan: number | null
}

export interface ChiTietTaiKhoan {
  MaTK: number
  Email: string | null
  SDT: string | null
  TrangThai: TrangThaiTaiKhoan
  LyDoKhoa: string | null
  KhoaDen: string | null
  SoLanSai: number
  PhaiDoiMatKhau: number
  LanDangNhapCuoi: string | null
  NgayTao: string
  VaiTro: VaiTro
  TenVaiTro: string
  NhanVien: null | {
    MaNV: number; HoTen: string; NgaySinh: string | null; GioiTinh: 'NAM' | 'NU' | null; SDT: string | null
    Email: string | null; DiaChi: string | null; HocHamHocVi: string | null; SoNamKinhNghiem: number | null
    GioiThieu: string | null; TenCK: string | null; MaSoPhong: string | null; TenPhong: string | null
    DiemDanhGiaTB: number | null; SoLuotDanhGia: number; TrangThai: string; Khoa: KhoaBacSi | null
  }
  BenhNhan: null | (BenhNhan & { SoLuotKham: number })
  LuotKham: LuotKhamTaiKhoan[]
  Phien: { MaPhien: number; ThietBi: string | null; NgayTao: string; HetHan: string }[]
  NhatKy: NhatKyThaoTac[]
}

/** Một lượt khám trước của bệnh nhân, hiện trong chi tiết tài khoản cho quản trị viên. */
export interface LuotKhamTaiKhoan {
  MaLK: number; MaLichHen: string; NgayKham: string; GioBatDau: string | null; TrangThai: TrangThaiLichHen
  LyDoKham: string | null; KenhDat: string; BacSi: string | null; TenCK: string | null; MaICD: string | null
  ChanDoan: string | null; TrangThaiHoSo: 'NHAP' | 'HOAN_TAT' | null; SoChiDinh: number; SoThuoc: number
  TienHoaDon: number | null; TrangThaiHoaDon: 'CHUA_THANH_TOAN' | 'DA_THANH_TOAN' | null
}

/** Số dữ liệu sẽ mất khi xóa tài khoản bệnh nhân kèm dữ liệu. */
export interface DuLieuBenhNhan {
  HoTen: string; SoLuotKham: number; SoLuotHoanThanh: number; SoHoaDon: number; TienDaThu: number
  SoDanhGia: number; SoGopY: number; SoDangKham: number
}

// ---------- Danh mục, mặt bằng (gói 3) ----------
export type TrangThaiDanhMuc = 'HOAT_DONG' | 'NGUNG_HOAT_DONG'
export type LoaiPhong = 'KHAM_BENH' | 'XET_NGHIEM' | 'X_QUANG' | 'SIEU_AM' | 'NOI_SOI'
export type LoaiDichVu = 'KHAM' | 'XET_NGHIEM' | 'CDHA' | 'NOI_SOI'

export interface ChuyenKhoaQuanLy extends ChuyenKhoa { TrangThai: TrangThaiDanhMuc; SoBacSi: number; SoPhong: number }

export interface PhongQuanLy {
  MaPhong: number; MaSoPhong: string; TenPhong: string; MaTang: number; TenTang: string; LoaiPhong: LoaiPhong
  MaCK: number | null; TenCK: string | null; TrangThai: TrangThaiDanhMuc; CoTrenSoDo: number
}

export interface DichVuQuanLy {
  MaDV: number; TenDV: string; LoaiDV: LoaiDichVu; MaCK: number | null; TenCK: string | null; MaPhong: number | null
  MaSoPhong: string | null; TenPhong: string | null; GiaDichVu: string; GiaBHYT: string | null; MauKetQua: string | null
  YeuCauNhinAn: boolean | number; ThoiGianThucHien: number | null; ThoiGianTraKetQua: number | null
  TrangThai: TrangThaiDanhMuc; SoChiSo: number; LamTruoc: number[]
}

export interface MauChiSo {
  MaChiSo: number; TenChiSo: string; DonVi: string | null; GioiHanDuoi: string | null; GioiHanTren: string | null
  BatBuoc: boolean | number; ThuTu: number; TrangThai: TrangThaiDanhMuc
}

export type ThuocQuanLy = ThuocDanhMuc & { TrangThai: TrangThaiDanhMuc }
export interface BenhIcd { MaICD: string; TenBenh: string; TrangThai: TrangThaiDanhMuc }

/** Thông tin liên hệ công khai của phòng khám (chân trang). */
export interface ThongTinLienHe {
  TenPhongKham: string; GioiThieu: string | null; DiaChi: string | null; GioLamViec: string | null; Hotline: string | null
  Email: string | null; LinkZalo: string | null; LinkMessenger: string | null
}
export interface ThongTinPhongKham {
  TenPhongKham: string; GioiThieu: string | null; DiaChi: string; GioLamViec: string; Hotline: string
  Email: string | null; LinkZalo: string | null; LinkMessenger: string | null; MaNganHang: string | null; SoTaiKhoan: string | null; TenTaiKhoan: string | null
}

export type LoaiDiem = 'PHONG' | 'HANH_LANG' | 'NGA_RE' | 'CAU_THANG' | 'THANG_MAY' | 'QUAY_TIEP_DON' | 'QUAY_THU_NGAN' | 'SANH'
export interface DiemNut {
  MaDiem: number; MaTang: number; TenDiem: string; LoaiDiem: LoaiDiem; ToaDoX: number; ToaDoY: number
  MaPhong: number | null; MaSoPhong: string | null; TenPhong: string | null
}
export interface TangMatBang {
  MaTang: number; SoTang: number; TenTang: string; AnhMatBang: string | null; TiLe: string; Diem: DiemNut[]
}
export interface DoanDuong {
  MaDoan: number; MaDiemDau: number; MaDiemCuoi: number; LoaiDoan: 'DI_BO' | 'CAU_THANG' | 'THANG_MAY'
  DoDai: string; SoTang: number
}
export interface SoDoMatBang { Tang: TangMatBang[]; Doan: DoanDuong[] }
export interface DuongDi { TongGiay: number; Diem: number[]; Doan: number[] }

export interface Phong { MaPhong: number; MaSoPhong: string; TenPhong: string; LoaiPhong: string }
