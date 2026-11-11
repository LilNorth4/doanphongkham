import { SearchOutlined } from '@ant-design/icons'
import { Input, Spin, Typography } from 'antd'
import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { api, type TaiKhoan } from '@/lib/api'
import { tenVaiTroKhoa } from '@/lib/hangSo'
import { dangGhepChu } from '@/lib/boGo'

const CHO_GO_MS = 200 // ngừng gõ 200ms mới gọi API
const SO_GOI_Y = 8

/** Khớp ở đầu (email, SĐT, họ tên hoặc một từ trong họ tên) xếp trước khớp ở giữa. */
function diemKhop(tk: TaiKhoan, q: string): number {
  const s = q.toLowerCase()
  const email = (tk.Email ?? '').toLowerCase()
  const ten = (tk.HoTen ?? '').toLowerCase()
  if (email.startsWith(s) || (tk.SDT ?? '').startsWith(s)) return 0
  if (ten.startsWith(s) || ten.split(' ').some((tu) => tu.startsWith(s))) return 1
  return 2
}

/** Tô đậm phần khớp với chữ đang gõ. */
function ToDam({ chu, q }: { chu: string; q: string }) {
  const i = chu.toLowerCase().indexOf(q.toLowerCase())
  if (!q || i < 0) return <>{chu}</>
  return <>{chu.slice(0, i)}<b>{chu.slice(i, i + q.length)}</b>{chu.slice(i + q.length)}</>
}

/** Giá trị điền vào ô khi chọn gợi ý: ưu tiên trường đang khớp (SĐT hoặc email), không thì họ tên. */
function giaTriChon(tk: TaiKhoan, q: string): string {
  const s = q.toLowerCase()
  if (tk.SDT && tk.SDT.includes(s)) return tk.SDT
  if (tk.Email && (tk.Email.toLowerCase().includes(s) || !tk.HoTen)) return tk.Email
  return tk.HoTen ?? tk.Email ?? tk.SDT ?? ''
}

type Props = {
  /** Enter / nút tìm: lọc bảng theo chữ đang gõ */
  onTim: (tuKhoa: string | undefined) => void
  /** Bấm một gợi ý: lọc đúng tài khoản đó (trang gọi bỏ các bộ lọc khác để chắc chắn thấy nó) */
  onChon: (tuKhoa: string) => void
}

/**
 * Ô tìm tài khoản: gõ vài ký tự (VD "dtc") là hiện ngay danh sách email / SĐT / họ tên gần giống bên dưới, bấm vào là xong.
 * Dùng Input thường thay cho AutoComplete: AutoComplete bỏ qua chữ khi bộ gõ tiếng Việt (Telex/VNI) đang ghép chữ,
 * nên với Unikey/bộ gõ Windows danh sách gợi ý không bao giờ hiện.
 */
export default function OTimTaiKhoan({ onTim, onChon }: Props) {
  const [chu, setChu] = useState('')
  const [goiY, setGoiY] = useState<TaiKhoan[]>([])
  const [dangTai, setDangTai] = useState(false)
  const [mo, setMo] = useState(false)
  const [dangChon, setDangChon] = useState(0) // dòng đang tô khi dùng phím lên/xuống
  const lanGoi = useRef(0)
  const khung = useRef<HTMLDivElement>(null)

  const q = chu.trim()

  useEffect(() => {
    const id = setTimeout(async () => {
      const lan = ++lanGoi.current
      if (!q) {
        setGoiY([])
        setDangTai(false)
        return
      }
      setDangTai(true)
      try {
        const ds = await api.dsTaiKhoan({ tu_khoa: q })
        if (lan !== lanGoi.current) return // kết quả cũ về muộn
        setGoiY([...ds].sort((a, b) => diemKhop(a, q) - diemKhop(b, q)).slice(0, SO_GOI_Y))
        setDangChon(0)
      } catch {
        if (lan === lanGoi.current) setGoiY([])
      } finally {
        if (lan === lanGoi.current) setDangTai(false)
      }
    }, CHO_GO_MS)
    return () => clearTimeout(id)
  }, [q])

  // Bấm ra ngoài thì đóng danh sách
  useEffect(() => {
    if (!mo) return
    const dong = (e: MouseEvent) => {
      if (!khung.current?.contains(e.target as Node)) setMo(false)
    }
    document.addEventListener('mousedown', dong)
    return () => document.removeEventListener('mousedown', dong)
  }, [mo])

  const chon = (tk: TaiKhoan) => {
    const v = giaTriChon(tk, q)
    setChu(v)
    setMo(false)
    onChon(v)
  }

  const phim = (e: KeyboardEvent<HTMLInputElement>) => {
    if (dangGhepChu(e)) return // bộ gõ đang ghép chữ: để bộ gõ xử lý phím (Enter để chốt chữ...)
    const coDs = mo && goiY.length > 0
    if (e.key === 'ArrowDown' && coDs) {
      e.preventDefault()
      setDangChon((i) => (i + 1) % goiY.length)
    } else if (e.key === 'ArrowUp' && coDs) {
      e.preventDefault()
      setDangChon((i) => (i - 1 + goiY.length) % goiY.length)
    } else if (e.key === 'Enter' && coDs) {
      e.preventDefault()
      chon(goiY[dangChon])
    } else if (e.key === 'Escape') {
      setMo(false)
    }
  }

  const hienDs = mo && q !== ''
  return (
    <div ref={khung} className="o-tim-tk">
      <Input.Search allowClear value={chu} loading={dangTai} placeholder="Tìm theo tên, email, số điện thoại"
        role="combobox" aria-expanded={hienDs} aria-controls="o-tim-tk-ds" aria-autocomplete="list"
        onChange={(e) => { setChu(e.target.value); setMo(true) }}
        onFocus={() => setMo(true)}
        onKeyDown={phim}
        onSearch={(v, _, info) => {
          setMo(false)
          // Nút xóa (x) cũng gọi onSearch với chuỗi rỗng: bỏ lọc từ khóa
          if (info?.source === 'clear' || !v.trim()) onTim(undefined)
          else onTim(v.trim())
        }} />
      {hienDs && (
        <div id="o-tim-tk-ds" role="listbox" className="o-tim-tk-ds">
          {goiY.length === 0 ? (
            <div className="o-tim-tk-trong">
              {dangTai ? <Spin size="small" /> : 'Không có tài khoản phù hợp'}
            </div>
          ) : goiY.map((tk, i) => (
            <div key={tk.MaTK} role="option" aria-selected={i === dangChon}
              className={i === dangChon ? 'o-tim-tk-dong dang-chon' : 'o-tim-tk-dong'}
              onMouseEnter={() => setDangChon(i)}
              onMouseDown={(e) => e.preventDefault() /* giữ focus ở ô nhập */}
              onClick={() => chon(tk)}>
              <SearchOutlined className="o-tim-tk-icon" aria-hidden />
              <div className="o-tim-tk-noi-dung">
                <Typography.Text ellipsis><ToDam chu={tk.Email ?? tk.SDT ?? '—'} q={q} /></Typography.Text>
                <Typography.Text type="secondary" ellipsis style={{ fontSize: 12 }}>
                  <ToDam chu={tk.HoTen ?? 'Chưa có hồ sơ'} q={q} />
                  {tk.Email && tk.SDT && <> · <ToDam chu={tk.SDT} q={q} /></>}
                </Typography.Text>
              </div>
              <Typography.Text type="secondary" style={{ fontSize: 12, flexShrink: 0 }}>
                {tenVaiTroKhoa(tk.VaiTro, tk.Khoa)}
              </Typography.Text>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
