import { ReloadOutlined, SendOutlined } from '@ant-design/icons'
import { Alert, Button, Card, Flex, Input, Result, Segmented, Typography, theme } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useRef, useState } from 'react'
import { api, LoiApi, type KenhNhanTin, type TinNhan } from '@/lib/api'

const KHOA_MA = 'phongkham.nhan-tin-thu'

/** Mã người dùng nền tảng giả lập (như PSID Messenger / user id Zalo), giữ qua các lần mở trang để tiếp tục hội thoại. */
function maNguoiDung(moi = false) {
  try {
    const cu = localStorage.getItem(KHOA_MA)
    if (cu && !moi) return cu
    const ma = 'thu-' + Math.random().toString(36).slice(2, 10)
    localStorage.setItem(KHOA_MA, ma)
    return ma
  } catch {
    return 'thu-' + Math.random().toString(36).slice(2, 10)
  }
}

/**
 * Chế độ thử (CHE_DO_THU=1): đóng vai khách nhắn tin đặt lịch qua Zalo / Messenger (UC13.11) khi chưa kết nối
 * tài khoản Zalo OA / trang Facebook thật. Tin nhắn đi vào hộp thư đặt lịch của lễ tân.
 */
export default function NhanTinThu() {
  const { token } = theme.useToken()
  const [batThu, setBatThu] = useState<boolean | null>(null)
  const [kenh, setKenh] = useState<KenhNhanTin>('ZALO')
  const [ma, setMa] = useState(() => maNguoiDung())
  const [ten, setTen] = useState('Khách nhắn thử')
  const [ds, setDs] = useState<TinNhan[]>([])
  const [noiDung, setNoiDung] = useState('')
  const [dangGui, setDangGui] = useState(false)
  const [loi, setLoi] = useState<string | null>(null)
  const cuoi = useRef<HTMLDivElement>(null)

  useEffect(() => { api.cauHinh().then((c) => setBatThu(c.che_do_thu)).catch(() => setBatThu(false)) }, [])
  const tai = useCallback(() => { api.hoiThoaiThu(kenh, ma).then(setDs).catch(() => {}) }, [kenh, ma])
  useEffect(() => {
    if (!batThu) return
    tai()
    // Lễ tân trả lời / đặt lịch ở hộp thư: tự tải để thấy tin nhắn mới
    const id = setInterval(tai, 5_000)
    return () => clearInterval(id)
  }, [batThu, tai])
  useEffect(() => { cuoi.current?.scrollIntoView({ block: 'nearest' }) }, [ds.length])

  const gui = async () => {
    if (!noiDung.trim()) return
    setDangGui(true)
    setLoi(null)
    try {
      await api.nhanTinThu({ kenh, ma_nguoi_dung: ma, ten_hien_thi: ten.trim() || undefined, noi_dung: noiDung.trim() })
      setNoiDung('')
      tai()
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Không gửi được tin nhắn')
    } finally {
      setDangGui(false)
    }
  }

  if (batThu === false) {
    return <Result status="404" title="Chỉ dùng ở chế độ thử" subTitle="Bật CHE_DO_THU=1 trong .env để nhắn tin thử." />
  }

  return (
    <Flex justify="center" style={{ padding: 16, minHeight: '100vh', background: token.colorBgLayout }}>
      <Card style={{ width: '100%', maxWidth: 480 }} title="Nhắn tin thử với Phòng khám Việt Bắc"
        extra={<Button size="small" icon={<ReloadOutlined />} onClick={() => { setMa(maNguoiDung(true)); setDs([]) }}>Khách mới</Button>}>
        <Flex vertical gap={12}>
          <Alert type="info" showIcon title="Đóng vai khách nhắn qua Zalo / Messenger. Lễ tân xử lý ở trang Hộp thư đặt lịch."
            description="Ví dụ: Tôi là Nguyễn Văn An, sđt 0912345678, muốn khám nhi cho con ngày mai, bé sốt 2 ngày." />
          <Flex gap={8} wrap>
            <Segmented<KenhNhanTin> value={kenh} onChange={setKenh} options={[{ value: 'ZALO', label: 'Zalo' }, { value: 'MESSENGER', label: 'Messenger' }]} />
            <Input style={{ flex: 1, minWidth: 160 }} value={ten} onChange={(e) => setTen(e.target.value)} maxLength={100} placeholder="Tên hiển thị" />
          </Flex>
          <div style={{ border: `1px solid ${token.colorBorderSecondary}`, borderRadius: 8, padding: 12, height: 380, overflowY: 'auto', background: token.colorFillQuaternary }}>
            {ds.length === 0 && <Typography.Text type="secondary">Chưa có tin nhắn</Typography.Text>}
            <Flex vertical gap={8}>
              {ds.map((t) => {
                const minh = t.NguoiGui === 'NGUOI_DUNG'
                return (
                  <Flex key={t.MaTN} justify={minh ? 'flex-end' : 'flex-start'}>
                    <div style={{
                      maxWidth: '80%', padding: '6px 10px', borderRadius: 10, whiteSpace: 'pre-wrap',
                      background: minh ? token.colorPrimary : token.colorBgContainer, color: minh ? '#fff' : undefined,
                      border: minh ? undefined : `1px solid ${token.colorBorderSecondary}`,
                    }}>
                      {!minh && <div style={{ fontSize: 11, opacity: 0.7 }}>{t.NguoiGui === 'LE_TAN' ? 'Lễ tân' : 'Phòng khám'} · {dayjs(t.ThoiGian).format('HH:mm')}</div>}
                      {t.NoiDung}
                    </div>
                  </Flex>
                )
              })}
              <div ref={cuoi} />
            </Flex>
          </div>
          {loi && <Alert type="error" showIcon title={loi} />}
          <Flex gap={8}>
            <Input.TextArea autoSize={{ minRows: 1, maxRows: 4 }} maxLength={2000} value={noiDung} onChange={(e) => setNoiDung(e.target.value)}
              placeholder="Nhập tin nhắn" onPressEnter={(e) => { if (!e.shiftKey) { e.preventDefault(); gui() } }} />
            <Button type="primary" icon={<SendOutlined />} loading={dangGui} disabled={!noiDung.trim()} onClick={gui} aria-label="Gửi" />
          </Flex>
        </Flex>
      </Card>
    </Flex>
  )
}
