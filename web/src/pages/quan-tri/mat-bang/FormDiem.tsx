import { Flex, Form, Input, InputNumber, Select } from 'antd'
import type { PhongQuanLy } from '@/lib/api'
import { TEN_LOAI_DIEM } from '@/lib/hangSo'
import type { GiaTriDiem } from './chung'

/** Form thêm / sửa điểm nút: loại điểm, phòng (với cửa phòng), tên, tọa độ. */
export default function FormDiem({ form, onFinish, dsPhong }: {
  form: ReturnType<typeof Form.useForm<GiaTriDiem>>[0]; onFinish: (v: GiaTriDiem) => void; dsPhong: PhongQuanLy[]
}) {
  const loai = Form.useWatch('loai_diem', form)
  return (
    <Form form={form} layout="vertical" onFinish={onFinish}>
      <Form.Item name="loai_diem" label="Loại điểm" rules={[{ required: true }]}>
        <Select options={Object.entries(TEN_LOAI_DIEM).map(([value, l]) => ({ value, label: l.ten }))} />
      </Form.Item>
      {loai === 'PHONG' && (
        <Form.Item name="ma_phong" label="Phòng" rules={[{ required: true, message: 'Chọn phòng' }]}
          extra={dsPhong.length === 0 ? 'Mọi phòng của tầng đã có điểm trên sơ đồ' : undefined}>
          <Select options={dsPhong.map((p) => ({ value: p.MaPhong, label: `${p.MaSoPhong} – ${p.TenPhong}` }))} />
        </Form.Item>
      )}
      <Form.Item name="ten_diem" label="Tên điểm" extra={loai === 'PHONG' ? 'Để trống sẽ đặt là "Cửa <mã phòng>"' : undefined}
        rules={[{ required: loai !== 'PHONG', whitespace: true, message: 'Nhập tên điểm' }]}>
        <Input maxLength={100} />
      </Form.Item>
      <Flex gap={12}>
        <Form.Item name="x" label="X" rules={[{ required: true }]}><InputNumber min={0} max={10000} /></Form.Item>
        <Form.Item name="y" label="Y" rules={[{ required: true }]}><InputNumber min={0} max={10000} /></Form.Item>
      </Flex>
    </Form>
  )
}
