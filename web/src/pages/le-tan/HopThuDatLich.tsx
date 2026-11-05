import { CalendarOutlined, CloseCircleOutlined, MessageOutlined, ReloadOutlined, SendOutlined } from '@ant-design/icons'
import { App, Badge, Button, Card, Col, Descriptions, Empty, Flex, Input, List, Modal, Row, Segmented, Tag, Typography, theme } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api, LoiApi, type TinNhan, type TrangThaiYeuCau, type YeuCauDatLich } from '@/lib/api'
import { SU_KIEN_SO_TIN_NHAN, thuNgay } from '@/lib/hangSo'

const TEN_KENH = { ZALO: { ten: 'Zalo', mau: 'blue' }, MESSENGER: { ten: 'Messenger', mau: 'purple' } }
const TEN_NGUOI_GUI: Record<TinNhan['NguoiGui'], string> = { NGUOI_DUNG: 'Khách', TRO_LY: 'Trợ lý', LE_TAN: 'Lễ tân', HE_THONG: 'Tự động' }

/**
 * UC7.14: hộp thư đặt lịch. Tin nhắn Zalo / Messenger được bóc thành yêu cầu (họ tên, SĐT, chuyên khoa, ngày muốn khám);
 * lễ tân xem hội thoại, nhắn lại, đặt lịch (màn đặt lịch hộ điền sẵn, kênh Tin nhắn) hoặc đóng yêu cầu.
 */
export default function HopThuDatLich() {
  const { message } = App.useApp()
  const { token } = theme.useToken()
  const navigate = useNavigate()
  const [params, setParams] = useSearchParams()
  const [trangThai, setTrangThai] = useState<TrangThaiYeuCau>('CHO_XU_LY')
  const [ds, setDs] = useState<YeuCauDatLich[] | null>(null)
  const [chon, setChon] = useState<(YeuCauDatLich & { TinNhan: TinNhan[] }) | null>(null)
  const [traLoi, setTraLoi] = useState('')
  const [dangGui, setDangGui] = useState(false)
  const [moDong, setMoDong] = useState(false)
  const [lyDoDong, setLyDoDong] = useState('')
  const [cheDoThu, setCheDoThu] = useState(false)
  const cuoi = useRef<HTMLDivElement>(null)
  const maChon = Number(params.get('yc')) || null

  const taiDs = useCallback(async () => {
    try {
      const d = await api.dsYeuCauDatLich(trangThai)
      setDs(d)
      if (trangThai === 'CHO_XU_LY') window.dispatchEvent(new CustomEvent(SU_KIEN_SO_TIN_NHAN, { detail: d.length }))
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được hộp thư')
    }
  }, [trangThai, message])

  const taiChiTiet = useCallback(async (ma: number) => {
    try {
      setChon(await api.yeuCauDatLich(ma))
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được yêu cầu')
    }
  }, [message])

  useEffect(() => { taiDs() }, [taiDs])
  useEffect(() => {
    const id = setInterval(() => { taiDs(); if (maChon) taiChiTiet(maChon) }, 20_000)
    return () => clearInterval(id)
  }, [taiDs, taiChiTiet, maChon])
  useEffect(() => { if (maChon) taiChiTiet(maChon); else setChon(null) }, [maChon, taiChiTiet])
  useEffect(() => { cuoi.current?.scrollIntoView({ block: 'nearest' }) }, [chon?.TinNhan.length])
  useEffect(() => { api.cauHinh().then((c) => setCheDoThu(c.che_do_thu)).catch(() => {}) }, [])

  const chonYeuCau = (ma: number) => setParams({ yc: String(ma) })

  const gui = async () => {
    if (!chon || !traLoi.trim()) return
    setDangGui(true)
    try {
      setChon(await api.traLoiYeuCau(chon.MaYC, traLoi.trim()))
      setTraLoi('')
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không gửi được tin nhắn')
    } finally {
      setDangGui(false)
    }
  }

  const dong = async () => {
    if (!chon || !lyDoDong.trim()) return
    try {
      setChon(await api.dongYeuCau(chon.MaYC, lyDoDong.trim()))
      setMoDong(false)
      setLyDoDong('')
      message.success('Đã đóng yêu cầu')
      taiDs()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không đóng được yêu cầu')
    }
  }

  const choXuLy = chon?.TrangThai === 'CHO_XU_LY'

  return (
    <Card>
      <Flex justify="space-between" align="center" wrap gap={12} style={{ marginBottom: 12 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>Hộp thư đặt lịch</Typography.Title>
        <Flex gap={8} wrap>
          {cheDoThu && <Button icon={<MessageOutlined />} href="/nhan-tin-thu" target="_blank">Nhắn tin thử</Button>}
          <Button icon={<ReloadOutlined />} onClick={() => { taiDs(); if (maChon) taiChiTiet(maChon) }}>Làm mới</Button>
        </Flex>
      </Flex>
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={9}>
          <Segmented<TrangThaiYeuCau> value={trangThai} onChange={setTrangThai} style={{ marginBottom: 12 }}
            options={[{ value: 'CHO_XU_LY', label: 'Chờ xử lý' }, { value: 'DA_XU_LY', label: 'Đã xử lý' }]} />
          <List loading={!ds} dataSource={ds ?? []} locale={{ emptyText: trangThai === 'CHO_XU_LY' ? 'Không có yêu cầu chờ xử lý' : 'Chưa có yêu cầu đã xử lý' }}
            renderItem={(y) => (
              <List.Item onClick={() => chonYeuCau(y.MaYC)} style={{
                cursor: 'pointer', paddingInline: 8, borderRadius: 8,
                background: y.MaYC === maChon ? token.colorPrimaryBg : undefined,
              }}>
                <Flex vertical style={{ width: '100%', minWidth: 0 }}>
                  <Flex justify="space-between" gap={8}>
                    <Typography.Text strong ellipsis>{y.HoTen ?? y.TenHienThi ?? 'Khách chưa xưng tên'}</Typography.Text>
                    <Tag color={TEN_KENH[y.KenhNhanTin].mau} style={{ marginInlineEnd: 0 }}>{TEN_KENH[y.KenhNhanTin].ten}</Tag>
                  </Flex>
                  <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                    {[y.SDT ?? 'chưa có SĐT', y.TenCK, y.NgayMongMuon && dayjs(y.NgayMongMuon).format('DD/MM')].filter(Boolean).join(' · ')}
                  </Typography.Text>
                  <Typography.Text type="secondary" ellipsis style={{ fontSize: 12 }}>
                    {y.TrangThai === 'DA_XU_LY' ? (y.MaLichHen ? `Đã đặt lịch ${y.MaLichHen}` : `Đã đóng: ${y.GhiChuXuLy}`) : y.TinCuoi}
                  </Typography.Text>
                </Flex>
              </List.Item>
            )} />
        </Col>
        <Col xs={24} lg={15}>
          {!chon ? <Empty description="Chọn một yêu cầu để xem hội thoại" style={{ marginTop: 48 }} /> : (
            <Flex vertical gap={12}>
              <Descriptions size="small" column={{ xs: 1, md: 2 }} bordered
                title={<Flex gap={8} align="center">Yêu cầu #{chon.MaYC} <Tag color={TEN_KENH[chon.KenhNhanTin].mau}>{TEN_KENH[chon.KenhNhanTin].ten}</Tag>
                  {choXuLy ? <Badge status="processing" text="Chờ xử lý" /> : <Badge status="success" text="Đã xử lý" />}</Flex>}>
                <Descriptions.Item label="Họ tên">{chon.HoTen ?? <Typography.Text type="warning">Chưa có</Typography.Text>}</Descriptions.Item>
                <Descriptions.Item label="SĐT">{chon.SDT ?? <Typography.Text type="warning">Chưa có</Typography.Text>}</Descriptions.Item>
                <Descriptions.Item label="Chuyên khoa">{chon.TenCK ?? '—'}</Descriptions.Item>
                <Descriptions.Item label="Ngày muốn khám">{chon.NgayMongMuon ? thuNgay(chon.NgayMongMuon) : '—'}</Descriptions.Item>
                {!choXuLy && (
                  <Descriptions.Item label="Kết quả" span={2}>
                    {chon.MaLichHen ? `Đã đặt lịch ${chon.MaLichHen}` : `Đã đóng: ${chon.GhiChuXuLy}`}
                    {chon.LeTan && ` · ${chon.LeTan}`}{chon.ThoiDiemXuLy && ` · ${dayjs(chon.ThoiDiemXuLy).format('HH:mm DD/MM')}`}
                  </Descriptions.Item>
                )}
              </Descriptions>
              {choXuLy && (
                <Flex gap={8} wrap>
                  <Button type="primary" icon={<CalendarOutlined />} onClick={() => navigate(`/le-tan/dat-lich?yc=${chon.MaYC}`)}>
                    Đặt lịch cho yêu cầu này
                  </Button>
                  <Button danger icon={<CloseCircleOutlined />} onClick={() => setMoDong(true)}>Đóng không đặt lịch</Button>
                </Flex>
              )}
              <div style={{ border: `1px solid ${token.colorBorderSecondary}`, borderRadius: 8, padding: 12, maxHeight: 420, overflowY: 'auto', background: token.colorFillQuaternary }}>
                <Flex vertical gap={8}>
                  {chon.TinNhan.map((t) => {
                    const khach = t.NguoiGui === 'NGUOI_DUNG'
                    return (
                      <Flex key={t.MaTN} justify={khach ? 'flex-start' : 'flex-end'}>
                        <div style={{
                          maxWidth: '80%', padding: '6px 10px', borderRadius: 10, whiteSpace: 'pre-wrap',
                          background: khach ? token.colorBgContainer : t.NguoiGui === 'LE_TAN' ? token.colorPrimaryBg : token.colorSuccessBg,
                          border: `1px solid ${token.colorBorderSecondary}`,
                        }}>
                          <Typography.Text type="secondary" style={{ fontSize: 11 }}>
                            {TEN_NGUOI_GUI[t.NguoiGui]} · {dayjs(t.ThoiGian).format('HH:mm DD/MM')}
                          </Typography.Text>
                          <div>{t.NoiDung}</div>
                        </div>
                      </Flex>
                    )
                  })}
                  <div ref={cuoi} />
                </Flex>
              </div>
              <Flex gap={8}>
                <Input.TextArea autoSize={{ minRows: 1, maxRows: 4 }} maxLength={1000} value={traLoi} onChange={(e) => setTraLoi(e.target.value)}
                  placeholder="Nhắn lại cho khách" onPressEnter={(e) => { if (!e.shiftKey) { e.preventDefault(); gui() } }} />
                <Button type="primary" icon={<SendOutlined />} loading={dangGui} disabled={!traLoi.trim()} onClick={gui}>Gửi</Button>
              </Flex>
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                Tin nhắn lưu trong hội thoại; gửi sang Zalo / Messenger khi phòng khám kết nối tài khoản Zalo OA / trang Facebook.
              </Typography.Text>
            </Flex>
          )}
        </Col>
      </Row>
      <Modal title="Đóng yêu cầu không đặt lịch" open={moDong} onCancel={() => setMoDong(false)} onOk={dong}
        okText="Đóng yêu cầu" okButtonProps={{ danger: true, disabled: !lyDoDong.trim() }} cancelText="Hủy">
        <Input.TextArea rows={3} maxLength={255} value={lyDoDong} onChange={(e) => setLyDoDong(e.target.value)}
          placeholder="Lý do (VD: khách đổi ý, gọi không liên lạc được)" />
      </Modal>
    </Card>
  )
}
