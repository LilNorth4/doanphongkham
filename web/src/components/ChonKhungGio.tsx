import { CalendarOutlined, ClockCircleOutlined } from '@ant-design/icons'
import { Alert, App, Button, Col, Empty, Flex, Row, Select, Skeleton, Typography, theme } from 'antd'
import ONhapNgay from '@/components/ONhapNgay'
import dayjs, { type Dayjs } from 'dayjs'
import { useEffect, useMemo, useState, type ReactNode } from 'react'
import { api, type KhungGio, type NgayTrong } from '@/lib/api'
import { thuNgay } from '@/lib/hangSo'
import { hienTrongDanhSach, lyDoKhongCoKhung } from '@/lib/lyDoKhungGio'
import { khopGio } from '@/lib/timKiem'

interface Props {
  maCk?: number
  maBs?: number
  /** Lễ tân xếp khách vãng lai: chỉ các khung còn lại trong hôm nay (UC7.7). */
  vangLai?: boolean
  value?: KhungGio | null
  onChange: (kg: KhungGio | null) => void
  /** Bỏ qua khung giờ này (đang là lịch hiện tại khi đổi lịch). */
  boQuaMaKg?: number
  /** Người khám: khung trùng lịch hẹn khác của họ (BR03) bị khóa kèm lý do ngay khi chọn giờ. */
  maBn?: number
  /** Lịch đang đổi: không tính là trùng với chính nó. */
  boQuaMaLk?: number
  /** Nội dung hiện khi ngày đã chọn hết chỗ, VD nút đăng ký danh sách chờ. */
  khiHetCho?: (ngay: Dayjs | null) => ReactNode
}

/** Đặt trước tối đa bao nhiêu ngày (BR02). */
const SO_NGAY_DAT_TRUOC = 30

/** Chọn ngày (chỉ ngày còn chỗ trong 30 ngày tới, BR02) rồi chọn khung giờ theo ca. */
export default function ChonKhungGio({ maCk, maBs, vangLai, value, onChange, boQuaMaKg, maBn, boQuaMaLk, khiHetCho }: Props) {
  const { token } = theme.useToken()
  const { message } = App.useApp()
  const [ngayTrong, setNgayTrong] = useState<NgayTrong[] | null>(null)
  const [ngay, setNgay] = useState<Dayjs | null>(vangLai ? dayjs() : null)
  // Mọi khung trong ngày (cả đã đặt, đã qua giờ, bị khóa) để báo đúng lý do khi gõ một giờ không đặt được
  const [tatCa, setTatCa] = useState<KhungGio[] | null>(null)
  const [tim, setTim] = useState('')
  const [loi, setLoi] = useState<string | null>(null)
  // Ngày gần nhất còn khung trống: gợi ý bằng nút bấm khi hôm nay nghỉ / hết chỗ, không tự đổi ngày thay bệnh nhân
  const [ganNhat, setGanNhat] = useState<Dayjs | null>(null)

  // Ngày -> số khung còn trống; ngày có bác sĩ làm nhưng đã kín lịch có giá trị 0
  const soKhung = useMemo(() => new Map((ngayTrong ?? []).map((n) => [n.Ngay, Number(n.SoKhungTrong)])), [ngayTrong])
  const conTrong = (d: Dayjs) => (soKhung.get(d.format('YYYY-MM-DD')) ?? 0) > 0

  useEffect(() => {
    if (vangLai) return
    let huy = false
    setNgayTrong(null)
    api.ngayTrong({ ma_ck: maCk, ma_bs: maBs })
      .then((ds) => {
        if (huy) return
        setNgayTrong(ds)
        const dau = ds.find((n) => Number(n.SoKhungTrong) > 0)
        setGanNhat(dau ? dayjs(dau.Ngay) : null)
        // Hôm nay còn chỗ thì chọn hôm nay; không thì vẫn hiện hôm nay để báo rõ lý do (nghỉ, hết giờ, kín lịch)
        setNgay(dayjs().startOf('day'))
      })
      .catch((e) => !huy && setLoi(e.message))
    return () => { huy = true }
  }, [maCk, maBs, vangLai])

  useEffect(() => {
    if (!ngay) {
      setTatCa([])
      return
    }
    let huy = false
    setTatCa(null)
    setTim('')
    api.khungGio({ ngay: ngay.format('YYYY-MM-DD'), ma_ck: maCk, ma_bs: maBs, vang_lai: vangLai, ma_bn: maBn,
      bo_qua: boQuaMaLk, kem_khong_trong: true })
      .then((ds) => !huy && setTatCa(ds))
      .catch((e) => !huy && setLoi(e.message))
    return () => { huy = true }
  }, [ngay, maCk, maBs, vangLai, maBn, boQuaMaLk])

  const khung = useMemo(() => tatCa && tatCa.filter((k) => k.MaKG !== boQuaMaKg && hienTrongDanhSach(k)),
    [tatCa, boQuaMaKg])

  // Đổi người khám thì khung đã chọn có thể thành trùng lịch: bỏ chọn để không đi tiếp với khung không đặt được
  useEffect(() => {
    if (value && khung?.some((k) => k.MaKG === value.MaKG && k.LyDoTrung)) onChange(null)
  }, [khung, value, onChange])

  if (loi) return <Alert type="error" showIcon title={loi} />

  const theoCa = (ca: KhungGio['CaLam']) => (khung ?? []).filter((k) => k.CaLam === ca)
  const nhieuBacSi = !maBs && new Set((khung ?? []).map((k) => k.MaBS)).size > 1
  // Lý do trùng chung cho cả ngày (VD đã có lịch với bác sĩ này) để báo một lần thay vì chỉ hiện ở từng nút
  const lyDoTrung = [...new Set((khung ?? []).map((k) => k.LyDoTrung).filter((l): l is string => !!l))]
  const tatCaTrung = !!khung?.length && khung.every((k) => k.LyDoTrung)

  // Có khiHetCho (đăng ký danh sách chờ) thì ngày đã kín vẫn chọn được, để hiện nút đăng ký chờ cho ngày đó.
  // Ngày không có bác sĩ làm (Chủ nhật, ngày chưa xếp ca) thì không chọn được: không có gì để chờ.
  const chonDuoc = (d: Dayjs) => conTrong(d) || (!!khiHetCho && soKhung.get(d.format('YYYY-MM-DD')) === 0)

  /** Vì sao ngày d không chọn được, để báo khi người dùng bấm vào ô ngày bị khóa trên lịch. */
  const lyDoKhongChon = (d: Dayjs) => {
    const homNay = dayjs().startOf('day')
    const ai = maBs ? 'Bác sĩ đã chọn' : 'Chuyên khoa này'
    if (d.isBefore(homNay, 'day')) return 'Ngày này đã qua, không thể đặt lịch.'
    if (d.isAfter(homNay.add(SO_NGAY_DAT_TRUOC, 'day'), 'day')) return `Chỉ đặt lịch trước tối đa ${SO_NGAY_DAT_TRUOC} ngày.`
    if (soKhung.get(d.format('YYYY-MM-DD')) === 0) {
      return `${thuNgay(d)} đã kín lịch: mọi khung giờ đều có người đặt. Vui lòng chọn ngày khác${maBs ? ' hoặc bác sĩ khác' : ''}.`
    }
    if (d.day() === 0) {
      return d.isSame(homNay, 'day') ? 'Hôm nay là Chủ nhật, phòng khám nghỉ, không có lịch khám.'
        : `${thuNgay(d)} là Chủ nhật, phòng khám nghỉ, không có lịch khám.`
    }
    if (d.isSame(homNay, 'day')) {
      return `Hôm nay không còn khung giờ nào để đặt: các ca khám hôm nay đã qua giờ hoặc ${ai.toLowerCase()} không có lịch khám hôm nay. Vui lòng chọn ngày khác.`
    }
    return `${ai} chưa có lịch khám ${thuNgay(d)}. Vui lòng chọn ngày khác.`
  }
  const baoKhongChon = (d: Dayjs) => message.warning({ content: lyDoKhongChon(d), key: 'ngay-khong-chon', duration: 4 })

  const lyDoHetCho = () => {
    if (vangLai) return 'Hôm nay không còn khung giờ trống'
    if (ngay && soKhung.get(ngay.format('YYYY-MM-DD')) === 0) return 'Ngày này đã kín lịch'
    if (ngay?.isSame(dayjs(), 'day')) return 'Hôm nay không còn khung giờ nào chưa bắt đầu'
    return 'Ngày này không có lịch khám'
  }

  const danhSachKhung = (
    <div>
      <div style={{ marginBottom: 8 }}>
        <Typography.Text strong><ClockCircleOutlined /> Giờ khám</Typography.Text>
        {vangLai && ngay && <Typography.Text type="secondary"> · {thuNgay(ngay)}</Typography.Text>}
      </div>
      {khung === null ? (
        <Skeleton active paragraph={{ rows: 4 }} />
      ) : khung.length === 0 && !vangLai && ngay && !chonDuoc(ngay) ? (
        <Alert type="warning" showIcon title={lyDoKhongChon(ngay)}
          description={ganNhat ? 'Bạn chọn ngày khác trong lịch bên cạnh.' : 'Không còn lịch trống trong 30 ngày tới.'}
          action={ganNhat && (
            <Button size="small" type="primary" onClick={() => { setNgay(ganNhat); onChange(null) }}>
              Chọn {thuNgay(ganNhat)}
            </Button>
          )} />
      ) : khung.length === 0 ? (
        <>
          <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description={lyDoHetCho()} />
          {khiHetCho?.(ngay)}
        </>
      ) : (
        <>
          {lyDoTrung.length > 0 && (
            <Alert type="warning" showIcon style={{ marginBottom: 12 }}
              title={tatCaTrung ? `${lyDoTrung.join('; ')}. Hãy chọn ngày${maBs ? ' hoặc bác sĩ' : ''} khác.` : `Một số khung giờ bị khóa: ${lyDoTrung.join('; ').toLowerCase()}.`} />
          )}
          <Select<number>
            size="large"
            style={{ width: '100%' }}
            placeholder="Chọn hoặc gõ giờ, VD: 8h45, 830, chiều"
            value={value?.MaKG}
            onChange={(ma) => onChange(khung.find((k) => k.MaKG === ma) ?? null)}
            allowClear
            onClear={() => onChange(null)}
            suffixIcon={<ClockCircleOutlined />}
            listHeight={320}
            showSearch={{
              searchValue: tim,
              onSearch: setTim,
              filterOption: (nhap, opt) => !!opt && 'tim' in opt && khopGio(nhap, String(opt.gio), String(opt.tim)),
            }}
            notFoundContent={<KhongCoKhung nhap={tim} tatCa={tatCa ?? []} boQuaMaKg={boQuaMaKg}
              chon={(k) => { onChange(k); setTim('') }} />}
            options={(['SANG', 'CHIEU'] as const).filter((ca) => theoCa(ca).length > 0).map((ca) => ({
              label: `${ca === 'SANG' ? 'Buổi sáng' : 'Buổi chiều'} · còn ${theoCa(ca).filter((k) => !k.LyDoTrung).length} khung`,
              options: theoCa(ca).map((k) => ({
                value: k.MaKG,
                disabled: !!k.LyDoTrung,
                gio: k.GioBatDau,
                tim: `${ca === 'SANG' ? 'sang' : 'chieu'} ${k.BacSi}`,
                label: (
                  <Flex justify="space-between" gap={12} title={k.LyDoTrung ?? undefined}>
                    <span style={{ fontWeight: 600 }}>{k.GioBatDau}</span>
                    <Typography.Text type="secondary" ellipsis style={{ fontSize: 13 }}>
                      {k.LyDoTrung ?? (nhieuBacSi ? k.BacSi : '')}
                    </Typography.Text>
                  </Flex>
                ),
              })),
            }))}
          />
          <Typography.Paragraph type="secondary" style={{ fontSize: 12, margin: '6px 0 0' }}>
            Còn {khung.filter((k) => !k.LyDoTrung).length} khung giờ trống trong ngày, mỗi khung khoảng 15 phút.
          </Typography.Paragraph>
        </>
      )}
    </div>
  )

  if (vangLai) return danhSachKhung

  if (ngayTrong === null) return <Skeleton active paragraph={{ rows: 6 }} />
  // Có khiHetCho (đăng ký danh sách chờ) thì ngày đã kín vẫn chọn được, để hiện nút đăng ký chờ cho ngày đó.
  // Ngày không có bác sĩ làm (Chủ nhật, ngày chưa xếp ca) thì không chọn được: không có gì để chờ.

  const soConTrong = ngay ? soKhung.get(ngay.format('YYYY-MM-DD')) : undefined

  return (
    <Row gutter={[24, 16]}>
      <Col xs={24} md={10}>
        <div style={{ marginBottom: 8 }}>
          <Typography.Text strong><CalendarOutlined /> Ngày khám</Typography.Text>
        </div>
        <ONhapNgay choGoThieuNam
          size="large"
          style={{ width: '100%' }}
          value={ngay}
          allowClear={false}
          placeholder="Chọn hoặc gõ ngày, VD: 12/11"
          format="DD/MM/YYYY"
          minDate={dayjs().startOf('day')}
          maxDate={dayjs().add(SO_NGAY_DAT_TRUOC, 'day').endOf('day')}
          disabledDate={(d) => !chonDuoc(d)}
          onNgayKhoa={baoKhongChon}
          showToday={false}
          onChange={(d) => {
            if (d && chonDuoc(d)) {
              setNgay(d)
              onChange(null)
            } else if (d) {
              // Gõ tay một ngày không đặt được: báo lý do thay vì im lặng bỏ qua
              baoKhongChon(d)
            }
          }}
          cellRender={(d, info) => {
            if (info.type !== 'date' || !dayjs.isDayjs(d)) return info.originNode
            const n = soKhung.get(d.format('YYYY-MM-DD'))
            const chon = ngay?.isSame(d, 'day')
            // Ô ngày bị khóa: lịch không phản hồi khi bấm, nên tự báo lý do
            const khoa = !chonDuoc(d)
            return (
              <div className="ant-picker-cell-inner" style={{ height: 'auto', lineHeight: 1.15, padding: '2px 4px', minWidth: 30 }}
                title={khoa ? lyDoKhongChon(d) : undefined} onClick={khoa ? () => baoKhongChon(d) : undefined}>
                <div>{d.date()}</div>
                <div style={{ fontSize: 9, minHeight: 10, color: chon ? '#fff' : n === 0 ? token.colorError : token.colorSuccess }}>
                  {n === 0 ? 'Kín' : n || ''}
                </div>
              </div>
            )
          }}
        />
        <Typography.Paragraph type="secondary" style={{ fontSize: 12, margin: '6px 0 0' }}>
          {ngay && <><b>{thuNgay(ngay)}</b>{soConTrong === 0 ? ' · đã kín lịch' : soConTrong ? ` · còn ${soConTrong} khung trống` : ' · không có lịch khám'}. </>}
          Số nhỏ dưới mỗi ngày trong lịch là số khung còn trống.
          {khiHetCho && ' Ngày đã kín chỗ có thể đăng ký danh sách chờ.'}
        </Typography.Paragraph>
      </Col>
      <Col xs={24} md={14}>{danhSachKhung}</Col>
    </Row>
  )
}

/** Nội dung khi giờ gõ vào không có khung đặt được: lý do cụ thể và các khung trống gần nhất để chọn nhanh. */
function KhongCoKhung({ nhap, tatCa, boQuaMaKg, chon }: {
  nhap: string; tatCa: KhungGio[]; boQuaMaKg?: number; chon: (k: KhungGio) => void
}) {
  const kq = lyDoKhongCoKhung(nhap, tatCa, boQuaMaKg)
  if (!kq) return <Typography.Text type="secondary">Không có khung giờ phù hợp</Typography.Text>
  return (
    <div style={{ padding: '4px 0' }}>
      {kq.thongBao.map((t) => (
        <Typography.Paragraph key={t} type="warning" style={{ margin: '0 0 4px' }}>{t}</Typography.Paragraph>
      ))}
      {kq.goiY.length > 0 ? (
        <Flex wrap align="center" gap={8} style={{ marginTop: 8 }}>
          <Typography.Text type="secondary">Khung trống gần nhất:</Typography.Text>
          {kq.goiY.map((k) => (
            // Giữ tiêu điểm ở ô chọn để bấm không đóng danh sách trước khi chọn xong
            <Button key={k.MaKG} size="small" onMouseDown={(e) => e.preventDefault()} onClick={() => chon(k)}>
              {k.GioBatDau.slice(0, 5)}
            </Button>
          ))}
        </Flex>
      ) : <Typography.Text type="secondary">Ngày này không còn khung trống, vui lòng chọn ngày khác.</Typography.Text>}
    </div>
  )
}
