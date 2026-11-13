// Kiểu dữ liệu: trợ lý sức khỏe (UC14.1).

export type MucDoKhan = 'CAP_CUU' | 'KHAM_SOM' | 'THEO_DOI' | 'TU_CHAM_SOC'

/** AI = Claude, LLM = mô hình mở chạy trên máy chủ (Ollama), LUAT = luật + kho kiến thức. */
export type NguonTraLoi = 'AI' | 'LLM' | 'LUAT' | 'THONG_TIN' | 'TRA_CUU'

/** Phân loại kèm theo câu trả lời của trợ lý; ThamKhao: các mục kho kiến thức đã dùng. */
export interface GoiYTroLy {
  Nguon: NguonTraLoi
  ThamKhao?: { MaKT: number; TieuDe: string }[]
  MucDo?: MucDoKhan
  LyDo?: string | null
  MaCK?: number
  TenCK?: string
}

export interface TinNhanTroLy {
  MaTN: number
  NguoiGui: 'NGUOI_DUNG' | 'TRO_LY'
  NoiDung: string
  DuLieu: GoiYTroLy | null
  ThoiGian: string
}

export interface HoiThoaiTroLy {
  MaHT: number | null
  MaBN: number
  CheDo: NguonTraLoi
  MoHinh: string | null
  HoSo: { MaBN: number; Ten: string }[]
  TinNhan: TinNhanTroLy[]
}

export type ChuDeKienThuc = 'TRIEU_CHUNG' | 'SO_CUU' | 'BENH' | 'XET_NGHIEM' | 'CHAM_SOC' | 'PHONG_KHAM'

export interface MucKienThuc {
  MaKT: number
  ChuDe: ChuDeKienThuc
  TieuDe: string
  NoiDung: string
  TuKhoa: string | null
  Nguon: string | null
  TrangThai: 'HOAT_DONG' | 'NGUNG_HOAT_DONG'
  NgayCapNhat: string
  CoVector: number
}

export interface MucKienThucNhap {
  chu_de: ChuDeKienThuc
  tieu_de: string
  noi_dung: string
  tu_khoa?: string | null
  nguon?: string | null
}
