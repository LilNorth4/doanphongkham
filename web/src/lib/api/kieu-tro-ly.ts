// Kiểu dữ liệu: trợ lý sức khỏe (UC14.1).

export type MucDoKhan = 'CAP_CUU' | 'KHAM_SOM' | 'THEO_DOI' | 'TU_CHAM_SOC'

/**
 * LLM = mô hình mở chạy trên máy chủ phòng khám (Ollama), LUAT = luật + kho kiến thức. AI chỉ còn ở tin nhắn cũ, lúc
 * trợ lý còn dùng Claude; trợ lý hiện không gửi câu hỏi ra dịch vụ AI bên ngoài.
 */
export type NguonTraLoi = 'AI' | 'LLM' | 'LUAT' | 'THONG_TIN' | 'TRA_CUU'

/**
 * Phân loại kèm theo câu trả lời của trợ lý. ThamKhao: các mục kho kiến thức đã dùng, PhuHop là độ tương đồng (%) khi
 * tìm theo nghĩa (vector). HoaDon: hóa đơn chưa thanh toán khi hỏi về hóa đơn, để hiện nút thanh toán ngay trong chat.
 */
export interface GoiYTroLy {
  Nguon: NguonTraLoi
  ThamKhao?: { MaKT: number; TieuDe: string; PhuHop?: number }[]
  HoaDon?: { MaHD: number; MaSoHoaDon: string; ConPhaiThu: number | string }[]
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
  CheDo: 'LLM' | 'LUAT'
  MoHinh: string | null
  HoSo: { MaBN: number; Ten: string }[]
  TinNhan: TinNhanTroLy[]
  /** Còn tin cũ hơn chưa tải (mỗi lần mở chỉ tải trang tin gần nhất) */
  ConTinCu: boolean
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
