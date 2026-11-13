import { App, AutoComplete, Badge, Button, Form, Modal, Space, Tabs, Tag, Typography, type TableProps } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useState } from 'react'
import BangThichUng from '@/components/BangThichUng'
import { api, LoiApi, type CaLam, type YeuCauDoiCa } from '@/lib/api'
import { CA_LAM, thuNgay, TRANG_THAI_DANG_KY_CA } from '@/lib/hangSo'

const LY_DO_TU_CHOI = [
  'Không còn bác sĩ thay thế trong ca này',
  'Ca mới đã đủ bác sĩ, vui lòng chọn ca khác',
  'Yêu cầu gửi quá sát giờ, vui lòng liên hệ trực tiếp',
]

const moTaCa = (ngay: string, ca: CaLam) => `${CA_LAM[ca].ten} ${thuNgay(ngay)}`

/**
 * UC4.5: quản trị viên duyệt yêu cầu xin nghỉ / đổi ca của bác sĩ. Duyệt thì lịch hẹn của ca chuyển sang bác sĩ khác
 * cùng chuyên khoa (không ai trống thì hủy); đổi ca thì tạo ca mới. onSoCho báo số yêu cầu chờ duyệt cho trang cha.
 */
export default function DuyetYeuCauDoiCa({ onSoCho }: { onSoCho: (so: number) => void }) {
  const { message, modal } = App.useApp()
  const [tab, setTab] = useState('cho')
  const [dsCho, setDsCho] = useState<YeuCauDoiCa[]>([])
  const [dsXong, setDsXong] = useState<YeuCauDoiCa[]>([])
  const [dangTai, setDangTai] = useState(false)
  const [ycTuChoi, setYcTuChoi] = useState<YeuCauDoiCa | null>(null)
  const [dangGui, setDangGui] = useState(false)
  const [formTuChoi] = Form.useForm<{ ly_do: string }>()

  const tai = useCallback(async () => {
    setDangTai(true)
    try {
      const [cho, xong] = await Promise.all([
        api.dsYeuCauDoiCa({ trang_thai: ['CHO_DUYET'] }),
        api.dsYeuCauDoiCa({ trang_thai: ['DA_DUYET', 'TU_CHOI', 'DA_HUY'] }),
      ])
      setDsCho(cho)
      setDsXong(xong)
      const homNay = dayjs().format('YYYY-MM-DD')
      onSoCho(cho.filter((y) => y.NgayLamCu >= homNay).length)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được yêu cầu nghỉ / đổi ca')
    } finally {
      setDangTai(false)
    }
  }, [message, onSoCho])

  useEffect(() => { tai() }, [tai])

  const duyet = (yc: YeuCauDoiCa) => modal.confirm({
    title: yc.Loai === 'NGHI' ? 'Duyệt cho bác sĩ nghỉ ca?' : 'Duyệt đổi ca?',
    content: (
      <>
        <Typography.Paragraph>
          {yc.BacSi}: {moTaCa(yc.NgayLamCu, yc.CaLamCu)}
          {yc.Loai === 'DOI' && yc.NgayLamMoi && yc.CaLamMoi && ` → ${moTaCa(yc.NgayLamMoi, yc.CaLamMoi)}`}
        </Typography.Paragraph>
        {yc.SoLichHen > 0 ? (
          <Typography.Paragraph type="warning" style={{ marginBottom: 0 }}>
            Ca có {yc.SoLichHen} lịch hẹn: hệ thống chuyển sang bác sĩ cùng chuyên khoa còn trống đúng giờ, không ai trống
            thì hủy và báo bệnh nhân.
          </Typography.Paragraph>
        ) : <Typography.Paragraph type="secondary" style={{ marginBottom: 0 }}>Ca chưa có lịch hẹn.</Typography.Paragraph>}
      </>
    ),
    okText: 'Duyệt', cancelText: 'Đóng',
    onOk: async () => {
      try {
        const kq = await api.duyetYeuCauDoiCa(yc.MaYC)
        message.success(`Đã duyệt: chuyển ${kq.so_chuyen} lịch hẹn, hủy ${kq.so_huy} lịch hẹn`)
      } catch (e) {
        message.error(e instanceof LoiApi ? e.message : 'Không duyệt được yêu cầu')
      } finally {
        tai()
      }
    },
  })

  const tuChoi = async (v: { ly_do: string }) => {
    if (!ycTuChoi) return
    setDangGui(true)
    try {
      await api.tuChoiYeuCauDoiCa(ycTuChoi.MaYC, v.ly_do.trim())
      message.success('Đã từ chối yêu cầu')
      setYcTuChoi(null)
      tai()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không từ chối được yêu cầu')
    } finally {
      setDangGui(false)
    }
  }

  const cot = (choDuyet: boolean): TableProps<YeuCauDoiCa>['columns'] => [
    {
      title: 'Bác sĩ', key: 'bs', render: (_, y) => (
        <div>
          <Typography.Text strong>{y.BacSi}</Typography.Text>
          <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{y.TenCK ?? '—'}</Typography.Text></div>
        </div>
      ),
    },
    {
      title: 'Yêu cầu', key: 'yc', render: (_, y) => (
        <div>
          <Tag color={y.Loai === 'NGHI' ? 'red' : 'blue'}>{y.Loai === 'NGHI' ? 'Xin nghỉ' : 'Xin đổi'}</Tag>
          {moTaCa(y.NgayLamCu, y.CaLamCu)} · {y.PhongCu}
          {y.Loai === 'DOI' && y.NgayLamMoi && y.CaLamMoi && (
            <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>sang {moTaCa(y.NgayLamMoi, y.CaLamMoi)}</Typography.Text></div>
          )}
        </div>
      ),
    },
    { title: 'Lý do', dataIndex: 'LyDo' },
    ...(choDuyet ? [
      {
        title: 'Lịch hẹn', key: 'lich',
        render: (_: unknown, y: YeuCauDoiCa) => y.SoLichHen > 0 ? <Tag color="blue">{y.SoLichHen}</Tag> : '—',
      },
      { title: 'Gửi lúc', key: 'gui', render: (_: unknown, y: YeuCauDoiCa) => dayjs(y.NgayTao).format('HH:mm DD/MM/YYYY') },
      {
        title: 'Thao tác', key: 'tac', fixed: 'right' as const, render: (_: unknown, y: YeuCauDoiCa) => (
          <Space>
            <Button size="small" type="primary" onClick={() => duyet(y)}>Duyệt</Button>
            <Button size="small" danger onClick={() => { formTuChoi.resetFields(); setYcTuChoi(y) }}>Từ chối</Button>
          </Space>
        ),
      },
    ] : [
      {
        title: 'Trạng thái', key: 'tt',
        render: (_: unknown, y: YeuCauDoiCa) => <Tag color={TRANG_THAI_DANG_KY_CA[y.TrangThai].mau}>{TRANG_THAI_DANG_KY_CA[y.TrangThai].ten}</Tag>,
      },
      {
        title: 'Kết quả', key: 'kq', render: (_: unknown, y: YeuCauDoiCa) => (
          <div>
            {y.TrangThai === 'TU_CHOI' ? <Typography.Text type="danger">{y.LyDoTuChoi}</Typography.Text> : (y.KetQua ?? '—')}
            {y.NguoiDuyet && <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>
              {y.NguoiDuyet}{y.NgayDuyet && ` · ${dayjs(y.NgayDuyet).format('HH:mm DD/MM/YYYY')}`}
            </Typography.Text></div>}
          </div>
        ),
      },
    ]),
  ]

  return (
    <>
      <Tabs activeKey={tab} onChange={setTab} items={[
        {
          key: 'cho', label: <Badge count={dsCho.length} offset={[10, -2]} size="small">Chờ duyệt</Badge>,
          children: (
            <BangThichUng soCotTieuDe={2} rowKey="MaYC" columns={cot(true)} dataSource={dsCho} loading={dangTai}
              size="middle" pagination={{ pageSize: 20, hideOnSinglePage: true }} scroll={{ x: 'max-content' }}
              locale={{ emptyText: 'Không có yêu cầu nào chờ duyệt' }} />
          ),
        },
        {
          key: 'xong', label: 'Đã xử lý',
          children: (
            <BangThichUng soCotTieuDe={2} rowKey="MaYC" columns={cot(false)} dataSource={dsXong} loading={dangTai}
              size="middle" pagination={{ pageSize: 20, hideOnSinglePage: true }} scroll={{ x: 'max-content' }}
              locale={{ emptyText: 'Chưa có yêu cầu nào' }} />
          ),
        },
      ]} />
      <Modal title="Từ chối yêu cầu" open={!!ycTuChoi} onCancel={() => setYcTuChoi(null)} okText="Từ chối"
        cancelText="Đóng" okButtonProps={{ danger: true, loading: dangGui }} onOk={() => formTuChoi.submit()}>
        {ycTuChoi && (
          <Typography.Paragraph>
            {ycTuChoi.BacSi} · {moTaCa(ycTuChoi.NgayLamCu, ycTuChoi.CaLamCu)}. Ca giữ nguyên, bác sĩ nhận được lý do.
          </Typography.Paragraph>
        )}
        <Form form={formTuChoi} layout="vertical" onFinish={tuChoi}>
          <Form.Item name="ly_do" label="Lý do" rules={[{ required: true, whitespace: true, message: 'Nhập lý do' }, { max: 255 }]}>
            <AutoComplete options={LY_DO_TU_CHOI.map((l) => ({ value: l }))} placeholder="Chọn hoặc nhập lý do" />
          </Form.Item>
        </Form>
      </Modal>
    </>
  )
}
