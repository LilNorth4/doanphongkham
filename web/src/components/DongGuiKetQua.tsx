import { CheckCircleOutlined, ClockCircleOutlined } from '@ant-design/icons'
import { Flex, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import type { GuiKetQuaCls } from '@/lib/api'

/**
 * Một lần phòng cận lâm sàng gửi kết quả cho bác sĩ chỉ định: lời nhắn, khẩn, đã xem hay chưa.
 * phia 'cls': phòng cận lâm sàng xem bác sĩ đã đọc chưa; 'bac-si': bác sĩ thấy lời nhắn mới.
 */
export default function DongGuiKetQua({ g, phia }: { g: GuiKetQuaCls; phia: 'cls' | 'bac-si' }) {
  const khan = !!g.KhanCap
  const nguoi = phia === 'cls' ? `Gửi ${g.BacSiNhan}` : g.NguoiGui
  return (
    <Flex vertical gap={2} style={{ borderLeft: `3px solid ${khan ? '#ff4d4f' : '#d9d9d9'}`, paddingLeft: 10 }}>
      <Flex gap={6} wrap align="center">
        {khan && <Tag color="red">Khẩn</Tag>}
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          {nguoi} · {dayjs(g.ThoiDiemGui).format('HH:mm DD/MM')}
        </Typography.Text>
        {g.ThoiDiemXem
          ? <Tag icon={<CheckCircleOutlined />} color="success">Đã xem {dayjs(g.ThoiDiemXem).format('HH:mm')}</Tag>
          : (
            <Tag icon={<ClockCircleOutlined />} color={phia === 'bac-si' ? 'processing' : 'default'}>
              {phia === 'bac-si' ? 'Mới' : 'Chưa xem'}
            </Tag>
          )}
      </Flex>
      {g.LoiNhan
        ? <Typography.Text style={{ whiteSpace: 'pre-line' }}>{g.LoiNhan}</Typography.Text>
        : <Typography.Text type="secondary">Gửi kết quả (không kèm lời nhắn)</Typography.Text>}
    </Flex>
  )
}
