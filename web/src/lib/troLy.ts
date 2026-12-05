/** Lần khám cần trợ lý giải thích kết quả (UC14.2). */
export interface LuotGiaiThich {
  maLk: number
  maBn?: number
}

const SU_KIEN = 'mo-tro-ly'

/**
 * Mở bong bóng chat trợ lý sức khỏe từ bất kỳ trang nào (VD nút "Hỏi AI về kết quả này" ở hồ sơ sức khỏe).
 * Có luot thì trợ lý giải thích kết quả lần khám đó ngay khi mở.
 */
export function moTroLy(luot?: LuotGiaiThich) {
  window.dispatchEvent(new CustomEvent<LuotGiaiThich | undefined>(SU_KIEN, { detail: luot }))
}

/** BongBongTroLy đăng ký nghe yêu cầu mở; trả về hàm hủy đăng ký. */
export function ngheMoTroLy(xuLy: (luot?: LuotGiaiThich) => void) {
  const nghe = (e: Event) => xuLy((e as CustomEvent<LuotGiaiThich | undefined>).detail)
  window.addEventListener(SU_KIEN, nghe)
  return () => window.removeEventListener(SU_KIEN, nghe)
}
