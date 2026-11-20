import { ClusterOutlined, CompassOutlined } from '@ant-design/icons'
import { Alert, Card, Checkbox, Col, Empty, Flex, Row, Segmented, Select, Skeleton, Tag, Typography } from 'antd'
import { useEffect, useMemo, useState } from 'react'
import { api, LoiApi, type DiemNut, type DuongDi, type LuotHomNay, type SoDoMatBang } from '@/lib/api'
import BanDoTuyen from '@/components/tuyen-di/BanDoTuyen'
import { TuyenDiNoiDung } from '@/components/tuyen-di/TuyenDiGoiY'

/** Lượt khám hôm nay còn phải di chuyển (đã check-in, đang làm CLS, đã có kết quả chờ bác sĩ). */
const CAN_DI = ['DA_CHECK_IN', 'CHO_CLS', 'DA_CO_KET_QUA']
/** Điểm trên sơ đồ người bệnh có thể chọn làm điểm đi / đến (bỏ hành lang, ngã rẽ). */
const laDiemChon = (d: DiemNut) => d.LoaiDiem !== 'HANH_LANG' && d.LoaiDiem !== 'NGA_RE'
const tenDiem = (d: DiemNut) => (d.MaSoPhong ? `${d.MaSoPhong} – ${d.TenPhong}` : d.TenDiem)

function phut(giay: number) {
  return giay < 60 ? `${giay} giây` : `${Math.round(giay / 60)} phút`
}

/** Chỉ đường cho lượt khám hôm nay; có nhiều lượt (bản thân, người thân) thì chọn lượt. */
function ChiDuongHomNay() {
  const [ds, setDs] = useState<LuotHomNay[] | null>(null)
  const [chon, setChon] = useState<number>()

  useEffect(() => {
    api.luotHomNay().then((d) => setDs(d.filter((lk) => CAN_DI.includes(lk.TrangThai)))).catch(() => setDs([]))
  }, [])

  if (!ds) return <Skeleton active />
  if (ds.length === 0) {
    return (
      <Empty image={Empty.PRESENTED_IMAGE_SIMPLE}
        description="Hôm nay bạn chưa có lượt khám đã check-in. Sau khi check-in tại quầy, hệ thống sẽ gợi ý thứ tự các phòng cần đến và đường đi ngắn nhất." />
    )
  }
  const maLk = chon ?? ds[0].MaLK
  return (
    <Flex vertical gap={12}>
      {ds.length > 1 && (
        <Segmented value={maLk} onChange={(v) => setChon(v as number)}
          options={ds.map((lk) => ({ value: lk.MaLK, label: `${lk.HoTen} · ${lk.MaSoPhong}` }))} />
      )}
      <TuyenDiNoiDung key={maLk} maLk={maLk} />
    </Flex>
  )
}

/** Xem sơ đồ các tầng và tự tìm đường từ một điểm đến phòng bất kỳ. */
function TimDuong({ soDo }: { soDo: SoDoMatBang }) {
  const moiDiem = useMemo(() => soDo.Tang.flatMap((t) => t.Diem), [soDo])
  const sanh = moiDiem.find((d) => d.LoaiDiem === 'SANH') ?? moiDiem.find((d) => d.LoaiDiem === 'QUAY_TIEP_DON')
  const [tu, setTu] = useState<number | undefined>(sanh?.MaDiem)
  const [den, setDen] = useState<number>()
  const [tranh, setTranh] = useState(false)
  const [duong, setDuong] = useState<DuongDi | null>(null)
  const [loi, setLoi] = useState<string | null>(null)

  useEffect(() => {
    if (tu == null || den == null || tu === den) return
    let huy = false
    api.chiDuongBenhNhan(tu, den, tranh)
      .then((d) => { if (!huy) { setDuong(d); setLoi(null) } })
      .catch((e: unknown) => { if (!huy) { setDuong(null); setLoi(e instanceof LoiApi ? e.message : 'Không tìm được đường') } })
    return () => { huy = true }
  }, [tu, den, tranh])

  const luaChon = soDo.Tang.map((t) => ({ label: t.TenTang, options: t.Diem.filter(laDiemChon).map((d) => ({ value: d.MaDiem, label: tenDiem(d) })) }))
  const coDuong = duong && den != null && tu !== den
  const doiDiem = (setter: (v: number | undefined) => void) => (v: number | undefined) => { setDuong(null); setLoi(null); setter(v) }

  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={8}>
        <Flex vertical gap={12}>
          <Select showSearch optionFilterProp="label" placeholder="Đi từ" value={tu} options={luaChon} onChange={doiDiem(setTu)} />
          <Select showSearch allowClear optionFilterProp="label" placeholder="Muốn đến phòng…" value={den} options={luaChon}
            onChange={doiDiem(setDen)} />
          <Checkbox checked={tranh} onChange={(e) => setTranh(e.target.checked)}>Tránh cầu thang bộ (đi thang máy)</Checkbox>
          {loi && <Alert type="warning" showIcon title={loi} />}
          {coDuong && <Alert type="success" showIcon title={`Đi bộ khoảng ${phut(duong.TongGiay)}`} />}
          <div>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>Hoặc bấm chọn phòng:</Typography.Text>
            {soDo.Tang.map((t) => (
              <div key={t.MaTang} style={{ marginTop: 8 }}>
                <Typography.Text strong style={{ fontSize: 13 }}>{t.TenTang}</Typography.Text>
                <Flex wrap gap={6} style={{ marginTop: 4 }}>
                  {t.Diem.filter((d) => d.MaPhong != null).map((d) => (
                    <Tag key={d.MaDiem} color={d.MaDiem === den ? 'red' : undefined} style={{ cursor: 'pointer', marginInlineEnd: 0 }}
                      title={d.TenPhong ?? undefined} onClick={() => doiDiem(setDen)(d.MaDiem)}>
                      {d.MaSoPhong}
                    </Tag>
                  ))}
                </Flex>
              </div>
            ))}
          </div>
        </Flex>
      </Col>
      <Col xs={24} lg={16}>
        <BanDoTuyen key={`${tu}-${den}-${coDuong ? 1 : 0}`} soDo={soDo} chang={0} xuatPhat={tu ?? null}
          buoc={den != null ? [{ MaDiem: den, Duong: coDuong ? duong : null }] : []} />
      </Col>
    </Row>
  )
}

/**
 * Sơ đồ phòng khám cho bệnh nhân: chỉ đường theo lượt khám hôm nay (thứ tự phòng tối ưu, chọn phòng tiếp theo) và
 * xem sơ đồ các tầng, tự tìm đường tới phòng bất kỳ.
 */
export default function SoDoPhongKham() {
  const [soDo, setSoDo] = useState<SoDoMatBang | null>(null)
  const [loi, setLoi] = useState<string | null>(null)

  useEffect(() => {
    api.soDoPhongKham().then(setSoDo).catch((e: unknown) => setLoi(e instanceof LoiApi ? e.message : 'Không tải được sơ đồ'))
  }, [])

  return (
    <Flex vertical gap={16}>
      <Card>
        <Typography.Title level={4} style={{ margin: 0 }}><ClusterOutlined /> Sơ đồ phòng khám</Typography.Title>
        <Typography.Paragraph type="secondary" style={{ margin: '4px 0 0' }}>
          Xem vị trí các phòng và đường đi. Đã check-in thì hệ thống gợi ý thứ tự phòng để ít phải chờ và đi lại nhất.
        </Typography.Paragraph>
      </Card>
      <Card title={<><CompassOutlined /> Chỉ đường hôm nay</>}>
        <ChiDuongHomNay />
      </Card>
      <Card title={<><ClusterOutlined /> Sơ đồ và tìm phòng</>}>
        {loi ? <Alert type="error" showIcon title={loi} />
          : !soDo ? <Skeleton active />
            : soDo.Tang.length === 0 ? <Empty description="Phòng khám chưa có sơ đồ mặt bằng" />
              : <TimDuong soDo={soDo} />}
      </Card>
    </Flex>
  )
}
