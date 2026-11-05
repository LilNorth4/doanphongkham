import {
  ArrowLeftOutlined, CheckCircleOutlined, ExperimentOutlined, ReloadOutlined, SaveOutlined, SoundOutlined,
} from '@ant-design/icons'
import {
  Alert, App, Button, Card, Col, Empty, Flex, Form, Input, InputNumber, Modal, Result, Row, Select, Skeleton, Space, Tag,
  Typography,
} from 'antd'
import ONhapNgay from '@/components/ONhapNgay'
import dayjs from 'dayjs'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import XemLanKham, { BangDonThuoc, DsGhiChu, DsKetQuaCls, ThongTinHoSo } from '@/components/XemLanKham'
import { useManHinhNho } from '@/hooks/manHinh'
import {
  api, LoiApi, type CanhBaoThuoc, type LanKham, type LuotKhamChiTiet, type LuuHoSoBenhAn, type ThuocDanhMuc,
} from '@/lib/api'
import { usePhien } from '@/lib/auth'
import { thuNgay, TRANG_THAI_LICH_HEN, tuoi } from '@/lib/hangSo'
import ChiDinhCls from './kham-benh/ChiDinhCls'
import { type GiaTriForm } from './kham-benh/chung'
import CotBenhNhan from './kham-benh/CotBenhNhan'
import DonThuoc from './kham-benh/DonThuoc'

const so = (v: string | number | null | undefined) => (v == null ? null : Number(v))

/**
 * Bác sĩ khám một lượt (UC8.3-8.11): ghi sinh hiệu, chẩn đoán ICD-10, kê đơn, chỉ định cận lâm sàng, hoàn tất.
 * Hồ sơ đã hoàn tất chỉ xem và bổ sung ghi chú; người giám sát (KHAM.XEM) chỉ xem.
 */
export default function KhamBenh() {
  const { maLk: thamSo } = useParams()
  const maLk = Number(thamSo)
  const navigate = useNavigate()
  const nho = useManHinhNho()
  const { message, modal } = App.useApp()
  const nguoiDung = usePhien().nguoiDung
  const quyen = nguoiDung?.Quyen ?? []
  const [form] = Form.useForm<GiaTriForm>()
  const [lk, setLk] = useState<LuotKhamChiTiet | null>(null)
  const [loi, setLoi] = useState<string | null>(null)
  const [dangLuu, setDangLuu] = useState(false)
  const [dsThuoc, setDsThuoc] = useState<ThuocDanhMuc[]>([])
  const [dsIcd, setDsIcd] = useState<{ MaICD: string; TenBenh: string }[]>([])
  const [moChiDinh, setMoChiDinh] = useState(false)
  const [lanTruoc, setLanTruoc] = useState<LanKham | null>(null)
  const [ghiChu, setGhiChu] = useState('')
  const timIcdLan = useRef(0)

  const laBacSiDieuTri = !!lk && quyen.includes('KHAM.THUC_HIEN') && lk.MaBS === nguoiDung?.MaNV
  const duocKeDon = quyen.includes('KHAM.KE_DON')
  const duocChiDinh = quyen.includes('KHAM.CHI_DINH')
  const dangKham = laBacSiDieuTri && lk?.TrangThai === 'DANG_KHAM' && lk.HoSo?.TrangThai === 'NHAP'
  const hoanTat = lk?.HoSo?.TrangThai === 'HOAN_TAT'

  const napForm = useCallback((d: LuotKhamChiTiet) => {
    const hs = d.HoSo
    form.setFieldsValue({
      mach: hs?.Mach ?? null, huyet_ap: hs?.HuyetAp ?? undefined, nhiet_do: so(hs?.NhietDo), can_nang: so(hs?.CanNang),
      chieu_cao: so(hs?.ChieuCao), trieu_chung: hs?.TrieuChung ?? d.TrieuChungSoBo ?? undefined,
      kham_lam_sang: hs?.KhamLamSang ?? undefined, ma_icd: hs?.MaICD ?? null, chan_doan: hs?.ChanDoan ?? undefined,
      loi_dan: hs?.LoiDan ?? undefined, ngay_tai_kham: hs?.NgayTaiKham ? dayjs(hs.NgayTaiKham) : null,
      don_thuoc: hs?.DonThuoc.map((t) => ({
        ma_thuoc: t.MaThuoc, so_luong: t.SoLuong, lieu_dung: t.LieuDung ?? undefined, cach_dung: t.CachDung ?? undefined,
        so_ngay_dung: t.SoNgayDung, ly_do_canh_bao: t.LyDoBoQuaCanhBao ?? undefined,
      })) ?? [],
    })
    if (hs?.MaICD) setDsIcd([{ MaICD: hs.MaICD, TenBenh: hs.TenBenh ?? '' }])
  }, [form])

  const tai = useCallback(async (giuForm = false) => {
    try {
      const d = await api.chiTietKham(maLk)
      setLk(d)
      setLoi(null)
      // Form chỉ hiện khi bác sĩ điều trị đang khám (hồ sơ nháp)
      if (!giuForm && d.TrangThai === 'DANG_KHAM' && d.HoSo?.TrangThai === 'NHAP') napForm(d)
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Không tải được lượt khám')
    }
  }, [maLk, napForm])

  useEffect(() => { tai() }, [tai])
  // Bác sĩ điều trị đã thấy kết quả / lời nhắn phòng CLS gửi: báo phòng CLS là đã xem (lần tải này vẫn hiện "Mới")
  const coGuiMoi = !!lk?.ChiDinh.some((p) => p.GuiBS?.some((g) => !g.ThoiDiemXem))
  useEffect(() => {
    if (coGuiMoi && laBacSiDieuTri) api.daXemKetQuaCls(maLk).catch(() => { /* chỉ là trạng thái, không chặn màn hình khám */ })
  }, [coGuiMoi, laBacSiDieuTri, maLk])
  // Bệnh nhân đang đi làm CLS: tự tải lại để thấy kết quả phòng CLS vừa trả
  const choCls = lk?.TrangThai === 'CHO_CLS'
  useEffect(() => {
    if (!choCls) return
    const id = setInterval(() => tai(), 30_000)
    return () => clearInterval(id)
  }, [choCls, tai])
  useEffect(() => {
    if (dangKham && duocKeDon && dsThuoc.length === 0) api.dsThuoc().then(setDsThuoc).catch(() => {})
  }, [dangKham, duocKeDon, dsThuoc.length])
  useEffect(() => { if (dangKham) api.timIcd().then((d) => setDsIcd((cu) => [...cu, ...d.filter((x) => !cu.some((c) => c.MaICD === x.MaICD))])).catch(() => {}) }, [dangKham])

  const timIcd = (tuKhoa: string) => {
    const lan = ++timIcdLan.current
    api.timIcd(tuKhoa).then((d) => { if (lan === timIcdLan.current) setDsIcd(d) }).catch(() => {})
  }

  const thuocTheoMa = useMemo(() => new Map(dsThuoc.map((t) => [t.MaThuoc, t])), [dsThuoc])

  // BR35: kiểm tra lại mỗi khi danh sách thuốc trong đơn thay đổi (máy chủ đối chiếu dị ứng, hoạt chất)
  const donDangKe = Form.useWatch('don_thuoc', form)
  const maThuocDangKe = (donDangKe ?? []).map((t) => t?.ma_thuoc).filter((m): m is number => !!m).join(',')
  const [canhBao, setCanhBao] = useState<CanhBaoThuoc[]>([])
  const kiemTraLan = useRef(0)
  useEffect(() => {
    const lan = ++kiemTraLan.current
    if (!dangKham || !duocKeDon || !maThuocDangKe) { setCanhBao([]); return }
    api.kiemTraDon(maLk, maThuocDangKe.split(',').map(Number))
      .then((d) => { if (lan === kiemTraLan.current) setCanhBao(d) }).catch(() => {})
  }, [dangKham, duocKeDon, maLk, maThuocDangKe])

  const baoLoi = (e: unknown, macDinh: string) => message.error(e instanceof LoiApi ? e.message : macDinh)

  /** Gửi form lên máy chủ; trả về false nếu dữ liệu chưa hợp lệ hoặc lỗi. */
  const luu = async (imLang = false) => {
    let v: GiaTriForm
    try {
      v = await form.validateFields()
    } catch {
      message.warning('Vui lòng kiểm tra lại các ô đang báo lỗi')
      return false
    }
    const b: LuuHoSoBenhAn = {
      mach: v.mach ?? null, huyet_ap: v.huyet_ap || null, nhiet_do: v.nhiet_do ?? null, can_nang: v.can_nang ?? null,
      chieu_cao: v.chieu_cao ?? null, trieu_chung: v.trieu_chung || null, kham_lam_sang: v.kham_lam_sang || null,
      ma_icd: v.ma_icd || null, chan_doan: v.chan_doan || null, loi_dan: v.loi_dan || null,
      ngay_tai_kham: v.ngay_tai_kham ? v.ngay_tai_kham.format('YYYY-MM-DD') : null,
    }
    if (duocKeDon) {
      b.don_thuoc = (v.don_thuoc ?? []).filter((t) => t.ma_thuoc).map((t) => ({
        ma_thuoc: t.ma_thuoc!, so_luong: t.so_luong!, lieu_dung: t.lieu_dung || null, cach_dung: t.cach_dung || null,
        so_ngay_dung: t.so_ngay_dung ?? null, ly_do_canh_bao: t.ly_do_canh_bao || null,
      }))
    }
    setDangLuu(true)
    try {
      await api.luuHoSoBenhAn(maLk, b)
      if (!imLang) message.success('Đã lưu tạm hồ sơ')
      return true
    } catch (e) {
      baoLoi(e, 'Không lưu được hồ sơ')
      return false
    } finally {
      setDangLuu(false)
    }
  }

  const goiVao = async () => {
    try {
      await api.goiKham(maLk)
      message.success('Đã gọi bệnh nhân vào khám')
      tai()
    } catch (e) {
      baoLoi(e, 'Không gọi được bệnh nhân')
    }
  }

  const hoanTatKham = async () => {
    if (!form.getFieldValue('chan_doan')?.trim()) {
      form.validateFields(['chan_doan']).catch(() => {})
      message.warning('Vui lòng ghi chẩn đoán trước khi hoàn tất')
      return
    }
    if (!(await luu(true))) return
    modal.confirm({
      title: 'Hoàn tất lượt khám?',
      content: 'Sau khi hoàn tất, hồ sơ và đơn thuốc không sửa được nữa, chỉ có thể bổ sung ghi chú.',
      okText: 'Hoàn tất',
      cancelText: 'Xem lại',
      onOk: async () => {
        try {
          await api.hoanTatKham(maLk)
          message.success('Đã hoàn tất lượt khám')
          navigate('/bac-si/lich-kham')
        } catch (e) {
          baoLoi(e, 'Không hoàn tất được lượt khám')
          tai(true)
        }
      },
    })
  }

  const huyPhieu = (maPcd: number, ten: string) => {
    let lyDo = ''
    modal.confirm({
      title: `Hủy chỉ định ${ten}?`,
      content: <Input.TextArea rows={2} placeholder="Lý do hủy" onChange={(e) => { lyDo = e.target.value }} />,
      okText: 'Hủy chỉ định',
      okButtonProps: { danger: true },
      cancelText: 'Đóng',
      onOk: async () => {
        if (!lyDo.trim()) {
          message.warning('Vui lòng nhập lý do hủy')
          throw new Error('thiếu lý do')
        }
        try {
          await api.huyChiDinh(maPcd, lyDo.trim())
          message.success('Đã hủy chỉ định')
          tai(true)
        } catch (e) {
          baoLoi(e, 'Không hủy được chỉ định')
        }
      },
    })
  }

  const guiGhiChu = async () => {
    try {
      await api.ghiChuHoSo(maLk, ghiChu)
      setGhiChu('')
      message.success('Đã bổ sung ghi chú')
      tai()
    } catch (e) {
      baoLoi(e, 'Không lưu được ghi chú')
    }
  }

  const phanHoi = async (p: 'HUU_ICH' | 'CHUA_CHINH_XAC') => {
    try {
      await api.phanHoiTomTat(maLk, p)
      message.success('Cảm ơn phản hồi của bạn')
      tai(true)
    } catch (e) {
      baoLoi(e, 'Không gửi được phản hồi')
    }
  }

  const moLanTruoc = async (maLkCu: number) => {
    try {
      setLanTruoc(await api.lanKhamTruoc(maLk, maLkCu))
    } catch (e) {
      baoLoi(e, 'Không tải được lần khám trước')
    }
  }

  if (loi) {
    return <Result status="warning" title={loi} extra={<Button onClick={() => navigate(-1)}>Quay lại</Button>} />
  }
  if (!lk) return <Card><Skeleton active paragraph={{ rows: 10 }} /></Card>

  const bn = lk.BenhNhan
  const tt = TRANG_THAI_LICH_HEN[lk.TrangThai]

  return (
    <Flex vertical gap={16}>
      <Card styles={{ body: { padding: nho ? 12 : 16 } }}>
        <Flex justify="space-between" align="center" wrap gap={12}>
          <Space wrap>
            <Button icon={<ArrowLeftOutlined />} onClick={() => navigate(-1)} aria-label="Quay lại" />
            <div>
              <Typography.Title level={4} style={{ margin: 0 }}>{bn.HoTen}</Typography.Title>
              <Typography.Text type="secondary">
                {[bn.GioiTinh === 'NAM' ? 'Nam' : bn.GioiTinh === 'NU' ? 'Nữ' : null,
                  tuoi(bn.NgaySinh) != null ? `${tuoi(bn.NgaySinh)} tuổi` : null, `Mã ${lk.MaLichHen}`,
                  lk.SoThuTu ? `STT ${lk.SoThuTu}` : null].filter(Boolean).join(' · ')}
              </Typography.Text>
            </div>
            <Tag color={tt.mau}>{tt.ten}</Tag>
            {lk.TrangThaiBHYT === 'HOP_LE' && <Tag color="green">BHYT {lk.MucHuong}%</Tag>}
            {!laBacSiDieuTri && <Tag>Chỉ xem</Tag>}
          </Space>
          <Space wrap>
            <Button icon={<ReloadOutlined />} onClick={() => tai(dangKham)} aria-label="Làm mới" />
            {laBacSiDieuTri && (lk.TrangThai === 'DA_CHECK_IN' || lk.TrangThai === 'DA_CO_KET_QUA') && (
              <Button type="primary" icon={<SoundOutlined />} onClick={goiVao}>
                {lk.TrangThai === 'DA_CO_KET_QUA' ? 'Gọi vào đọc kết quả' : 'Gọi vào khám'}
              </Button>
            )}
            {dangKham && (
              <>
                <Button icon={<SaveOutlined />} loading={dangLuu} onClick={() => luu()}>Lưu tạm</Button>
                {duocChiDinh && (
                  <Button icon={<ExperimentOutlined />} onClick={async () => { if (await luu(true)) setMoChiDinh(true) }}>
                    Chỉ định CLS
                  </Button>
                )}
                <Button type="primary" icon={<CheckCircleOutlined />} onClick={hoanTatKham}>Hoàn tất khám</Button>
              </>
            )}
          </Space>
        </Flex>
        {lk.TrangThai === 'CHO_CLS' && (
          <Alert style={{ marginTop: 12 }} type="info" showIcon
            title="Bệnh nhân đang đi làm cận lâm sàng. Khi có đủ kết quả, bệnh nhân quay lại hàng chờ để bạn gọi vào." />
        )}
      </Card>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={8}>
          <CotBenhNhan lk={lk} laBacSiDieuTri={laBacSiDieuTri} onPhanHoi={phanHoi} onMoLanTruoc={moLanTruoc} />
        </Col>

        <Col xs={24} lg={16}>
          <Flex vertical gap={16}>
            {!lk.HoSo ? (
              <Card><Empty description={laBacSiDieuTri ? 'Gọi bệnh nhân vào khám để bắt đầu ghi hồ sơ' : 'Chưa có hồ sơ bệnh án'} /></Card>
            ) : dangKham ? (
              <Form form={form} layout="vertical" disabled={dangLuu} requiredMark={false}>
                <Card size="small" title="Sinh hiệu" style={{ marginBottom: 16 }}>
                  <Row gutter={12}>
                    <Col xs={12} md={5}><Form.Item name="mach" label="Mạch (lần/phút)"><InputNumber min={20} max={250} style={{ width: '100%' }} /></Form.Item></Col>
                    <Col xs={12} md={5}>
                      <Form.Item name="huyet_ap" label="Huyết áp (mmHg)"
                        rules={[{ pattern: /^\d{2,3}\/\d{2,3}$/, message: 'VD 120/80' }]}>
                        <Input placeholder="120/80" />
                      </Form.Item>
                    </Col>
                    <Col xs={8} md={5}><Form.Item name="nhiet_do" label="Nhiệt độ (°C)"><InputNumber min={34} max={43} step={0.1} style={{ width: '100%' }} /></Form.Item></Col>
                    <Col xs={8} md={4}><Form.Item name="can_nang" label="Cân nặng (kg)"><InputNumber min={0.5} max={300} step={0.1} style={{ width: '100%' }} /></Form.Item></Col>
                    <Col xs={8} md={5}><Form.Item name="chieu_cao" label="Chiều cao (cm)"><InputNumber min={30} max={250} step={0.5} style={{ width: '100%' }} /></Form.Item></Col>
                  </Row>
                </Card>

                <Card size="small" title="Khám và chẩn đoán" style={{ marginBottom: 16 }}>
                  <Form.Item name="trieu_chung" label="Triệu chứng"><Input.TextArea autoSize={{ minRows: 2, maxRows: 6 }} /></Form.Item>
                  <Form.Item name="kham_lam_sang" label="Khám lâm sàng"><Input.TextArea autoSize={{ minRows: 2, maxRows: 6 }} /></Form.Item>
                  <Row gutter={12}>
                    <Col xs={24} md={10}>
                      <Form.Item name="ma_icd" label="Mã ICD-10">
                        <Select showSearch allowClear filterOption={false} onSearch={timIcd} placeholder="Tìm theo mã hoặc tên bệnh"
                          options={dsIcd.map((i) => ({ value: i.MaICD, label: `${i.MaICD} – ${i.TenBenh}` }))}
                          onChange={(ma) => {
                            const benh = dsIcd.find((i) => i.MaICD === ma)
                            if (benh && !form.getFieldValue('chan_doan')) form.setFieldValue('chan_doan', benh.TenBenh)
                          }} />
                      </Form.Item>
                    </Col>
                    <Col xs={24} md={14}>
                      <Form.Item name="chan_doan" label="Chẩn đoán"><Input placeholder="Bắt buộc khi chỉ định CLS và hoàn tất" /></Form.Item>
                    </Col>
                  </Row>
                  <Form.Item name="loi_dan" label="Lời dặn"><Input.TextArea autoSize={{ minRows: 2, maxRows: 6 }} /></Form.Item>
                  <Form.Item name="ngay_tai_kham" label="Hẹn tái khám" style={{ marginBottom: 0 }}>
                    <ONhapNgay disabledDate={(d) => !d.isAfter(dayjs(), 'day')} style={{ width: nho ? '100%' : 200 }} />
                  </Form.Item>
                </Card>

                {duocKeDon && (
                  <DonThuoc form={form} donDangKe={donDangKe} canhBao={canhBao} dsThuoc={dsThuoc} thuocTheoMa={thuocTheoMa} />
                )}
              </Form>
            ) : (
              <Card size="small" title={hoanTat ? `Hồ sơ bệnh án · hoàn tất ${dayjs(lk.HoSo.NgayHoanTat).format('HH:mm DD/MM/YYYY')}` : 'Hồ sơ bệnh án (bản nháp)'}>
                <ThongTinHoSo hs={lk.HoSo} />
                <Typography.Title level={5} style={{ marginTop: 16 }}>Đơn thuốc</Typography.Title>
                <BangDonThuoc don={lk.HoSo.DonThuoc} />
              </Card>
            )}

            {lk.ChiDinh.length > 0 && (
              <Card size="small" title="Chỉ định cận lâm sàng">
                <DsKetQuaCls ds={lk.ChiDinh} />
                {laBacSiDieuTri && !hoanTat && duocChiDinh && lk.ChiDinh.some((p) => p.TrangThai === 'CHO_THANH_TOAN' || p.TrangThai === 'CHO_THUC_HIEN') && (
                  <Flex gap={8} wrap style={{ marginTop: 12 }}>
                    {lk.ChiDinh.filter((p) => p.TrangThai === 'CHO_THANH_TOAN' || p.TrangThai === 'CHO_THUC_HIEN').map((p) => (
                      <Button key={p.MaPCD} size="small" danger onClick={() => huyPhieu(p.MaPCD, p.TenDV)}>Hủy {p.TenDV}</Button>
                    ))}
                  </Flex>
                )}
              </Card>
            )}

            {hoanTat && lk.HoSo && (
              <Card size="small" title="Ghi chú bổ sung">
                {lk.HoSo.GhiChu.length > 0 ? <DsGhiChu ds={lk.HoSo.GhiChu} /> : <Typography.Text type="secondary">Chưa có ghi chú</Typography.Text>}
                {laBacSiDieuTri && (
                  <Flex vertical gap={8} style={{ marginTop: 12 }}>
                    <Input.TextArea rows={2} value={ghiChu} onChange={(e) => setGhiChu(e.target.value)}
                      placeholder="Bổ sung thông tin sau khi hoàn tất (hồ sơ gốc giữ nguyên)" />
                    <Button type="primary" disabled={!ghiChu.trim()} onClick={guiGhiChu} style={{ alignSelf: 'flex-end' }}>Thêm ghi chú</Button>
                  </Flex>
                )}
              </Card>
            )}
          </Flex>
        </Col>
      </Row>

      {moChiDinh && (
        <ChiDinhCls lk={lk} onDong={() => setMoChiDinh(false)} onXong={() => { setMoChiDinh(false); tai() }} />
      )}
      <Modal open={!!lanTruoc} onCancel={() => setLanTruoc(null)} footer={null} width={800}
        title={lanTruoc ? `Lần khám ${thuNgay(lanTruoc.NgayKham)}` : ''}>
        {lanTruoc && <XemLanKham lk={lanTruoc} />}
      </Modal>
    </Flex>
  )
}
