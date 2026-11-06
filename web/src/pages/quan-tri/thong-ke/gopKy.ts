import dayjs, { type Dayjs } from 'dayjs'
import type { DongThongKe } from '@/lib/api'

export type Ky = 'ngay' | 'tuan' | 'thang'

export const TEN_KY: Record<Ky, string> = { ngay: 'Theo ngày', tuan: 'Theo tuần', thang: 'Theo tháng' }

/**
 * Cách gộp một cột khi xem theo tuần / tháng:
 * - tong: cộng dồn (số lượt, tiền)
 * - lonNhat: lấy giá trị lớn nhất (thời gian chờ lâu nhất)
 * - tiLe: tính lại tỉ lệ % từ hai cột đã cộng dồn (tử số, mẫu số)
 * - trungBinh: trung bình có trọng số theo một cột đếm (phút chờ trung bình theo số lượt)
 */
export type CachGop = 'tong' | 'lonNhat' | { tiLe: [string, string] } | { trungBinh: string }

/** Thứ Hai đầu tuần chứa ngày d. */
export const dauTuan = (d: Dayjs) => d.subtract((d.day() + 6) % 7, 'day').startOf('day')

function khoaKy(d: Dayjs, ky: Ky) {
  if (ky === 'tuan') return dauTuan(d)
  if (ky === 'thang') return d.startOf('month')
  return d.startOf('day')
}

/** Nhãn ngắn trên biểu đồ và nhãn đầy đủ trong bảng của một kỳ, cắt theo khoảng đang xem. */
export function nhanKy(batDau: Dayjs, ky: Ky, tu: Dayjs, den: Dayjs): { ngan: string; day: string } {
  if (ky === 'ngay') return { ngan: batDau.format('DD/MM'), day: batDau.format('dd DD/MM/YYYY') }
  if (ky === 'thang') return { ngan: batDau.format('MM/YYYY'), day: `Tháng ${batDau.format('MM/YYYY')}` }
  const a = batDau.isBefore(tu, 'day') ? tu : batDau
  const cuoi = batDau.add(6, 'day')
  const b = cuoi.isAfter(den, 'day') ? den : cuoi
  return { ngan: a.format('DD/MM'), day: `Tuần ${a.format('DD/MM')} – ${b.format('DD/MM/YYYY')}` }
}

const so = (v: unknown) => Number(v ?? 0)

/** Gộp các dòng theo ngày thành dòng theo tuần hoặc tháng; dòng kết quả có thêm KyBatDau (YYYY-MM-DD). */
export function gopTheoKy(ds: DongThongKe[], ky: Ky, cot: { khoa: string; gop?: CachGop }[]): DongThongKe[] {
  const nhom = new Map<string, DongThongKe[]>()
  for (const r of ds) {
    const k = khoaKy(dayjs(String(r.Ngay)), ky).format('YYYY-MM-DD')
    nhom.set(k, [...(nhom.get(k) ?? []), r])
  }
  return [...nhom.entries()].map(([k, dong]) => {
    const tong = (khoa: string) => dong.reduce((t, r) => t + so(r[khoa]), 0)
    const kq: DongThongKe = { Ngay: k, KyBatDau: k }
    for (const c of cot) {
      const gop = c.gop ?? 'tong'
      if (gop === 'tong') kq[c.khoa] = tong(c.khoa)
      else if (gop === 'lonNhat') kq[c.khoa] = Math.max(0, ...dong.map((r) => so(r[c.khoa])))
      else if ('tiLe' in gop) {
        const mau = tong(gop.tiLe[1])
        kq[c.khoa] = mau ? Math.round((1000 * tong(gop.tiLe[0])) / mau) / 10 : 0
      } else {
        const trongSo = tong(gop.trungBinh)
        kq[c.khoa] = trongSo ? Math.round((10 * dong.reduce((t, r) => t + so(r[c.khoa]) * so(r[gop.trungBinh]), 0)) / trongSo) / 10 : null
      }
    }
    return kq
  })
}
