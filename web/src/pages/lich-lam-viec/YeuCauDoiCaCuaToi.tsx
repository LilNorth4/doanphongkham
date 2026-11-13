import { ReloadOutlined, SwapOutlined } from '@ant-design/icons'
import { Alert, App, Button, Card, Flex, Form, Input, Modal, Radio, Space, Tag, Typography, type TableProps } from 'antd'
import dayjs, { type Dayjs } from 'dayjs'
import { useCallback, useEffect, useMemo, useState } from 'react'
import BangThichUng from '@/components/BangThichUng'
import ONhapNgay from '@/components/ONhapNgay'
import { api, LoiApi, type CaLam, type CaLamViec, type LoaiYeuCauDoiCa, type YeuCauDoiCa } from '@/lib/api'
import { usePhien } from '@/lib/auth'
import { CA_LAM, DS_CA_LAM, thuNgay, TRANG_THAI_DANG_KY_CA } from '@/lib/hangSo'

/** Xem trước bao nhiêu ngày (khớp giới hạn 62 ngày của lịch làm việc). */
const SO_NGAY_XEM = 62

interface FormYeuCau { loai: LoaiYeuCauDoiCa; ngay_moi?: Dayjs; ca_moi?: CaLam; ly_do: string }

const batDauCa = (ngay: string, ca: CaLam) => dayjs(`${ngay} ${CA_LAM[ca].batDau}`)
const moTaCa = (ngay: string, ca: CaLam) => `${CA_LAM[ca].ten} ${thuNgay(ngay)}`

/** UC4.5: bác sĩ (khám bệnh, cận lâm sàng) xin nghỉ hoặc đổi ca đã xếp, theo dõi kết quả duyệt và rút yêu cầu. */
export default function YeuCauDoiCaCuaToi() {
  const { message, modal } = App.useApp()
  const { nguoiDung } = usePhien()
  const [dsCa, setDsCa] = useState<CaLamViec[]>([])
  const [dsYc, setDsYc] = useState<YeuCauDoiCa[]>([])
  const [dangTai, setDangTai] = useState(false)
  const [caChon, setCaChon] = useState<CaLamViec | null>(null)
  const [dangGui, setDangGui] = useState(false)
  const [form] = Form.useForm<FormYeuCau>()
  const loai = Form.useWatch('loai', form)

  const tai = useCallback(async () => {
    if (!nguoiDung?.MaNV) return
    setDangTai(true)
    try {
      const [ca, yc] = await Promise.all([
        api.dsCa({ tu_ngay: dayjs().format('YYYY-MM-DD'), den_ngay: dayjs().add(SO_NGAY_XEM, 'day').format('YYYY-MM-DD'),
          ma_bs: nguoiDung.MaNV }),
        api.yeuCauDoiCaCuaToi(),
      ])
      setDsCa(ca.filter((c) => batDauCa(c.NgayLam, c.CaLam).isAfter(dayjs())))
      setDsYc(yc)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được lịch làm việc')
    } finally {
      setDangTai(false)
    }
  }, [message, nguoiDung?.MaNV])

  useEffect(() => { tai() }, [tai])

  // Ca đang có yêu cầu chờ duyệt: không gửi thêm
  const caDangCho = useMemo(() => new Set(dsYc.filter((y) => y.TrangThai === 'CHO_DUYET').map((y) => y.MaCa)), [dsYc])

  const moForm = (ca: CaLamViec, l: LoaiYeuCauDoiCa) => {
    form.resetFields()
    form.setFieldsValue({ loai: l, ca_moi: ca.CaLam })
    setCaChon(ca)
  }

  const gui = async (v: FormYeuCau) => {
    if (!caChon) return
    setDangGui(true)
    try {
      await api.guiYeuCauDoiCa({
        ma_ca: caChon.MaCa, loai: v.loai, ly_do: v.ly_do.trim(),
        ...(v.loai === 'DOI' ? { ngay_moi: v.ngay_moi?.format('YYYY-MM-DD'), ca_moi: v.ca_moi } : {}),
      })
      message.success('Đã gửi yêu cầu, chờ quản trị viên duyệt')
      setCaChon(null)
      tai()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không gửi được yêu cầu')
    } finally {
      setDangGui(false)
    }
  }

  const rut = (yc: YeuCauDoiCa) => modal.confirm({
    title: 'Rút yêu cầu?', content: moTaCa(yc.NgayLamCu, yc.CaLamCu), okText: 'Rút yêu cầu', cancelText: 'Đóng',
    okButtonProps: { danger: true },
    onOk: async () => {
      try {
        await api.rutYeuCauDoiCa(yc.MaYC)
        message.success('Đã rút yêu cầu')
      } catch (e) {
        message.error(e instanceof LoiApi ? e.message : 'Không rút được yêu cầu')
      } finally {
        tai()
      }
    },
  })

  const laCaTruc = (ca: CaLamViec) => ca.LoaiPhong !== 'KHAM_BENH'

  const cotCa: TableProps<CaLamViec>['columns'] = [
    {
      title: 'Ca', key: 'ca', render: (_, c) => (
        <div>
          <Typography.Text strong>{CA_LAM[c.CaLam].ten}</Typography.Text>
          <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{thuNgay(c.NgayLam)}</Typography.Text></div>
        </div>
      ),
    },
    { title: 'Phòng', key: 'phong', render: (_, c) => `${c.MaSoPhong} – ${c.TenPhong}` },
    {
      title: 'Lịch hẹn', key: 'lich', render: (_, c) => laCaTruc(c) ? <Tag>Ca trực</Tag>
        : c.SoDaDat > 0 ? <Tag color="blue">{c.SoDaDat} lịch hẹn</Tag> : <Typography.Text type="secondary">Chưa có</Typography.Text>,
    },
    {
      title: 'Thao tác', key: 'tac', fixed: 'right', render: (_, c) => caDangCho.has(c.MaCa)
        ? <Tag color="gold">Đang chờ duyệt</Tag>
        : (
          <Space>
            <Button size="small" danger onClick={() => moForm(c, 'NGHI')}>Xin nghỉ</Button>
            <Button size="small" icon={<SwapOutlined />} onClick={() => moForm(c, 'DOI')}>Xin đổi</Button>
          </Space>
        ),
    },
  ]

  const cotYc: TableProps<YeuCauDoiCa>['columns'] = [
    {
      title: 'Yêu cầu', key: 'yc', render: (_, y) => (
        <div>
          <Tag color={y.Loai === 'NGHI' ? 'red' : 'blue'}>{y.Loai === 'NGHI' ? 'Xin nghỉ' : 'Xin đổi'}</Tag>
          <Typography.Text strong>{moTaCa(y.NgayLamCu, y.CaLamCu)}</Typography.Text>
          {y.Loai === 'DOI' && y.NgayLamMoi && y.CaLamMoi && (
            <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>
              sang {moTaCa(y.NgayLamMoi, y.CaLamMoi)}
            </Typography.Text></div>
          )}
        </div>
      ),
    },
    { title: 'Lý do', dataIndex: 'LyDo', responsive: ['md'] },
    {
      title: 'Trạng thái', key: 'tt',
      render: (_, y) => <Tag color={TRANG_THAI_DANG_KY_CA[y.TrangThai].mau}>{TRANG_THAI_DANG_KY_CA[y.TrangThai].ten}</Tag>,
    },
    {
      title: 'Kết quả', key: 'kq', render: (_, y) => y.TrangThai === 'DA_DUYET' ? y.KetQua
        : y.TrangThai === 'TU_CHOI' ? <Typography.Text type="danger">{y.LyDoTuChoi}</Typography.Text>
          : <Typography.Text type="secondary">—</Typography.Text>,
    },
    {
      title: 'Thao tác', key: 'tac', fixed: 'right',
      render: (_, y) => y.TrangThai === 'CHO_DUYET' ? <Button size="small" danger onClick={() => rut(y)}>Rút</Button> : null,
    },
  ]

  return (
    <Flex vertical gap={16}>
      <Card size="small" title="Ca sắp tới của tôi"
        extra={<Button icon={<ReloadOutlined />} onClick={tai} loading={dangTai} aria-label="Làm mới" />}>
        <BangThichUng rowKey="MaCa" columns={cotCa} dataSource={dsCa} loading={dangTai} size="middle"
          pagination={{ pageSize: 10, hideOnSinglePage: true }} scroll={{ x: 'max-content' }}
          locale={{ emptyText: `Không có ca nào trong ${SO_NGAY_XEM} ngày tới` }} />
      </Card>
      <Card size="small" title="Yêu cầu nghỉ / đổi ca của tôi">
        <BangThichUng rowKey="MaYC" columns={cotYc} dataSource={dsYc} loading={dangTai} size="middle"
          pagination={{ pageSize: 10, hideOnSinglePage: true }} scroll={{ x: 'max-content' }}
          locale={{ emptyText: 'Chưa có yêu cầu nào' }} />
      </Card>

      <Modal title={loai === 'DOI' ? 'Xin đổi ca' : 'Xin nghỉ ca'} open={!!caChon} onCancel={() => setCaChon(null)}
        okText="Gửi yêu cầu" cancelText="Đóng" okButtonProps={{ loading: dangGui }} onOk={() => form.submit()} destroyOnHidden>
        {caChon && (
          <Typography.Paragraph>
<b>{moTaCa(caChon.NgayLam, caChon.CaLam)}</b> · phòng {caChon.MaSoPhong}
          </Typography.Paragraph>
        )}
        {caChon && !laCaTruc(caChon) && caChon.SoDaDat > 0 && (
          <Alert type="info" showIcon style={{ marginBottom: 12 }}
            title={`Ca có ${caChon.SoDaDat} lịch hẹn`}
            description="Khi được duyệt, lịch hẹn chuyển sang bác sĩ khác cùng chuyên khoa còn trống đúng giờ; không ai trống thì lịch bị hủy và bệnh nhân được báo đặt lại." />
        )}
        <Form form={form} layout="vertical" requiredMark={false} onFinish={gui}>
          <Form.Item name="loai">
            <Radio.Group optionType="button" buttonStyle="solid"
              options={[{ value: 'NGHI', label: 'Xin nghỉ' }, { value: 'DOI', label: 'Đổi sang ca khác' }]} />
          </Form.Item>
          {loai === 'DOI' && (
            <Flex gap={12} wrap>
              <Form.Item name="ngay_moi" label="Ngày mới" style={{ flex: '1 1 200px' }}
                rules={[{ required: true, message: 'Chọn ngày' }]}>
                <ONhapNgay choGoThieuNam format="dd, DD/MM/YYYY" style={{ width: '100%' }} placeholder="Chọn ngày"
                  disabledDate={(d) => d.isBefore(dayjs(), 'day') || d.isAfter(dayjs().add(SO_NGAY_XEM, 'day')) || d.day() === 0} />
              </Form.Item>
              <Form.Item name="ca_moi" label="Ca mới" rules={[{ required: true, message: 'Chọn ca' }]}>
                <Radio.Group optionType="button" options={DS_CA_LAM.map((c) => ({ value: c, label: CA_LAM[c].ten }))} />
              </Form.Item>
            </Flex>
          )}
          <Form.Item name="ly_do" label="Lý do" rules={[{ required: true, whitespace: true, message: 'Nhập lý do' }, { max: 255 }]}>
            <Input.TextArea rows={2} placeholder="VD: đi hội thảo, việc gia đình, ốm..." />
          </Form.Item>
        </Form>
      </Modal>
    </Flex>
  )
}
