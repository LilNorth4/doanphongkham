import { Button, Card, Result, Spin } from 'antd'
import { useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api, LoiApi, type GiaoDichVNPay } from '@/lib/api'
import { usePhien } from '@/lib/auth'
import { tien } from '@/lib/hangSo'

/** Số lần hỏi lại khi VNPay chưa xác nhận (3 giây một lần, khoảng 30 giây). */
const SO_LAN_HOI_LAI = 10
const KHOANG_HOI_MS = 3000

/**
 * VNPay đưa người dùng về đây sau khi thanh toán, kèm kết quả vnp_* có chữ ký trên đường dẫn. Trang gửi kết quả về
 * máy chủ; máy chủ kiểm chữ ký và hỏi lại VNPay (hoặc chờ IPN) trước khi ghi nhận, không tin tham số trên đường dẫn.
 */
export default function KetQuaVNPay() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const { nguoiDung } = usePhien()
  const laThuNgan = !!nguoiDung?.Quyen.includes('THANH_TOAN.THU')
  // Chưa đăng nhập trên trình duyệt này (VD trả bằng điện thoại): dùng API công khai, máy chủ kiểm chữ ký VNPay
  const congKhai = !nguoiDung
  const [gd, setGd] = useState<GiaoDichVNPay | null>(null)
  const [loi, setLoi] = useState<string | null>(null)
  const daGui = useRef(false)

  useEffect(() => {
    if (daGui.current) return
    daGui.current = true
    const thamSo = Object.fromEntries([...params.entries()].filter(([k]) => k.startsWith('vnp_')))
    if (!thamSo.vnp_TxnRef) {
      setLoi('Thiếu thông tin giao dịch VNPay')
      return
    }
    ;(congKhai ? api.ketQuaVNPayCongKhai(thamSo) : api.ketQuaVNPay(thamSo)).then(setGd)
      .catch((e) => setLoi(e instanceof LoiApi ? e.message : 'Không xác nhận được kết quả'))
  }, [params, congKhai])

  // VNPay chưa xác nhận (IPN chưa tới): hỏi lại vài lần
  useEffect(() => {
    if (gd?.TrangThai !== 'CHO_THANH_TOAN') return
    let lan = 0
    const id = setInterval(async () => {
      lan++
      try {
        const moi = congKhai
          ? await api.ketQuaVNPayCongKhai(Object.fromEntries([...params.entries()].filter(([k]) => k.startsWith('vnp_'))))
          : await api.trangThaiVNPay(gd.MaThamChieu)
        if (moi.TrangThai !== 'CHO_THANH_TOAN' || lan >= SO_LAN_HOI_LAI) {
          clearInterval(id)
          setGd(moi)
        }
      } catch { /* thử lại lần sau */ }
    }, KHOANG_HOI_MS)
    return () => clearInterval(id)
  }, [gd, congKhai, params])

  const veHoaDon = () => navigate(congKhai ? '/' : laThuNgan ? '/le-tan/thanh-toan' : `/hoa-don${gd?.MaHD ? `?hd=${gd.MaHD}` : ''}`)

  return (
    <Card>
      {loi ? (
        <Result status="error" title="Không xác nhận được thanh toán" subTitle={loi}
          extra={<Button type="primary" onClick={veHoaDon}>Về trang hóa đơn</Button>} />
      ) : !gd ? (
        <Result icon={<Spin size="large" />} title="Đang xác nhận thanh toán với VNPay…" />
      ) : gd.TrangThai === 'THANH_CONG' ? (
        <Result status="success" title={`Đã thanh toán ${tien(gd.SoTien)}`}
          subTitle={`Hóa đơn ${gd.MaSoHoaDon} · mã giao dịch VNPay ${gd.MaGiaoDichVNPay ?? ''}${gd.MaNganHang ? ` · ${gd.MaNganHang}` : ''}`}
          extra={<Button type="primary" onClick={veHoaDon}>Xem hóa đơn</Button>} />
      ) : gd.TrangThai === 'THAT_BAI' ? (
        <Result status="warning" title="Thanh toán chưa thành công" subTitle={gd.ThongDiep ?? 'Giao dịch bị hủy hoặc hết hạn'}
          extra={<Button type="primary" onClick={veHoaDon}>Về trang hóa đơn để thử lại</Button>} />
      ) : (
        <Result status="info" title="VNPay đang xử lý giao dịch"
          subTitle="Trang sẽ tự cập nhật. Nếu đã trừ tiền mà chưa thấy cập nhật, vui lòng báo quầy thu ngân."
          extra={<Button onClick={veHoaDon}>Về trang hóa đơn</Button>} />
      )}
    </Card>
  )
}
