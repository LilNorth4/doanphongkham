import { Card } from 'antd'
import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import KhungChatTroLy from '@/components/KhungChatTroLy'

/**
 * UC14.1: trợ lý sức khỏe cho bệnh nhân – mô tả triệu chứng để được gợi ý sơ cứu, bệnh có thể gặp, chuyên khoa nên khám;
 * hỏi về kết quả xét nghiệm của bản thân hoặc người thân đã liên kết. Không thay thế bác sĩ.
 * Cùng khung chat có trong bong bóng chat ở góc màn hình (BongBongTroLy).
 * UC14.2: mở từ hồ sơ sức khỏe với ?luot=..&ma_bn=.. thì trợ lý giải thích kết quả lần khám đó trước.
 */
export default function TroLySucKhoe() {
  const [thamSo] = useSearchParams()
  // Chỉ lấy một lần khi vào trang: tải lại hay đổi hồ sơ không gửi lại yêu cầu giải thích
  const [luot] = useState(() => {
    const maLk = Number(thamSo.get('luot'))
    return maLk ? { maLk, maBn: Number(thamSo.get('ma_bn')) || undefined } : undefined
  })
  return (
    // Khung vừa khít màn hình (trừ thanh đầu trang): ô nhập luôn ở đáy, khỏi phải cuộn cả trang mới gõ được
    <Card className="trang-tro-ly" styles={{ body: { padding: 0 } }}>
      <KhungChatTroLy luotGiaiThich={luot} />
    </Card>
  )
}
