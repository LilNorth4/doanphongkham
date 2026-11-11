import { CloseOutlined, RobotOutlined } from '@ant-design/icons'
import { Drawer } from 'antd'
import { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import KhungChatTroLy from '@/components/KhungChatTroLy'
import { useManHinhNho } from '@/hooks/manHinh'

/**
 * Trang không hiện bong bóng: chỉ chính trang trợ lý (đã là khung chat). Trang có thanh nút dính đáy màn hình điện thoại
 * (VD đặt lịch) vẫn hiện, bong bóng tự nâng lên trên thanh đó (CSS .thanh-duoi-mobile).
 */
const AN_O = ['/tro-ly']

/**
 * Bong bóng chat trợ lý sức khỏe ở góc phải dưới mọi trang của bệnh nhân. Bấm mở khung chat gọn (máy tính) hoặc toàn màn
 * hình (điện thoại). Khung chat chỉ tải khi mở lần đầu và giữ nguyên khi chuyển trang; nội dung lưu ở máy chủ nên khớp với
 * trang /tro-ly.
 */
export default function BongBongTroLy() {
  const nho = useManHinhNho()
  const { pathname } = useLocation()
  const [mo, setMo] = useState(false)
  const [daMo, setDaMo] = useState(false)

  useEffect(() => {
    if (mo) setDaMo(true)
  }, [mo])

  // Phím Esc đóng khung chat trên máy tính
  useEffect(() => {
    if (!mo || nho) return
    const phim = (e: KeyboardEvent) => e.key === 'Escape' && setMo(false)
    window.addEventListener('keydown', phim)
    return () => window.removeEventListener('keydown', phim)
  }, [mo, nho])

  if (AN_O.some((p) => pathname.startsWith(p))) return null

  const khung = daMo && <KhungChatTroLy gon onDong={() => setMo(false)} />
  return (
    <>
      {nho ? (
        <Drawer open={mo} onClose={() => setMo(false)} placement="bottom" size="100%" closable={false}
          styles={{ body: { padding: 0, display: 'flex', flexDirection: 'column' } }}>
          {khung}
        </Drawer>
      ) : (
        <div className={mo ? 'bong-bong-khung mo' : 'bong-bong-khung'} role="dialog" aria-label="Trợ lý sức khỏe"
          aria-hidden={!mo}>
          {khung}
        </div>
      )}
      <button type="button" className={mo ? 'bong-bong-nut mo' : 'bong-bong-nut'} onClick={() => setMo((m) => !m)}
        aria-label={mo ? 'Đóng trợ lý sức khỏe' : 'Mở trợ lý sức khỏe'} aria-expanded={mo}>
        {mo ? <CloseOutlined /> : <RobotOutlined />}
        {!mo && !nho && <span className="bong-bong-chu">Hỏi trợ lý sức khỏe</span>}
      </button>
    </>
  )
}
