import { BankOutlined, CreditCardOutlined, QrcodeOutlined, SearchOutlined } from '@ant-design/icons'
import { Alert, Button, Empty, Flex, Input, Modal, Segmented, Skeleton, Typography } from 'antd'
import { useEffect, useMemo, useState, type ReactNode } from 'react'
import { api, type LuaChonVNPay } from '@/lib/api'
import { khongDau } from '@/lib/timKiem'
import { tien } from '@/lib/hangSo'

type Nhom = 'VNPAYQR' | 'VNBANK' | 'INTCARD'
type NganHang = LuaChonVNPay['NganHang'][number]

const NHOM: { ma: Nhom; ten: string; icon: ReactNode }[] = [
  { ma: 'VNPAYQR', ten: 'Quét mã QR', icon: <QrcodeOutlined /> },
  { ma: 'VNBANK', ten: 'Thẻ ATM / Tài khoản', icon: <BankOutlined /> },
  { ma: 'INTCARD', ten: 'Thẻ quốc tế', icon: <CreditCardOutlined /> },
]

interface Props {
  open: boolean
  soTien: number
  dangTao: boolean
  /** ma: mã gửi sang VNPay (VNPAYQR, mã ngân hàng, VNBANK / INTCARD để chọn tiếp trên VNPay) */
  onChon: (ma: string) => void
  onDong: () => void
}

/** Một ô ngân hàng: logo của VNPay (lỗi tải thì chỉ còn tên). */
function ONganHang({ nh, chon, onChon }: { nh: NganHang; chon: boolean; onChon: () => void }) {
  const [loiAnh, setLoiAnh] = useState(false)
  return (
    <button type="button" className={`chon-ngan-hang${chon ? ' dang-chon' : ''}`} onClick={onChon} aria-pressed={chon}
      title={nh.ten}>
      {nh.logo && !loiAnh
        ? <img src={nh.logo} alt="" loading="lazy" onError={() => setLoiAnh(true)} />
        : <BankOutlined style={{ fontSize: 22, color: 'var(--chu-phu)' }} />}
      <span>{nh.ten.replace(/^Ngân hàng\s+/i, '')}</span>
    </button>
  )
}

/**
 * Hộp chọn cách trả trước khi sang VNPay, như các trang thanh toán thương mại: quét QR, chọn ngân hàng nội địa
 * (VNPay mở thẳng trang của ngân hàng đó) hoặc thẻ quốc tế. Danh sách ngân hàng lấy từ VNPay qua máy chủ phòng khám.
 */
export default function ChonNganHangVNPay({ open, soTien, dangTao, onChon, onDong }: Props) {
  const [luaChon, setLuaChon] = useState<LuaChonVNPay | null>(null)
  const [loi, setLoi] = useState(false)
  const [nhom, setNhom] = useState<Nhom>('VNBANK')
  const [ma, setMa] = useState<string | null>(null)
  const [tuKhoa, setTuKhoa] = useState('')

  useEffect(() => {
    if (!open || luaChon) return
    api.luaChonVNPay().then(setLuaChon).catch(() => setLoi(true))
  }, [open, luaChon])

  const dsNhom = useMemo(() => {
    const loai = nhom === 'INTCARD' ? 'QUOC_TE' : 'NOI_DIA'
    const k = khongDau(tuKhoa.trim())
    return (luaChon?.NganHang ?? []).filter((n) => n.loai === loai
      && (!k || khongDau(`${n.ten} ${n.ma}`).includes(k)))
  }, [luaChon, nhom, tuKhoa])

  // Nhóm QR không có ngân hàng con; nhóm khác chưa chọn ngân hàng thì để VNPay hiện danh sách của nhóm đó
  const maGui = nhom === 'VNPAYQR' ? 'VNPAYQR' : ma ?? nhom
  const doiNhom = (n: Nhom) => { setNhom(n); setMa(null); setTuKhoa('') }

  return (
    <Modal open={open} onCancel={onDong} title="Chọn phương thức thanh toán VNPay" width={640} destroyOnHidden
      footer={(
        <Flex justify="space-between" align="center" gap={12} wrap>
          <Typography.Text>Số tiền: <Typography.Text strong style={{ fontSize: 16 }}>{tien(soTien)}</Typography.Text></Typography.Text>
          <Flex gap={8}>
            <Button onClick={onDong}>Hủy</Button>
            <Button type="primary" loading={dangTao} onClick={() => onChon(maGui)}
              style={{ background: '#005BAA', borderColor: '#005BAA' }}>
              Tiếp tục thanh toán
            </Button>
          </Flex>
        </Flex>
      )}>
      <Flex vertical gap={12}>
        <Segmented block value={nhom} onChange={(v) => doiNhom(v as Nhom)}
          options={NHOM.map((n) => ({ value: n.ma, label: <Flex gap={6} justify="center" align="center">{n.icon}{n.ten}</Flex> }))} />
        {luaChon?.PhuongThuc && <Typography.Text type="secondary">{luaChon.PhuongThuc[nhom]}</Typography.Text>}

        {nhom === 'VNPAYQR' ? (
          <Alert type="info" showIcon title="Mở app ngân hàng hoặc ví hỗ trợ VNPAY-QR để quét mã ở bước sau." />
        ) : loi ? (
          <Alert type="warning" showIcon title="Chưa tải được danh sách ngân hàng, bạn sẽ chọn ngân hàng trên trang VNPay." />
        ) : !luaChon ? <Skeleton active /> : (
          <>
            {nhom === 'VNBANK' && (
              <Input allowClear prefix={<SearchOutlined />} placeholder="Tìm ngân hàng (VD: Vietcombank, MB, NCB)"
                value={tuKhoa} onChange={(e) => setTuKhoa(e.target.value)} />
            )}
            {dsNhom.length === 0
              ? <Empty description="Không có ngân hàng phù hợp" image={Empty.PRESENTED_IMAGE_SIMPLE} />
              : (
                <div className="luoi-ngan-hang" role="group" aria-label="Danh sách ngân hàng">
                  {dsNhom.map((nh) => (
                    <ONganHang key={nh.ma} nh={nh} chon={ma === nh.ma} onChon={() => setMa(ma === nh.ma ? null : nh.ma)} />
                  ))}
                </div>
              )}
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              {ma ? `Đã chọn: ${dsNhom.find((n) => n.ma === ma)?.ten ?? ma}.` : 'Chưa chọn: bạn sẽ chọn trên trang VNPay.'}
            </Typography.Text>
          </>
        )}

        {luaChon?.MoiTruongThu && (
          <Alert type="warning" showIcon title="Môi trường thử của VNPay, không trừ tiền thật"
            description="Thẻ thử: ngân hàng NCB, số thẻ 9704198526191432198, tên NGUYEN VAN A, ngày phát hành 07/15, OTP 123456." />
        )}
      </Flex>
    </Modal>
  )
}
