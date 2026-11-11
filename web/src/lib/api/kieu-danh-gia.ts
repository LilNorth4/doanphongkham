// Kiểu dữ liệu API: đánh giá, góp ý.

// ---------- Đánh giá, góp ý (gói 12) ----------
export type CamXuc = 'TICH_CUC' | 'TRUNG_TINH' | 'TIEU_CUC'
export type MucDoNghiemTrong = 'THAP' | 'TRUNG_BINH' | 'CAO'
export type CotTieuChi = 'DiemThoiGianCho' | 'DiemThuTucTiepDon' | 'DiemThaiDoNhanVien' | 'DiemCoSoVatChat' | 'DiemDichVuCLS' | 'DiemChiPhi'
export interface TepDinhKem { MaTep: number; DuongDan: string; TenTep: string; LoaiTep?: string; KichThuoc?: number }
export interface LuotChoDanhGia {
  MaLK: number; MaLichHen: string; NgayKham: string; BacSi: string; HocHamHocVi: string | null; TenCK: string | null
  NgayThanhToan: string; HanDanhGia: string
}
/** Nhân viên được chấm trong đánh giá tự do */
export interface DiemNhanVienDaGui { MaNV: number; Diem: number; NhanXet: string | null; HoTen: string; LoaiNhanVien: string; Khoa: string | null; TenCK: string | null }
export interface NhanVienDanhGia {
  MaNV: number; HoTen: string; LoaiNhanVien: string; /** LE_TAN hoặc khoa của bác sĩ */ Nhom: string; HocHamHocVi: string | null; AnhDaiDien: string | null
  DiemDanhGiaTB: string | null; SoLuotDanhGia: number; TenCK: string | null; MaSoPhong: string | null
}
export interface BieuMauTuDo { TieuChi: Record<CotTieuChi, string>; NhomNhanVien: Record<string, string>; NhanVien: NhanVienDanhGia[] }

export type DanhGia = Partial<Record<CotTieuChi, number | null>> & {
  /** SAU_KHAM: gắn lượt khám (BR24); TU_DO: gửi bất kỳ lúc nào, chấm dịch vụ và từng nhân viên */
  LoaiDanhGia: 'SAU_KHAM' | 'TU_DO'; NhanVien?: DiemNhanVienDaGui[]
  MaDG: number; MaLK: number | null; MaBS: number | null; DiemBacSi: number | null; NhanXetBacSi: string | null; NhanXetDichVu: string | null
  ThoiGian: string; TrangThaiPhanTich: 'CHUA_PHAN_TICH' | 'DA_PHAN_TICH'; CamXuc: CamXuc | null; ChuDe: string[] | null
  MucDoNghiemTrong: MucDoNghiemTrong | null; Anh: TepDinhKem[]
  MaLichHen?: string; NgayKham?: string; BacSi?: string; TenCK?: string | null; BenhNhan?: string; MaTKBenhNhan?: number | null
}
export interface BieuMauDanhGia {
  MaLK: number; MaLichHen: string; NgayKham: string; TrangThai: string; BacSi: string; HocHamHocVi: string | null
  AnhDaiDien: string | null; TenCK: string | null; NgayThanhToan: string | null; HanDanhGia: string | null; SoCLS: number
  DanhGia: DanhGia | null; LyDoKhongDuoc: string | null; TieuChi: Record<CotTieuChi, string>
}
export interface BaoCaoDanhGia {
  TongQuan: Partial<Record<CotTieuChi, number | null>> & { SoDanhGia: number; DiemBacSi: number | null; TichCuc: number
    TrungTinh: number; TieuCuc: number; ChuaPhanTich: number }
  TheoThang: { Thang: string; SoDanhGia: number; DiemBacSi: number | null; DiemDichVu: number | null; TichCuc: number; TieuCuc: number }[]
  ChuDe: { ChuDe: string; TichCuc: number; TrungTinh: number; TieuCuc: number }[]
  BacSi: { MaNV: number; HoTen: string; LoaiNhanVien?: string; Khoa?: string | null; TenCK: string | null; SoDanhGia: number; DiemBacSi: number | null; TieuCuc: number }[]
  TongHop: { CoTongHop: true; MoDau: string; DiemManh: string[]; CanCaiThien: string[] } | { CoTongHop: false; LyDo: string }
  /** Nội dung nhận xét được phân tích bằng Claude (true) hay luật từ khóa (chưa cấu hình ANTHROPIC_API_KEY) */
  PhanTichAI: boolean
  /** Nguồn phân tích: "AI Claude", "AI trên máy chủ (qwen2.5:7b)" hoặc "luật từ khóa" */
  PhanTichNguon?: string
}
export type LoaiGopY = 'GOP_Y' | 'KHIEU_NAI'
export type TrangThaiGopY = 'MOI' | 'DANG_XU_LY' | 'DA_PHAN_HOI' | 'DA_DONG'
export interface DongGopY {
  MaPhieu: number; MaSoPhieu: string; Loai: LoaiGopY; ChuDe: string; TrangThai: TrangThaiGopY; ThoiDiemGui: string
  HanPhanHoi: string; ThoiDiemPhanHoi: string | null; ThoiDiemDong?: string | null; MaLichHen: string | null
  CamXuc?: CamXuc | null; MucDoNghiemTrong?: MucDoNghiemTrong | null; HoTen?: string; SDT?: string; TomTat?: string; QuaHan?: number
  /** Tài khoản của bệnh nhân gửi phiếu (null: hồ sơ do lễ tân tạo, chưa có tài khoản) */
  MaTKBenhNhan?: number | null
}
export interface TraoDoiGopY {
  MaTD: number; Loai: 'PHAN_HOI' | 'BO_SUNG' | 'GHI_CHU_NOI_BO'; NoiDung: string; ThoiGian: string; CuaBenhNhan: number; NguoiGui: string
}
export interface PhieuGopY extends DongGopY {
  NoiDung: string; MaLK: number | null; NgayKham: string | null; BacSi: string | null; TenCK: string | null
  TrangThaiLuot: string | null; HoTen: string; SDT: string; EmailBN: string | null; QuaHan: number
  TraoDoi: TraoDoiGopY[]; Tep: TepDinhKem[]
}
