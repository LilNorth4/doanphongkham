import { SendOutlined } from '@ant-design/icons'
import { App, Button, Checkbox, Flex, Form, Input, Modal, Typography } from 'antd'
import { useState } from 'react'
import DongGuiKetQua from '@/components/DongGuiKetQua'
import { api, LoiApi, type ChiTietPhieuCls } from '@/lib/api'

/** Phòng cận lâm sàng: các lần đã gửi kết quả cho bác sĩ chỉ định và nút gửi thêm kèm lời nhắn. */
export default function GuiBacSi({ p, onDaGui }: { p: ChiTietPhieuCls; onDaGui: () => void }) {
  const { message } = App.useApp()
  const [mo, setMo] = useState(false)
  const [dangGui, setDangGui] = useState(false)
  const [form] = Form.useForm<{ loi_nhan: string; khan_cap?: boolean }>()

  const gui = async (v: { loi_nhan: string; khan_cap?: boolean }) => {
    setDangGui(true)
    try {
      await api.guiBacSiCls(p.MaPCD, { loi_nhan: v.loi_nhan.trim(), khan_cap: !!v.khan_cap })
      message.success(`Đã gửi kết quả cho ${p.BacSiChiDinh}`)
      setMo(false)
      form.resetFields()
      onDaGui()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không gửi được')
    } finally {
      setDangGui(false)
    }
  }

  return (
    <div>
      <Flex justify="space-between" align="center" gap={8} wrap style={{ marginBottom: 8 }}>
        <Typography.Title level={5} style={{ margin: 0 }}>Gửi bác sĩ chỉ định</Typography.Title>
        {p.TrangThai === 'CO_KET_QUA' && (
          <Button icon={<SendOutlined />} onClick={() => setMo(true)}>Gửi cho {p.BacSiChiDinh}</Button>
        )}
      </Flex>
      {p.DaGui.length === 0
        ? <Typography.Text type="secondary">Chưa gửi</Typography.Text>
        : <Flex vertical gap={10}>{p.DaGui.map((g) => <DongGuiKetQua key={g.MaGui} g={g} phia="cls" />)}</Flex>}

      <Modal title={`Gửi kết quả ${p.TenDV} cho ${p.BacSiChiDinh}`} open={mo} onCancel={() => setMo(false)}
        okText="Gửi" okButtonProps={{ icon: <SendOutlined /> }} confirmLoading={dangGui} onOk={() => form.submit()}
        destroyOnHidden>
        <Form form={form} layout="vertical" onFinish={gui} preserve={false}>
          <Typography.Paragraph type="secondary">
            Bác sĩ nhận thông báo kèm kết quả và ảnh / PDF đã tải lên; bấm vào thông báo mở thẳng lượt khám.
          </Typography.Paragraph>
          <Form.Item name="loi_nhan" label="Lời nhắn"
            rules={[{ required: true, whitespace: true, message: 'Vui lòng nhập lời nhắn' }]}>
            <Input.TextArea autoSize={{ minRows: 3, maxRows: 8 }} maxLength={1000} showCount
              placeholder="VD: Hình ảnh nghi tổn thương thùy dưới phổi phải, đề nghị chụp CT ngực" />
          </Form.Item>
          <Form.Item name="khan_cap" valuePropName="checked" style={{ marginBottom: 0 }}>
            <Checkbox>Khẩn – cần bác sĩ xem ngay</Checkbox>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
