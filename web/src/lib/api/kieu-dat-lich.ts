// Kiểu dữ liệu API: đặt lịch, lịch hẹn, bệnh nhân, thẻ bhyt, thông báo, lịch làm việc.

// ---------- Đặt lịch ----------
export type TrangThaiLichHen = 'CHO_XAC_NHAN' | 'DA_XAC_NHAN' | 'DA_CHECK_IN' | 'DANG_KHAM' | 'CHO_CLS'
  | 'DA_CO_KET_QUA' | 'HOAN_THANH' | 'DA_HUY' | 'VANG_MAT'
export type KenhDat = 'UNG_DUNG' | 'WEB' | 'DIEN_THOAI' | 'TIN_NHAN' | 'TAI_QUAY'

export interface BacSi {
  MaBS: number
  HoTen: string
  AnhDaiDien: string | null
  GioiTinh: 'NAM' | 'NU' | null
  HocHamHocVi: string | null
  SoNamKinhNghiem: number | null
  GioiThieu: string | null
  DiemDanhGiaTB: string | null
  SoLuotDanhGia: number
  MaCK: number
  TenCK: string
}

/** SoKhung: khung chưa bắt đầu của ngày; SoKhungTrong = 0 là ngày đã kín lịch. */
export interface NgayTrong { Ngay: string; SoKhung: number; SoKhungTrong: number }

export interface KhungGio {
  MaKG: number
  NgayKham: string // YYYY-MM-DD
  GioBatDau: string // HH:mm
  GioKetThuc: string
  CaLam: 'SANG' | 'CHIEU'
  MaBS: number
  BacSi: string
  MaSoPhong: string
  TenPhong: string
  /** Khi gửi kèm ma_bn: lý do khung này trùng lịch của bệnh nhân (BR03), null là đặt được */
  LyDoTrung: string | null
}

export interface LichHen {
  MaLK: number
  /** Lễ tân: số phiếu CLS chờ tạm thu, hóa đơn cuối lượt chưa thanh toán (để hiện nút thu nhanh) */
  SoPhieuChoThu?: number
  MaHDChuaThu?: number | null
  MaLichHen: string
  NgayKham: string
  GioBatDau: string
  GioKetThuc: string
  TrangThai: TrangThaiLichHen
  KenhDat: KenhDat
  LyDoKham: string | null
  TrieuChungSoBo: string | null
  SoLanDoi: number
  SoThuTu: number | null
  ThoiDiemCheckIn: string | null
  LyDoHuy: string | null
  TrangThaiBHYT: 'KHONG_CO' | 'HOP_LE' | 'KHONG_HOP_LE' | 'CHO_XAC_MINH'
  MucHuong: number | null
  GioDuKienVaoKham: string | null
  NgayTao: string
  MaBN: number
  BenhNhan: string
  SDT: string | null
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  MaBS: number
  BacSi: string
  HocHamHocVi: string | null
  MaCK: number
  TenCK: string
  MaSoPhong: string
  TenPhong: string
}

export interface DangKyCho {
  MaDKC: number
  NgayMongMuon: string
  Buoi: 'SANG' | 'CHIEU' | 'CA_NGAY'
  LyDoKham: string | null
  TrangThai: 'DANG_CHO' | 'DANG_DUOC_MOI' | 'DA_NHAN_CHO' | 'HET_HAN' | 'DA_HUY'
  HanGiuCho: string | null
  ThoiDiemDangKy: string
  MaLK: number | null
  TenCK: string
  BacSi: string | null
  NgayKham: string | null
  GioBatDau: string | null
  BacSiDuocMoi: string | null
  ViTri: number
}

export interface BenhNhan {
  MaBN: number
  MaTK: number | null
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  SDT: string | null
  CCCD: string | null
  Email: string | null
  DiaChi: string | null
  NguoiLienHe: string | null
  SDTNguoiLienHe: string | null
  DiUng: string | null
}

/** Thẻ BHYT: số thẻ 15 ký tự = mã đối tượng + mã mức hưởng (1-5) + mã tỉnh + mã số BHXH 10 số */
export interface TheBHYT {
  MaThe: string; MaSoBHXH: string; MaDoiTuong: string; TenDoiTuong: string; MaMucHuong: number; MaTinh: string
  HoTenTrenThe: string; NgaySinhTrenThe: string; NoiDKKCB: string | null; NgayBatDau: string; NgayHetHan: string
  /** Tỷ lệ quỹ BHYT trả (%) theo mã mức hưởng */
  MucHuong: number
  NgayDu5NamLienTuc: string | null; MienCungChiTraTu: string | null
  ConHan: boolean; MienCungChiTra: boolean
}

/** Cổng giám định BHYT giả lập: giải mã số thẻ, thẻ đã có trên cổng thì kèm thông tin */
export interface TraCuuBhyt {
  MaThe: string; MaDoiTuong: string; TenDoiTuong: string; MaMucHuong: number; MucHuong: number; MaTinh: string
  MaSoBHXH: string; CoCungChiTra: boolean
  TrenCong: (Pick<TheBHYT, 'MaThe' | 'NgayBatDau' | 'NgayHetHan' | 'NoiDKKCB'> & { HoTen: string; MaBN: number }) | null
}

export interface NhapTheBhyt {
  so_the: string; tu_ngay: string | null; den_ngay: string | null; noi_dkkcb: string | null
  ngay_du_5_nam: string | null; mien_cung_chi_tra_tu: string | null
}

export interface ThongBao {
  MaTB: number
  LoaiSuKien: string
  TieuDe: string
  NoiDung: string
  LoaiDoiTuong: string | null
  MaDoiTuong: number | null
  DaDoc: boolean | number
  ThoiGianTao: string
}
// ---------- Lịch làm việc (gói 4) ----------
export type CaLam = 'SANG' | 'CHIEU'
export type TrangThaiKhungGio = 'TRONG' | 'DA_DAT' | 'DANG_GIU_CHO' | 'DA_KHOA'
export type TrangThaiDangKyCa = 'CHO_DUYET' | 'DA_DUYET' | 'TU_CHOI' | 'DA_HUY'

export interface CaLamViec {
  MaCa: number
  MaBS: number
  BacSi: string
  MaCK: number
  TenCK: string
  NgayLam: string
  CaLam: CaLam
  MaPhong: number
  MaSoPhong: string
  TenPhong: string
  ThoiLuongKhungGio: number
  MaDK: number | null
  TongKhung: number
  SoTrong: number
  SoDaDat: number
  SoKhoa: number
}

export interface KhungGioCa {
  MaKG: number
  GioBatDau: string
  GioKetThuc: string
  TrangThai: TrangThaiKhungGio
  LyDoKhoa: string | null
  NguoiKhoa: string | null
  MaLK: number | null
  MaLichHen: string | null
  TrangThaiLichHen: TrangThaiLichHen | null
  BenhNhan: string | null
}

export type ChiTietCa = Omit<CaLamViec, 'MaCK' | 'TongKhung' | 'SoTrong' | 'SoDaDat' | 'SoKhoa'> & { KhungGio: KhungGioCa[] }

export interface PhongKham { MaPhong: number; MaSoPhong: string; TenPhong: string; BacSiDangDung: string | null }

export interface DangKyCa {
  MaDK: number
  MaBS: number
  BacSi: string
  MaCK: number
  TenCK: string
  NgayLam: string
  CaLam: CaLam
  GhiChu: string | null
  TrangThai: TrangThaiDangKyCa
  LyDoTuChoi: string | null
  NgayDuyet: string | null
  NguoiDuyet: string | null
  NgayTao: string
  MaCa: number | null
  MaSoPhong: string | null
  TenPhong: string | null
  /** Bác sĩ đã có ca trùng (do quản trị viên xếp trực tiếp) */
  DaCoCa: number
}

export interface KetQuaTaoCa {
  so_ca: number
  so_khung_gio: number
  bo_qua: { ngay: string; ca_lam: CaLam; ly_do: string }[]
}

// ---------- Theo dõi lượt khám hôm nay (UC6.8), màn hình gọi số (UC7.9), tự check-in QR (UC6.7) ----------
export interface PhieuLoTrinh {
  MaPCD: number; TenDV: string; MaSoPhong: string; TenPhong: string
  TrangThai: 'CHO_THANH_TOAN' | 'CHO_THUC_HIEN' | 'DANG_THUC_HIEN' | 'CO_KET_QUA'
  ThuTuGoiY: number | null; ThoiGianChoDuKien: number | null
}

export interface LuotHomNay {
  MaLK: number; MaLichHen: string; MaBN: number; HoTen: string; BacSi: string
  TrangThai: 'DA_CHECK_IN' | 'DANG_KHAM' | 'CHO_CLS' | 'DA_CO_KET_QUA'
  SoThuTu: number | null; SoDangKham: number | null; SoNguoiTruoc: number | null
  ThoiGianChoDuKien: number | null; GioDuKienVaoKham: string | null; GioBatDau: string
  MaSoPhong: string; TenPhong: string; LoTrinhCls: PhieuLoTrinh[]
}

/** Số thứ tự và tên viết tắt (BR38) */
export interface SoGoi { SoThuTu: number | null; TenVietTat: string }

export interface PhongGoiSo {
  MaPhong: number; MaSoPhong: string; TenPhong: string; LoaiPhong: string; HoatDong: boolean; BacSi?: string | null
  DangGoi?: SoGoi | null; KeTiep?: SoGoi[]
}

export interface ManHinhGoiSo {
  Tang: { MaTang: number; SoTang: number; TenTang: string }
  Phong: PhongGoiSo[]
  LuotGoi: (SoGoi & { MaGoi: number; ThoiDiem: string; MaSoPhong: string; TenPhong: string })[]
  MaQr: string | null
  GiayLamMoiQr: number
}

export interface LuotTuCheckIn {
  MaLK: number; MaLichHen: string; MaBN: number; HoTen: string; BacSi: string; TenCK: string | null; GioBatDau: string
  TrangThai: string; TrieuChungSoBo: string | null; MaSoPhong: string; NgaySinh: string | null; GioiTinh: 'NAM' | 'NU' | null
  SDT: string | null; DiaChi: string | null; DiUng: string | null; DuocCheckIn: boolean; LyDo: string | null
}
