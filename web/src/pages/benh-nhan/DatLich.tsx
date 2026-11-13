import { CheckOutlined } from '@ant-design/icons'
import {
  Alert, App, Button, Card, Col, Descriptions, Flex, Form, Input, Modal, Result, Row, Segmented,
  Skeleton, Steps, Tag, Typography, theme,
} from 'antd'
import type { Dayjs } from 'dayjs'
import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { useKieuBuoc, useManHinhNho } from '@/hooks/manHinh'
import { anhChuyenKhoa } from '@/lib/anh'
import { api, LoiApi, type BacSi, type ChuyenKhoa, type DangKyCho, type KhungGio, type LichHen } from '@/lib/api'
import AnhDaiDien from '@/components/AnhDaiDien'
import GioiThieuChuyenKhoa from '@/components/GioiThieuChuyenKhoa'
import ChonBacSi from '@/components/ChonBacSi'
import ChonKhungGio from '@/components/ChonKhungGio'
import ChonNguoiKham, { tenNguoiKham, useNguoiKham } from '@/components/ChonNguoiKham'
import { LICH_CON_HIEU_LUC, TEN_BUOI, thuNgay, tien } from '@/lib/hangSo'

/** Thẻ lựa chọn có viền nổi bật khi được chọn, có thể kèm ảnh đầu thẻ. */
function TheChon({ chon, onClick, anh, children }: {
  chon: boolean; onClick: () => void; anh?: string; children: React.ReactNode
}) {
  const { token } = theme.useToken()
  return (
    <Card hoverable onClick={onClick} cover={anh && <img src={anh} alt="" loading="lazy" className="the-anh" />} style={{
      height: '100%', overflow: 'hidden', borderColor: chon ? token.colorPrimary : undefined,
      boxShadow: chon ? `0 0 0 2px ${token.colorPrimaryBg}` : undefined,
    }}>
      {chon && <CheckOutlined style={{
        position: 'absolute', top: 12, right: 12, padding: 6, borderRadius: '50%', zIndex: 1,
        color: '#fff', background: token.colorPrimary,
      }} />}
      {children}
    </Card>
  )
}

/** Tóm tắt lựa chọn ở các bước trước (chuyên khoa, bác sĩ), kèm nút đổi nhanh. */
function DaChon({ ck, bacSi, doiCk, doiBs }: {
  ck: ChuyenKhoa; bacSi?: BacSi | null; doiCk: () => void; doiBs: () => void
}) {
  const { token } = theme.useToken()
  const o = (nhan: string, noiDung: React.ReactNode, doi: () => void) => (
    <Flex align="center" gap={12} style={{ flex: '1 1 260px', minWidth: 0 }}>
      <div style={{ minWidth: 0, flex: 1 }}>
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>{nhan}</Typography.Text>
        <div>{noiDung}</div>
      </div>
      <Button type="link" size="small" onClick={doi}>Đổi</Button>
    </Flex>
  )
  return (
    <Flex wrap gap={16} style={{
      padding: '12px 16px', marginBottom: 16, borderRadius: token.borderRadiusLG,
      background: token.colorFillQuaternary, border: `1px solid ${token.colorBorderSecondary}`,
    }}>
      {o('Chuyên khoa', <><Typography.Text strong>{ck.TenCK}</Typography.Text>
        <Typography.Text type="secondary"> · phí khám từ {tien(ck.PhiKhamCoBan)}</Typography.Text></>, doiCk)}
      {bacSi !== undefined && o('Bác sĩ', bacSi ? (
        <Flex align="center" gap={8} style={{ minWidth: 0 }}>
          <div style={{ flex: 'none' }}><AnhDaiDien anh={bacSi.AnhDaiDien} hoTen={bacSi.HoTen} co={28} /></div>
          <Typography.Text strong ellipsis>{bacSi.HoTen}</Typography.Text>
          {bacSi.HocHamHocVi && <Tag style={{ margin: 0 }}>{bacSi.HocHamHocVi}</Tag>}
        </Flex>
      ) : <Typography.Text strong>Bác sĩ bất kỳ trong chuyên khoa</Typography.Text>, doiBs)}
    </Flex>
  )
}

/** UC6.1: bệnh nhân đặt lịch khám trên web, lịch ở trạng thái Chờ xác nhận cho tới khi lễ tân duyệt (UC7.2). */
export default function DatLich() {
  const { message } = App.useApp()
  const navigate = useNavigate()
  const [buoc, setBuoc] = useState(0)
  const kieuBuoc = useKieuBuoc()
  const nho = useManHinhNho()
  const [dsCk, setDsCk] = useState<ChuyenKhoa[] | null>(null)
  const [dsBs, setDsBs] = useState<BacSi[] | null>(null)
  const [ck, setCk] = useState<ChuyenKhoa | null>(null)
  const [maBs, setMaBs] = useState<number | null>(null)
  const [kg, setKg] = useState<KhungGio | null>(null)
  const [dsLich, setDsLich] = useState<LichHen[]>([])
  // UC1.7: người khám là bản thân (undefined) hoặc người thân; mở từ trang Người thân thì chọn sẵn qua ?ma_bn=
  const [thamSo] = useSearchParams()
  const dsNguoiKham = useNguoiKham()
  const [maBn, setMaBn] = useState<number | undefined>(thamSo.get('ma_bn') ? Number(thamSo.get('ma_bn')) : undefined)
  const nguoiKham = dsNguoiKham.find((n) => n.MaBN === maBn) ?? dsNguoiKham[0]
  // Mở từ menu "Đặt lịch hộ người thân" (?ho=1): chọn sẵn người thân đầu tiên, chỉ một lần để vẫn đổi lại được
  const datHo = thamSo.get('ho') === '1'
  const coNguoiThan = dsNguoiKham.length > 1
  const daChonSan = useRef(false)
  useEffect(() => {
    // Cùng một trang cho /dat-lich và /dat-lich?ho=1: chuyển về "Đặt lịch khám" thì trả lại người khám là bản thân
    if (!datHo) {
      if (daChonSan.current) {
        daChonSan.current = false
        setMaBn(undefined)
      }
      return
    }
    if (daChonSan.current || !coNguoiThan || maBn !== undefined) return
    daChonSan.current = true
    setMaBn(dsNguoiKham[1].MaBN)
  }, [datHo, coNguoiThan, maBn, dsNguoiKham])
  // BR03 tính riêng từng người khám
  const soLichHieuLuc = dsLich.filter((l) => l.MaBN === nguoiKham?.MaBN && LICH_CON_HIEU_LUC.includes(l.TrangThai)).length
  const [dangGui, setDangGui] = useState(false)
  const [loi, setLoi] = useState<string | null>(null)
  const [maLichHen, setMaLichHen] = useState<string | null>(null)
  const [form] = Form.useForm<{ ly_do?: string; trieu_chung?: string }>()
  const [cho, setCho] = useState<{ ngay: Dayjs } | null>(null)
  const [formCho] = Form.useForm<{ buoi: DangKyCho['Buoi']; ly_do?: string }>()

  useEffect(() => {
    // Mở từ gợi ý của trợ lý sức khỏe hoặc liên kết chuyên khoa (?ma_ck=): chọn sẵn chuyên khoa, sang bước chọn bác sĩ
    const maCkGoiY = Number(thamSo.get('ma_ck'))
    api.dsChuyenKhoa().then((ds) => {
      setDsCk(ds)
      const goiY = ds.find((c) => c.MaCK === maCkGoiY)
      if (goiY) {
        setCk(goiY)
        setBuoc(1)
      }
    }).catch((e) => setLoi(e.message))
    api.lichHenCuaToi().then(setDsLich).catch(() => {})
  }, [thamSo])

  useEffect(() => {
    if (!ck) return
    setDsBs(null)
    api.dsBacSi(ck.MaCK).then(setDsBs).catch((e) => setLoi(e.message))
  }, [ck])

  const bacSi = dsBs?.find((b) => b.MaBS === maBs)

  const datLich = async (v: { ly_do?: string; trieu_chung?: string }) => {
    if (!kg) return
    setDangGui(true)
    setLoi(null)
    try {
      const { ma_lk } = await api.datLich({ ma_kg: kg.MaKG, ly_do: v.ly_do?.trim(), trieu_chung: v.trieu_chung?.trim(), ma_bn: maBn })
      const lh = (await api.lichHenCuaToi()).find((l) => l.MaLK === ma_lk)
      setMaLichHen(lh?.MaLichHen ?? '')
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Đặt lịch thất bại')
      // Khung giờ vừa bị người khác đặt (BR01): quay lại bước chọn giờ
      if (e instanceof LoiApi && e.message.includes('không còn trống')) {
        setKg(null)
        setBuoc(2)
      }
    } finally {
      setDangGui(false)
    }
  }

  const dangKyCho = async (v: { buoi: DangKyCho['Buoi']; ly_do?: string }) => {
    if (!ck || !cho) return
    try {
      await api.dangKyCho({ ma_ck: ck.MaCK, ngay: cho.ngay.format('YYYY-MM-DD'), buoi: v.buoi,
        ma_bs: maBs || undefined, ly_do: v.ly_do?.trim(), ma_bn: maBn })
      setCho(null)
      message.success('Đã đăng ký danh sách chờ. Khi có chỗ trống, hệ thống sẽ giữ chỗ 15 phút và báo cho bạn.')
      navigate('/lich-hen-cua-toi?tab=cho')
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Đăng ký thất bại')
    }
  }

  if (maLichHen !== null) {
    return (
      <Card>
        <Result status="success" title="Đã gửi yêu cầu đặt lịch!"
          subTitle={<>Mã lịch hẹn <b>{maLichHen}</b> · {kg && `${kg.GioBatDau} ${thuNgay(kg.NgayKham)}`}.
            Lịch đang chờ lễ tân xác nhận, bạn sẽ nhận thông báo khi lịch được xác nhận. Khi đi khám, hãy đến quầy lễ tân check-in trước giờ khám 15 phút, mang theo CCCD và thẻ BHYT nếu có.</>}
          extra={[
            <Button type="primary" key="xem" onClick={() => navigate('/lich-hen-cua-toi')}>Xem lịch hẹn của tôi</Button>,
            <Button key="moi" onClick={() => { setMaLichHen(null); setKg(null); setBuoc(0); form.resetFields() }}>
              Đặt lịch khác
            </Button>,
          ]} />
      </Card>
    )
  }

  const duocTiep = [!!ck, maBs !== null, !!kg][buoc] ?? true

  return (
    <Card>
      <Typography.Title level={4} style={{ marginTop: 0 }}>Đặt lịch khám</Typography.Title>
      {datHo && (
        <Alert type="info" showIcon style={{ marginBottom: 12 }}
          title={coNguoiThan ? 'Đặt lịch hộ người thân: chọn người được khám ở ô "Người khám" bên dưới'
            : 'Bạn chưa có hồ sơ người thân để đặt lịch hộ'}
          description={!coNguoiThan && <>Thêm hồ sơ cho con, bố mẹ trong <Link to="/nguoi-than">Người thân</Link>,
            rồi quay lại đây để đặt lịch.</>} />
      )}
      <div style={{ marginBottom: 8 }}><ChonNguoiKham ds={dsNguoiKham} value={maBn} onChange={setMaBn} /></div>
      <Steps current={buoc} size="small" style={{ margin: '8px 0 24px' }} {...kieuBuoc}
        items={[{ title: 'Chuyên khoa' }, { title: 'Bác sĩ' }, { title: 'Ngày giờ' }, { title: 'Xác nhận' }]} />

      {soLichHieuLuc >= 3 && (
        <Alert type="warning" showIcon style={{ marginBottom: 16 }}
          title={`${nguoiKham && maBn ? nguoiKham.HoTen : 'Bạn'} đã có 3 lịch hẹn chưa hoàn thành`}
          description={<>Mỗi bệnh nhân có tối đa 3 lịch hẹn cùng lúc. Hãy hoàn thành hoặc hủy bớt
            trong <Link to="/lich-hen-cua-toi">Lịch hẹn của tôi</Link> trước khi đặt thêm.</>} />
      )}
      {loi && <Alert type="error" showIcon title={loi} style={{ marginBottom: 16 }} closable={{ onClose: () => setLoi(null) }} />}

      {(buoc === 1 || buoc === 2) && ck && (
        <DaChon ck={ck} bacSi={buoc === 2 ? (bacSi ?? null) : undefined}
          doiCk={() => setBuoc(0)} doiBs={() => setBuoc(1)} />
      )}
      {buoc === 1 && ck && <GioiThieuChuyenKhoa key={ck.MaCK} ck={ck} moSan={thamSo.has('ma_ck')} />}

      {buoc === 0 && (dsCk === null ? <Skeleton active /> : (
        <Row gutter={[16, 16]}>
          {dsCk.map((c) => (
            <Col xs={24} sm={12} lg={8} key={c.MaCK}>
              <TheChon chon={ck?.MaCK === c.MaCK} anh={anhChuyenKhoa(c.MaCK, c.AnhDaiDien)}
                onClick={() => { setCk(c); setMaBs(null); setKg(null); setBuoc(1) }}>
                <Typography.Title level={5} style={{ marginTop: 0 }}>{c.TenCK}</Typography.Title>
                <Typography.Paragraph type="secondary" ellipsis={{ rows: 2 }} style={{ minHeight: 44 }}>
                  {c.MoTa}
                </Typography.Paragraph>
                <Typography.Text>Phí khám từ <b>{tien(c.PhiKhamCoBan)}</b></Typography.Text>
              </TheChon>
            </Col>
          ))}
        </Row>
      ))}

      {buoc === 1 && (dsBs === null ? <Skeleton active /> : (
        <ChonBacSi ds={dsBs} tenCk={ck?.TenCK} value={maBs}
          onChange={(ma) => { setMaBs(ma); setKg(null); setBuoc(2) }} />
      ))}

      {buoc === 2 && ck && (
        <ChonKhungGio maCk={ck.MaCK} maBs={maBs || undefined} maBn={nguoiKham?.MaBN} value={kg}
          onChange={setKg}
          khiHetCho={(ngay) => (
            <Flex justify="center" style={{ marginTop: 12 }}>
              <Button disabled={!ngay} onClick={() => {
                if (!ngay) return
                formCho.resetFields()
                setCho({ ngay })
              }}>
                Đăng ký danh sách chờ{ngay ? ` ngày ${ngay.format('DD/MM')}` : ''}
              </Button>
            </Flex>
          )} />
      )}

      {buoc === 3 && ck && kg && (
        <Row gutter={[24, 16]}>
          <Col xs={24} lg={11}>
            <Descriptions bordered column={1} size="small" items={[
              ...(nguoiKham ? [{ key: 'nk', label: 'Người khám', children: <b>{tenNguoiKham(nguoiKham)}</b> }] : []),
              { key: 'ck', label: 'Chuyên khoa', children: ck.TenCK },
              { key: 'bs', label: 'Bác sĩ', children: bacSi?.HoTen ?? kg.BacSi },
              { key: 'tg', label: 'Thời gian', children: <b>{kg.GioBatDau} – {kg.GioKetThuc}, {thuNgay(kg.NgayKham)}</b> },
              { key: 'p', label: 'Phòng', children: `${kg.MaSoPhong} – ${kg.TenPhong}` },
              { key: 'phi', label: 'Phí khám cơ bản', children: tien(ck.PhiKhamCoBan) },
            ]} />
            <Alert type="info" showIcon style={{ marginTop: 16 }} title="Lưu ý" description={
              <ul style={{ margin: 0, paddingInlineStart: 18 }}>
                <li>Sau khi bạn bấm Xác nhận đặt lịch, lễ tân sẽ duyệt rồi lịch mới chuyển sang Đã xác nhận. Lịch chưa được duyệt trước giờ khám sẽ tự hủy.</li>
                <li>Chỉ hủy hoặc đổi lịch trước giờ khám ít nhất 4 giờ, đổi tối đa 2 lần. Đặt nhầm thì được hủy trong 15 phút sau khi đặt.</li>
                <li>Vui lòng đến trước giờ hẹn 15 phút, mang theo CCCD và thẻ BHYT (nếu có).</li>
              </ul>
            } />
          </Col>
          <Col xs={24} lg={13}>
            <Form form={form} layout="vertical" onFinish={datLich} disabled={soLichHieuLuc >= 3}>
              <Form.Item name="ly_do" label="Lý do khám" rules={[{ max: 500 }]}>
                <Input placeholder="VD: Khám sức khỏe định kỳ, tái khám huyết áp..." />
              </Form.Item>
              <Form.Item name="trieu_chung" label="Triệu chứng (nếu có)" rules={[{ max: 500 }]}
                extra="Giúp bác sĩ chuẩn bị trước khi khám.">
                <Input.TextArea rows={4} placeholder="VD: Ho, sốt nhẹ 3 ngày nay..." showCount maxLength={500} />
              </Form.Item>
              <Button type="primary" htmlType="submit" size="large" block loading={dangGui}>
                Xác nhận đặt lịch
              </Button>
            </Form>
          </Col>
        </Row>
      )}

      <Flex justify="space-between" className={nho ? 'thanh-duoi-mobile' : undefined} style={{ marginTop: 24 }}>
        <Button disabled={buoc === 0} onClick={() => setBuoc(buoc - 1)}>Quay lại</Button>
        {buoc < 3 && <Button type="primary" disabled={!duocTiep} onClick={() => setBuoc(buoc + 1)}>Tiếp tục</Button>}
      </Flex>

      <Modal title={`Đăng ký danh sách chờ – ${ck?.TenCK ?? ''}`} open={!!cho} onCancel={() => setCho(null)}
        okText="Đăng ký" onOk={() => formCho.submit()} destroyOnHidden>
        <Typography.Paragraph type="secondary">
          Ngày {cho && thuNgay(cho.ngay)}{bacSi ? `, ${bacSi.HoTen}` : ', bác sĩ bất kỳ'}. Khi có người hủy lịch,
          khung giờ phù hợp sẽ được giữ cho bạn 15 phút. Mỗi người tối đa 2 đăng ký chờ.
        </Typography.Paragraph>
        <Form form={formCho} layout="vertical" onFinish={dangKyCho} initialValues={{ buoi: 'CA_NGAY' }}>
          <Form.Item name="buoi" label="Buổi mong muốn">
            <Segmented block options={(['CA_NGAY', 'SANG', 'CHIEU'] as const).map((b) => ({ value: b, label: TEN_BUOI[b] }))} />
          </Form.Item>
          <Form.Item name="ly_do" label="Lý do khám" rules={[{ max: 500 }]}>
            <Input />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}
