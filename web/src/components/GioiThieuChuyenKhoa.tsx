import { Collapse, Col, Row, Typography, theme } from 'antd'
import { baiGioiThieuCk } from '@/lib/gioiThieuChuyenKhoa'
import type { ChuyenKhoa } from '@/lib/api'

interface Props {
  ck: ChuyenKhoa
  /** Mở sẵn phần giới thiệu (VD vào từ liên kết chuyên khoa ở chân trang) */
  moSan?: boolean
}

function DanhSach({ tieuDe, muc }: { tieuDe: string; muc: string[] }) {
  return (
    <div>
      <Typography.Title level={5} style={{ marginTop: 0, marginBottom: 8 }}>{tieuDe}</Typography.Title>
      <ul style={{ margin: 0, paddingInlineStart: 18, lineHeight: 1.7 }}>
        {muc.map((m) => <li key={m}>{m}</li>)}
      </ul>
    </div>
  )
}

/** Bài giới thiệu chuyên khoa (khám gì, bệnh thường gặp, khi nào nên khám, chuẩn bị) ở bước chọn bác sĩ. */
export default function GioiThieuChuyenKhoa({ ck, moSan }: Props) {
  const { token } = theme.useToken()
  const bai = baiGioiThieuCk(ck.TenCK)
  if (!bai && !ck.MoTa) return null
  return (
    <Collapse defaultActiveKey={moSan ? ['gt'] : []} style={{ marginBottom: 16, background: token.colorBgContainer }}
      items={[{
        key: 'gt',
        label: <Typography.Text strong>Giới thiệu chuyên khoa {ck.TenCK}</Typography.Text>,
        children: bai ? (
          <>
            <Typography.Paragraph style={{ fontSize: 15 }}>{bai.tongQuan}</Typography.Paragraph>
            <Row gutter={[24, 20]}>
              <Col xs={24} md={12}><DanhSach tieuDe="Bệnh thường gặp" muc={bai.benhThuongGap} /></Col>
              <Col xs={24} md={12}><DanhSach tieuDe="Khi nào nên đi khám" muc={bai.khiNaoNenKham} /></Col>
              <Col xs={24} md={12}><DanhSach tieuDe="Dịch vụ tại phòng khám" muc={bai.dichVu} /></Col>
              <Col xs={24} md={12}><DanhSach tieuDe="Chuẩn bị trước khi khám" muc={bai.chuanBi} /></Col>
            </Row>
            <Typography.Paragraph type="secondary" style={{ marginTop: 16, marginBottom: 0, fontSize: 12 }}>
              Thông tin chỉ mang tính tham khảo. Trường hợp khẩn cấp (khó thở, đau ngực dữ dội, trẻ li bì…) hãy đến cơ sở
              cấp cứu gần nhất.
            </Typography.Paragraph>
          </>
        ) : <Typography.Paragraph style={{ marginBottom: 0 }}>{ck.MoTa}</Typography.Paragraph>,
      }]} />
  )
}
