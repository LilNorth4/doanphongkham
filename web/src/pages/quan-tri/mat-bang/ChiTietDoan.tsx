import { DeleteOutlined } from '@ant-design/icons'
import { App, Button, Card, Descriptions, InputNumber, Popconfirm, Space, Typography } from 'antd'
import { useState } from 'react'
import { api, type DoanDuong } from '@/lib/api'
import { phutGiay, TEN_DOAN, thoiGianDoan, thongBaoLoi, type DiemCoTang } from './chung'

/** Xem đoạn đường; đoạn đi bộ sửa được độ dài. */
export default function ChiTietDoan({ doan, moiDiem, onXong, onXoa }: {
  doan: DoanDuong; moiDiem: Map<number, DiemCoTang>; onXong: () => void; onXoa: () => void
}) {
  const { message } = App.useApp()
  const [doDai, setDoDai] = useState<number | null>(Number(doan.DoDai))
  const a = moiDiem.get(doan.MaDiemDau)
  const b = moiDiem.get(doan.MaDiemCuoi)
  const luu = async () => {
    try {
      await api.suaDoDai(doan.MaDoan, doDai ?? 0)
      message.success('Đã lưu độ dài')
      onXong()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }
  const xoa = async () => {
    try {
      await api.xoaDoan(doan.MaDoan)
      message.success('Đã xóa đoạn đường')
      onXoa()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }
  return (
    <Card size="small" title="Đoạn đường">
      <Descriptions column={1} size="small">
        <Descriptions.Item label="Từ">{a?.TenDiem} ({a?.TenTang})</Descriptions.Item>
        <Descriptions.Item label="Đến">{b?.TenDiem} ({b?.TenTang})</Descriptions.Item>
        <Descriptions.Item label="Loại">{TEN_DOAN[doan.LoaiDoan]}</Descriptions.Item>
        <Descriptions.Item label="Thời gian đi">{phutGiay(thoiGianDoan(doan))}</Descriptions.Item>
      </Descriptions>
      {doan.LoaiDoan === 'DI_BO' && (
        <Space.Compact style={{ marginBottom: 12 }}>
          <InputNumber min={0} max={99999} step={0.5} value={doDai} onChange={setDoDai} suffix="m" style={{ width: 140 }} />
          <Button onClick={luu}>Lưu độ dài</Button>
        </Space.Compact>
      )}
      {doan.LoaiDoan === 'DI_BO' && (
        <Typography.Paragraph type="secondary" style={{ fontSize: 12 }}>
          Độ dài tự tính theo khoảng cách trên ảnh x tỉ lệ tầng; sửa tay khi đường thực tế dài hơn (VD vòng qua cửa).
          Kéo điểm sẽ tính lại theo tọa độ.
        </Typography.Paragraph>
      )}
      <Popconfirm title="Xóa đoạn đường này?" okText="Xóa" okButtonProps={{ danger: true }} cancelText="Đóng" onConfirm={xoa}>
        <Button danger icon={<DeleteOutlined />}>Xóa đoạn</Button>
      </Popconfirm>
    </Card>
  )
}
