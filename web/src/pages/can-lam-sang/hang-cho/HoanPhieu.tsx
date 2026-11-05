import { App, Form, Input, Modal, Radio, Typography } from 'antd'
import { useState } from 'react'
import { api, LoiApi, type PhieuChoCls } from '@/lib/api'

const LY_DO_HOAN = ['Bệnh nhân không có mặt khi gọi', 'Bệnh nhân chưa nhịn ăn', 'Bệnh nhân chưa ký cam kết', 'Khác']

/** Hoãn phiếu (bệnh nhân vắng, chưa nhịn ăn...): phiếu quay lại hàng chờ, có ghi lý do. */
export default function HoanPhieu({ p, onDong, onXong }: { p: PhieuChoCls; onDong: () => void; onXong: () => void }) {
  const { message } = App.useApp()
  const [form] = Form.useForm<{ ly_do: string; khac?: string }>()
  const [dangGui, setDangGui] = useState(false)
  const lyDo = Form.useWatch('ly_do', form)

  const gui = async (v: { ly_do: string; khac?: string }) => {
    setDangGui(true)
    try {
      await api.hoanCls(p.MaPCD, v.ly_do === 'Khác' ? v.khac!.trim() : v.ly_do)
      message.success(`Đã hoãn, ${p.HoTen} về cuối hàng chờ`)
      onXong()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không hoãn được phiếu')
    } finally {
      setDangGui(false)
    }
  }

  return (
    <Modal open title={`Hoãn ${p.TenDV} · ${p.HoTen}`} onCancel={onDong} okText="Hoãn" cancelText="Đóng"
      confirmLoading={dangGui} onOk={() => form.submit()}>
      <Typography.Paragraph type="secondary">Phiếu về cuối hàng chờ của phòng; bệnh nhân và bác sĩ điều trị thấy lý do.</Typography.Paragraph>
      <Form form={form} layout="vertical" onFinish={gui} initialValues={{ ly_do: LY_DO_HOAN[0] }}>
        <Form.Item name="ly_do">
          <Radio.Group options={LY_DO_HOAN} style={{ display: 'flex', flexDirection: 'column', gap: 8 }} />
        </Form.Item>
        {lyDo === 'Khác' && (
          <Form.Item name="khac" rules={[{ required: true, whitespace: true, message: 'Vui lòng nhập lý do' }]}>
            <Input maxLength={255} placeholder="Lý do hoãn" autoFocus />
          </Form.Item>
        )}
      </Form>
    </Modal>
  )
}
