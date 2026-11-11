// Tiện ích cho ô nhập chạy ổn với mọi bộ gõ (Unikey, bộ gõ Vietnamese Telex/VNI của Windows, Pinyin...).
//
// Khi bộ gõ đang "ghép chữ" (chữ có gạch chân, chưa chốt), trình duyệt vẫn bắn sự kiện gõ phím / thay đổi nội dung.
// Nếu lúc đó trang sửa lại nội dung ô (viết hoa, lọc ký tự, nhảy sang ô khác) hoặc xử lý phím Enter, bộ gõ mất dấu:
// chữ bị lặp, nhảy lùi, mất chữ cuối. Quy tắc chung: đang ghép thì để yên, bộ gõ chốt chữ rồi mới xử lý.
import type { CompositionEvent, KeyboardEvent } from 'react'

/** Phím vừa nhấn thuộc về bộ gõ đang ghép chữ (VD Enter để chốt chữ): trang không được xử lý phím này. */
export function dangGhepChu(e: KeyboardEvent | globalThis.KeyboardEvent): boolean {
  const goc = 'nativeEvent' in e ? e.nativeEvent : e
  // keyCode 229: Safari và một số bộ gõ báo phím thuộc bộ gõ theo cách này thay vì isComposing
  return goc.isComposing || goc.keyCode === 229
}

/**
 * Bỏ dấu tiếng Việt do bộ gõ tự thêm vào ô chỉ nhận chữ Latinh / số (mã thẻ, mã số...): "đ" (gõ dd) -> "dd",
 * "â" (gõ aa) -> "a"... để gõ Telex/VNI vào các ô này vẫn ra đúng ký tự.
 */
export function boDauGo(s: string): string {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'dd').replace(/Đ/g, 'DD')
}

/**
 * Dùng cho ô điều khiển (value/onChange) có chuẩn hóa nội dung: gắn các sự kiện trả về vào <input>.
 * Đang ghép chữ thì chỉ hiện đúng chữ bộ gõ đưa vào; bộ gõ chốt chữ (hoặc gõ không qua bộ gõ) mới gọi chuanHoa.
 */
export function suKienGoAnToan(
  dangGhep: { current: boolean },
  hienThi: (chu: string) => void,
  chot: (chu: string) => void,
) {
  return {
    onCompositionStart: () => { dangGhep.current = true },
    onCompositionEnd: (e: CompositionEvent<HTMLInputElement>) => {
      dangGhep.current = false
      chot(e.currentTarget.value)
    },
    onChange: (e: { target: { value: string } }) => {
      if (dangGhep.current) hienThi(e.target.value)
      else chot(e.target.value)
    },
  }
}
