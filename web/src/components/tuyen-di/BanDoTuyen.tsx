import { Segmented, Typography } from 'antd'
import { useEffect, useMemo, useState } from 'react'
import type { BuocTuyen, DiemNut, SoDoMatBang } from '@/lib/api'

const MAU_DUONG = '#f5222d'
const MAU_CHANG_KHAC = '#fa8c16'

/** Kích thước tự nhiên của ảnh mặt bằng (để tọa độ điểm khớp ảnh); chưa tải xong thì null. */
function useKichThuocAnh(src: string | null | undefined) {
  const [kt, setKt] = useState<{ src: string; w: number; h: number } | null>(null)
  useEffect(() => {
    if (!src) return
    const img = new Image()
    img.onload = () => setKt({ src, w: img.naturalWidth, h: img.naturalHeight })
    img.src = src
    return () => { img.onload = null }
  }, [src])
  return kt && kt.src === src ? kt : null
}

/**
 * Sơ đồ mặt bằng cho bệnh nhân: chặng đang chọn tô đỏ, các chặng khác tô cam nhạt, điểm dừng đánh số theo thứ tự,
 * vị trí hiện tại màu xanh. Chặng đi qua nhiều tầng thì chọn tầng ở thanh phía trên.
 */
export default function BanDoTuyen({ soDo, buoc, chang, xuatPhat }: {
  soDo: SoDoMatBang; buoc: Pick<BuocTuyen, 'Duong' | 'MaDiem'>[]; chang: number; xuatPhat: number | null
}) {
  const moiDiem = useMemo(() => new Map(soDo.Tang.flatMap((t) => t.Diem.map((d) => [d.MaDiem, d] as const))), [soDo])
  const duongChon = buoc[chang]?.Duong
  const tangMacDinh = (duongChon ? moiDiem.get(duongChon.Diem[0]) : undefined)?.MaTang
    ?? (xuatPhat != null ? moiDiem.get(xuatPhat)?.MaTang : undefined) ?? soDo.Tang[0]?.MaTang
  // Đổi chặng thì cha đổi key nên tầng mặc định được tính lại
  const [maTang, setMaTang] = useState<number | undefined>(tangMacDinh)

  const tang = soDo.Tang.find((t) => t.MaTang === maTang) ?? soDo.Tang[0]
  const kichThuoc = useKichThuocAnh(tang?.AnhMatBang)
  if (!tang) return <Typography.Text type="secondary">Phòng khám chưa có sơ đồ mặt bằng.</Typography.Text>

  const viTri = new Map<number, DiemNut>(tang.Diem.map((d) => [d.MaDiem, d]))
  const rong = kichThuoc?.w ?? Math.max(800, ...tang.Diem.map((d) => d.ToaDoX + 80))
  const cao = kichThuoc?.h ?? Math.max(600, ...tang.Diem.map((d) => d.ToaDoY + 80))
  const r = Math.max(8, Math.round(Math.max(rong, cao) / 90))
  const doanTang = soDo.Doan.filter((d) => viTri.has(d.MaDiemDau) && viTri.has(d.MaDiemCuoi))

  /** Các đoạn liên tiếp của một đường nằm trên tầng này (bỏ đoạn sang tầng khác). */
  const netVe = (diem: number[]) => diem.slice(1).flatMap((ma, i) => {
    const a = viTri.get(diem[i])
    const b = viTri.get(ma)
    return a && b ? [[a, b] as const] : []
  })
  const soThuTu = new Map<number, number[]>()
  buoc.forEach((b, i) => { if (b.MaDiem != null) soThuTu.set(b.MaDiem, [...(soThuTu.get(b.MaDiem) ?? []), i + 1]) })
  const tangCoDuong = new Set((duongChon?.Diem ?? []).map((ma) => moiDiem.get(ma)?.MaTang))

  return (
    <div>
      {soDo.Tang.length > 1 && (
        <Segmented size="small" style={{ marginBottom: 8 }} value={tang.MaTang} onChange={(v) => setMaTang(v as number)}
          options={soDo.Tang.map((t) => ({ value: t.MaTang, label: `${t.TenTang}${tangCoDuong.has(t.MaTang) ? ' •' : ''}` }))} />
      )}
      <div style={{ overflow: 'auto', border: '1px solid var(--ant-color-border, #f0f0f0)', borderRadius: 8 }}>
        <svg viewBox={`0 0 ${rong} ${cao}`} width="100%" role="img" aria-label={`Sơ đồ ${tang.TenTang}`}
          style={{ display: 'block', minWidth: 480, aspectRatio: `${rong} / ${cao}`, background: '#fafafa' }}>
          <defs>
            <pattern id="luoi-tuyen" width="50" height="50" patternUnits="userSpaceOnUse">
              <path d="M 50 0 L 0 0 0 50" fill="none" stroke="#eee" strokeWidth="1" />
            </pattern>
            <marker id="mui-ten" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill={MAU_DUONG} />
            </marker>
          </defs>
          {tang.AnhMatBang
            ? <image href={tang.AnhMatBang} x={0} y={0} width={rong} height={cao} />
            : <rect x={0} y={0} width={rong} height={cao} fill="url(#luoi-tuyen)" />}

          {doanTang.map((d) => {
            const a = viTri.get(d.MaDiemDau)!
            const b = viTri.get(d.MaDiemCuoi)!
            return <line key={d.MaDoan} x1={a.ToaDoX} y1={a.ToaDoY} x2={b.ToaDoX} y2={b.ToaDoY} stroke="#bfbfbf" strokeWidth={r / 4} strokeLinecap="round" />
          })}

          {buoc.map((b, i) => i !== chang && b.Duong && netVe(b.Duong.Diem).map(([a, c], k) => (
            <line key={`${i}-${k}`} x1={a.ToaDoX} y1={a.ToaDoY} x2={c.ToaDoX} y2={c.ToaDoY} stroke={MAU_CHANG_KHAC}
              strokeOpacity={0.45} strokeWidth={r / 2.5} strokeLinecap="round" />
          )))}
          {duongChon && netVe(duongChon.Diem).map(([a, c], k) => (
            <line key={`chon-${k}`} x1={a.ToaDoX} y1={a.ToaDoY} x2={c.ToaDoX} y2={c.ToaDoY} stroke={MAU_DUONG}
              strokeWidth={r / 1.6} strokeLinecap="round" markerEnd="url(#mui-ten)" />
          ))}

          {tang.Diem.filter((d) => d.LoaiDiem !== 'HANH_LANG' && d.LoaiDiem !== 'NGA_RE').map((d) => (
            <text key={`t${d.MaDiem}`} x={d.ToaDoX + r * 1.4} y={d.ToaDoY + r * 0.4} fontSize={r * 1.15} fill="#262626"
              stroke="#fff" strokeWidth={r / 3} paintOrder="stroke">{d.MaSoPhong ?? d.TenDiem}</text>
          ))}

          {xuatPhat != null && viTri.has(xuatPhat) && (
            <g>
              <circle cx={viTri.get(xuatPhat)!.ToaDoX} cy={viTri.get(xuatPhat)!.ToaDoY} r={r * 1.5} fill="#52c41a" stroke="#fff" strokeWidth={r / 4} />
              <text x={viTri.get(xuatPhat)!.ToaDoX} y={viTri.get(xuatPhat)!.ToaDoY - r * 2} fontSize={r * 1.15} textAnchor="middle"
                fill="#389e0d" fontWeight={700} stroke="#fff" strokeWidth={r / 3} paintOrder="stroke">Bạn ở đây</text>
            </g>
          )}
          {[...soThuTu.entries()].filter(([ma]) => viTri.has(ma)).map(([ma, so]) => {
            const d = viTri.get(ma)!
            const dangDen = buoc[chang]?.MaDiem === ma
            return (
              <g key={`s${ma}`}>
                <circle cx={d.ToaDoX} cy={d.ToaDoY} r={r * 1.3} fill={dangDen ? MAU_DUONG : '#1677ff'} stroke="#fff" strokeWidth={r / 4} />
                <text x={d.ToaDoX} y={d.ToaDoY + r * 0.45} fontSize={r * 1.2} textAnchor="middle" fill="#fff" fontWeight={700}>
                  {so.join(',')}
                </text>
              </g>
            )
          })}
        </svg>
      </div>
    </div>
  )
}
