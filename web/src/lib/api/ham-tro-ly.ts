// Hàm gọi API: trợ lý sức khỏe (UC14.1).
import { goi, query } from './goi'
import type { ChuDeKienThuc, HoiThoaiTroLy, MucKienThuc, MucKienThucNhap, TinNhanTroLy } from './kieu-tro-ly'

export const apiTroLy = {
  hoiThoaiTroLy: (ma_bn?: number) => goi<HoiThoaiTroLy>(`/tro-ly${query({ ma_bn })}`),
  guiTroLy: (noi_dung: string, ma_bn?: number) =>
    goi<{ MaHT: number; TinNhan: TinNhanTroLy }>('/tro-ly/tin-nhan', 'POST', { noi_dung, ma_bn }),
  troLyMoi: (ma_bn?: number) => goi<HoiThoaiTroLy>('/tro-ly/moi', 'POST', { ma_bn }),
  /** UC14.2: "Hỏi AI về kết quả này" của một lần khám đã hoàn tất */
  giaiThichLuot: (maLk: number) => goi<{ MaHT: number; TinNhan: TinNhanTroLy }>(`/tro-ly/luot-kham/${maLk}`, 'POST'),

  // Kho kiến thức của trợ lý (quản trị viên)
  dsKienThuc: (loc: { chu_de?: ChuDeKienThuc; tu_khoa?: string }) =>
    goi<{ ds: MucKienThuc[]; tim_theo_nghia: boolean }>(`/kien-thuc${query(loc)}`),
  themKienThuc: (b: MucKienThucNhap) => goi<{ ma_kt: number }>('/kien-thuc', 'POST', b),
  suaKienThuc: (ma: number, b: MucKienThucNhap) => goi(`/kien-thuc/${ma}`, 'PUT', b),
  doiTrangThaiKienThuc: (ma: number, hoat_dong: boolean) => goi(`/kien-thuc/${ma}/trang-thai`, 'POST', { hoat_dong }),
  dongBoKienThuc: () => goi<{ so_luong: number }>('/kien-thuc/dong-bo', 'POST'),
  thuTimKienThuc: (q: string) =>
    goi<{ MaKT: number; ChuDe: ChuDeKienThuc; TieuDe: string; Diem: number }[]>(`/kien-thuc/tim${query({ q })}`),
}
