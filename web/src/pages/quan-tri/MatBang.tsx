import {
  AimOutlined, DeleteOutlined, EditOutlined, NodeIndexOutlined, PictureOutlined, PlusOutlined, ReloadOutlined, SelectOutlined,
} from '@ant-design/icons'
import {
  Alert, App, Button, Card, Col, Empty, Flex, Form, Input, InputNumber, Modal, Popconfirm, Row,
  Segmented, Space, Tag, Typography, Upload,
} from 'antd'
import { useCallback, useEffect, useMemo, useRef, useState, type MouseEvent as SuKienChuot } from 'react'
import { useManHinhNho } from '@/hooks/manHinh'
import { api, type DiemNut, type PhongQuanLy, type SoDoMatBang } from '@/lib/api'
import { TEN_LOAI_DIEM } from '@/lib/hangSo'
import ChiTietDiem from './mat-bang/ChiTietDiem'
import ChiTietDoan from './mat-bang/ChiTietDoan'
import { thongBaoLoi, type CheDo, type GiaTriDiem, type ThuDuong } from './mat-bang/chung'
import FormDiem from './mat-bang/FormDiem'
import ThuChiDuong from './mat-bang/ThuChiDuong'


/**
 * UC3.9: sơ đồ mặt bằng từng tầng. Điểm nút (cửa phòng, hành lang, cầu thang...) đặt trên ảnh mặt bằng,
 * đoạn đường nối các điểm làm đồ thị chỉ đường (BR22). Kéo thả điểm để đổi vị trí, độ dài đoạn tự tính lại.
 */
export default function MatBang() {
  const nho = useManHinhNho()
  const { message } = App.useApp()
  const [soDo, setSoDo] = useState<SoDoMatBang | null>(null)
  const [dsPhong, setDsPhong] = useState<PhongQuanLy[]>([])
  const [maTang, setMaTang] = useState<number>()
  const [cheDo, setCheDo] = useState<CheDo>('chon')
  const [chon, setChon] = useState<{ diem?: number; doan?: number }>({})
  const [diemNoi, setDiemNoi] = useState<number | null>(null)
  const [diemMoi, setDiemMoi] = useState<{ x: number; y: number } | null>(null)
  const [suaTang, setSuaTang] = useState<'moi' | 'sua' | null>(null)
  const [keo, setKeo] = useState<{ ma: number; x: number; y: number } | null>(null)
  const [kichThuocAnh, setKichThuocAnh] = useState<{ w: number; h: number } | null>(null)
  const [duong, setDuong] = useState<ThuDuong>({ tranh: false, kq: null })
  const [formDiem] = Form.useForm<GiaTriDiem>()
  const [formTang] = Form.useForm<{ so_tang: number; ten_tang: string; ti_le: number }>()
  const svg = useRef<SVGSVGElement>(null)
  const daKeo = useRef(false)

  const tai = useCallback(async () => {
    try {
      const [s, p] = await Promise.all([api.soDoMatBang(), api.qlPhong()])
      setSoDo(s)
      setDsPhong(p)
      setMaTang((m) => (m && s.Tang.some((t) => t.MaTang === m) ? m : s.Tang[0]?.MaTang))
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }, [message])
  useEffect(() => { tai() }, [tai])

  const tang = soDo?.Tang.find((t) => t.MaTang === maTang)
  const moiDiem = useMemo(() => new Map((soDo?.Tang ?? []).flatMap((t) => t.Diem.map((d) => [d.MaDiem, { ...d, TenTang: t.TenTang }]))), [soDo])
  const diemTang = useMemo(() => tang?.Diem.map((d) => (keo?.ma === d.MaDiem ? { ...d, ToaDoX: keo.x, ToaDoY: keo.y } : d)) ?? [], [tang, keo])
  const viTri = useMemo(() => new Map(diemTang.map((d) => [d.MaDiem, d])), [diemTang])
  const doanTang = (soDo?.Doan ?? []).filter((d) => viTri.has(d.MaDiemDau) && viTri.has(d.MaDiemCuoi))
  // Điểm có đoạn nối sang tầng khác (cầu thang, thang máy)
  const sangTang = useMemo(() => {
    const m = new Map<number, string[]>()
    for (const d of soDo?.Doan ?? []) {
      if (d.LoaiDoan === 'DI_BO') continue
      for (const [a, b] of [[d.MaDiemDau, d.MaDiemCuoi], [d.MaDiemCuoi, d.MaDiemDau]]) {
        const den = moiDiem.get(b)
        if (den) m.set(a, [...(m.get(a) ?? []), den.TenTang])
      }
    }
    return m
  }, [soDo, moiDiem])

  // Khung vẽ theo kích thước ảnh mặt bằng; chưa có ảnh thì đủ chứa mọi điểm
  const rong = kichThuocAnh?.w ?? Math.max(800, ...diemTang.map((d) => d.ToaDoX + 80))
  const cao = kichThuocAnh?.h ?? Math.max(600, ...diemTang.map((d) => d.ToaDoY + 80))
  useEffect(() => {
    setKichThuocAnh(null)
    if (!tang?.AnhMatBang) return
    const img = new Image()
    img.onload = () => setKichThuocAnh({ w: img.naturalWidth, h: img.naturalHeight })
    img.src = tang.AnhMatBang
  }, [tang?.AnhMatBang])

  const duongDiem = new Set(duong.kq?.Diem ?? [])
  const duongDoan = new Set(duong.kq?.Doan ?? [])

  /** Tọa độ chuột trên khung vẽ (đơn vị điểm ảnh của ảnh mặt bằng). */
  const toaDo = (e: { clientX: number; clientY: number }) => {
    const p = svg.current!.createSVGPoint()
    p.x = e.clientX
    p.y = e.clientY
    const q = p.matrixTransform(svg.current!.getScreenCTM()!.inverse())
    return { x: Math.max(0, Math.round(q.x)), y: Math.max(0, Math.round(q.y)) }
  }

  const bamNen = (e: SuKienChuot<SVGSVGElement>) => {
    if (e.target !== e.currentTarget && (e.target as Element).getAttribute('data-nen') == null) return
    if (cheDo === 'them') {
      const p = toaDo(e)
      setDiemMoi(p)
      formDiem.setFieldsValue({ ten_diem: '', loai_diem: 'HANH_LANG', ma_phong: null, ...p })
    } else {
      setChon({})
    }
  }

  const bamDiem = async (d: DiemNut) => {
    if (daKeo.current) return
    if (cheDo === 'noi') {
      if (diemNoi == null) {
        setDiemNoi(d.MaDiem)
        return
      }
      if (diemNoi === d.MaDiem) {
        setDiemNoi(null)
        return
      }
      try {
        await api.themDoan({ ma_diem_dau: diemNoi, ma_diem_cuoi: d.MaDiem })
        message.success('Đã nối đoạn đường')
        setDiemNoi(d.MaDiem)
        tai()
      } catch (e) {
        message.error(thongBaoLoi(e))
      }
      return
    }
    if (cheDo === 'chi-duong') {
      setDuong((x) => (x.tu == null || x.den != null ? { ...x, tu: d.MaDiem, den: undefined, kq: null } : { ...x, den: d.MaDiem }))
      return
    }
    setChon({ diem: d.MaDiem })
  }

  // Kéo thả điểm ở chế độ Chọn
  const batDauKeo = (e: SuKienChuot, d: DiemNut) => {
    if (cheDo !== 'chon') return
    e.stopPropagation()
    daKeo.current = false
    setKeo({ ma: d.MaDiem, x: d.ToaDoX, y: d.ToaDoY })
  }
  const diChuyen = (e: SuKienChuot<SVGSVGElement>) => {
    if (!keo) return
    daKeo.current = true
    setKeo({ ...keo, ...toaDo(e) })
  }
  const thaKeo = async () => {
    if (!keo) return
    const d = moiDiem.get(keo.ma)
    const cu = keo
    setKeo(null)
    if (!d || !daKeo.current || (d.ToaDoX === cu.x && d.ToaDoY === cu.y)) {
      setTimeout(() => { daKeo.current = false })
      return
    }
    try {
      await api.suaDiem(d.MaDiem, { ten_diem: d.TenDiem, loai_diem: d.LoaiDiem, x: cu.x, y: cu.y, ma_phong: d.MaPhong })
      await tai()
    } catch (e) {
      message.error(thongBaoLoi(e))
    } finally {
      setTimeout(() => { daKeo.current = false })
    }
  }

  const luuDiemMoi = async (v: GiaTriDiem) => {
    try {
      const { ma_diem } = await api.themDiem({ ...v, ma_tang: maTang!, ten_diem: v.ten_diem || undefined })
      message.success('Đã thêm điểm')
      setDiemMoi(null)
      setChon({ diem: ma_diem })
      tai()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }

  const timDuong = async () => {
    if (duong.tu == null || duong.den == null) return
    try {
      const kq = await api.chiDuong(duong.tu, duong.den, duong.tranh)
      setDuong((x) => ({ ...x, kq }))
      const dau = moiDiem.get(duong.tu)
      if (dau) setMaTang(dau.MaTang)
    } catch (e) {
      setDuong((x) => ({ ...x, kq: null }))
      message.error(thongBaoLoi(e))
    }
  }
  useEffect(() => { if (duong.tu != null && duong.den != null) timDuong() }, [duong.tu, duong.den, duong.tranh]) // eslint-disable-line react-hooks/exhaustive-deps

  const moTang = (loai: 'moi' | 'sua') => {
    setSuaTang(loai)
    formTang.setFieldsValue(loai === 'moi' || !tang
      ? { so_tang: Math.max(0, ...(soDo?.Tang ?? []).map((t) => t.SoTang)) + 1, ten_tang: '', ti_le: 0.05 }
      : { so_tang: tang.SoTang, ten_tang: tang.TenTang, ti_le: Number(tang.TiLe) })
  }
  const luuTang = async (v: { so_tang: number; ten_tang: string; ti_le: number }) => {
    try {
      if (suaTang === 'moi') {
        const { ma_tang } = await api.themTang(v)
        setMaTang(ma_tang)
      } else if (tang) {
        await api.suaTang(tang.MaTang, v)
      }
      message.success('Đã lưu tầng')
      setSuaTang(null)
      tai()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }
  const xoaTang = async () => {
    try {
      await api.xoaTang(tang!.MaTang)
      message.success('Đã xóa tầng')
      setMaTang(undefined)
      tai()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }
  const taiAnh = async (tep: File) => {
    try {
      await api.doiAnhTang(tang!.MaTang, tep)
      message.success('Đã cập nhật ảnh mặt bằng')
      tai()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
    return false
  }

  if (!soDo) return <Card loading />

  const diemChon = chon.diem != null ? moiDiem.get(chon.diem) : undefined
  const doanChon = chon.doan != null ? soDo.Doan.find((d) => d.MaDoan === chon.doan) : undefined
  const phongChuaCo = dsPhong.filter((p) => p.MaTang === maTang && !p.CoTrenSoDo)
  const r = Math.max(8, Math.round(Math.max(rong, cao) / 90))      // bán kính điểm theo cỡ ảnh

  const HUONG_DAN: Record<CheDo, string> = {
    chon: 'Bấm vào điểm hoặc đoạn đường để xem, sửa; kéo điểm để đổi vị trí.',
    them: 'Bấm vào chỗ trống trên sơ đồ để đặt điểm mới.',
    noi: diemNoi == null ? 'Bấm điểm đầu, rồi bấm lần lượt các điểm tiếp theo để nối thành đường đi bộ.'
      : `Đang nối từ "${moiDiem.get(diemNoi)?.TenDiem}". Bấm điểm tiếp theo, bấm lại điểm này để dừng.`,
    'chi-duong': 'Bấm điểm xuất phát rồi điểm đến (hoặc chọn ở khung bên phải) để thử chỉ đường.',
  }

  return (
    <Flex vertical gap={16}>
      <Card styles={{ body: { padding: nho ? 12 : 16 } }}>
        <Flex justify="space-between" align="center" wrap gap={12}>
          <Space wrap>
            <Typography.Title level={4} style={{ margin: 0 }}>Sơ đồ mặt bằng</Typography.Title>
            <Segmented value={maTang} onChange={(v) => { setMaTang(v as number); setChon({}); setDiemNoi(null) }}
              options={soDo.Tang.map((t) => ({ value: t.MaTang, label: t.TenTang }))} />
          </Space>
          <Space wrap>
            <Button icon={<PlusOutlined />} onClick={() => moTang('moi')}>Thêm tầng</Button>
            {tang && (
              <>
                <Button icon={<EditOutlined />} onClick={() => moTang('sua')}>Sửa tầng</Button>
                <Upload accept="image/png,image/jpeg,image/webp" showUploadList={false} beforeUpload={taiAnh}>
                  <Button icon={<PictureOutlined />}>{tang.AnhMatBang ? 'Đổi ảnh mặt bằng' : 'Tải ảnh mặt bằng'}</Button>
                </Upload>
                <Popconfirm title={`Xóa ${tang.TenTang}?`} description="Chỉ xóa được tầng không còn phòng và điểm trên sơ đồ."
                  okText="Xóa" okButtonProps={{ danger: true }} cancelText="Đóng" onConfirm={xoaTang}>
                  <Button danger icon={<DeleteOutlined />} aria-label="Xóa tầng" />
                </Popconfirm>
              </>
            )}
            <Button icon={<ReloadOutlined />} onClick={tai} aria-label="Làm mới" />
          </Space>
        </Flex>
      </Card>

      {!tang ? <Card><Empty description="Chưa có tầng nào. Thêm tầng để bắt đầu vẽ sơ đồ." /></Card> : (
        <Row gutter={[16, 16]}>
          <Col xs={24} xl={16}>
            <Card size="small" styles={{ body: { padding: 8 } }}>
              <Flex justify="space-between" align="center" wrap gap={8} style={{ marginBottom: 8 }}>
                <Segmented value={cheDo} onChange={(v) => { setCheDo(v as CheDo); setDiemNoi(null); setChon({}) }}
                  options={[
                    { value: 'chon', label: 'Chọn', icon: <SelectOutlined /> },
                    { value: 'them', label: 'Thêm điểm', icon: <PlusOutlined /> },
                    { value: 'noi', label: 'Nối đường', icon: <NodeIndexOutlined /> },
                    { value: 'chi-duong', label: 'Chỉ đường', icon: <AimOutlined /> },
                  ]} />
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                  Tỉ lệ {Number(tang.TiLe)} m / điểm ảnh
                </Typography.Text>
              </Flex>
              <Alert type="info" showIcon title={HUONG_DAN[cheDo]} style={{ marginBottom: 8 }} />
              <div style={{ overflow: 'auto', border: '1px solid #f0f0f0', borderRadius: 8, background: '#fafafa' }}>
                <svg ref={svg} viewBox={`0 0 ${rong} ${cao}`} width="100%" style={{ display: 'block', minWidth: 600, aspectRatio: `${rong} / ${cao}`,
                  cursor: cheDo === 'them' ? 'crosshair' : keo ? 'grabbing' : 'default', userSelect: 'none' }}
                  onClick={bamNen} onMouseMove={diChuyen} onMouseUp={thaKeo} onMouseLeave={thaKeo}>
                  <defs>
                    <pattern id="luoi" width="50" height="50" patternUnits="userSpaceOnUse">
                      <path d="M 50 0 L 0 0 0 50" fill="none" stroke="#e8e8e8" strokeWidth="1" />
                    </pattern>
                  </defs>
                  {tang.AnhMatBang
                    ? <image href={tang.AnhMatBang} x={0} y={0} width={rong} height={cao} data-nen="" />
                    : <rect x={0} y={0} width={rong} height={cao} fill="url(#luoi)" data-nen="" />}

                  {doanTang.map((d) => {
                    const a = viTri.get(d.MaDiemDau)!
                    const b = viTri.get(d.MaDiemCuoi)!
                    const tren = duongDoan.has(d.MaDoan)
                    const dangChon = chon.doan === d.MaDoan
                    return (
                      <g key={d.MaDoan} style={{ cursor: cheDo === 'chon' ? 'pointer' : undefined }}
                        onClick={(e) => { e.stopPropagation(); if (cheDo === 'chon') setChon({ doan: d.MaDoan }) }}>
                        <line x1={a.ToaDoX} y1={a.ToaDoY} x2={b.ToaDoX} y2={b.ToaDoY} stroke="transparent" strokeWidth={r * 1.6} />
                        <line x1={a.ToaDoX} y1={a.ToaDoY} x2={b.ToaDoX} y2={b.ToaDoY}
                          stroke={tren ? '#f5222d' : dangChon ? '#1677ff' : '#8c8c8c'} strokeWidth={tren || dangChon ? r / 2 : r / 4}
                          strokeLinecap="round" />
                        <text x={(a.ToaDoX + b.ToaDoX) / 2} y={(a.ToaDoY + b.ToaDoY) / 2 - r / 2} fontSize={r * 1.1}
                          textAnchor="middle" fill="#595959" style={{ pointerEvents: 'none' }}>{Number(d.DoDai)} m</text>
                      </g>
                    )
                  })}

                  {diemTang.map((d) => {
                    const loai = TEN_LOAI_DIEM[d.LoaiDiem]
                    const noi = diemNoi === d.MaDiem
                    const dangChon = chon.diem === d.MaDiem
                    const laDauCuoi = d.MaDiem === duong.tu || d.MaDiem === duong.den
                    return (
                      <g key={d.MaDiem} style={{ cursor: cheDo === 'chon' ? 'grab' : 'pointer' }}
                        onMouseDown={(e) => batDauKeo(e, d)} onClick={(e) => { e.stopPropagation(); bamDiem(d) }}>
                        {(noi || dangChon || laDauCuoi) && (
                          <circle cx={d.ToaDoX} cy={d.ToaDoY} r={r * 1.7} fill="none" strokeWidth={r / 3}
                            stroke={laDauCuoi ? '#f5222d' : noi ? '#fa8c16' : '#1677ff'} />
                        )}
                        <circle cx={d.ToaDoX} cy={d.ToaDoY} r={r} fill={loai.mau} stroke="#fff" strokeWidth={r / 4}
                          opacity={duong.kq && !duongDiem.has(d.MaDiem) ? 0.45 : 1} />
                        {sangTang.has(d.MaDiem) && (
                          <text x={d.ToaDoX} y={d.ToaDoY + r * 0.4} fontSize={r * 1.1} textAnchor="middle" fill="#fff"
                            style={{ pointerEvents: 'none' }}>↕</text>
                        )}
                        <text x={d.ToaDoX + r * 1.4} y={d.ToaDoY + r * 0.4} fontSize={r * 1.2} fill="#262626" stroke="#fff"
                          strokeWidth={r / 3} paintOrder="stroke" style={{ pointerEvents: 'none' }}>
                          {d.MaSoPhong ?? d.TenDiem}
                        </text>
                      </g>
                    )
                  })}
                </svg>
              </div>
              <Flex wrap gap={8} style={{ marginTop: 8 }}>
                {Object.values(TEN_LOAI_DIEM).map((l) => (
                  <Space key={l.ten} size={4} style={{ fontSize: 12 }}>
                    <span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: 5, background: l.mau }} />{l.ten}
                  </Space>
                ))}
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>↕ nối sang tầng khác</Typography.Text>
              </Flex>
            </Card>
          </Col>

          <Col xs={24} xl={8}>
            <Flex vertical gap={16}>
              {cheDo === 'chi-duong' ? (
                <ThuChiDuong soDo={soDo} moiDiem={moiDiem} duong={duong} setDuong={setDuong} onChonTang={setMaTang} />
              ) : diemChon ? (
                <ChiTietDiem key={diemChon.MaDiem} diem={diemChon} soDo={soDo} moiDiem={moiDiem} dsPhong={dsPhong}
                  onXong={() => tai()} onXoa={() => { setChon({}); tai() }} />
              ) : doanChon ? (
                <ChiTietDoan key={doanChon.MaDoan} doan={doanChon} moiDiem={moiDiem} onXong={() => tai()}
                  onXoa={() => { setChon({}); tai() }} />
              ) : (
                <Card size="small" title={`${tang.TenTang}: ${tang.Diem.length} điểm, ${doanTang.length} đoạn đường`}>
                  {phongChuaCo.length > 0 ? (
                    <>
                      <Typography.Paragraph type="warning">
                        {phongChuaCo.length} phòng của tầng chưa có trên sơ đồ nên chưa chỉ đường tới được:
                      </Typography.Paragraph>
                      <Flex wrap gap={6}>{phongChuaCo.map((p) => <Tag key={p.MaPhong}>{p.MaSoPhong}</Tag>)}</Flex>
                      <Typography.Paragraph type="secondary" style={{ marginTop: 8, marginBottom: 0 }}>
                        Chọn "Thêm điểm", bấm vào vị trí cửa phòng, chọn loại "Cửa phòng" rồi nối vào hành lang.
                      </Typography.Paragraph>
                    </>
                  ) : <Typography.Text type="secondary">Mọi phòng của tầng đã có trên sơ đồ.</Typography.Text>}
                </Card>
              )}
            </Flex>
          </Col>
        </Row>
      )}

      <Modal title="Thêm điểm" open={!!diemMoi} onCancel={() => setDiemMoi(null)} okText="Thêm" cancelText="Đóng"
        onOk={() => formDiem.submit()} destroyOnHidden>
        <FormDiem form={formDiem} onFinish={luuDiemMoi} dsPhong={dsPhong.filter((p) => p.MaTang === maTang && !p.CoTrenSoDo)} />
      </Modal>

      <Modal title={suaTang === 'moi' ? 'Thêm tầng' : 'Sửa tầng'} open={!!suaTang} onCancel={() => setSuaTang(null)}
        okText="Lưu" cancelText="Đóng" onOk={() => formTang.submit()} destroyOnHidden>
        <Form form={formTang} layout="vertical" onFinish={luuTang}>
          <Flex gap={12}>
            <Form.Item name="so_tang" label="Số tầng" rules={[{ required: true, message: 'Nhập số tầng' }]} extra="Âm là tầng hầm">
              <InputNumber min={-5} max={50} />
            </Form.Item>
            <Form.Item name="ten_tang" label="Tên tầng" style={{ flex: 1 }} rules={[{ required: true, whitespace: true, message: 'Nhập tên tầng' }]}>
              <Input maxLength={50} placeholder="Tầng 3" />
            </Form.Item>
          </Flex>
          <Form.Item name="ti_le" label="Tỉ lệ (mét trên 1 điểm ảnh)" rules={[{ required: true, message: 'Nhập tỉ lệ' }]}
            extra="Dùng để tính độ dài đoạn đi bộ từ khoảng cách trên ảnh. VD ảnh rộng 1000 điểm ảnh ứng với 50 m thì tỉ lệ 0,05.">
            <InputNumber min={0.0001} max={10} step={0.01} style={{ width: 160 }} />
          </Form.Item>
        </Form>
      </Modal>
    </Flex>
  )
}
