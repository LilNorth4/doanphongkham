import { Card, Col, Empty, Flex, Row, Statistic, Tooltip, Typography } from 'antd'
import BieuDoCot, { MAU_COT } from '@/components/BieuDoCot'
import type { KetQuaThongKe } from '@/lib/api'

export const TEN_THU = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
export const khungGio = (g: number) => `${String(g).padStart(2, '0')}h–${String(g + 1).padStart(2, '0')}h`

/** Độ đậm của ô bảng nhiệt: ô đông nhất đậm nhất, ô không có lượt để trắng. */
const nenO = (so: number, max: number) => (so && max ? `color-mix(in srgb, ${MAU_COT} ${Math.round(12 + (88 * so) / max)}%, white)` : undefined)

/** Khoảng thời gian đông khách: theo giờ trong ngày, theo thứ trong tuần và bảng nhiệt thứ × giờ. */
export default function GioDongKhach({ kq, onXem }: {
  kq: KetQuaThongKe
  /** Bấm cột giờ, cột thứ hoặc ô bảng nhiệt: mở danh sách lượt đã đến (gio: 0-23, thu: 0 = thứ Hai) */
  onXem?: (tieuDe: string, gio?: number, thu?: number) => void
}) {
  const theoGio = kq.TheoGio ?? []
  const theoThu = TEN_THU.map((ten, i) => {
    const r = kq.TheoThu?.find((t) => t.Thu === i)
    return { ten, soLuot: r?.SoLuot ?? 0, soNgay: r?.SoNgay ?? 0 }
  })
  const tong = Number(kq.TongHop?.SoLuot ?? 0)
  if (!tong) return <Empty description="Không có lượt khám nào trong khoảng thời gian đã chọn" />

  const gioDong = theoGio.reduce((a, b) => (b.SoLuot > a.SoLuot ? b : a), theoGio[0])
  const thuDong = theoThu.reduce((a, b) => (b.soLuot > a.soLuot ? b : a), theoThu[0])
  const soNgay = Number(kq.TongHop?.SoNgay ?? 0)
  const cacGio = theoGio.map((g) => g.Gio)
  const o = new Map((kq.TheoThuGio ?? []).map((r) => [`${r.Thu}-${r.Gio}`, r.SoLuot]))
  const maxO = Math.max(0, ...o.values())

  return (
    <Flex vertical gap={16}>
      <Row gutter={[12, 12]}>
        {[
          { ten: 'Lượt khách đã đến', gt: tong.toLocaleString('vi-VN') },
          { ten: 'Trung bình mỗi ngày làm việc', gt: soNgay ? (Math.round((10 * tong) / soNgay) / 10).toLocaleString('vi-VN') : '0' },
          { ten: 'Khung giờ đông nhất', gt: `${khungGio(gioDong.Gio)} · ${gioDong.SoLuot} lượt` },
          { ten: 'Ngày đông nhất trong tuần', gt: `${thuDong.ten} · ${thuDong.soLuot} lượt` },
        ].map((t) => (
          <Col xs={12} md={6} key={t.ten}>
            <Card size="small"><Statistic title={t.ten} value={t.gt} styles={{ content: { fontSize: 20, fontWeight: 600 } }} /></Card>
          </Col>
        ))}
      </Row>
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={14}>
          <Card size="small" title="Lượt khách theo giờ trong ngày">
            <BieuDoCot tieuDe="Lượt khách theo giờ trong ngày"
              onBam={onXem && ((i) => theoGio[i] && onXem(`Lượt khách ${khungGio(theoGio[i].Gio)}`, theoGio[i].Gio))}
              duLieu={theoGio.map((g) => ({ nhan: `${g.Gio}h`, giaTri: g.SoLuot, chuThich: `${khungGio(g.Gio)}: ${g.SoLuot} lượt` }))} />
          </Card>
        </Col>
        <Col xs={24} lg={10}>
          <Card size="small" title="Lượt khách theo thứ trong tuần">
            <BieuDoCot tieuDe="Lượt khách theo thứ trong tuần"
              onBam={onXem && ((i) => onXem(`Lượt khách ${TEN_THU[i]}`, undefined, i))}
              duLieu={theoThu.map((t) => ({
                nhan: t.ten.replace('Thứ ', 'T').replace('Chủ nhật', 'CN'), giaTri: t.soLuot,
                chuThich: `${t.ten}: ${t.soLuot} lượt${t.soNgay ? ` (${t.soNgay} ngày, TB ${Math.round((10 * t.soLuot) / t.soNgay) / 10}/ngày)` : ''}`,
              }))} />
          </Card>
        </Col>
      </Row>
      <Card size="small" title="Bảng nhiệt thứ × giờ" extra={<Typography.Text type="secondary" style={{ fontSize: 12 }}>Ô càng đậm càng đông</Typography.Text>}>
        <div style={{ overflowX: 'auto' }}>
          <table className="bang-nhiet">
            <thead>
              <tr><th />{cacGio.map((g) => <th key={g}>{g}h</th>)}</tr>
            </thead>
            <tbody>
              {TEN_THU.map((ten, thu) => (
                <tr key={ten}>
                  <th>{ten}</th>
                  {cacGio.map((g) => {
                    const so = o.get(`${thu}-${g}`) ?? 0
                    return (
                      <Tooltip key={g} title={`${ten}, ${khungGio(g)}: ${so} lượt`}>
                        <td style={{ background: nenO(so, maxO), color: so > maxO * 0.6 ? '#fff' : undefined, cursor: so && onXem ? 'pointer' : undefined }}
                          onClick={so && onXem ? () => onXem(`Lượt khách ${ten}, ${khungGio(g)}`, g, thu) : undefined}>{so || ''}</td>
                      </Tooltip>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </Flex>
  )
}
