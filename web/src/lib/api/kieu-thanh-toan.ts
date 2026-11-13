// Kiểu dữ liệu API: tạm thu, hóa đơn, momo, tin nhắn đặt lịch, hoàn tiền, thống kê.
import type { KenhDat, LichHen, TrangThaiLichHen } from './kieu-dat-lich'
import type { PhieuChiDinh, TrangThaiPhieuCls } from './kieu-kham'

// ---------- Thu tạm thu (gói 10) ----------
export type HinhThucThu = 'TIEN_MAT' | 'CHUYEN_KHOAN'
export type HinhThucHoaDon = HinhThucThu | 'MOMO' | 'VNPAY'

// ---------- Hóa đơn cuối lượt khám, MoMo (gói 10) ----------
export interface DongHoaDon {
  MaHD: number
  MaSoHoaDon: string
  /** Danh sách hóa đơn của bệnh nhân: người khám (bản thân hoặc người thân, UC1.7) */
  BenhNhan?: string
  MaLK: number
  MaLichHen: string
  NgayKham: string
  HoTen?: string
  NgaySinh?: string | null
  GioiTinh?: 'NAM' | 'NU' | null
  SDT?: string | null
  BacSi: string
  TenCK: string | null
  NgayLap: string
  TongTien: string
  BHYTChiTra: string
  DaTamThu: string
  ConPhaiThu: string
  TrangThai: 'CHUA_THANH_TOAN' | 'DA_THANH_TOAN' | 'DA_HUY'
  HinhThuc: HinhThucHoaDon | null
  NgayThanhToan: string | null
  ThuNgan?: string | null
}

export interface GiaoDichMoMo {
  MaDonMoMo: string; MaHD?: number; SoTien: string; TrangThai: 'CHO_THANH_TOAN' | 'THANH_CONG' | 'THAT_BAI'
  MaGiaoDichMoMo: number | null; ThongDiep: string | null; ThoiDiemTao?: string; ThoiDiemCapNhat?: string | null
  MaSoHoaDon?: string; TrangThaiHoaDon?: DongHoaDon['TrangThai']
}

/** Giao dịch cổng VNPay (thẻ ATM, QR ngân hàng, thẻ quốc tế) */
export interface GiaoDichVNPay {
  MaThamChieu: string; MaHD?: number; SoTien: string; TrangThai: 'CHO_THANH_TOAN' | 'THANH_CONG' | 'THAT_BAI'
  MaGiaoDichVNPay: string | null; MaNganHang: string | null; ThongDiep: string | null; ThoiDiemTao?: string
  ThoiDiemCapNhat?: string | null; MaSoHoaDon?: string; TrangThaiHoaDon?: DongHoaDon['TrangThai']
}

export type KenhNhanTin = 'ZALO' | 'MESSENGER'
export type TrangThaiYeuCau = 'CHO_XU_LY' | 'DA_XU_LY'
export interface TinNhan { MaTN: number; NguoiGui: 'NGUOI_DUNG' | 'TRO_LY' | 'LE_TAN' | 'HE_THONG'; NoiDung: string; ThoiGian: string }
/** Yêu cầu đặt lịch bóc từ tin nhắn Zalo / Messenger, chờ lễ tân xử lý (UC7.14) */
export interface YeuCauDatLich {
  MaYC: number; HoTen: string | null; SDT: string | null; MaCK: number | null; TenCK: string | null; TrieuChung: string | null
  NgayMongMuon: string | null; TrangThai: TrangThaiYeuCau; ThoiDiemTao: string; ThoiDiemXuLy: string | null
  GhiChuXuLy: string | null; MaLK: number | null; MaLichHen: string | null; LeTan: string | null
  KenhNhanTin: KenhNhanTin; TenHienThi: string | null; CapNhatCuoi?: string; TinCuoi?: string | null
}

/** BR27: hóa đơn của lượt có thẻ BHYT chờ xác minh */
export interface HoaDonChoXacMinh {
  MaHD: number; MaSoHoaDon: string; MaLK: number; MaLichHen: string; NgayKham: string; SoTheChoXacMinh: string | null
  HoTen: string; SDT: string | null; TongTien: string; TrangThai: DongHoaDon['TrangThai']; NgayThanhToan: string | null
}

export interface HoaDon extends DongHoaDon {
  MaBN: number
  LyDoHuy: string | null
  NguoiHuy: string | null
  MaSoHoaDonGoc: string | null
  HoaDonThayThe: string | null
  PhieuHoanTien: { MaPHT: number; MaSoPhieu: string; LyDo: LyDoHoan; SoTien: string; TrangThai: TrangThaiHoan
    ThoiDiemLap: string; ThoiDiemHoan: string | null; MaChungTu: string }[]
  TrangThaiBHYT: LichHen['TrangThaiBHYT']
  MucHuong: number | null
  MaMucHuong: number | null
  /** Lý do BHYT trả 100% (chi phí dưới 15% lương cơ sở, giấy miễn cùng chi trả), hoặc kết quả xác minh thẻ (BR27) */
  GhiChuBHYT: string | null
  /** BR27: lượt có thẻ chờ xác minh, hóa đơn tính theo giá dịch vụ; NgayHoanBHYT có giá trị khi đã xác minh xong */
  ChoHoanBHYT: boolean | number
  SoTienHoanBHYT: string | null
  NgayHoanBHYT: string | null
  SoTheChoXacMinh: string | null
  TienKhachDua: string | null
  ChiTiet: {
    MaCTHD: number; LoaiMuc: 'KHAM' | 'CLS' | 'THUOC'; NoiDung: string; SoLuong: number; GiaDichVu: string
    GiaBHYT: string | null; ThanhTien: string; BHYTChiTra: string; BenhNhanTra: string; DaTamThu: boolean | number
  }[]
  GiaoDichMoMo: GiaoDichMoMo[]
  PhongKham: { TenPhongKham: string; DiaChi: string; Hotline: string }
  /** Đang dùng môi trường thử của MoMo (không trừ tiền thật) */
  MoMoThu: boolean
  GiaoDichVNPay: GiaoDichVNPay[]
  /** Phòng khám đã cấu hình VNPay (có mã website, khóa bí mật) */
  VNPayBat: boolean
  /** Đang dùng sandbox VNPay (không trừ tiền thật) */
  VNPayThu: boolean
}

export interface LenhMoMo { ma_don: string; pay_url: string; so_tien: string | number }

// ---------- Hoàn tiền (UC10.4, BR31) ----------
export type LyDoHoan = 'HUY_PHIEU_CLS' | 'BHYT_XAC_MINH' | 'HOA_DON_THAY_THE' | 'CHUYEN_KHOAN_THUA' | 'KHAC'
export type TrangThaiHoan = 'CHO_DUYET' | 'CHO_HOAN' | 'DA_HOAN' | 'TU_CHOI'

export interface DongPhieuHoan {
  MaPHT: number; MaSoPhieu: string; MaBL: number | null; MaHD: number | null; MaChungTu: string; LyDo: LyDoHoan
  GhiChu: string | null; SoTien: string; TrangThai: TrangThaiHoan; ThoiDiemLap: string; HinhThuc: HinhThucThu | null
  ThoiDiemHoan: string | null; LyDoTuChoi: string | null; HoTen: string; SDT: string | null; MaLichHen: string
  TenDV: string | null
}

export interface PhieuHoan extends DongPhieuHoan {
  NganHang: string | null; SoTaiKhoan: string | null; TenTaiKhoan: string | null; NguoiLap: string | null
  NguoiDuyet: string | null; ThoiDiemDuyet: string | null; ThuNgan: string | null
  ChungTu: { Loai: 'BIEN_LAI' | 'HOA_DON'; MaSo: string; DaThu: string; DaHoan: string; TrangThai: string
    HinhThuc: HinhThucHoaDon | null; NgayThu: string | null; MaLichHen: string; HoTen: string; SDT: string | null }
  PhongKham: { TenPhongKham: string; DiaChi: string; Hotline: string }
}

// ---------- Thống kê (UC13.1, 13.2) ----------
export type LoaiThongKe = 'LUOT_KHAM' | 'DOANH_THU' | 'HUY_VANG' | 'HIEU_SUAT' | 'THOI_GIAN_CHO' | 'GIO_DONG_KHACH'
export interface DoanhThu { TamThu: number; HoaDon: number; HoanTien: number; Thuan: number }
export interface TongQuan {
  Ngay: string
  LuotKham: { HomNay: number; HoanThanhHomNay: number; Thang: number; HuyThang: number; VangThang: number; LichThang: number }
  LichMoiTheoKenh: { KenhDat: KenhDat; HomNay: number; Thang: number }[]
  DoanhThuHomNay: DoanhThu
  DoanhThuThang: DoanhThu
  CanXuLy: { GopYQuaHan: number; MoMoChuaDoiSoat: number; HoanChoDuyet: number; HoanChoChi: number; HoaDonChuaThu: number }
  BayNgay: { Ngay: string; DaDen: number; HoanThanh: number; HuyVang: number }[]
}
/** Kết quả thống kê: các bảng có cột tùy loại (số liệu dạng number). */
export type DongThongKe = Record<string, string | number | null>
export interface KetQuaThongKe {
  Loai: LoaiThongKe; TuNgay: string; DenNgay: string; TongHop?: DongThongKe
  TheoNgay?: DongThongKe[]; TheoChuyenKhoa?: DongThongKe[]; TheoKenh?: DongThongKe[]; TheoHinhThuc?: DongThongKe[]
  TheoBacSi?: DongThongKe[]
  /** GIO_DONG_KHACH: lượt đã đến theo giờ, theo thứ (0 = thứ Hai), theo ô thứ × giờ */
  TheoGio?: { Gio: number; SoLuot: number }[]
  TheoThu?: { Thu: number; SoLuot: number; SoNgay: number }[]
  TheoThuGio?: { Thu: number; Gio: number; SoLuot: number }[]
}

export interface LuotChoTamThu {
  MaLK: number
  MaLichHen: string
  NgayKham: string
  TrangThaiBHYT: LichHen['TrangThaiBHYT']
  MucHuong: number | null
  MaBN: number
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  SDT: string | null
  BacSi: string
  SoPhieu: number
  TongGia: string
  BHYTChiTra: string
  SoTienPhaiThu: string
  ThoiDiemChiDinh: string
  Phieu: {
    MaPCD: number; TenDV: string; LoaiDV: PhieuChiDinh['LoaiDV']; MaSoPhong: string; TenPhong: string
    GiaDichVu: string; GiaBHYT: string | null; BHYTChiTra: string; BenhNhanTra: string; ThoiDiemChiDinh: string
    YeuCauNhinAn: boolean | number
  }[]
}

export interface BienLai {
  MaBL: number
  MaSoBienLai: string
  MaLK: number
  TongTien: string
  HinhThuc: HinhThucThu
  TienKhachDua: string | null
  TienThua: string | null
  ThoiDiemThu: string
  TrangThai: 'DA_THU' | 'DA_HUY'
  ThuNgan: string
  MaLichHen: string
  HoTen: string
  NgaySinh: string | null
  GioiTinh: 'NAM' | 'NU' | null
  SDT: string | null
  BacSi: string
  Phieu: { MaPCD: number; TenDV: string; MaSoPhong: string; TenPhong: string; GiaDichVu: string; BHYTChiTra: string
    BenhNhanTra: string; TrangThai: TrangThaiPhieuCls }[]
  PhongKham: { TenPhongKham: string; DiaChi: string; Hotline: string }
}

export interface DongBienLai {
  MaBL: number; MaSoBienLai: string; MaLK: number; MaLichHen: string; HoTen: string; TongTien: string
  HinhThuc: HinhThucThu; ThoiDiemThu: string; TrangThai: 'DA_THU' | 'DA_HUY'; ThuNgan: string; SoPhieu: number
}

// ---------- Xem chi tiết một dòng / ô thống kê (UC13.2) ----------
/** Nhóm trạng thái theo cột của bảng thống kê (khớp ThongKeChiTietService) */
export type NhomTrangThaiThongKe = 'HOAN_THANH' | 'DANG_XU_LY' | 'CHUA_DEN' | 'DA_HUY' | 'VANG_MAT' | 'CO_BHYT' | 'DA_DEN'
  | 'CO_THOI_GIAN_CHO'

export type LocLuotThongKe = {
  tu_ngay: string; den_ngay: string; ma_ck?: number; ma_bs?: number; kenh?: string; ten_ck?: string
  nhom?: NhomTrangThaiThongKe; gio?: number; thu?: number
}

export interface LuotThongKe {
  MaLK: number; MaLichHen: string; NgayKham: string; GioBatDau: string | null; TrangThai: TrangThaiLichHen
  KenhDat: KenhDat; TrangThaiBHYT: string | null; LyDoKham: string | null; LyDoHuy: string | null; SoThuTu: number | null
  MaBN: number; BenhNhan: string; SDT: string | null; MaBS: number; BacSi: string; TenCK: string | null
  PhutCho: number | null; PhutKham: number | null; MaICD: string | null; ChanDoan: string | null
}

export interface ChiTietLuotThongKe extends LuotThongKe {
  GioKetThuc: string | null; TrieuChungSoBo: string | null; ThoiDiemHuy: string | null; SoLanDoi: number; NgayTao: string
  ThoiDiemDuyet: string | null; ThoiDiemCheckIn: string | null; ThoiDiemBatDauKham: string | null
  ThoiDiemKetThucKham: string | null; MucHuong: number | null; MaThe: string | null
  NgaySinh: string | null; GioiTinh: 'NAM' | 'NU' | null; MaSoPhong: string | null; TenPhong: string | null
  NguoiTao: string | null; NguoiDuyet: string | null; NguoiHuy: string | null; LoiDan: string | null; NgayTaiKham: string | null
  DonThuoc: { TenThuoc: string; HamLuong: string | null; SoLuong: number; DonViTinh: string; LieuDung: string | null; CachDung: string | null }[]
  ChiDinh: { MaPCD: number; TenDV: string; LoaiDV: string; TrangThai: string; GiaDichVu: string; KetLuan: string | null }[]
  HoaDon: { MaHD: number; MaSoHoaDon: string; TongTien: string; BHYTChiTra: string; BenhNhanTra: string; TrangThai: string
    HinhThuc: string | null; NgayThanhToan: string | null }[]
  DanhGia: { DiemBacSi: number | null; NhanXetBacSi: string | null; NhanXetDichVu: string | null; CamXuc: string | null
    ThoiGian: string } | null
}

export interface ThuChiThongKe {
  Loai: 'TAM_THU' | 'HOA_DON' | 'HOAN_TIEN'; MaSo: string; ThoiDiem: string; SoTien: string; HinhThuc: string | null
  MaLK: number; MaLichHen: string; BenhNhan: string; BacSi: string; MaHD: number | null
}
