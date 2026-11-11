import { ExpandOutlined, SoundOutlined, WarningOutlined } from '@ant-design/icons'
import { Alert, Button, Flex, Select, Space, Switch, Typography } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useRef, useState } from 'react'
import { api, LoiApi, type ManHinhGoiSo as DuLieu, type PhongGoiSo } from '@/lib/api'
import { usePhien } from '@/lib/auth'
import { TEN_PHONG_KHAM } from '@/lib/hangSo'

/** Màn hình hỏi lại mỗi 3 giây (thay cho kết nối thời gian thực); số vừa gọi nổi bật trong 15 giây. */
const CHU_KY_MS = 3000
const NOI_BAT_MS = 15000

type LuotGoi = DuLieu['LuotGoi'][number]

/** Tiếng "ding-dong" ngắn bằng Web Audio, không cần tệp âm thanh. */
function phatChuong() {
  try {
    const ctx = new AudioContext()
    ;[880, 660].forEach((f, i) => {
      const o = ctx.createOscillator()
      const g = ctx.createGain()
      o.frequency.value = f
      g.gain.setValueAtTime(0.25, ctx.currentTime + i * 0.35)
      g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + i * 0.35 + 0.6)
      o.connect(g).connect(ctx.destination)
      o.start(ctx.currentTime + i * 0.35)
      o.stop(ctx.currentTime + i * 0.35 + 0.6)
    })
  } catch { /* trình duyệt chặn âm thanh khi chưa có thao tác người dùng */ }
}

/** BR38: giọng đọc chỉ đọc số thứ tự và tên phòng. */
function docSo(g: LuotGoi): Promise<void> {
  return new Promise((xong) => {
    if (!('speechSynthesis' in window)) { xong(); return }
    const u = new SpeechSynthesisUtterance(`Mời số ${g.SoThuTu ?? ''} vào phòng ${g.MaSoPhong.split('').join(' ')}`)
    u.lang = 'vi-VN'
    u.rate = 0.9
    u.onend = () => xong()
    u.onerror = () => xong()
    window.speechSynthesis.speak(u)
  })
}

function OPhong({ p, noiBat }: { p: PhongGoiSo; noiBat: boolean }) {
  return (
    <div className={`goi-so-phong${noiBat ? ' goi-so-noi-bat' : ''}${p.HoatDong ? '' : ' goi-so-tat'}`}>
      <div className="goi-so-ten">{p.MaSoPhong} · {p.TenPhong}</div>
      {!p.HoatDong ? <div className="goi-so-ke">Không hoạt động</div> : (
        <>
          <div className="goi-so-so">{p.DangGoi ? p.DangGoi.SoThuTu ?? '—' : '—'}</div>
          <div className="goi-so-viet-tat">{p.DangGoi?.TenVietTat ?? 'Chưa gọi'}</div>
          <div className="goi-so-ke">
            Kế tiếp: {p.KeTiep && p.KeTiep.length > 0 ? p.KeTiep.map((k) => `${k.SoThuTu ?? '?'} ${k.TenVietTat}`).join(' · ') : 'không có'}
          </div>
        </>
      )}
    </div>
  )
}

/**
 * UC7.9: lễ tân mở trên TV ở sảnh, chọn tầng để xem mọi phòng; bác sĩ chỉ xem phòng mình đang làm hôm nay. Mỗi phòng:
 * số đang gọi, các số kế tiếp (BR38); có lượt gọi mới thì làm nổi bật, phát chuông và đọc lần lượt theo thời điểm gọi.
 * Mất kết nối: hiện cảnh báo và tự thử lại. Bệnh nhân check-in tại quầy tiếp đón.
 */
export default function ManHinhGoiSo() {
  const { nguoiDung } = usePhien()
  const laLeTan = !!nguoiDung?.Quyen.includes('LICH_HEN.DUYET')
  const [loiPhong, setLoiPhong] = useState<string | null>(null)
  const [dsTang, setDsTang] = useState<DuLieu['Tang'][]>([])
  const [tang, setTang] = useState<number>()
  const [dl, setDl] = useState<DuLieu | null>(null)
  const [matKetNoi, setMatKetNoi] = useState(false)
  const [coTieng, setCoTieng] = useState(true)
  const [noiBat, setNoiBat] = useState<Record<string, number>>({})
  const sauMaGoi = useRef<number | null>(null)
  const hangDoc = useRef<LuotGoi[]>([])
  const dangDoc = useRef(false)
  const coTiengRef = useRef(coTieng)
  const [bayGio, setBayGio] = useState(dayjs())

  useEffect(() => { coTiengRef.current = coTieng }, [coTieng])
  useEffect(() => {
    if (!laLeTan) return
    api.dsTangGoiSo().then((d) => { setDsTang(d); setTang((t) => t ?? d[0]?.MaTang) }).catch(() => setMatKetNoi(true))
  }, [laLeTan])
  useEffect(() => {
    const id = setInterval(() => setBayGio(dayjs()), 1000)
    return () => clearInterval(id)
  }, [])

  // Đọc lần lượt theo thời điểm gọi (3a); tắt âm thanh thì chỉ hiển thị (1a)
  const docTiep = useCallback(async () => {
    if (dangDoc.current) return
    dangDoc.current = true
    while (hangDoc.current.length > 0) {
      const g = hangDoc.current.shift()!
      setNoiBat((n) => ({ ...n, [g.MaSoPhong]: Date.now() }))
      if (coTiengRef.current) {
        phatChuong()
        await new Promise((r) => setTimeout(r, 900))
        await docSo(g)
      }
    }
    dangDoc.current = false
  }, [])

  useEffect(() => {
    if (laLeTan && !tang) return
    sauMaGoi.current = null
    hangDoc.current = []
    let huy = false
    const tai = async () => {
      try {
        const sau = sauMaGoi.current ?? undefined
        const d = laLeTan ? await api.manHinhGoiSo(tang!, sau) : await api.manHinhGoiSoPhongCuaToi(sau)
        if (huy) return
        // Lần tải đầu chỉ ghi nhận mốc, không đọc lại các lượt gọi cũ
        if (sauMaGoi.current != null && d.LuotGoi.length > 0) {
          hangDoc.current.push(...d.LuotGoi)
          docTiep()
        }
        const cuoi = d.LuotGoi[d.LuotGoi.length - 1]?.MaGoi
        sauMaGoi.current = Math.max(sauMaGoi.current ?? 0, cuoi ?? 0)
        setDl(d)
        setMatKetNoi(false)
        setLoiPhong(null)
      } catch (e) {
        if (huy) return
        // Lỗi nghiệp vụ (chưa có ca, chưa được phân công phòng) khác với mất kết nối
        if (e instanceof LoiApi && e.status < 500) setLoiPhong(e.message)
        else setMatKetNoi(true)
      }
    }
    tai()
    const id = setInterval(tai, CHU_KY_MS)
    return () => { huy = true; clearInterval(id) }
  }, [laLeTan, tang, docTiep])

  const daNoiBat = (ma: string) => (noiBat[ma] ?? 0) > bayGio.valueOf() - NOI_BAT_MS

  return (
    <div className="goi-so">
      <Flex className="goi-so-dau" justify="space-between" align="center" wrap gap={12}>
        <div>
          <Typography.Title level={3} style={{ margin: 0, color: 'inherit' }}>{TEN_PHONG_KHAM}</Typography.Title>
          <span>{dl?.Tang.TenTang ?? ''} · {bayGio.format('HH:mm:ss DD/MM/YYYY')}</span>
        </div>
        <Space wrap className="goi-so-dieu-khien">
          {laLeTan && <Select value={tang} onChange={setTang} style={{ width: 140 }} aria-label="Chọn tầng"
            options={dsTang.map((t) => ({ value: t.MaTang, label: t.TenTang }))} />}
          <Space><SoundOutlined /><Switch checked={coTieng} onChange={setCoTieng} aria-label="Bật giọng đọc" /></Space>
          <Button icon={<ExpandOutlined />} onClick={() => document.documentElement.requestFullscreen?.()}>Toàn màn hình</Button>
        </Space>
      </Flex>
      {loiPhong && <Alert type="warning" showIcon banner title={loiPhong} />}
      {matKetNoi && <Alert type="error" showIcon icon={<WarningOutlined />} banner title="Mất kết nối máy chủ – đang tự kết nối lại…" />}
      <div className="goi-so-than">
        <div className="goi-so-luoi">
          {(dl?.Phong ?? []).map((p) => <OPhong key={p.MaPhong} p={p} noiBat={daNoiBat(p.MaSoPhong)} />)}
        </div>
      </div>
    </div>
  )
}
