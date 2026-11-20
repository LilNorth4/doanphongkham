import { Alert, Checkbox, Col, Flex, Modal, Radio, Row, Select, Skeleton, Steps, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { useEffect, useState } from 'react'
import { api, LoiApi, type BuocTuyen, type LuaChonTuyen, type SoDoMatBang, type TuyenDi } from '@/lib/api'
import BanDoTuyen from './BanDoTuyen'

/** "3 phút", "45 giây"; làm tròn lên phút khi từ 1 phút trở lên. */
function phut(giay: number) {
  return giay < 60 ? `${giay} giây` : `${Math.round(giay / 60)} phút`
}

const ICON_LOAI: Record<BuocTuyen['Loai'], string> = { TAM_THU: '💳', CLS: '🧪', KHAM: '🩺', THU_NGAN: '💳' }

/** Mô tả ngắn một chặng: đi bao lâu, qua tầng nào, bao nhiêu người chờ, chờ bao lâu, đến lúc nào. */
function moTaChang(b: BuocTuyen, soDo: SoDoMatBang) {
  const tangCua = new Map(soDo.Tang.flatMap((t) => t.Diem.map((d) => [d.MaDiem, t.TenTang] as const)))
  const tang = [...new Set((b.Duong?.Diem ?? []).map((ma) => tangCua.get(ma)))].filter(Boolean)
  const phan = [
    b.DiChuyenGiay > 0 ? `Đi bộ ${phut(b.DiChuyenGiay)}${tang.length > 1 ? ` (${tang.join(' → ')})` : ''}` : 'Ngay tại chỗ',
    `${b.SoNguoiCho} người đang chờ`,
    b.ChoGiay > 0 ? `chờ khoảng ${phut(b.ChoGiay)}` : 'không phải chờ',
  ]
  if (b.ChoKetQuaGiay) phan.push(`chờ đủ kết quả ${phut(b.ChoKetQuaGiay)}`)
  if (b.TraKetQuaGiay) phan.push(`có kết quả sau ${phut(b.TraKetQuaGiay)}`)
  return `${phan.join(' · ')} · đến lúc ${dayjs(b.DenLuc).format('HH:mm')}`
}

function moTaSoVoiGoiY(kq: TuyenDi) {
  const lech = kq.ChamHonGiay ?? 0
  if (kq.DaChon == null || kq.DaChon === kq.GoiY) {
    return 'Thứ tự đã tối ưu theo quãng đường, số người đang chờ, thời gian trả kết quả và ưu tiên làm sớm dịch vụ cần nhịn ăn.'
  }
  if (lech > 0) return `Thứ tự bạn chọn chậm hơn gợi ý khoảng ${phut(lech)}.`
  if (lech < 0) return `Xong sớm hơn gợi ý khoảng ${phut(-lech)} nhưng dịch vụ cần nhịn ăn bị làm muộn hơn.`
  return 'Thứ tự bạn chọn xong cùng lúc với gợi ý.'
}

function NhanLuaChon({ c, goiY }: { c: LuaChonTuyen; goiY: number | null | undefined }) {
  return (
    <Flex vertical gap={2}>
      <span>
        <Typography.Text strong>{c.MaSoPhong}</Typography.Text> · {c.TenDV}{' '}
        {c.MaPCD === goiY ? <Tag color="green">Gợi ý</Tag>
          : c.ChamHonGiay != null && c.ChamHonGiay > 0 ? <Tag color="orange">chậm hơn {phut(c.ChamHonGiay)}</Tag>
            : c.ChamHonGiay != null && c.ChamHonGiay < 0 ? <Tag color="blue">sớm hơn {phut(-c.ChamHonGiay)}</Tag>
            : c.HopLe ? <Tag>như gợi ý</Tag> : null}
      </span>
      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
        {c.HopLe ? `${c.SoNguoiCho} người chờ${c.ChoGiay > 0 ? `, ~${phut(c.ChoGiay)}` : ''}` : c.LyDo}
      </Typography.Text>
      {c.LuuY && <Typography.Text type="warning" style={{ fontSize: 12 }}>⚠ {c.LuuY}</Typography.Text>}
    </Flex>
  )
}

/**
 * Gợi ý tuyến đi trong ngày khám (UC15.5, BR18, BR22): các phòng cận lâm sàng còn lại → quay lại phòng khám nhận kết
 * quả → thu ngân. Bệnh nhân chọn phòng đến tiếp theo và vị trí đang đứng; bấm một chặng để xem đường trên sơ đồ.
 */
export function TuyenDiNoiDung({ maLk }: { maLk: number }) {
  const [tiepTheo, setTiepTheo] = useState<number | undefined>()
  const [tu, setTu] = useState<number | undefined>()
  const [tranh, setTranh] = useState(false)
  const [kq, setKq] = useState<TuyenDi | null>(null)
  const [loi, setLoi] = useState<string | null>(null)
  const [chang, setChang] = useState(0)

  useEffect(() => {
    let huy = false
    api.tuyenDi(maLk, { tiep_theo: tiepTheo, tu, tranh_cau_thang: tranh })
      .then((d) => { if (!huy) { setKq(d); setLoi(null); setChang(0) } })
      .catch((e: unknown) => { if (!huy) setLoi(e instanceof LoiApi ? e.message : 'Không tải được gợi ý tuyến đi') })
    return () => { huy = true }
  }, [maLk, tiepTheo, tu, tranh])

  const viTri = kq?.SoDo.Tang.map((t) => ({
    label: t.TenTang,
    options: t.Diem.filter((d) => d.LoaiDiem !== 'HANH_LANG' && d.LoaiDiem !== 'NGA_RE')
      .map((d) => ({ value: d.MaDiem, label: d.MaSoPhong ? `${d.MaSoPhong} – ${d.TenPhong}` : d.TenDiem })),
  })) ?? []

  return (
    <>
      {loi && <Alert type="error" showIcon title={loi} style={{ marginBottom: 12 }} />}
      {!kq ? <Skeleton active /> : (
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={10}>
            <Flex vertical gap={12}>
              {kq.ThongBao ? <Alert type="info" showIcon title={kq.ThongBao} /> : (
                <Alert type={kq.DaChon != null && kq.DaChon !== kq.GoiY ? 'warning' : 'success'} showIcon
                  title={`Dự kiến xong lúc ${dayjs(kq.GioDuKienXong).format('HH:mm')} (khoảng ${phut(kq.TongGiay ?? 0)}), đi bộ tổng ${phut(kq.TongDiBoGiay ?? 0)}`}
                  description={moTaSoVoiGoiY(kq)} />
              )}
              <Flex gap={8} wrap align="center">
                <Select allowClear showSearch optionFilterProp="label" style={{ minWidth: 240, flex: 1 }}
                  placeholder="Tôi đang ở… (mặc định: vị trí gần nhất)" value={tu} options={viTri} onChange={setTu} />
                <Checkbox checked={tranh} onChange={(e) => setTranh(e.target.checked)}>Tránh cầu thang bộ</Checkbox>
              </Flex>

              {kq.LuaChon.length > 1 && (
                <div>
                  <Typography.Text strong>Chọn phòng muốn đến tiếp theo</Typography.Text>
                  <Radio.Group style={{ display: 'flex', flexDirection: 'column', gap: 8, marginTop: 8 }}
                    value={tiepTheo ?? kq.GoiY} onChange={(e) => setTiepTheo(e.target.value === kq.GoiY ? undefined : e.target.value)}>
                    {kq.LuaChon.map((c) => (
                      <Radio key={c.MaPCD} value={c.MaPCD} disabled={!c.HopLe}><NhanLuaChon c={c} goiY={kq.GoiY} /></Radio>
                    ))}
                  </Radio.Group>
                </div>
              )}

              {kq.Buoc.length > 0 && (
                <Steps direction="vertical" size="small" current={chang} onChange={setChang}
                  items={kq.Buoc.map((b, i) => ({
                    status: i === chang ? 'process' : 'wait',   // chỉ đánh dấu chặng đang xem, chưa bước nào xong
                    title: `${ICON_LOAI[b.Loai]} ${b.MaSoPhong ? `${b.MaSoPhong} · ` : ''}${b.Ten}`,
                    description: (
                      <span style={{ fontSize: 12 }}>
                        {moTaChang(b, kq.SoDo)}
                        {b.PhongKhongHoatDong && <Tag color="red" style={{ marginLeft: 6 }}>phòng chưa có bác sĩ</Tag>}
                        {i === chang && !b.Duong && b.DiChuyenGiay > 0 && <div>Chặng này chưa vẽ trên sơ đồ.</div>}
                      </span>
                    ),
                  }))} />
              )}
            </Flex>
          </Col>
          <Col xs={24} lg={14}>
            <BanDoTuyen key={`${chang}-${kq.Buoc[chang]?.MaDiem}`} soDo={kq.SoDo} buoc={kq.Buoc} chang={chang}
              xuatPhat={chang === 0 ? kq.XuatPhat : kq.Buoc[chang - 1]?.MaDiem ?? kq.XuatPhat} />
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              Đỏ: chặng đang xem · cam: các chặng khác · số: thứ tự điểm dừng. Bấm từng bước bên trái để xem đường.
            </Typography.Text>
          </Col>
        </Row>
      )}
    </>
  )
}

/** Hộp thoại gợi ý đường đi mở từ thẻ "Lượt khám hôm nay". */
export default function TuyenDiGoiY({ maLk, open, onClose }: { maLk: number; open: boolean; onClose: () => void }) {
  return (
    <Modal title="Gợi ý đường đi" open={open} onCancel={onClose} footer={null} width={1100} destroyOnHidden>
      <TuyenDiNoiDung maLk={maLk} />
    </Modal>
  )
}
