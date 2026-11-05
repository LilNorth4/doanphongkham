import { LoiApi, type DiemNut, type DoanDuong, type DuongDi, type LoaiDiem } from '@/lib/api'

export type CheDo = 'chon' | 'them' | 'noi' | 'chi-duong'
export const thongBaoLoi = (e: unknown) => (e instanceof LoiApi ? e.message : 'Có lỗi xảy ra')
export const TEN_DOAN = { DI_BO: 'Đi bộ', CAU_THANG: 'Cầu thang bộ', THANG_MAY: 'Thang máy' }

export interface GiaTriDiem { ten_diem?: string; loai_diem: LoaiDiem; ma_phong?: number | null; x: number; y: number }

/** Điểm kèm tên tầng của nó (dùng khi hiện điểm ở tầng khác). */
export type DiemCoTang = DiemNut & { TenTang: string }

/** Trạng thái thử chỉ đường: điểm đi, điểm đến, tránh cầu thang, kết quả. */
export interface ThuDuong { tu?: number; den?: number; tranh: boolean; kq: DuongDi | null }

/** Thời gian đi một đoạn (giây), khớp trọng số Dijkstra ở MatBangService.chiDuong (BR22). */
export function thoiGianDoan(d: DoanDuong) {
  return d.LoaiDoan === 'CAU_THANG' ? 30 * d.SoTang : d.LoaiDoan === 'THANG_MAY' ? 60 : Math.round(Number(d.DoDai))
}

export function phutGiay(giay: number) {
  return giay < 60 ? `${giay} giây` : `${Math.floor(giay / 60)} phút${giay % 60 ? ` ${giay % 60} giây` : ''}`
}
