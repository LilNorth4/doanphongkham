import { CompassOutlined, EnvironmentOutlined, FieldTimeOutlined, TeamOutlined } from '@ant-design/icons'
import { Alert, Button, Card, Col, Flex, Row, Statistic, Steps, Tag, Typography } from 'antd'
import dayjs from 'dayjs'
import { useEffect, useState } from 'react'
import { api, type LuotHomNay, type PhieuLoTrinh } from '@/lib/api'
import TuyenDiGoiY from './tuyen-di/TuyenDiGoiY'

/** Chu kỳ tự tải lại (giây): hàng chờ đổi khi bác sĩ gọi số, phòng CLS trả kết quả. */
const CHU_KY = 15

const TRANG_THAI: Record<LuotHomNay['TrangThai'], { ten: string; mau: string }> = {
  DA_CHECK_IN: { ten: 'Đang chờ khám', mau: 'processing' },
  DANG_KHAM: { ten: 'Đang được khám', mau: 'success' },
  CHO_CLS: { ten: 'Đang làm cận lâm sàng', mau: 'purple' },
  DA_CO_KET_QUA: { ten: 'Đã có kết quả, chờ bác sĩ đọc', mau: 'cyan' },
}

const BUOC: Record<PhieuLoTrinh['TrangThai'], 'wait' | 'process' | 'finish'> = {
  CHO_THANH_TOAN: 'wait', CHO_THUC_HIEN: 'wait', DANG_THUC_HIEN: 'process', CO_KET_QUA: 'finish',
}

/** Lộ trình cận lâm sàng theo thứ tự gợi ý (UC15.5): phòng nào xong, phòng nào đang làm, phòng tiếp theo. */
function LoTrinh({ ds }: { ds: PhieuLoTrinh[] }) {
  const tiepTheo = ds.find((p) => p.TrangThai === 'CHO_THUC_HIEN')
  return (
    <>
      {ds.some((p) => p.TrangThai === 'CHO_THANH_TOAN') && (
        <Alert type="warning" showIcon style={{ marginBottom: 8 }} title="Còn dịch vụ chưa tạm thu: vui lòng đến quầy thu ngân trước." />
      )}
      {tiepTheo && !ds.some((p) => p.TrangThai === 'DANG_THUC_HIEN') && (
        <Alert type="info" showIcon style={{ marginBottom: 8 }}
          title={`Phòng tiếp theo: ${tiepTheo.MaSoPhong} – ${tiepTheo.TenDV}${tiepTheo.ThoiGianChoDuKien ? `, chờ khoảng ${tiepTheo.ThoiGianChoDuKien} phút` : ''}`} />
      )}
      <Steps size="small" direction="vertical" items={ds.map((p) => ({
        status: BUOC[p.TrangThai],
        title: `${p.MaSoPhong} · ${p.TenDV}`,
        description: p.TrangThai === 'CO_KET_QUA' ? 'Đã có kết quả' : p.TrangThai === 'DANG_THUC_HIEN' ? 'Đang thực hiện'
          : p.TrangThai === 'CHO_THANH_TOAN' ? 'Chờ tạm thu' : p.ThoiGianChoDuKien ? `Chờ khoảng ${p.ThoiGianChoDuKien} phút` : 'Đang chờ',
      }))} />
    </>
  )
}

function TheLuot({ lk }: { lk: LuotHomNay }) {
  const tt = TRANG_THAI[lk.TrangThai]
  const choKham = lk.TrangThai === 'DA_CHECK_IN' || lk.TrangThai === 'DA_CO_KET_QUA'
  const [moTuyen, setMoTuyen] = useState(false)
  return (
    <Card size="small" title={<Flex gap={8} wrap align="center">Lượt khám hôm nay · {lk.HoTen}<Tag color={tt.mau}>{tt.ten}</Tag></Flex>}
      extra={lk.TrangThai !== 'DANG_KHAM' && (
        <Button type="primary" ghost size="small" icon={<CompassOutlined />} onClick={() => setMoTuyen(true)}>Chỉ đường</Button>
      )}>
      <TuyenDiGoiY maLk={lk.MaLK} open={moTuyen} onClose={() => setMoTuyen(false)} />
      <Typography.Paragraph type="secondary" style={{ marginBottom: 12 }}>
        <EnvironmentOutlined /> Phòng {lk.MaSoPhong} – {lk.TenPhong} · {lk.BacSi} · Mã {lk.MaLichHen}
      </Typography.Paragraph>
      <Row gutter={[16, 16]}>
        <Col xs={12} sm={6}><Statistic title="Số của bạn" value={lk.SoThuTu ?? '—'} styles={{ content: { color: '#1677ff', fontWeight: 700 } }} /></Col>
        <Col xs={12} sm={6}><Statistic title="Đang khám số" value={lk.SoDangKham ?? '—'} /></Col>
        {choKham && (
          <>
            <Col xs={12} sm={6}><Statistic title="Người đứng trước" value={lk.SoNguoiTruoc ?? 0} prefix={<TeamOutlined />} /></Col>
            <Col xs={12} sm={6}>
              <Statistic title="Dự kiến vào khám" prefix={<FieldTimeOutlined />}
                value={lk.GioDuKienVaoKham ? dayjs(lk.GioDuKienVaoKham).format('HH:mm') : '—'}
                suffix={lk.ThoiGianChoDuKien != null ? <Typography.Text type="secondary" style={{ fontSize: 13 }}>~{lk.ThoiGianChoDuKien} phút</Typography.Text> : null} />
            </Col>
          </>
        )}
      </Row>
      {lk.TrangThai === 'DANG_KHAM' && <Alert type="success" showIcon style={{ marginTop: 12 }} title={`Mời bạn vào phòng ${lk.MaSoPhong}`} />}
      {lk.TrangThai === 'CHO_CLS' && lk.LoTrinhCls.length > 0 && <div style={{ marginTop: 12 }}><LoTrinh ds={lk.LoTrinhCls} /></div>}
    </Card>
  )
}

/**
 * UC6.8: thẻ "Lượt khám hôm nay" – số của mình, số đang khám, số người đứng trước, giờ dự kiến vào khám; đang làm cận
 * lâm sàng thì hiện lộ trình phòng. Tự cập nhật mỗi 15 giây; không có lượt nào đã check-in thì không hiện gì.
 */
export default function TheoDoiLuotKham() {
  const [ds, setDs] = useState<LuotHomNay[]>([])

  useEffect(() => {
    let huy = false
    const tai = () => api.luotHomNay().then((d) => { if (!huy) setDs(d) }).catch(() => { /* giữ dữ liệu cũ, lần sau tải lại */ })
    tai()
    const id = setInterval(() => { if (document.visibilityState === 'visible') tai() }, CHU_KY * 1000) // tab ẩn thì nghỉ
    return () => { huy = true; clearInterval(id) }
  }, [])

  if (ds.length === 0) return null
  return <Flex vertical gap={12} style={{ marginBottom: 16 }}>{ds.map((lk) => <TheLuot key={lk.MaLK} lk={lk} />)}</Flex>
}
