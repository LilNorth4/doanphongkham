import { DatePicker, Flex, Segmented, Select } from 'antd'
import dayjs, { type Dayjs } from 'dayjs'
import { useState } from 'react'
import { useManHinhNho } from '@/hooks/manHinh'

/** Khoảng ngày [từ, đến]; null là không giới hạn (tất cả). */
export type KhoangNgay = [Dayjs | null, Dayjs | null] | null

export type CheDoLoc = 'HOM_NAY' | 'TUAN' | 'THANG' | 'NAM' | 'TAT_CA' | 'TUY_CHON'

const LUA_CHON: { value: CheDoLoc, label: string }[] = [
  { value: 'HOM_NAY', label: 'Hôm nay' },
  { value: 'TUAN', label: 'Tuần này' },
  { value: 'THANG', label: 'Tháng này' },
  { value: 'NAM', label: 'Năm nay' },
  { value: 'TAT_CA', label: 'Tất cả' },
  { value: 'TUY_CHON', label: 'Tùy chọn' },
]

/** Khoảng ngày của chế độ lọc nhanh; tuần bắt đầu từ thứ Hai (locale vi). */
export function khoangTheoCheDo(cheDo: CheDoLoc): KhoangNgay {
  const nay = dayjs()
  switch (cheDo) {
    case 'HOM_NAY': return [nay.startOf('day'), nay.endOf('day')]
    case 'TUAN': return [nay.startOf('week'), nay.endOf('week')]
    case 'THANG': return [nay.startOf('month'), nay.endOf('month')]
    case 'NAM': return [nay.startOf('year'), nay.endOf('year')]
    default: return null
  }
}

/** Ngày (chuỗi YYYY-MM-DD hoặc ISO) có nằm trong khoảng không; khoảng null hoặc thiếu đầu nào thì không giới hạn đầu đó. */
export function trongKhoang(ngay: string, khoang: KhoangNgay): boolean {
  if (!khoang) return true
  const d = dayjs(ngay)
  const [tu, den] = khoang
  return (!tu || !d.isBefore(tu, 'day')) && (!den || !d.isAfter(den, 'day'))
}

/**
 * Lọc theo thời gian: Hôm nay, Tuần này, Tháng này, Năm nay, Tất cả, hoặc Tùy chọn khoảng ngày. Báo khoảng ngày mới qua
 * onChange mỗi khi đổi chế độ hoặc đổi khoảng tùy chọn.
 */
export default function BoLocThoiGian({ macDinh, onChange }: { macDinh: CheDoLoc, onChange: (k: KhoangNgay) => void }) {
  const nho = useManHinhNho()
  const [cheDo, setCheDo] = useState<CheDoLoc>(macDinh)
  const [tuyChon, setTuyChon] = useState<KhoangNgay>(null)

  const doiCheDo = (c: CheDoLoc) => {
    setCheDo(c)
    onChange(c === 'TUY_CHON' ? tuyChon : khoangTheoCheDo(c))
  }

  return (
    <Flex wrap gap={8} align="center" style={{ maxWidth: '100%' }}>
      {/* Màn hình hẹp: 6 lựa chọn không vừa một hàng, dùng danh sách thả xuống thay vì để khuất bên phải */}
      {nho
        ? <Select<CheDoLoc> value={cheDo} onChange={doiCheDo} options={LUA_CHON} style={{ width: '100%' }}
            aria-label="Lọc theo thời gian" />
        : <Segmented<CheDoLoc> value={cheDo} onChange={doiCheDo} options={LUA_CHON} aria-label="Lọc theo thời gian" />}
      {cheDo === 'TUY_CHON' && (
        <DatePicker.RangePicker value={tuyChon} format="DD/MM/YYYY" placeholder={['Từ ngày', 'Đến ngày']}
          style={{ width: nho ? '100%' : 260 }}
          onChange={(k) => { setTuyChon(k); onChange(k) }} />
      )}
    </Flex>
  )
}
