import { DeleteOutlined, PlusOutlined, WarningOutlined } from '@ant-design/icons'
import { Alert, Button, Card, Col, Form, Input, InputNumber, Row, Select, Typography, type FormInstance } from 'antd'
import type { CanhBaoThuoc, ThuocDanhMuc } from '@/lib/api'
import type { GiaTriForm } from './chung'

/**
 * Phần kê đơn trong form khám (dùng bên trong Form của trang khám). BR35: thuốc trùng dị ứng bắt buộc nhập lý do,
 * trùng hoạt chất chỉ nhắc.
 */
export default function DonThuoc({ form, donDangKe, canhBao, dsThuoc, thuocTheoMa }: {
  form: FormInstance<GiaTriForm>; donDangKe: GiaTriForm['don_thuoc']; canhBao: CanhBaoThuoc[]
  dsThuoc: ThuocDanhMuc[]; thuocTheoMa: Map<number, ThuocDanhMuc>
}) {
  return (
      <Card size="small" title="Đơn thuốc">
        <Form.List name="don_thuoc">
          {(dong, { add, remove }) => (
            <>
              {dong.map(({ key, name }) => {
                const maThuoc = donDangKe?.[name]?.ma_thuoc
                const cbDong = maThuoc ? canhBao.filter((c) => c.ma_thuoc === maThuoc) : []
                const diUng = cbDong.find((c) => c.muc === 'CAO')
                return (
                  <Row key={key} gutter={8} align="top" style={{ borderBottom: '1px dashed #f0f0f0', marginBottom: 8 }}>
                    <Col xs={24} md={8}>
                      <Form.Item name={[name, 'ma_thuoc']} rules={[{ required: true, message: 'Chọn thuốc' }]} style={{ marginBottom: 8 }}>
                        <Select showSearch optionFilterProp="label" placeholder="Chọn thuốc"
                          options={dsThuoc.map((x) => ({
                            value: x.MaThuoc,
                            label: `${x.TenThuoc}${x.HamLuong ? ` ${x.HamLuong}` : ''}${x.HoatChat ? ` (${x.HoatChat})` : ''}`,
                          }))} />
                      </Form.Item>
                    </Col>
                    <Col xs={12} md={4}>
                      <Form.Item noStyle shouldUpdate={(a: GiaTriForm, b: GiaTriForm) =>
                        a.don_thuoc?.[name]?.ma_thuoc !== b.don_thuoc?.[name]?.ma_thuoc}>
                        {() => (
                          <Form.Item name={[name, 'so_luong']} rules={[{ required: true, message: 'Số lượng' }]} style={{ marginBottom: 8 }}>
                            <InputNumber min={1} max={1000} placeholder="SL" style={{ width: '100%' }}
                              suffix={thuocTheoMa.get(form.getFieldValue(['don_thuoc', name, 'ma_thuoc']))?.DonViTinh} />
                          </Form.Item>
                        )}
                      </Form.Item>
                    </Col>
                    <Col xs={12} md={4}>
                      <Form.Item name={[name, 'so_ngay_dung']} style={{ marginBottom: 8 }}>
                        <InputNumber min={1} max={90} placeholder="Số ngày" style={{ width: '100%' }} />
                      </Form.Item>
                    </Col>
                    <Col xs={10} md={3}>
                      <Form.Item name={[name, 'lieu_dung']} style={{ marginBottom: 8 }}><Input placeholder="1 viên/lần" /></Form.Item>
                    </Col>
                    <Col xs={11} md={4}>
                      <Form.Item name={[name, 'cach_dung']} style={{ marginBottom: 8 }}><Input placeholder="Uống sau ăn, sáng-tối" /></Form.Item>
                    </Col>
                    <Col xs={3} md={1}>
                      <Button type="text" danger icon={<DeleteOutlined />} onClick={() => remove(name)} aria-label="Xóa thuốc" />
                    </Col>
                    {cbDong.length > 0 && (
                      <Col xs={24} style={{ marginBottom: 8 }}>
                        {/* BR35: trùng dị ứng phải nhập lý do mới lưu được; trùng hoạt chất chỉ nhắc */}
                        {diUng && (
                          <Alert type="error" showIcon icon={<WarningOutlined />} style={{ marginBottom: 8 }}
                            title={<><Typography.Text strong>Cảnh báo dị ứng: </Typography.Text>{diUng.noi_dung}</>}
                            description={
                              <Form.Item name={[name, 'ly_do_canh_bao']} style={{ marginBottom: 0, marginTop: 8 }}
                                rules={[{ required: true, whitespace: true, message: 'Nhập lý do tiếp tục kê hoặc chọn thuốc khác' }]}>
                                <Input maxLength={255} placeholder="Lý do vẫn kê thuốc này (VD: đã test dị ứng âm tính)" />
                              </Form.Item>
                            } />
                        )}
                        {cbDong.filter((c) => c.muc === 'THUONG').map((c) => (
                          <Alert key={c.noi_dung} type="warning" showIcon style={{ marginBottom: 8 }} title={c.noi_dung} />
                        ))}
                      </Col>
                    )}
                  </Row>
                )
              })}
              <Button type="dashed" icon={<PlusOutlined />} onClick={() => add({ so_luong: 1 })} block>Thêm thuốc</Button>
            </>
          )}
        </Form.List>
      </Card>
  )
}
