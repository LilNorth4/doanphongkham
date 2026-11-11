import { EyeOutlined, ReloadOutlined, SearchOutlined } from '@ant-design/icons'
import { App, Button, Card, DatePicker, Descriptions, Empty, Flex, Input, Space, Table, Tag, Typography, type TableProps } from 'antd'
import dayjs, { type Dayjs } from 'dayjs'
import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useManHinhNho } from '@/hooks/manHinh'
import { api, LoiApi, type LuotDaKham } from '@/lib/api'
import { TEN_LOAI_DV, TRANG_THAI_PHIEU_CLS, tuoi } from '@/lib/hangSo'
import { dangGhepChu } from '@/lib/boGo'

type KhoangNgay = [Dayjs | null, Dayjs | null] | null

const SO_NGAY_MAC_DINH = 30
const tenGioiTinh = (g: LuotDaKham['GioiTinh']) => (g === 'NAM' ? 'Nam' : g === 'NU' ? 'Nữ' : '—')

/** Đơn thuốc và chỉ định cận lâm sàng của một lượt, hiện khi mở rộng dòng. */
function ChiTietLuot({ lk }: { lk: LuotDaKham }) {
  return (
    <Flex vertical gap={16}>
      <Descriptions size="small" column={{ xs: 1, md: 2 }} bordered items={[
        { key: 'sdt', label: 'Số điện thoại', children: lk.SDT ?? '—' },
        { key: 'dc', label: 'Địa chỉ', children: lk.DiaChi ?? '—' },
        { key: 'du', label: 'Dị ứng', children: lk.DiUng ? <Typography.Text type="danger">{lk.DiUng}</Typography.Text> : 'Không' },
        { key: 'ld', label: 'Lý do khám', children: lk.LyDoKham ?? '—' },
        { key: 'loi', label: 'Lời dặn', children: lk.LoiDan ?? '—' },
        { key: 'tk', label: 'Tái khám', children: lk.NgayTaiKham ? dayjs(lk.NgayTaiKham).format('DD/MM/YYYY') : '—' },
      ]} />
      <div>
        <Typography.Text strong>Đơn thuốc ({lk.DonThuoc.length})</Typography.Text>
        {lk.DonThuoc.length === 0 ? <div><Typography.Text type="secondary">Không kê đơn</Typography.Text></div> : (
          <Table size="small" pagination={false} rowKey={(t) => t.TenThuoc} dataSource={lk.DonThuoc} scroll={{ x: 600 }} columns={[
            { title: 'Thuốc', render: (_, t) => <>{t.TenThuoc}{t.HamLuong && <Typography.Text type="secondary"> {t.HamLuong}</Typography.Text>}</> },
            { title: 'Số lượng', render: (_, t) => `${t.SoLuong} ${t.DonViTinh}` },
            { title: 'Liều dùng', dataIndex: 'LieuDung' },
            { title: 'Cách dùng', dataIndex: 'CachDung' },
            { title: 'Số ngày', dataIndex: 'SoNgayDung' },
          ]} />
        )}
      </div>
      <div>
        <Typography.Text strong>Cận lâm sàng đã chỉ định ({lk.ChiDinh.length})</Typography.Text>
        {lk.ChiDinh.length === 0 ? <div><Typography.Text type="secondary">Không chỉ định</Typography.Text></div> : (
          <Table size="small" pagination={false} rowKey="MaPCD" dataSource={lk.ChiDinh} scroll={{ x: 600 }} columns={[
            { title: 'Dịch vụ', dataIndex: 'TenDV' },
            { title: 'Loại', render: (_, p) => TEN_LOAI_DV[p.LoaiDV] },
            { title: 'Trạng thái', render: (_, p) => <Tag color={TRANG_THAI_PHIEU_CLS[p.TrangThai].mau}>{TRANG_THAI_PHIEU_CLS[p.TrangThai].ten}</Tag> },
            { title: 'Kết luận', dataIndex: 'KetLuan', render: (v: string | null) => v ?? '—' },
          ]} />
        )}
      </div>
    </Flex>
  )
}

/** Bác sĩ xem lại các bệnh nhân mình đã khám xong: thông tin bệnh nhân, chẩn đoán, đơn thuốc, cận lâm sàng. */
export default function LichSuKham() {
  const nho = useManHinhNho()
  const { message } = App.useApp()
  const navigate = useNavigate()
  const [khoang, setKhoang] = useState<KhoangNgay>([dayjs().subtract(SO_NGAY_MAC_DINH, 'day'), dayjs()])
  const [tuKhoa, setTuKhoa] = useState('')
  const [ds, setDs] = useState<LuotDaKham[]>([])
  const [dangTai, setDangTai] = useState(false)

  const tai = useCallback(async (tk: string) => {
    setDangTai(true)
    try {
      setDs(await api.lichSuKham(khoang?.[0]?.format('YYYY-MM-DD'), khoang?.[1]?.format('YYYY-MM-DD'), tk.trim()))
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được lịch sử khám')
    } finally {
      setDangTai(false)
    }
  }, [khoang, message])

  // Đổi khoảng ngày thì tải lại; từ khóa chỉ áp dụng khi bấm tìm
  useEffect(() => { tai(tuKhoa) }, [tai])

  const cot: TableProps<LuotDaKham>['columns'] = [
    { title: 'Ngày khám', dataIndex: 'NgayKham', width: 110, render: (v: string) => dayjs(v).format('DD/MM/YYYY') },
    {
      title: 'Bệnh nhân', width: 220, render: (_, lk) => (
        <div>
          <Typography.Text strong>{lk.HoTen}</Typography.Text>
          <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>
            {tenGioiTinh(lk.GioiTinh)}{lk.NgaySinh && ` · ${tuoi(lk.NgaySinh)} tuổi`}{lk.SDT && ` · ${lk.SDT}`}
          </Typography.Text></div>
        </div>
      ),
    },
    {
      title: 'Chẩn đoán', render: (_, lk) => (
        <span>{lk.MaICD && <Tag>{lk.MaICD}</Tag>}{lk.ChanDoan ?? lk.TenBenh ?? '—'}</span>
      ),
    },
    {
      title: 'Đơn thuốc', width: 220, render: (_, lk) => lk.DonThuoc.length === 0 ? <Typography.Text type="secondary">—</Typography.Text>
        : <Typography.Text ellipsis={{ tooltip: true }} style={{ maxWidth: 200 }}>{lk.DonThuoc.map((t) => t.TenThuoc).join(', ')}</Typography.Text>,
    },
    {
      title: 'Cận lâm sàng', width: 220, render: (_, lk) => lk.ChiDinh.length === 0 ? <Typography.Text type="secondary">—</Typography.Text>
        : <Typography.Text ellipsis={{ tooltip: true }} style={{ maxWidth: 200 }}>{lk.ChiDinh.map((p) => p.TenDV).join(', ')}</Typography.Text>,
    },
    {
      key: 'thao_tac', width: 110, render: (_, lk) => (
        <Button size="small" icon={<EyeOutlined />} onClick={() => navigate(`/bac-si/kham/${lk.MaLK}`)}>Hồ sơ</Button>
      ),
    },
  ]

  return (
    <Card title="Lịch sử khám" extra={<Typography.Text type="secondary">{ds.length} lượt</Typography.Text>}>
      <Flex wrap gap={12} style={{ marginBottom: 16 }}>
        <DatePicker.RangePicker value={khoang} onChange={setKhoang} format="DD/MM/YYYY"
          placeholder={['Từ ngày', 'Đến ngày']} style={{ width: nho ? '100%' : 280 }} />
        <Space.Compact style={{ width: nho ? '100%' : 360 }}>
          <Input allowClear placeholder="Tên, số điện thoại, mã lịch hẹn" value={tuKhoa}
            onChange={(e) => setTuKhoa(e.target.value)} onPressEnter={(e) => { if (!dangGhepChu(e)) tai(tuKhoa) }} />
          <Button type="primary" icon={<SearchOutlined />} onClick={() => tai(tuKhoa)}>Tìm</Button>
        </Space.Compact>
        <Button icon={<ReloadOutlined />} onClick={() => tai(tuKhoa)}>Tải lại</Button>
      </Flex>
      <Table<LuotDaKham> rowKey="MaLK" loading={dangTai} dataSource={ds} columns={cot} scroll={{ x: 1000 }}
        locale={{ emptyText: <Empty description="Chưa có bệnh nhân nào đã khám trong khoảng này" /> }}
        pagination={{ pageSize: 20, showSizeChanger: false }}
        expandable={{ expandedRowRender: (lk) => <ChiTietLuot lk={lk} /> }} />
    </Card>
  )
}
