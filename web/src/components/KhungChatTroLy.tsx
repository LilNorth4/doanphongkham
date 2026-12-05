import { AlertOutlined, CalendarOutlined, CloseOutlined, CreditCardOutlined, PhoneOutlined, PlusOutlined, RobotOutlined, SendOutlined } from '@ant-design/icons'
import { Alert, App, Button, Flex, Input, Select, Skeleton, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { Fragment, useCallback, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, LoiApi, type GoiYTroLy, type HoiThoaiTroLy, type MucDoKhan, type TinNhanTroLy } from '@/lib/api'
import { dangGhepChu } from '@/lib/boGo'
import { useManHinhNho } from '@/hooks/manHinh'
import { tien } from '@/lib/hangSo'

const CAU_MAU = [
  'Con tôi sốt 38,5 độ từ tối qua, ho nhiều',
  'Đọc kết quả xét nghiệm của tôi',
  'Bị bỏng nước sôi ở mu bàn tay, sơ cứu thế nào?',
  'Đau bụng, tiêu chảy từ sáng, buồn nôn',
  'Tôi còn hóa đơn nào chưa thanh toán?',
]

const MUC_DO: Record<MucDoKhan, { ten: string; mau: string }> = {
  CAP_CUU: { ten: 'Cần cấp cứu', mau: 'red' },
  KHAM_SOM: { ten: 'Nên khám sớm', mau: 'orange' },
  THEO_DOI: { ten: 'Theo dõi thêm', mau: 'gold' },
  TU_CHAM_SOC: { ten: 'Chăm sóc tại nhà', mau: 'green' },
}

/** Liên kết [chữ](https://...) hoặc địa chỉ https://... để trơn; chỉ nhận http/https (không chạy được javascript:). */
const LIEN_KET = /(\[[^\]]+\]\(https?:\/\/[^\s)]+\)|https?:\/\/[^\s)]+)/g

/** Định dạng tối giản câu trả lời: **đậm**, _nghiêng_, liên kết, dòng "- " thành gạch đầu dòng. Không chèn HTML. */
function DinhDang({ noiDung }: { noiDung: string }) {
  const chu = (s: string, k: string): ReactNode[] => s.split(/(\*\*[^*]+\*\*|_[^_]+_)/g).map((p, i) => {
    if (p.startsWith('**') && p.endsWith('**')) return <strong key={`${k}-${i}`}>{p.slice(2, -2)}</strong>
    if (p.length > 2 && p.startsWith('_') && p.endsWith('_')) return <em key={`${k}-${i}`} style={{ opacity: 0.75 }}>{p.slice(1, -1)}</em>
    return <Fragment key={`${k}-${i}`}>{p}</Fragment>
  })
  // Tách liên kết trước để dấu "_" trong địa chỉ web không bị hiểu thành chữ nghiêng
  const doan = (s: string): ReactNode[] => s.split(LIEN_KET).flatMap((p, i) => {
    const md = p.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/)
    const url = md ? md[2] : /^https?:\/\/\S+$/.test(p) ? p : null
    if (!url) return chu(p, String(i))
    return [<a key={i} href={url} target="_blank" rel="noopener noreferrer">{md ? md[1] : p}</a>]
  })
  return (
    <div className="tro-ly-noi-dung">
      {noiDung.split('\n').map((dong, i) => {
        if (!dong.trim()) return <div key={i} style={{ height: 6 }} />
        const muc = dong.match(/^\s*[-•]\s+(.*)$/)
        return muc
          ? <div key={i} style={{ display: 'flex', gap: 8, paddingInlineStart: 4 }}><span aria-hidden>•</span><span>{doan(muc[1])}</span></div>
          : <div key={i}>{doan(dong)}</div>
      })}
    </div>
  )
}

/** Hóa đơn chưa thanh toán trong câu trả lời: mỗi hóa đơn một nút mở trang hóa đơn (chọn MoMo / VNPay ở đó). */
function NutHoaDon({ hoaDon, onDiTiep }: { hoaDon: NonNullable<GoiYTroLy['HoaDon']>; onDiTiep?: () => void }) {
  const navigate = useNavigate()
  return (
    <Flex gap={8} wrap style={{ marginTop: 10 }}>
      {hoaDon.map((h) => (
        <Button key={h.MaHD} size="small" type="primary" icon={<CreditCardOutlined />}
          onClick={() => { onDiTiep?.(); navigate(`/hoa-don?hd=${h.MaHD}`) }}>
          Thanh toán {h.MaSoHoaDon} · {tien(h.ConPhaiThu)}
        </Button>
      ))}
    </Flex>
  )
}

/** "Tên mục (92%)" khi có độ phù hợp theo vector, để người dùng thấy câu trả lời dựa vào tài liệu nào và mức độ khớp. */
const tenNguon = (k: NonNullable<GoiYTroLy['ThamKhao']>[number]) => (k.PhuHop != null ? `${k.TieuDe} (${k.PhuHop}%)` : k.TieuDe)

function HanhDong({ goiY, maBn, onDiTiep }: { goiY: GoiYTroLy; maBn: number; onDiTiep?: () => void }) {
  const navigate = useNavigate()
  // Câu trả lời tra cứu (lịch trống, bác sĩ, giá) có chuyên khoa nhưng không có mức khẩn: chỉ hiện nút đặt lịch
  if (!goiY.MucDo) {
    return goiY.MaCK ? (
      <Flex style={{ marginTop: 10 }}>
        <Button size="small" icon={<CalendarOutlined />}
          onClick={() => { onDiTiep?.(); navigate(`/dat-lich?ma_ck=${goiY.MaCK}&ma_bn=${maBn}`) }}>
          Đặt lịch khám {goiY.TenCK}
        </Button>
      </Flex>
    ) : null
  }
  const md = MUC_DO[goiY.MucDo]
  return (
    <Flex vertical gap={8} style={{ marginTop: 10 }}>
      {goiY.MucDo === 'CAP_CUU' && (
        <Alert type="error" showIcon icon={<AlertOutlined />} title="Có dấu hiệu cần cấp cứu"
          action={<Button danger type="primary" icon={<PhoneOutlined />} href="tel:115">Gọi 115</Button>} />
      )}
      <Flex gap={8} wrap align="center">
        <Tag color={md.mau} style={{ marginInlineEnd: 0 }}>{md.ten}</Tag>
        {goiY.MaCK && goiY.MucDo !== 'CAP_CUU' && goiY.MucDo !== 'TU_CHAM_SOC' && (
          <Button size="small" icon={<CalendarOutlined />}
            onClick={() => { onDiTiep?.(); navigate(`/dat-lich?ma_ck=${goiY.MaCK}&ma_bn=${maBn}`) }}>
            Đặt lịch khám {goiY.TenCK}
          </Button>
        )}
      </Flex>
    </Flex>
  )
}

interface Props {
  /** Bản gọn trong bong bóng chat: tiêu đề nhỏ, khung tin nhắn co giãn theo khung chứa. */
  gon?: boolean
  /** Nút đóng ở tiêu đề (bong bóng chat); cũng gọi khi chuyển sang trang đặt lịch. */
  onDong?: () => void
  /** UC14.2: mở để giải thích kết quả một lần khám (hồ sơ maBn) */
  luotGiaiThich?: { maLk: number; maBn?: number }
}

/** Khung trò chuyện với trợ lý sức khỏe, dùng ở trang /tro-ly và trong bong bóng chat. */
export default function KhungChatTroLy({ gon, onDong, luotGiaiThich }: Props) {
  const { message } = App.useApp()
  // Bong bóng chat hoặc màn hình hẹp: đầu khung gọn (chọn hồ sơ hẹp hơn, nút chỉ có biểu tượng)
  const nho = useManHinhNho()
  const hep = gon || nho
  const [ht, setHt] = useState<HoiThoaiTroLy | null>(null)
  const [maBn, setMaBn] = useState<number>()
  const [cau, setCau] = useState('')
  const [dangGui, setDangGui] = useState(false)
  const cuoi = useRef<HTMLDivElement>(null)

  const tai = useCallback(async (bn?: number) => {
    try {
      const d = await api.hoiThoaiTroLy(bn)
      setHt(d)
      setMaBn(d.MaBN)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được trợ lý')
    }
  }, [message])
  const daGiaiThich = useRef(false)
  useEffect(() => {
    if (!luotGiaiThich) {
      tai()
      return
    }
    if (daGiaiThich.current) return   // StrictMode chạy effect hai lần: chỉ gửi một yêu cầu
    daGiaiThich.current = true
    setDangGui(true)
    api.giaiThichLuot(luotGiaiThich.maLk)
      .catch((e) => message.error(e instanceof LoiApi ? e.message : 'Không giải thích được kết quả lần khám'))
      .finally(() => { setDangGui(false); tai(luotGiaiThich.maBn) })
  }, [tai, luotGiaiThich, message])
  // Phần câu trả lời mô hình đang viết dở (hiện dần); xong thì thay bằng tin đã hoàn chỉnh
  const [dangViet, setDangViet] = useState('')
  const [dangTaiTinCu, setDangTaiTinCu] = useState(false)
  const khungTin = () => cuoi.current?.parentElement ?? null

  const cuocDangMo = ht ? `${ht.MaBN}-${ht.MaHT}` : null
  // Theo tin cuối chứ không theo số tin: chèn tin cũ lên đầu thì không bị kéo xuống cuối
  const tinCuoi = ht?.TinNhan.at(-1)?.MaTN
  const daCuonToi = useRef<string | null>(null)
  useEffect(() => {
    const khung = khungTin()
    if (!khung || !cuocDangMo) return
    // Mở cuộc trò chuyện (lần đầu, đổi hồ sơ, cuộc mới): nhảy thẳng xuống cuối, không cuộn mượt qua cả lịch sử
    if (daCuonToi.current !== cuocDangMo) {
      daCuonToi.current = cuocDangMo
      khung.scrollTop = khung.scrollHeight
      return
    }
    cuoi.current?.scrollIntoView({ block: 'end', behavior: 'smooth' })
  }, [cuocDangMo, tinCuoi, dangGui])
  useEffect(() => {
    // Chữ đang hiện dần: bám theo cuối khung nếu người dùng đang ở gần cuối (không giật khi họ cuộn lên đọc tin cũ)
    const khung = khungTin()
    if (khung && dangViet && khung.scrollHeight - khung.scrollTop - khung.clientHeight < 160) {
      khung.scrollTop = khung.scrollHeight
    }
  }, [dangViet])

  // Giữ nguyên chỗ đang đọc sau khi chèn tin cũ ở trên: bù phần chiều cao vừa thêm, trước khi trình duyệt vẽ
  const caoTruocKhiMoThem = useRef<number | null>(null)
  const tinDau = ht?.TinNhan[0]?.MaTN
  useLayoutEffect(() => {
    const khung = khungTin()
    if (!khung || caoTruocKhiMoThem.current == null) return
    khung.scrollTop += khung.scrollHeight - caoTruocKhiMoThem.current
    caoTruocKhiMoThem.current = null
  }, [tinDau])
  const xemTinCu = async () => {
    if (!ht?.MaHT || tinDau == null || dangTaiTinCu) return
    setDangTaiTinCu(true)
    try {
      const r = await api.tinCuTroLy(ht.MaHT, tinDau)
      caoTruocKhiMoThem.current = khungTin()?.scrollHeight ?? null
      setHt((h) => h && { ...h, ConTinCu: r.ConTinCu, TinNhan: [...r.TinNhan, ...h.TinNhan] })
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được tin nhắn cũ')
    } finally {
      setDangTaiTinCu(false)
    }
  }

  const gui = async (noiDung: string) => {
    const nd = noiDung.trim()
    if (!nd || dangGui || !ht) return
    const tam: TinNhanTroLy = { MaTN: -Date.now(), NguoiGui: 'NGUOI_DUNG', NoiDung: nd, DuLieu: null, ThoiGian: dayjs().format() }
    setHt({ ...ht, TinNhan: [...ht.TinNhan, tam] })
    setCau('')
    setDangGui(true)
    try {
      const r = await api.guiTroLyLuong(nd, maBn, (doan) => setDangViet((v) => v + doan))
      setHt((h) => h && { ...h, MaHT: r.MaHT, TinNhan: [...h.TinNhan, r.TinNhan] })
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không gửi được câu hỏi')
      setHt((h) => h && { ...h, TinNhan: h.TinNhan.filter((t) => t.MaTN !== tam.MaTN) })
      setCau(nd)
    } finally {
      setDangViet('')
      setDangGui(false)
    }
  }

  const moi = async () => {
    try {
      const d = await api.troLyMoi(maBn)
      setHt(d)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tạo được cuộc trò chuyện mới')
    }
  }

  if (!ht) return <div style={{ padding: 16 }}><Skeleton active /></div>
  const tenHoSo = ht.HoSo.find((h) => h.MaBN === maBn)?.Ten
  return (
    <div className={gon ? 'tro-ly tro-ly-gon' : 'tro-ly'}>
      <Flex className="tro-ly-dau" justify="space-between" align="center" gap={8} wrap>
        <Flex align="center" gap={10}>
          <span className="tro-ly-bieu-tuong" aria-hidden><RobotOutlined /></span>
          <div>
            <Typography.Title level={gon ? 5 : 4} style={{ margin: 0 }}>Trợ lý sức khỏe</Typography.Title>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              {ht.CheDo === 'AI' ? 'Trả lời bằng Claude AI'
                : ht.CheDo === 'LLM' ? `Mô hình ${ht.MoHinh ?? ''} chạy tại máy chủ phòng khám`
                  : 'Chế độ cơ bản (kho kiến thức có sẵn)'} · không thay thế bác sĩ
            </Typography.Text>
          </div>
        </Flex>
        <Flex gap={8} wrap>
          {ht.HoSo.length > 1 && (
            <Select value={maBn} onChange={(v) => tai(v)} style={{ minWidth: hep ? 120 : 180, maxWidth: hep ? 160 : undefined }} size={hep ? 'small' : 'middle'}
              aria-label="Hồ sơ đang hỏi"
              options={ht.HoSo.map((h) => ({ value: h.MaBN, label: `Hỏi cho: ${h.Ten}` }))} />
          )}
          <Button icon={<PlusOutlined />} onClick={moi} disabled={!ht.TinNhan.length} size={hep ? 'small' : 'middle'}
            aria-label="Cuộc trò chuyện mới">{hep ? null : 'Cuộc mới'}</Button>
          {onDong && <Button type="text" size="small" icon={<CloseOutlined />} onClick={onDong} aria-label="Đóng trợ lý" />}
        </Flex>
      </Flex>

      <div className="tro-ly-khung" aria-live="polite">
        {ht.TinNhan.length === 0 && (
          <Flex vertical gap={12} className="tro-ly-chao">
            <Typography.Text>
              Chào bạn! Hãy kể triệu chứng {tenHoSo && tenHoSo !== 'Bản thân' ? `của ${tenHoSo} ` : ''}(bị gì, bao lâu, mức độ)
              hoặc hỏi về kết quả xét nghiệm. Mình sẽ gợi ý cách sơ cứu, bệnh có thể gặp và chuyên khoa nên khám.
            </Typography.Text>
            <Flex gap={8} wrap>
              {CAU_MAU.map((c) => <Button key={c} size="small" onClick={() => gui(c)}>{c}</Button>)}
            </Flex>
          </Flex>
        )}
        {ht.ConTinCu && (
          <Button type="link" size="small" onClick={xemTinCu} loading={dangTaiTinCu} style={{ alignSelf: 'center' }}>
            Xem tin cũ hơn
          </Button>
        )}
        {ht.TinNhan.map((t) => (
          <div key={t.MaTN} className={t.NguoiGui === 'NGUOI_DUNG' ? 'tro-ly-tin tro-ly-toi' : 'tro-ly-tin tro-ly-ban'}>
            {t.NguoiGui === 'NGUOI_DUNG' ? <div style={{ whiteSpace: 'pre-wrap' }}>{t.NoiDung}</div> : <DinhDang noiDung={t.NoiDung} />}
            {t.DuLieu && maBn && <HanhDong goiY={t.DuLieu} maBn={maBn} onDiTiep={onDong} />}
            {t.DuLieu?.HoaDon && t.DuLieu.HoaDon.length > 0 && <NutHoaDon hoaDon={t.DuLieu.HoaDon} onDiTiep={onDong} />}
            {t.DuLieu?.ThamKhao && t.DuLieu.ThamKhao.length > 0 && (
              <div className="tro-ly-nguon">
                Tham khảo: {t.DuLieu.ThamKhao.map(tenNguon).join(' · ')}
              </div>
            )}
            <div className="tro-ly-gio">{dayjs(t.ThoiGian).format('HH:mm')}</div>
          </div>
        ))}
        {dangGui && (dangViet
          // aria-busy: trình đọc màn hình chờ câu trả lời hoàn chỉnh mới đọc, không đọc từng mẩu chữ
          ? <div className="tro-ly-tin tro-ly-ban" aria-busy="true"><DinhDang noiDung={dangViet} /></div>
          : <div className="tro-ly-tin tro-ly-ban tro-ly-dang-go" aria-label="Trợ lý đang trả lời"><span /><span /><span /></div>)}
        <div ref={cuoi} />
      </div>

      <div className="tro-ly-nhap">
        <Flex gap={8} align="flex-end">
          <Input.TextArea value={cau} onChange={(e) => setCau(e.target.value)} autoSize={{ minRows: 1, maxRows: 5 }}
            maxLength={2000} placeholder="Mô tả triệu chứng hoặc hỏi về kết quả xét nghiệm…" aria-label="Câu hỏi"
            onPressEnter={(e) => { if (!e.shiftKey && !dangGhepChu(e)) { e.preventDefault(); gui(cau) } }} />
          <Button type="primary" icon={<SendOutlined />} loading={dangGui} disabled={!cau.trim()} onClick={() => gui(cau)}
            aria-label="Gửi" />
        </Flex>
        <Typography.Text type="secondary" style={{ fontSize: 11, display: 'block', marginTop: 6 }}>
          Thông tin chỉ mang tính tham khảo. Trường hợp khẩn cấp hãy gọi ngay 115.
        </Typography.Text>
      </div>
    </div>
  )
}
