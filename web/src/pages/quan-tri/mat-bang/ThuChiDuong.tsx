import { Card, Checkbox, Flex, Select, Timeline, Typography } from 'antd'
import type { SoDoMatBang } from '@/lib/api'
import { phutGiay, TEN_DOAN, type DiemCoTang, type ThuDuong } from './chung'

/** Thử thuật toán chỉ đường (Dijkstra, BR22) giữa hai điểm bất kỳ, kể cả khác tầng. */
export default function ThuChiDuong({ soDo, moiDiem, duong, setDuong, onChonTang }: {
  soDo: SoDoMatBang; moiDiem: Map<number, DiemCoTang>
  duong: ThuDuong
  setDuong: (f: (x: ThuDuong) => ThuDuong) => void
  onChonTang: (maTang: number) => void
}) {
  const luaChon = soDo.Tang.map((t) => ({
    label: t.TenTang,
    options: t.Diem.map((d) => ({ value: d.MaDiem, label: d.MaSoPhong ? `${d.MaSoPhong} – ${d.TenPhong}` : d.TenDiem })),
  }))
  const doanTheoMa = new Map(soDo.Doan.map((d) => [d.MaDoan, d]))
  return (
    <Card size="small" title="Thử chỉ đường">
      <Flex vertical gap={8}>
        <Select showSearch optionFilterProp="label" placeholder="Điểm xuất phát" value={duong.tu} options={luaChon}
          onChange={(tu) => setDuong((x) => ({ ...x, tu, kq: null }))} />
        <Select showSearch optionFilterProp="label" placeholder="Điểm đến" value={duong.den} options={luaChon}
          onChange={(den) => setDuong((x) => ({ ...x, den, kq: null }))} />
        <Checkbox checked={duong.tranh} onChange={(e) => setDuong((x) => ({ ...x, tranh: e.target.checked }))}>
          Tránh cầu thang bộ (người đi lại khó khăn)
        </Checkbox>
      </Flex>
      {duong.kq && (
        <>
          <Typography.Paragraph style={{ marginTop: 12 }}>
            Thời gian dự kiến: <Typography.Text strong>{phutGiay(duong.kq.TongGiay)}</Typography.Text>
          </Typography.Paragraph>
          <Timeline items={duong.kq.Diem.map((ma, i) => {
            const d = moiDiem.get(ma)
            const doan = i > 0 ? doanTheoMa.get(duong.kq!.Doan[i - 1]) : undefined
            return {
              color: i === 0 ? 'green' : i === duong.kq!.Diem.length - 1 ? 'red' : 'blue',
              content: (
                <span style={{ cursor: 'pointer' }} onClick={() => d && onChonTang(d.MaTang)}>
                  {d?.TenDiem} <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                    {d?.TenTang}{doan && ` · ${doan.LoaiDoan === 'DI_BO' ? `${Number(doan.DoDai)} m` : TEN_DOAN[doan.LoaiDoan]}`}
                  </Typography.Text>
                </span>
              ),
            }
          })} />
        </>
      )}
    </Card>
  )
}
