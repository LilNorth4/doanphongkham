import { useEffect, useState } from 'react'
import { api, type ThongTinLienHe } from '@/lib/api'

/** Hotline dùng khi chưa tải được thông tin phòng khám (khớp V30__hotline_phong_kham.sql). */
export const HOTLINE_MAC_DINH = '0867871340'

/**
 * Hiện số dễ đọc: tổng đài 1900/1800 → "1900 1234"; di động 10 số → "0867 871 340"; số khác giữ nguyên.
 * Chỉ để hiển thị, đường dẫn tel: dùng số liền.
 */
export function docHotline(s: string) {
  const so = s.replace(/[^\d]/g, '')
  if (/^1[89]00\d{4}$/.test(so)) return `${so.slice(0, 4)} ${so.slice(4)}`
  if (/^0\d{9}$/.test(so)) return `${so.slice(0, 4)} ${so.slice(4, 7)} ${so.slice(7)}`
  return s
}

/** Mở địa chỉ trên Google Maps (tìm theo chuỗi địa chỉ, không cần khóa API). */
export function linkBanDo(diaChi: string) {
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(diaChi)}`
}

let dangTai: Promise<ThongTinLienHe | null> | null = null

/** Thông tin liên hệ phòng khám (hotline, địa chỉ, Zalo...), tải một lần cho cả trang. */
export function useLienHe() {
  const [tt, setTt] = useState<ThongTinLienHe | null>(null)
  useEffect(() => {
    dangTai ??= api.thongTinLienHe().catch(() => {
      dangTai = null
      return null
    })
    let huy = false
    dangTai.then((d) => { if (!huy) setTt(d) })
    return () => { huy = true }
  }, [])
  return tt
}

/** Hotline hiện tại của phòng khám (số liền, dùng cho tel:) */
export function useHotline() {
  return useLienHe()?.Hotline || HOTLINE_MAC_DINH
}
