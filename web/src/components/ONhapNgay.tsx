import { useState } from 'react'
import { DatePicker, type DatePickerProps } from 'antd'
import dayjs, { type Dayjs } from 'dayjs'
import { dangGhepChu } from '@/lib/boGo'

/**
 * Đọc ngày gõ tay theo nhiều kiểu người dùng hay gõ: 20/02/1988, 20/2/1988, 20-02-1988, 20.02.1988, 20//02/1988,
 * 20021988, 20/02/88. Trả về null nếu không phải ngày có thật (VD 31/02/1988).
 * thieuNam: cho gõ ngày/tháng không kèm năm (12/11, 12-11, 1211), lấy năm nay; dùng cho ô chọn ngày gần hiện tại.
 */
export function docNgay(chu: string, thieuNam = false): Dayjs | null {
  const s = chu.trim()
  if (!s) return null
  let nhom: string[] = s.match(/\d+/g) ?? []
  if (nhom.length === 1 && (nhom[0].length === 8 || nhom[0].length === 6)) {
    const so = nhom[0]
    nhom = [so.slice(0, 2), so.slice(2, 4), so.slice(4)]
  } else if (thieuNam && nhom.length === 1 && nhom[0].length === 4) {
    nhom = [nhom[0].slice(0, 2), nhom[0].slice(2)]
  }
  if (thieuNam && nhom.length === 2) nhom = [...nhom, String(dayjs().year())]
  if (nhom.length !== 3) return null
  const [d, m] = nhom.slice(0, 2).map(Number)
  let y = Number(nhom[2])
  if (nhom[2].length === 2) {
    // Năm 2 chữ số: không vượt quá năm nay thì là 20xx, ngược lại 19xx
    y += y <= dayjs().year() % 100 ? 2000 : 1900
  } else if (nhom[2].length !== 4) {
    return null
  }
  const ngay = dayjs(new Date(y, m - 1, d))
  return ngay.isValid() && ngay.date() === d && ngay.month() === m - 1 && ngay.year() === y ? ngay : null
}

/**
 * Ô chọn ngày dạng dd/mm/yyyy, nhận cả ngày gõ tay theo nhiều kiểu (xem docNgay). DatePicker của antd chỉ nhận
 * chuỗi đúng hệt định dạng và bỏ chữ đã gõ khi rời ô; ở đây đọc lại chữ đã gõ lúc rời ô / nhấn Enter.
 * Dùng thay DatePicker (trong Form.Item hoặc điều khiển bằng value/onChange).
 * choGoThieuNam: nhận cả "12/11" (năm nay), cho ô chọn ngày khám, ngày lọc gần hiện tại.
 */
type Props = Omit<DatePickerProps, 'onChange'> & {
  choGoThieuNam?: boolean
  onChange?: (ngay: Dayjs | null, chu: string) => void
  /** Gõ tay một ngày bị khóa (disabledDate): ô quay về ngày đang chọn, gọi hàm này để báo lý do */
  onNgayKhoa?: (ngay: Dayjs) => void
}

export default function ONhapNgay({ choGoThieuNam = false, onNgayKhoa, ...props }: Props) {
  const { onBlur, onKeyDown, onChange, disabledDate, format = 'DD/MM/YYYY', placeholder = 'dd/mm/yyyy', ...con } = props
  // Đổi key để dựng lại ô: chữ đã gõ không hợp lệ bị bỏ, ô hiện lại đúng ngày đang chọn (không để "08/11" trong khi chọn 09/11)
  const [lan, setLan] = useState(0)
  const nhan = (chu: string) => {
    const ngay = docNgay(chu, choGoThieuNam)
    if (!ngay || (props.value && dayjs(props.value as Dayjs).isSame(ngay, 'day'))) return
    if (disabledDate?.(ngay, { type: 'date' })) {
      setLan((l) => l + 1)
      onNgayKhoa?.(ngay)
      return
    }
    onChange?.(ngay, ngay.format('DD/MM/YYYY'))
  }
  return (
    <DatePicker key={lan} {...con} format={format} placeholder={placeholder as string} disabledDate={disabledDate}
      onChange={(d, chu) => onChange?.(d as Dayjs | null, String(chu))}
      onBlur={(e, info) => { nhan((e.target as HTMLInputElement).value); onBlur?.(e, info) }}
      onKeyDown={(e, ...r) => {
        if (e.key === 'Enter' && !dangGhepChu(e)) nhan((e.target as HTMLInputElement).value)
        onKeyDown?.(e, ...r)
      }} />
  )
}
