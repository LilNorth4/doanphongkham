import { PrinterOutlined, ReloadOutlined } from '@ant-design/icons'
import { App, Button, Card, Drawer, Empty, Flex, List, Skeleton, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import ChonNganHangVNPay from '@/components/ChonNganHangVNPay'
import XemHoaDon, { inHoaDon, TRANG_THAI_HOA_DON } from '@/components/XemHoaDon'
import { useManHinhNho } from '@/hooks/manHinh'
import { api, LoiApi, type DongHoaDon, type HoaDon } from '@/lib/api'
import { usePhien } from '@/lib/auth'
import { hinhThucTrongCau, tien } from '@/lib/hangSo'

/** Logo chữ của MoMo cho nút thanh toán (màu nhận diện #A50064). */
const NUT_MOMO = { background: '#A50064', borderColor: '#A50064' }
/** Màu nhận diện VNPay. */
const NUT_VNPAY = { background: '#005BAA', borderColor: '#005BAA' }
const MOMO_TOI_THIEU = 1000
const VNPAY_TOI_THIEU = 5000

/**
 * UC10.2: bệnh nhân xem hóa đơn các lượt khám và tự thanh toán phần còn lại qua ví MoMo hoặc cổng VNPay (thẻ ATM,
 * QR ngân hàng): bấm thanh toán thì chuyển sang trang của cổng, xong cổng đưa về trang kết quả của phòng khám.
 */
export default function HoaDonCuaToi() {
  const { message } = App.useApp()
  const nho = useManHinhNho()
  // UC1.7: hóa đơn của người thân hiện tên người khám
  const toi = usePhien().nguoiDung?.HoTen
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const [ds, setDs] = useState<DongHoaDon[] | null>(null)
  const [xem, setXem] = useState<HoaDon | null>(null)
  const [dangTra, setDangTra] = useState<string | null>(null)
  const [coVNPay, setCoVNPay] = useState(false)
  /** Hóa đơn đang chọn ngân hàng trước khi sang VNPay */
  const [chonVNPay, setChonVNPay] = useState<{ maHd: number; soTien: number } | null>(null)
  useEffect(() => { api.cauHinh().then((c) => setCoVNPay(!!c.vnpay)).catch(() => setCoVNPay(false)) }, [])

  const tai = useCallback(() => {
    api.hoaDonCuaToi().then(setDs).catch((e) => message.error(e instanceof LoiApi ? e.message : 'Không tải được hóa đơn'))
  }, [message])
  useEffect(() => { tai() }, [tai])

  const moXem = useCallback(async (maHd: number) => {
    try {
      setXem(await api.hoaDonCuaToiChiTiet(maHd))
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được hóa đơn')
    }
  }, [message])

  // Mở từ thông báo: /hoa-don?hd=123
  useEffect(() => {
    const ma = Number(params.get('hd'))
    if (ma) moXem(ma)
  }, [params, moXem])

  /** Tạo lệnh ở cổng đã chọn rồi chuyển trình duyệt sang trang thanh toán của cổng (VNPay kèm ngân hàng đã chọn). */
  const tra = async (maHd: number, cong: 'MOMO' | 'VNPAY', nganHang?: string) => {
    setDangTra(`${cong}${maHd}`)
    try {
      const lenh = cong === 'MOMO' ? await api.momoCuaToi(maHd) : await api.vnpayCuaToi(maHd, nganHang)
      window.location.href = lenh.pay_url
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : `Không tạo được lệnh thanh toán ${cong === 'MOMO' ? 'MoMo' : 'VNPay'}`)
      setDangTra(null)
    }
  }

  const nutThanhToan = (maHd: number, conLai: number, lon = false) => (
    <>
      {coVNPay && conLai >= VNPAY_TOI_THIEU && (
        <Button type="primary" size={lon ? 'large' : undefined} block={lon} style={{ ...NUT_VNPAY, ...(nho && !lon ? { flex: 2 } : {}) }}
          loading={dangTra === `VNPAY${maHd}`} onClick={() => setChonVNPay({ maHd, soTien: conLai })}>
          {lon ? `Thanh toán ${tien(conLai)} qua VNPay` : 'Thanh toán VNPay'}
        </Button>
      )}
      {conLai >= MOMO_TOI_THIEU && (
        <Button type="primary" size={lon ? 'large' : undefined} block={lon} style={{ ...NUT_MOMO, ...(nho && !lon ? { flex: 2 } : {}) }}
          loading={dangTra === `MOMO${maHd}`} onClick={() => tra(maHd, 'MOMO')}>
          {lon ? `Thanh toán ${tien(conLai)} bằng MoMo` : 'Thanh toán bằng MoMo'}
        </Button>
      )}
    </>
  )

  return (
    <Card>
      <Flex justify="space-between" align="center" style={{ marginBottom: 12 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>Hóa đơn của tôi</Typography.Title>
        <Button icon={<ReloadOutlined />} onClick={tai} aria-label="Làm mới" />
      </Flex>
      {ds === null ? <Skeleton active /> : ds.length === 0 ? <Empty description="Chưa có hóa đơn nào" /> : (
        <List dataSource={ds} renderItem={(h) => {
          const chuaTra = h.TrangThai === 'CHUA_THANH_TOAN'
          const conLai = Math.max(Number(h.ConPhaiThu), 0)
          return (
            <List.Item style={{ display: 'block' }}>
              <Flex justify="space-between" gap={12} wrap align="center">
                <div>
                  <Flex gap={8} align="center" wrap>
                    <Typography.Text strong>{dayjs(h.NgayKham).format('DD/MM/YYYY')}</Typography.Text>
                    <Tag color={TRANG_THAI_HOA_DON[h.TrangThai].mau}>{TRANG_THAI_HOA_DON[h.TrangThai].ten}</Tag>
                    {h.BenhNhan && h.BenhNhan !== toi && <Tag color="purple">{h.BenhNhan}</Tag>}
                  </Flex>
                  <Typography.Text type="secondary" style={{ fontSize: 13 }}>
                    {h.BacSi}{h.TenCK && ` · ${h.TenCK}`} · {h.MaSoHoaDon}
                  </Typography.Text>
                  <div style={{ marginTop: 4 }}>
                    {chuaTra
                      ? <>Còn phải thanh toán <Typography.Text strong style={{ fontSize: 16 }}>{tien(conLai)}</Typography.Text></>
                      : <Typography.Text type="secondary">Đã thanh toán {h.HinhThuc && hinhThucTrongCau(h.HinhThuc)} · {dayjs(h.NgayThanhToan).format('DD/MM/YYYY')}</Typography.Text>}
                  </div>
                </div>
                <Flex gap={8} wrap style={nho ? { width: '100%' } : undefined}>
                  <Button onClick={() => moXem(h.MaHD)} style={nho ? { flex: 1 } : undefined}>Chi tiết</Button>
                  {!chuaTra && h.NgayThanhToan && dayjs().diff(dayjs(h.NgayThanhToan), 'day', true) < 7 && (
                    <Button onClick={() => navigate(`/danh-gia?luot=${h.MaLK}`)} style={nho ? { flex: 1 } : undefined}>Đánh giá</Button>
                  )}
                  {chuaTra && nutThanhToan(h.MaHD, conLai)}
                </Flex>
              </Flex>
            </List.Item>
          )
        }} />
      )}
      <Typography.Paragraph type="secondary" style={{ marginTop: 16, marginBottom: 0, fontSize: 12 }}>
        Có thể thanh toán tại quầy thu ngân (tiền mặt, chuyển khoản, quét mã MoMo) hoặc tự thanh toán bằng ví MoMo
        {coVNPay && ', thẻ ATM / QR ngân hàng qua VNPay'} tại đây.
      </Typography.Paragraph>

      <ChonNganHangVNPay open={!!chonVNPay} soTien={chonVNPay?.soTien ?? 0} dangTao={!!chonVNPay && dangTra === `VNPAY${chonVNPay.maHd}`}
        onDong={() => setChonVNPay(null)} onChon={(ma) => chonVNPay && tra(chonVNPay.maHd, 'VNPAY', ma)} />

      <Drawer open={!!xem} onClose={() => setXem(null)} size={nho ? '100%' : 640} title={xem ? `Hóa đơn ${xem.MaSoHoaDon}` : ''}
        extra={xem && <Button icon={<PrinterOutlined />} onClick={() => inHoaDon(xem)}>In</Button>}>
        {xem && (
          <Flex vertical gap={16}>
            <XemHoaDon hd={xem} />
            {xem.TrangThai === 'CHUA_THANH_TOAN' && nutThanhToan(xem.MaHD, Math.max(Number(xem.ConPhaiThu), 0), true)}
            {(xem.MoMoThu || (xem.VNPayBat && xem.VNPayThu)) && xem.TrangThai === 'CHUA_THANH_TOAN' && (
              <Typography.Text type="secondary" style={{ fontSize: 12, textAlign: 'center' }}>
                Đang dùng môi trường thử của {[xem.MoMoThu && 'MoMo', xem.VNPayBat && xem.VNPayThu && 'VNPay'].filter(Boolean).join(' và ')},
                không trừ tiền thật.
              </Typography.Text>
            )}
          </Flex>
        )}
      </Drawer>
    </Card>
  )
}
