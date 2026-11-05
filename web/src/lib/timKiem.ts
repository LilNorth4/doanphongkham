/** Bỏ dấu tiếng Việt, chữ thường: gõ "ngoc anh" vẫn khớp "Ngọc Anh", "chieu" khớp "chiều". */
export function khongDau(s: string): string {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/gi, 'd').toLowerCase()
}

/**
 * Tách giờ, phút từ chữ người dùng gõ. Hiểu được "8", "830", "0830", "8:30", "8.30", "8h30", "8h",
 * "8 giờ 30", "8g30", "8h30p", "8 giờ 30 phút". Không phải dạng giờ thì trả về null.
 * coPhanCach = false khi chỉ gõ số giờ trơn (VD "1"), để "1" còn khớp cả 10:xx, 11:xx...
 */
export function tachGio(nhap: string): { gio: string; phut: string; coPhanCach: boolean } | null {
  const tk = khongDau(nhap).trim().replace(/\s+/g, ' ')
  if (/^\d{3,4}$/.test(tk)) return { gio: tk.slice(0, -2), phut: tk.slice(-2), coPhanCach: true }
  const m = tk.match(/^(\d{1,2})(?:\s*(h|g|gio|:|\.)\s*(\d{0,2})\s*(?:p|ph|phut)?)?$/)
  if (!m) return null
  return { gio: m[1], phut: m[3] ?? '', coPhanCach: !!m[2] }
}

/** Khung "HH:mm" có khớp chữ gõ vào không: theo giờ nếu gõ dạng giờ, ngược lại tìm chữ trong moTa (buổi, bác sĩ). */
export function khopGio(nhap: string, gioBatDau: string, moTa = ''): boolean {
  if (!nhap.trim()) return true
  const t = tachGio(nhap)
  if (!t) return khongDau(moTa).includes(khongDau(nhap).trim())
  const [gH, gP] = gioBatDau.slice(0, 5).split(':')
  const dungGio = t.coPhanCach ? Number(gH) === Number(t.gio) : String(Number(gH)).startsWith(t.gio) || gH.startsWith(t.gio)
  if (!dungGio) return false
  return !t.phut || gP.startsWith(t.phut) || Number(gP) === Number(t.phut)
}
