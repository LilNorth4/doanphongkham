import { CloseOutlined, RobotOutlined } from '@ant-design/icons'
import { Drawer } from 'antd'
import { useEffect, useState } from 'react'
import KhungChatTroLy from '@/components/KhungChatTroLy'
import { useManHinhNho } from '@/hooks/manHinh'
import { ngheMoTroLy, type LuotGiaiThich } from '@/lib/troLy'

/**
 * Bong bóng chat trợ lý sức khỏe ở góc phải dưới mọi trang của bệnh nhân. Bấm mở khung chat gọn (máy tính) hoặc toàn màn
 * hình (điện thoại). Khung chat chỉ tải khi mở lần đầu và giữ nguyên khi chuyển trang; nội dung lưu ở máy chủ.
 * Trợ lý chỉ có dạng bong bóng: trang khác mở bằng moTroLy() (VD "Hỏi AI về kết quả này" truyền lần khám cần giải thích).
 * Trang có thanh nút dính đáy màn hình điện thoại (VD đặt lịch), bong bóng tự nâng lên trên thanh đó (.thanh-duoi-mobile).
 */
export default function BongBongTroLy() {
  const nho = useManHinhNho()
  const [mo, setMo] = useState(false)
  const [daMo, setDaMo] = useState(false)
  // Mỗi yêu cầu giải thích một lần khám tạo lại khung chat (khóa mới) để gửi đúng một yêu cầu giải thích
  const [luot, setLuot] = useState<{ khoa: number; giaiThich?: LuotGiaiThich }>({ khoa: 0 })

  useEffect(() => ngheMoTroLy((l) => {
    if (l) setLuot((cu) => ({ khoa: cu.khoa + 1, giaiThich: l }))
    setMo(true)
  }), [])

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

  const khung = daMo && (
    <KhungChatTroLy key={luot.khoa} gon onDong={() => setMo(false)} luotGiaiThich={luot.giaiThich} />
  )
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
