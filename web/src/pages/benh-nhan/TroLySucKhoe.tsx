import { useEffect, useRef } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { moTroLy } from '@/lib/troLy'

/**
 * UC14.1: trợ lý sức khỏe chỉ có dạng bong bóng chat ở góc màn hình (BongBongTroLy). Đường dẫn /tro-ly cũ (liên kết đã lưu,
 * thông báo) chuyển về trang chủ rồi mở bong bóng.
 * UC14.2: /tro-ly?luot=..&ma_bn=.. thì trợ lý giải thích kết quả lần khám đó ngay khi mở.
 */
export default function TroLySucKhoe() {
  const [thamSo] = useSearchParams()
  const navigate = useNavigate()
  const daMo = useRef(false)

  useEffect(() => {
    if (daMo.current) return   // StrictMode chạy effect hai lần: chỉ mở một lần
    daMo.current = true
    const maLk = Number(thamSo.get('luot'))
    const luot = maLk ? { maLk, maBn: Number(thamSo.get('ma_bn')) || undefined } : undefined
    navigate('/', { replace: true })
    // Đợi bong bóng (nằm trong AppLayout) đăng ký nghe xong rồi mới gửi yêu cầu mở
    setTimeout(() => moTroLy(luot), 0)
  }, [thamSo, navigate])

  return null
}
