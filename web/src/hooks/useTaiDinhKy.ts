import { useEffect } from 'react'

/**
 * Gọi `tai` theo chu kỳ thay cho kết nối thời gian thực, nhưng bỏ qua khi tab đang ẩn (người dùng mở tab khác,
 * thu nhỏ cửa sổ) để không gửi yêu cầu vô ích lên máy chủ; quay lại tab thì tải ngay một lần cho dữ liệu mới.
 * Không tự gọi lần đầu: trang vẫn tự tải khi mở như trước.
 */
export function useTaiDinhKy(tai: () => unknown, chuKyMs: number, bat = true) {
  useEffect(() => {
    if (!bat) return
    const id = setInterval(() => {
      if (document.visibilityState === 'visible') tai()
    }, chuKyMs)
    const khiHien = () => {
      if (document.visibilityState === 'visible') tai()
    }
    document.addEventListener('visibilitychange', khiHien)
    return () => {
      clearInterval(id)
      document.removeEventListener('visibilitychange', khiHien)
    }
  }, [tai, chuKyMs, bat])
}
