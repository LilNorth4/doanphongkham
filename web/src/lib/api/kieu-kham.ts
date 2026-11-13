// Kiểu dữ liệu API: khám bệnh, cận lâm sàng, hồ sơ sức khỏe, người thân, thuốc.
import type { BenhNhan, LichHen, TrangThaiLichHen } from './kieu-dat-lich'
import type { LoaiPhong } from './kieu-quan-tri'

// ---------- Khám bệnh (gói 8), hồ sơ sức khỏe (gói 9) ----------
export interface LuotChoKham {
  MaLK: number
  MaLichHen: string
  SoThuTu: number | null
  TrangThai: TrangThaiLichHen
  ThoiDiemCheckIn: string | null
  GioDuKienVaoKham: string | null
  SoLanBoQua: number
  LyDoKham: string | null
  TrangThaiBHYT: LichHen['TrangThaiBHYT']
  MucHuong: number | null
  MaBN: number
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
}

export interface ThuocTrongDon {
  MaThuoc: number
  TenThuoc: string
  HoatChat: string | null
  HamLuong: string | null
  DonViTinh: string
  SoLuong: number
  LieuDung: string | null
  CachDung: string | null
  SoNgayDung: number | null
  /** BR35: lý do vẫn kê thuốc trùng dị ứng (chỉ có ở màn hình bác sĩ) */
  LyDoBoQuaCanhBao?: string | null
  DonGia: string
  GiaBHYT: string | null
}

export interface HoSoBenhAn {
  MaHSBA: number
  Mach: number | null
  HuyetAp: string | null
  NhietDo: string | null
  CanNang: string | null
  ChieuCao: string | null
  TrieuChung: string | null
  KhamLamSang: string | null
  /** Chẩn đoán sơ bộ bằng chữ (lúc khám, trước khi chỉ định CLS); không cần mã ICD */
  ChanDoanSoBo?: string | null
  /** Chẩn đoán xác định: mã ICD chọn khi kết luận, bắt buộc khi hoàn tất */
  MaICD: string | null
  TenBenh: string | null
  ChanDoan: string | null
  LoiDan: string | null
  NgayTaiKham: string | null
  TrangThai: 'NHAP' | 'HOAN_TAT'
  NgayHoanTat: string | null
  /** Bác sĩ điều trị xác nhận đã xem đủ kết quả CLS; có rồi mới kê đơn, hoàn tất */
  ThoiDiemXacNhanCls?: string | null
  DonThuoc: ThuocTrongDon[]
  GhiChu: { MaGC: number; NoiDung: string; ThoiGian: string; BacSi: string }[]
}

export type TrangThaiPhieuCls = 'CHO_THANH_TOAN' | 'CHO_THUC_HIEN' | 'DANG_THUC_HIEN' | 'CO_KET_QUA' | 'DA_HUY'

export interface PhieuChiDinh {
  MaPCD: number
  MaDV: number
  TenDV: string
  LoaiDV: 'XET_NGHIEM' | 'CDHA' | 'NOI_SOI'
  MaSoPhong: string
  TenPhong: string
  YeuCau: string | null
  GiaDichVu: string
  BHYTChiTra: string
  BenhNhanTra: string
  TrangThai: TrangThaiPhieuCls
  LyDoHuy: string | null
  /** Lý do phòng CLS hoãn phiếu (bệnh nhân vắng, chưa nhịn ăn...) */
  GhiChu?: string | null
  ThoiDiemChiDinh: string
  ThoiDiemCoKetQua: string | null
  MaKQ: number | null
  MoTa: string | null
  KetLuan: string | null
  NhanXet: string | null
  DaNhinAn?: boolean | number | null
  CoSinhThiet?: boolean | number | null
  SoMauSinhThiet?: number | null
  ViTriSinhThiet?: string | null
  PhienBan?: number | null
  NgayCapNhat?: string | null
  BacSiThucHien: string | null
  /** Bác sĩ cận lâm sàng đang phụ trách phòng thực hiện */
  BacSiPhong?: string | null
  ChiSo: { TenChiSo: string; DonVi: string | null; GioiHanDuoi: string | null; GioiHanTren: string | null; GiaTri: string
    DanhGia: 'BINH_THUONG' | 'CAO' | 'THAP' }[]
  Tep?: TepKetQua[]
  /** Chỉ có ở màn hình khám của bác sĩ: các lần phòng cận lâm sàng gửi kết quả kèm lời nhắn */
  GuiBS?: GuiKetQuaCls[]
}

/** Một lần phòng cận lâm sàng gửi kết quả cho bác sĩ chỉ định */
export interface GuiKetQuaCls {
  MaGui: number; LoiNhan: string | null; KhanCap: boolean | number; ThoiDiemGui: string; ThoiDiemXem: string | null
  NguoiGui: string; BacSiNhan: string
}

export interface TepKetQua {
  MaTep: number; DuongDan: string; TenTep: string; LoaiTep: 'JPG' | 'PNG' | 'PDF'; KichThuoc: number
  MoTa: string | null; ThoiGian?: string
}

// ---------- Cận lâm sàng (gói 14) ----------
export interface PhongCls { MaPhong: number; MaSoPhong: string; TenPhong: string; LoaiPhong: LoaiPhong }

export interface PhieuChoCls {
  MaPCD: number
  MaLK: number
  TrangThai: 'CHO_THUC_HIEN' | 'DANG_THUC_HIEN'
  ThoiDiemVaoHangCho: string | null
  ThoiDiemBatDau: string | null
  SoLanBoQua: number
  GhiChu: string | null
  YeuCau: string | null
  ChanDoanSoBo: string | null
  TenDV: string
  LoaiDV: PhieuChiDinh['LoaiDV']
  YeuCauNhinAn: boolean | number
  ThoiGianThucHien: number | null
  MaLichHen: string
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  BacSiChiDinh: string
  BacSiThucHien: string | null
  /** Dịch vụ cùng lượt phải làm trước (BR18) */
  CanLamTruoc: string | null
}

export interface PhieuDaXongCls {
  MaPCD: number; MaLK: number; ThoiDiemCoKetQua: string; TenDV: string; LoaiDV: PhieuChiDinh['LoaiDV']; MaLichHen: string
  TrangThaiLuot: TrangThaiLichHen; HoTen: string; NgaySinh: string | null; GioiTinh: 'NAM' | 'NU' | null
  KetLuan: string | null; NhanXet: string | null; PhienBan: number; BacSiThucHien: string | null
}

export interface HangChoCls {
  Phong: PhongCls; DangCho: PhieuChoCls[]; DaXong: PhieuDaXongCls[]
  /** Bác sĩ trực phòng ở ca hiện tại (UC4.5); null khi phòng không xếp ca trực ca này */
  CaTruc: { MaBS: number; HoTen: string; CaLam: 'SANG' | 'CHIEU'; LaToi: boolean } | null
}

export interface ChiTietPhieuCls {
  MaPCD: number
  /** Ảnh / PDF đã tải lên cho phiếu (kể cả trước khi trả kết quả); DuongDan có chữ ký, hết hạn sau 2 giờ */
  Tep: TepKetQua[]
  MaLK: number
  MaDV: number
  TrangThai: TrangThaiPhieuCls
  YeuCau: string | null
  ChanDoanSoBo: string | null
  GhiChu: string | null
  SoLanBoQua: number
  TenDV: string
  LoaiDV: PhieuChiDinh['LoaiDV']
  MauKetQua: string | null
  YeuCauNhinAn: boolean | number
  MaSoPhong: string
  TenPhong: string
  MaLichHen: string
  TrangThaiLuot: TrangThaiLichHen
  BacSiChiDinh: string
  CanLamTruoc: string | null
  BenhNhan: Pick<BenhNhan, 'MaBN' | 'HoTen' | 'NgaySinh' | 'GioiTinh' | 'SDT' | 'DiUng'>
  MauChiSo: { MaChiSo: number; TenChiSo: string; DonVi: string | null; GioiHanDuoi: string | null
    GioiHanTren: string | null; BatBuoc: boolean | number }[]
  KetQua: null | {
    MaKQ: number; MoTa: string | null; KetLuan: string | null; NhanXet: string | null
    DaNhinAn: boolean | number | null; DaKyDongY: boolean | number | null; CoSinhThiet: boolean | number | null
    SoMauSinhThiet: number | null; ViTriSinhThiet: string | null; PhienBan: number; ThoiGianTra: string
    NgayCapNhat: string | null; BacSiThucHien: string
    ChiSo: (PhieuChiDinh['ChiSo'][number] & { MaChiSo: number })[]
    Tep: TepKetQua[]
    LichSu: { PhienBan: number; NoiDungCu: string; LyDoDieuChinh: string; ThoiGian: string; NguoiSua: string }[]
  }
  DaGui: GuiKetQuaCls[]
}

export interface NhapKetQuaCls {
  mo_ta?: string | null
  ket_luan?: string | null
  nhan_xet?: string | null
  chi_so?: { ma_chi_so: number; gia_tri: number }[]
  da_nhin_an?: boolean | null
  da_ky_dong_y?: boolean | null
  co_sinh_thiet?: boolean | null
  so_mau_sinh_thiet?: number | null
  vi_tri_sinh_thiet?: string | null
  /** Bắt buộc khi điều chỉnh kết quả đã trả (UC14.7) */
  ly_do_dieu_chinh?: string
  /** Lời nhắn gửi bác sĩ chỉ định kèm kết quả */
  loi_nhan?: string | null
  khan_cap?: boolean
}

export interface TomTatTienSu {
  TrangThai: 'DA_TAO' | 'KHAM_LAN_DAU' | 'CHUA_CO_TOM_TAT'
  ThoiDiemTao: string
  PhanHoiBS: 'HUU_ICH' | 'CHUA_CHINH_XAC' | null
  NoiDung: null | {
    nhan: string
    benh_da_chan_doan: { ngay: string; icd: string | null; chan_doan: string | null }[]
    di_ung: string | null
    thuoc_don_gan_nhat: { ngay: string; thuoc: string[] }
    chi_so_bat_thuong: { ngay: string; chi_so: string; gia_tri: number; don_vi: string | null; danh_gia: string }[]
    loi_dan_lan_truoc: { ngay: string; loi_dan: string | null; ngay_tai_kham: string | null }
  }
}

export interface LuotKhamChiTiet {
  MaLK: number
  MaLichHen: string
  MaBN: number
  MaBS: number
  NgayKham: string
  GioBatDau: string
  TrangThai: TrangThaiLichHen
  LyDoKham: string | null
  TrieuChungSoBo: string | null
  SoThuTu: number | null
  TrangThaiBHYT: LichHen['TrangThaiBHYT']
  MucHuong: number | null
  MaThe: string | null
  BacSi: string
  TenCK: string | null
  MaSoPhong: string
  BenhNhan: Pick<BenhNhan, 'MaBN' | 'HoTen' | 'NgaySinh' | 'GioiTinh' | 'SDT' | 'DiaChi' | 'DiUng' | 'NguoiLienHe'
    | 'SDTNguoiLienHe'>
  HoSo: HoSoBenhAn | null
  ChiDinh: PhieuChiDinh[]
  TomTat: TomTatTienSu | null
  LichSu: { MaLK: number; NgayKham: string; BacSi: string; TenCK: string | null; MaICD: string | null; ChanDoan: string | null }[]
}

/** Một lần khám đã hoàn tất (bệnh nhân xem, hoặc bác sĩ xem lại lần khám trước). */
export interface LanKham {
  MaLK: number
  MaLichHen: string
  NgayKham: string
  LyDoKham: string | null
  BacSi: string
  HocHamHocVi: string | null
  TenCK: string | null
  BenhNhan: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  HoSo: HoSoBenhAn | null
  ChiDinh: PhieuChiDinh[]
}

/** UC1.7: hồ sơ người thân do tài khoản quản lý */
export interface NguoiThan {
  MaBN: number; QuanHe: string; TrangThai: 'CHO_OTP' | 'CHO_LE_TAN' | 'DA_LIEN_KET'; NgayLienKet: string | null
  NgayTao: string; HoTen: string; NgaySinh: string | null; GioiTinh: 'NAM' | 'NU' | null; SDT: string | null
  CCCD: string | null; DiaChi: string | null; SoLanKham: number
}
export interface KetQuaThemNguoiThan {
  ma_bn: number; trang_thai: NguoiThan['TrangThai']; ho_ten?: string; sdt_an?: string
  /** Chỉ có ở chế độ thử (không có cổng SMS thật) */
  otp_thu?: string
}
export interface LienKetChoLeTan { MaTK: number; MaBN: number; QuanHe: string; NgayTao: string; NguoiQuanLy: string; SDT: string | null; Email: string | null }

/** UC11.3: một dãy chỉ số qua các lần khám (GiaTri2 = tâm trương với huyết áp) */
export interface DayChiSo {
  Ma: string; Ten: string; Nhom: string; DonVi: string | null
  Duoi: number | null; Tren: number | null; Duoi2?: number; Tren2?: number
  Diem: { NgayKham: string; MaLK: number; GiaTri: string | number; GiaTri2?: string | number }[]
}

export interface DongHoSoSucKhoe {
  MaLK: number
  MaLichHen: string
  NgayKham: string
  BacSi: string
  HocHamHocVi: string | null
  TenCK: string | null
  MaICD: string | null
  TenBenh: string | null
  ChanDoan: string | null
  NgayTaiKham: string | null
  SoKetQua: number
  CoDonThuoc: number
}

export interface LuuHoSoBenhAn {
  mach?: number | null
  huyet_ap?: string | null
  nhiet_do?: number | null
  can_nang?: number | null
  chieu_cao?: number | null
  trieu_chung?: string | null
  kham_lam_sang?: string | null
  chan_doan_so_bo?: string | null
  ma_icd?: string | null
  chan_doan?: string | null
  loi_dan?: string | null
  ngay_tai_kham?: string | null
  /** Không gửi = giữ nguyên đơn (bác sĩ không có quyền kê đơn) */
  don_thuoc?: { ma_thuoc: number; so_luong: number; lieu_dung?: string | null; cach_dung?: string | null
    so_ngay_dung?: number | null; ly_do_canh_bao?: string | null }[]
}

/** BR35: CAO = trùng dị ứng (phải nhập lý do mới kê được), THUONG = trùng hoạt chất trong đơn */
export interface CanhBaoThuoc {
  ma_thuoc: number; muc: 'CAO' | 'THUONG'; noi_dung: string
}

export interface ThuocDanhMuc {
  MaThuoc: number; TenThuoc: string; HoatChat: string | null; HamLuong: string | null; DonViTinh: string
  DonGia: string; GiaBHYT: string | null
}
export interface DichVuCls {
  MaDV: number; TenDV: string; LoaiDV: PhieuChiDinh['LoaiDV']; GiaDichVu: string; GiaBHYT: string | null
  YeuCauNhinAn: boolean | number; ThoiGianTraKetQua: number | null; MaSoPhong: string; TenPhong: string
  BacSiPhong: string | null
}

/** Một lượt bác sĩ đã khám xong, hiện ở trang Lịch sử khám. */
export interface LuotDaKham {
  MaLK: number
  MaLichHen: string
  NgayKham: string
  LyDoKham: string | null
  ThoiDiemKetThucKham: string | null
  TrangThaiBHYT: LichHen['TrangThaiBHYT']
  MaBN: number
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  SDT: string | null
  DiaChi: string | null
  DiUng: string | null
  MaHSBA: number | null
  MaICD: string | null
  TenBenh: string | null
  ChanDoan: string | null
  LoiDan: string | null
  NgayTaiKham: string | null
  DonThuoc: {
    TenThuoc: string
    HamLuong: string | null
    DonViTinh: string
    SoLuong: number
    LieuDung: string | null
    CachDung: string | null
    SoNgayDung: number | null
  }[]
  ChiDinh: {
    MaPCD: number
    TenDV: string
    LoaiDV: PhieuChiDinh['LoaiDV']
    TrangThai: TrangThaiPhieuCls
    KetLuan: string | null
  }[]
}
