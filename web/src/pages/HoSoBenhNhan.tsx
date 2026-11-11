import { EditOutlined, HistoryOutlined, IdcardOutlined, PlusOutlined } from '@ant-design/icons'
import { App, Button, Card, Empty, Flex, Form, Input, List, Modal, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { CacTruongThe, theGuiApi, XemThe, type GiaTriThe } from '@/components/TheBhyt'
import { api, LoiApi, type DongHoSoSucKhoe, type HoSo, type TheBHYT } from '@/lib/api'

const ngay = (s?: string | null) => (s ? dayjs(s).format('DD/MM/YYYY') : '—')

/** Dị ứng: bệnh nhân tự ghi; bác sĩ xem lại và bổ sung khi khám. */
export function TheDiUng({ hs, onLuu }: { hs: HoSo; onLuu: (hs: HoSo) => void }) {
  const { message } = App.useApp()
  const [dangSua, setDangSua] = useState(false)
  const [giaTri, setGiaTri] = useState(hs.DiUng ?? '')
  const [dangLuu, setDangLuu] = useState(false)

  const luu = async () => {
    setDangLuu(true)
    try {
      onLuu(await api.capNhatHoSo({ ho_ten: hs.HoTen, di_ung: giaTri.trim() || null }))
      setDangSua(false)
      message.success('Đã cập nhật thông tin dị ứng')
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không lưu được')
    } finally {
      setDangLuu(false)
    }
  }

  const nutSua = !dangSua && (
    <Button type="link" icon={<EditOutlined />} onClick={() => { setGiaTri(hs.DiUng ?? ''); setDangSua(true) }}>Sửa</Button>
  )
  return (
    <Card title="Thông tin y tế" style={{ marginTop: 24 }} extra={nutSua}>
      <Typography.Text type="secondary">Dị ứng (thuốc, thức ăn...)</Typography.Text>
      {dangSua ? (
        <Flex vertical gap={8} style={{ marginTop: 8 }}>
          <Input.TextArea rows={3} maxLength={2000} showCount value={giaTri} autoFocus
            placeholder="VD: dị ứng penicillin, hải sản" onChange={(e) => setGiaTri(e.target.value)} />
          <Flex gap={8} justify="flex-end">
            <Button onClick={() => setDangSua(false)}>Hủy</Button>
            <Button type="primary" loading={dangLuu} onClick={luu}>Lưu</Button>
          </Flex>
        </Flex>
      ) : (
        <Typography.Paragraph style={{ margin: '4px 0 0', whiteSpace: 'pre-line' }}>{hs.DiUng || '—'}</Typography.Paragraph>
      )}
    </Card>
  )
}

/** Thẻ BHYT: bệnh nhân tự nhập thẻ mới, gia hạn hoặc sửa thẻ của mình; lễ tân vẫn đối chiếu khi check-in. */
export function TheBhytCuaToi({ hs, onLuu }: { hs: HoSo; onLuu: (hs: HoSo) => void }) {
  const { message } = App.useApp()
  const [mo, setMo] = useState(false)
  const [dangLuu, setDangLuu] = useState(false)
  const [form] = Form.useForm<GiaTriThe>()

  const moForm = (t?: TheBHYT) => {
    form.resetFields()
    if (t) {
      form.setFieldsValue({
        so_the: t.MaThe, tu_ngay: dayjs(t.NgayBatDau), den_ngay: dayjs(t.NgayHetHan), noi_dkkcb: t.NoiDKKCB ?? undefined,
        ngay_du_5_nam: t.NgayDu5NamLienTuc ? dayjs(t.NgayDu5NamLienTuc) : null,
        mien_cung_chi_tra_tu: t.MienCungChiTraTu ? dayjs(t.MienCungChiTraTu) : null,
      })
    }
    setMo(true)
  }

  const luu = async (v: GiaTriThe) => {
    setDangLuu(true)
    try {
      onLuu(await api.luuTheBhytCuaToi(theGuiApi(v)!))
      setMo(false)
      message.success('Đã lưu thẻ BHYT')
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không lưu được thẻ')
    } finally {
      setDangLuu(false)
    }
  }

  return (
    <Card title={<><IdcardOutlined /> Thẻ bảo hiểm y tế</>} style={{ marginTop: 24 }}
      extra={<Button type="link" icon={<PlusOutlined />} onClick={() => moForm()}>Nhập thẻ mới</Button>}>
      {hs.TheBHYT?.length ? (
        <Flex vertical gap={16}>
          {hs.TheBHYT.map((t) => (
            <div key={t.MaThe}>
              <XemThe the={t} />
              <Button type="link" size="small" icon={<EditOutlined />} style={{ paddingInline: 0 }} onClick={() => moForm(t)}>
                Gia hạn / sửa thẻ này
              </Button>
            </div>
          ))}
        </Flex>
      ) : (
        <Typography.Text type="secondary">Chưa có thẻ BHYT trong hồ sơ.</Typography.Text>
      )}
      <Modal title="Thẻ BHYT" open={mo} onCancel={() => setMo(false)} width={620} destroyOnHidden
        okText="Lưu thẻ" cancelText="Hủy" confirmLoading={dangLuu} onOk={() => form.submit()}>
        <Form form={form} layout="vertical" onFinish={luu} requiredMark="optional">
          <CacTruongThe traCuu={api.traCuuBhytCuaToi} />
        </Form>
      </Modal>
    </Card>
  )
}

/** Lịch sử khám của bản thân: các lượt đã khám, chẩn đoán; bấm để xem chi tiết ở Hồ sơ sức khỏe. */
export function LichSuKham() {
  const [ds, setDs] = useState<DongHoSoSucKhoe[] | null>(null)
  const [loi, setLoi] = useState<string | null>(null)

  useEffect(() => {
    api.hoSoSucKhoe().then(setDs).catch((e) => setLoi(e instanceof LoiApi ? e.message : 'Không tải được lịch sử khám'))
  }, [])

  return (
    <Card title={<><HistoryOutlined /> Lịch sử khám</>} style={{ marginTop: 24 }}
      extra={ds && ds.length > 0 && <Link to="/ho-so-suc-khoe">Xem tất cả</Link>}>
      {loi && <Typography.Text type="danger">{loi}</Typography.Text>}
      {!loi && (
        <List loading={!ds} dataSource={ds ?? []}
          locale={{ emptyText: <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="Chưa có lượt khám nào" /> }}
          pagination={ds && ds.length > 5 ? { pageSize: 5, size: 'small' } : false}
          renderItem={(l) => (
            <List.Item extra={<Link to={`/ho-so-suc-khoe?luot=${l.MaLK}`}>Chi tiết</Link>}>
              <List.Item.Meta
                title={<Flex gap={8} wrap align="center">
                  <span>{ngay(l.NgayKham)}</span>
                  {l.TenCK && <Tag>{l.TenCK}</Tag>}
                </Flex>}
                description={<>
                  <div>Bác sĩ: {l.HocHamHocVi ? `${l.HocHamHocVi} ` : ''}{l.BacSi}</div>
                  <div>Chẩn đoán: {l.TenBenh ? `${l.MaICD ? `${l.MaICD} · ` : ''}${l.TenBenh}` : l.ChanDoan || '—'}</div>
                  {l.NgayTaiKham && <div>Hẹn tái khám: {ngay(l.NgayTaiKham)}</div>}
                </>} />
            </List.Item>
          )} />
      )}
    </Card>
  )
}
