import type { KhungGio } from '@/lib/api'
import { khopGio, tachGio } from '@/lib/timKiem'

/** Kết quả khi giờ gõ vào không khớp khung nào đặt được: vì sao, và các khung trống gần giờ đó nhất. */
export interface LyDoKhongCoKhung {
  thongBao: string[]
  goiY: KhungGio[]
}

/** Số khung trống gần nhất gợi ý cho người dùng. */
const SO_GOI_Y = 3

const daQua = (k: KhungGio) => k.DaQua === true || Number(k.DaQua) === 1
/** Khung đặt được: còn trống, chưa bắt đầu, không trùng lịch khác của người khám. */
export const datDuoc = (k: KhungGio) => (k.TrangThai ?? 'TRONG') === 'TRONG' && !daQua(k) && !k.LyDoTrung
/** Khung hiện trong danh sách chọn: còn trống và chưa bắt đầu (khung trùng lịch hiện mờ kèm lý do). */
export const hienTrongDanhSach = (k: KhungGio) => (k.TrangThai ?? 'TRONG') === 'TRONG' && !daQua(k)

const phut = (gio: string) => {
  const [h, m] = gio.slice(0, 5).split(':').map(Number)
  return h * 60 + m
}
const gioNgan = (gio: string) => gio.slice(0, 5)

/** "lúc 09:00" hoặc "từ 09:00 đến 09:45" khi nhiều khung cùng khớp. */
function moTaGio(ds: KhungGio[]): string {
  const gio = [...new Set(ds.map((k) => gioNgan(k.GioBatDau)))].sort()
  return gio.length === 1 ? `lúc ${gio[0]}` : `từ ${gio[0]} đến ${gio[gio.length - 1]}`
}

/**
 * Giờ người dùng gõ không có khung nào đặt được: phân loại lý do (không có ca, đã có người đặt, đã qua giờ,
 * trùng lịch của chính người khám, bị khóa) dựa trên mọi khung trong ngày; null khi chữ gõ không phải dạng giờ.
 */
export function lyDoKhongCoKhung(nhap: string, tatCa: KhungGio[], boQuaMaKg?: number): LyDoKhongCoKhung | null {
  const t = tachGio(nhap)
  if (!t) return null
  const khop = tatCa.filter((k) => khopGio(nhap, k.GioBatDau))
  const thongBao: string[] = []
  if (khop.length === 0) {
    const gioGo = `${t.gio}${t.phut ? `:${t.phut.padStart(2, '0')}` : 'h'}`
    const sap = [...tatCa].sort((a, b) => phut(a.GioBatDau) - phut(b.GioBatDau))
    thongBao.push(sap.length
      ? `Không có ca khám lúc ${gioGo}. Ngày này bác sĩ khám từ ${gioNgan(sap[0].GioBatDau)} đến ${gioNgan(sap[sap.length - 1].GioKetThuc)}.`
      : `Không có ca khám lúc ${gioGo}.`)
  } else {
    const nhom = (dk: (k: KhungGio) => boolean) => khop.filter((k) => !datDuoc(k) && dk(k))
    const hienTai = nhom((k) => k.MaKG === boQuaMaKg)
    const cuaMinh = nhom((k) => k.MaKG !== boQuaMaKg && !!k.LyDoTrung)
    const daDat = nhom((k) => !k.LyDoTrung && !daQua(k) && (k.TrangThai === 'DA_DAT' || k.TrangThai === 'DANG_GIU_CHO'))
    const quaGio = nhom((k) => !k.LyDoTrung && daQua(k))
    const khoa = nhom((k) => !k.LyDoTrung && !daQua(k) && k.TrangThai === 'DA_KHOA')
    if (hienTai.length) thongBao.push(`Khung ${moTaGio(hienTai)} là giờ của lịch hẹn hiện tại.`)
    if (cuaMinh.length) thongBao.push(`Khung ${moTaGio(cuaMinh)}: ${cuaMinh[0].LyDoTrung}.`)
    if (daDat.length) thongBao.push(`Khung ${moTaGio(daDat)} đã có người đặt lịch.`)
    if (quaGio.length) thongBao.push(`Khung ${moTaGio(quaGio)} đã qua giờ, không thể đặt.`)
    if (khoa.length) thongBao.push(`Khung ${moTaGio(khoa)} tạm ngưng nhận lịch.`)
  }
  const mucTieu = Number(t.gio) * 60 + Number(t.phut || 0)
  // Nhiều bác sĩ trống cùng giờ thì chỉ gợi ý một khung cho giờ đó, để các gợi ý là các giờ khác nhau
  const moiGioMot = [...new Map(tatCa.filter(datDuoc).map((k) => [gioNgan(k.GioBatDau), k] as const)).values()]
  const goiY = moiGioMot
    .sort((a, b) => Math.abs(phut(a.GioBatDau) - mucTieu) - Math.abs(phut(b.GioBatDau) - mucTieu))
    .slice(0, SO_GOI_Y)
    .sort((a, b) => phut(a.GioBatDau) - phut(b.GioBatDau))
  return { thongBao, goiY }
}
