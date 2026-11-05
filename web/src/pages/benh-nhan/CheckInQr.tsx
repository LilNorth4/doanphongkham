import { CheckCircleOutlined, QrcodeOutlined } from '@ant-design/icons'
import { Alert, App, Button, Card, Checkbox, Descriptions, Empty, Flex, Input, Result, Skeleton, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import TheoDoiLuotKham from '@/components/TheoDoiLuotKham'
import { api, LoiApi, type LuotTuCheckIn } from '@/lib/api'

/** Một lịch hẹn hôm nay: xác nhận thông tin hành chính, cập nhật triệu chứng, check-in (hoặc lý do phải ra quầy). */
function TheCheckIn({ lk, ma, onXong }: { lk: LuotTuCheckIn; ma: string; onXong: (so: number) => void }) {
  const { message } = App.useApp()
  const [trieuChung, setTrieuChung] = useState(lk.TrieuChungSoBo ?? '')
  const [khongBhyt, setKhongBhyt] = useState(false)
  const [dangGui, setDangGui] = useState(false)

  const checkIn = async () => {
    setDangGui(true)
    try {
      const kq = await api.tuCheckIn(lk.MaLK, { ma, trieu_chung: trieuChung.trim() || undefined, khong_dung_bhyt: khongBhyt })
      onXong(kq.so_thu_tu)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không check-in được')
    } finally {
      setDangGui(false)
    }
  }

  return (
    <Card size="small" title={<Flex gap={8} wrap align="center">{lk.GioBatDau.slice(0, 5)} · {lk.HoTen}<Tag>{lk.MaLichHen}</Tag></Flex>}>
      <Descriptions size="small" column={1} style={{ marginBottom: 12 }} items={[
        { key: 'bs', label: 'Bác sĩ', children: `${lk.BacSi}${lk.TenCK ? ` · ${lk.TenCK}` : ''} · Phòng ${lk.MaSoPhong}` },
        { key: 'ns', label: 'Ngày sinh', children: lk.NgaySinh ? dayjs(lk.NgaySinh).format('DD/MM/YYYY') : '—' },
        { key: 'sdt', label: 'Điện thoại', children: lk.SDT ?? '—' },
        { key: 'dc', label: 'Địa chỉ', children: lk.DiaChi ?? '—' },
        { key: 'du', label: 'Dị ứng', children: lk.DiUng ?? 'Chưa ghi nhận' },
      ]} />
      {!lk.DuocCheckIn ? <Alert type="warning" showIcon title={lk.LyDo} /> : (
        <Flex vertical gap={10}>
          <Typography.Text type="secondary">Thông tin sai? Vui lòng báo lễ tân tại quầy để sửa trước khi khám.</Typography.Text>
          <Input.TextArea value={trieuChung} onChange={(e) => setTrieuChung(e.target.value)} maxLength={500} showCount
            autoSize={{ minRows: 2, maxRows: 5 }} placeholder="Cập nhật triệu chứng hiện tại (không bắt buộc)" aria-label="Triệu chứng" />
          <Checkbox checked={khongBhyt} onChange={(e) => setKhongBhyt(e.target.checked)}>
            Lần khám này tôi không dùng thẻ BHYT (muốn dùng thẻ BHYT, vui lòng check-in tại quầy)
          </Checkbox>
          <Button type="primary" size="large" icon={<CheckCircleOutlined />} disabled={!khongBhyt} loading={dangGui} onClick={checkIn}>
            Xác nhận check-in
          </Button>
        </Flex>
      )}
    </Card>
  )
}

/**
 * UC6.7: bệnh nhân quét mã QR trên màn hình ở sảnh (UC7.9) bằng điện thoại, mở trang này kèm ?ma=. Hệ thống kiểm tra mã
 * còn hiệu lực và điều kiện BR37, bệnh nhân xác nhận thông tin, cập nhật triệu chứng; xong thì hiện số thứ tự và theo dõi
 * lượt khám (UC6.8).
 */
export default function CheckInQr() {
  const navigate = useNavigate()
  const [thamSo] = useSearchParams()
  const ma = thamSo.get('ma') ?? ''
  const [ds, setDs] = useState<LuotTuCheckIn[] | null>(null)
  const [loi, setLoi] = useState<string | null>(null)
  const [soThuTu, setSoThuTu] = useState<number | null>(null)

  useEffect(() => {
    if (!ma) {
      setLoi('Chưa có mã QR. Hãy quét mã trên màn hình gọi số tại sảnh phòng khám.')
      return
    }
    api.dsTuCheckIn(ma).then(setDs).catch((e) => setLoi(e instanceof LoiApi ? e.message : 'Không kiểm tra được mã QR'))
  }, [ma])

  if (soThuTu != null) {
    return (
      <Card>
        <Result status="success" title={`Check-in thành công · Số thứ tự ${soThuTu}`}
          subTitle="Vui lòng chờ gần phòng khám, hệ thống sẽ báo khi sắp đến lượt."
          extra={<Button onClick={() => navigate('/lich-hen-cua-toi')}>Xem lịch hẹn</Button>} />
        <TheoDoiLuotKham />
      </Card>
    )
  }
  return (
    <Card title={<><QrcodeOutlined /> Check-in bằng mã QR</>} style={{ maxWidth: 640, margin: '0 auto' }}>
      {loi ? <Alert type="error" showIcon title={loi} /> : ds === null ? <Skeleton active /> : ds.length === 0
        ? <Empty description="Bạn không có lịch hẹn nào cần check-in hôm nay" />
        : <Flex vertical gap={12}>{ds.map((lk) => <TheCheckIn key={lk.MaLK} lk={lk} ma={ma} onXong={setSoThuTu} />)}</Flex>}
    </Card>
  )
}
