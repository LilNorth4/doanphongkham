// Kiểu dữ liệu API: đặt lịch, lịch hẹn, bệnh nhân, thẻ bhyt, thông báo, lịch làm việc.
import type { DuongDi, SoDoMatBang } from './kieu-quan-tri'

// ---------- Đặt lịch ----------
export type TrangThaiLichHen = 'CHO_XAC_NHAN' | 'DA_XAC_NHAN' | 'DA_CHECK_IN' | 'DANG_KHAM' | 'CHO_CLS'
  | 'DA_CO_KET_QUA' | 'HOAN_THANH' | 'DA_HUY' | 'VANG_MAT' | 'KHONG_HOAN_TAT'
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
  /** Trạng thái khung (gọi kèm kem_khong_trong mới có khung khác TRONG) */
  TrangThai?: TrangThaiKhungGio
  /** 1 = khung đã bắt đầu / đã qua giờ */
  DaQua?: number | boolean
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
  /** null với bác sĩ cận lâm sàng (TenCK là tên khoa) */
  MaCK: number | null
  TenCK: string
  NgayLam: string
  CaLam: CaLam
  MaPhong: number
  MaSoPhong: string
  TenPhong: string
  /** KHAM_BENH, hoặc loại phòng CLS với ca trực (không có khung giờ) */
  LoaiPhong: string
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

/** UC4.5: bác sĩ xin nghỉ hoặc đổi một ca đã xếp */
export type LoaiYeuCauDoiCa = 'NGHI' | 'DOI'

export interface YeuCauDoiCa {
  MaYC: number
  MaBS: number
  BacSi: string
  TenCK: string | null
  MaCa: number | null
  Loai: LoaiYeuCauDoiCa
  NgayLamCu: string
  CaLamCu: CaLam
  PhongCu: string
  NgayLamMoi: string | null
  CaLamMoi: CaLam | null
  LyDo: string
  TrangThai: TrangThaiDangKyCa
  LyDoTuChoi: string | null
  KetQua: string | null
  MaCaMoi: number | null
  PhongMoi: string | null
  NguoiDuyet: string | null
  NgayDuyet: string | null
  NgayTao: string
  /** Số lịch hẹn chưa đến của ca cũ (sẽ chuyển bác sĩ hoặc hủy khi duyệt) */
  SoLichHen: number
}

export interface KetQuaTaoCa {
  so_ca: number
  so_khung_gio: number
  bo_qua: { ngay: string; ca_lam: CaLam; ly_do: string }[]
}

// ---------- Theo dõi lượt khám hôm nay (UC6.8), màn hình gọi số (UC7.9) ----------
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

/** Một điểm dừng của tuyến đi gợi ý: tạm thu, phòng cận lâm sàng, quay lại phòng khám, thu ngân. */
export interface BuocTuyen {
  Loai: 'TAM_THU' | 'CLS' | 'KHAM' | 'THU_NGAN'
  Ten: string; MaPCD: number | null; MaSoPhong: string | null; TenPhong: string | null; MaDiem: number | null
  DiChuyenGiay: number; ChoGiay: number; ThucHienGiay: number; SoNguoiCho: number; DenLuc: string
  TraKetQuaGiay?: number; PhongKhongHoatDong?: boolean; ChoKetQuaGiay?: number
  Duong: DuongDi | null
}

/** Phòng cận lâm sàng bệnh nhân có thể chọn đi tiếp theo, kèm tuyến tốt nhất nếu chọn phòng đó. */
export interface LuaChonTuyen {
  MaPCD: number; TenDV: string; MaSoPhong: string; SoNguoiCho: number; ChoGiay: number
  HopLe: boolean; LyDo: string | null; LuuY: string | null; TongGiay: number | null; ChamHonGiay: number | null
}

export interface TuyenDi {
  MaLK: number; TrangThai: LuotHomNay['TrangThai'] | string; XuatPhat: number | null; TranhCauThang: boolean
  SoDo: SoDoMatBang; ThongBao?: string
  BayGio?: string; TongGiay?: number; TongDiBoGiay?: number; ChoKetQuaGiay?: number; GioDuKienXong?: string
  GoiY?: number | null; DaChon?: number | null; ChamHonGiay?: number
  Buoc: BuocTuyen[]; LuaChon: LuaChonTuyen[]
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
}

