import { HistoryOutlined, UploadOutlined, WarningOutlined } from '@ant-design/icons'
import { Alert, App, Button, Card, Checkbox, Col, Collapse, Descriptions, Drawer, Empty, Flex, Form, Input, InputNumber, Row, Skeleton, Table, Tag, Typography, Upload } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useMemo, useState } from 'react'
import { DsTep } from '@/components/XemLanKham'
import { useManHinhNho } from '@/hooks/manHinh'
import { api, LoiApi, type ChiTietPhieuCls, type NhapKetQuaCls, type TepKetQua } from '@/lib/api'
import { TEN_LOAI_DV } from '@/lib/hangSo'
import { dung, thongTinBn } from './chung'
import GuiBacSi from './GuiBacSi'

interface GiaTriKetQua {
  chi_so?: Record<number, number | null>
  mo_ta?: string
  ket_luan?: string
  nhan_xet?: string
  da_nhin_an?: boolean
  da_ky_dong_y?: boolean
  co_sinh_thiet?: boolean
  so_mau_sinh_thiet?: number | null
  vi_tri_sinh_thiet?: string
  ly_do_dieu_chinh?: string
  loi_nhan?: string
  khan_cap?: boolean
}

function danhGia(giaTri: number | null | undefined, duoi: string | null, tren: string | null) {
  if (giaTri == null) return null
  if (duoi != null && giaTri < Number(duoi)) return <Tag color="orange">↓ Thấp</Tag>
  if (tren != null && giaTri > Number(tren)) return <Tag color="red">↑ Cao</Tag>
  return <Tag color="green">Bình thường</Tag>
}

/** Ngăn nhập / điều chỉnh kết quả một phiếu: chỉ số xét nghiệm, mô tả và kết luận, thông tin nội soi, tệp đính kèm. */
export default function NhapKetQua({ maPcd, onDong, onXong }: { maPcd: number; onDong: () => void; onXong: () => void }) {
  const { message } = App.useApp()
  const nho = useManHinhNho()
  const [form] = Form.useForm<GiaTriKetQua>()
  const [p, setP] = useState<ChiTietPhieuCls | null>(null)
  const [dangGui, setDangGui] = useState(false)
  const chiSo = Form.useWatch('chi_so', form)
  const coSinhThiet = Form.useWatch('co_sinh_thiet', form)

  const tai = useCallback(async () => {
    try {
      const d = await api.chiTietPhieuCls(maPcd)
      setP(d)
      const kq = d.KetQua
      form.setFieldsValue({
        chi_so: Object.fromEntries((kq?.ChiSo ?? []).map((c) => [c.MaChiSo, Number(c.GiaTri)])),
        mo_ta: kq ? kq.MoTa ?? undefined : d.MauKetQua ?? undefined,
        ket_luan: kq?.KetLuan ?? undefined,
        nhan_xet: kq?.NhanXet ?? undefined,
        da_nhin_an: kq ? dung(kq.DaNhinAn) : dung(d.YeuCauNhinAn),
        da_ky_dong_y: kq ? dung(kq.DaKyDongY) : false,
        co_sinh_thiet: kq ? dung(kq.CoSinhThiet) : false,
        so_mau_sinh_thiet: kq?.SoMauSinhThiet ?? null,
        vi_tri_sinh_thiet: kq?.ViTriSinhThiet ?? undefined,
      })
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được phiếu')
      onDong()
    }
  }, [maPcd, form, message, onDong])

  useEffect(() => { tai() }, [tai])

  const kq = p?.KetQua ?? null
  const dieuChinh = !!kq
  const chiXem = !!p && (p.TrangThaiLuot === 'HOAN_THANH' || (p.TrangThai !== 'DANG_THUC_HIEN' && p.TrangThai !== 'CO_KET_QUA'))
  const coChiSo = (p?.MauChiSo.length ?? 0) > 0
  const laXetNghiem = p?.LoaiDV === 'XET_NGHIEM'

  const gui = async (v: GiaTriKetQua) => {
    if (!p) return
    const b: NhapKetQuaCls = {
      chi_so: Object.entries(v.chi_so ?? {}).filter(([, g]) => g != null).map(([ma, g]) => ({ ma_chi_so: Number(ma), gia_tri: g! })),
      mo_ta: v.mo_ta || null, ket_luan: v.ket_luan || null, nhan_xet: v.nhan_xet || null,
    }
    if (p.LoaiDV === 'NOI_SOI') {
      Object.assign(b, {
        da_nhin_an: dung(p.YeuCauNhinAn) ? !!v.da_nhin_an : null, da_ky_dong_y: !!v.da_ky_dong_y,
        co_sinh_thiet: !!v.co_sinh_thiet, so_mau_sinh_thiet: v.co_sinh_thiet ? v.so_mau_sinh_thiet : null,
        vi_tri_sinh_thiet: v.co_sinh_thiet ? v.vi_tri_sinh_thiet || null : null,
      })
    }
    setDangGui(true)
    try {
      if (dieuChinh) await api.capNhatKetQuaCls(p.MaPCD, { ...b, ly_do_dieu_chinh: v.ly_do_dieu_chinh?.trim() })
      else await api.traKetQuaCls(p.MaPCD, { ...b, loi_nhan: v.loi_nhan?.trim() || null, khan_cap: !!v.khan_cap })
      message.success(dieuChinh ? 'Đã điều chỉnh kết quả' : 'Đã trả kết quả, bác sĩ chỉ định đã nhận thông báo')
      onXong()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không lưu được kết quả')
    } finally {
      setDangGui(false)
    }
  }

  const xoaTep = async (t: TepKetQua) => {
    try {
      await api.xoaTepCls(t.MaTep)
      message.success('Đã xóa tệp')
      tai()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không xóa được tệp')
    }
  }

  const themTepNgay = async (f: File) => {
    if (!p) return
    try {
      await api.themTepCls(p.MaPCD, f)
      message.success(dieuChinh ? 'Đã bổ sung tệp, bác sĩ chỉ định đã nhận thông báo' : 'Đã tải lên')
      tai()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được tệp')
    }
  }

  const kiemTraTep = (f: File) => {
    if (!['image/jpeg', 'image/png', 'application/pdf'].includes(f.type)) {
      message.error('Chỉ nhận ảnh JPG, PNG hoặc tệp PDF')
      return false
    }
    if (f.size > 20 * 1024 * 1024) {
      message.error('Tệp tối đa 20 MB')
      return false
    }
    return true
  }

  const lichSu = useMemo(() => kq?.LichSu ?? [], [kq])
  // Ảnh / PDF tải lên ngay khi đang thực hiện (UC9.3, UC9.4); chẩn đoán hình ảnh, nội soi bắt buộc có ảnh mới trả được
  const tep = p?.Tep ?? []
  const batBuocAnh = p?.LoaiDV === 'CDHA' || p?.LoaiDV === 'NOI_SOI'

  return (
    <Drawer open onClose={onDong} size={nho ? '100%' : 760} destroyOnHidden
      title={p ? `${p.TenDV} · ${p.BenhNhan.HoTen}` : 'Kết quả cận lâm sàng'}
      extra={p && !chiXem && (
        <Button type="primary" loading={dangGui} onClick={() => form.submit()}>
          {dieuChinh ? 'Lưu điều chỉnh' : 'Trả kết quả'}
        </Button>
      )}>
      {!p ? <Skeleton active /> : (
        <Flex vertical gap={16}>
          {p.BenhNhan.DiUng && (
            <Alert type="error" showIcon icon={<WarningOutlined />} title={<><Typography.Text strong>Dị ứng: </Typography.Text>{p.BenhNhan.DiUng}</>} />
          )}
          <Descriptions size="small" column={nho ? 1 : 2} bordered>
            <Descriptions.Item label="Bệnh nhân">{p.BenhNhan.HoTen} · {thongTinBn(p.BenhNhan)}</Descriptions.Item>
            <Descriptions.Item label="Mã lịch hẹn">{p.MaLichHen}</Descriptions.Item>
            <Descriptions.Item label="Chỉ định">{p.BacSiChiDinh}</Descriptions.Item>
            <Descriptions.Item label="Loại">{TEN_LOAI_DV[p.LoaiDV]} · Phòng {p.MaSoPhong}</Descriptions.Item>
            {p.ChanDoanSoBo && <Descriptions.Item label="Chẩn đoán sơ bộ" span={2}>{p.ChanDoanSoBo}</Descriptions.Item>}
            {p.YeuCau && <Descriptions.Item label="Yêu cầu" span={2}>{p.YeuCau}</Descriptions.Item>}
          </Descriptions>
          {p.TrangThaiLuot === 'HOAN_THANH' && (
            <Alert type="info" showIcon title="Lượt khám đã hoàn tất, kết quả không còn điều chỉnh được." />
          )}
          {kq && (
            <Typography.Text type="secondary">
              Trả lúc {dayjs(kq.ThoiGianTra).format('HH:mm DD/MM/YYYY')} bởi {kq.BacSiThucHien}
              {kq.PhienBan > 1 && ` · bản ${kq.PhienBan}, sửa lúc ${dayjs(kq.NgayCapNhat).format('HH:mm')}`}
            </Typography.Text>
          )}

          <Form form={form} layout="vertical" onFinish={gui} disabled={chiXem}>
            {coChiSo && (
              <Table size="small" pagination={false} rowKey="MaChiSo" dataSource={p.MauChiSo} style={{ marginBottom: 16 }}
                scroll={{ x: 'max-content' }}
                columns={[
                  {
                    title: 'Chỉ số', key: 'ten',
                    render: (_, c) => <>{c.TenChiSo}{dung(c.BatBuoc) && <Typography.Text type="danger"> *</Typography.Text>}</>,
                  },
                  {
                    title: 'Kết quả', key: 'gt', width: 150,
                    render: (_, c) => (
                      <Form.Item name={['chi_so', c.MaChiSo]} noStyle
                        rules={dung(c.BatBuoc) ? [{ required: true, message: 'Bắt buộc' }] : undefined}>
                        <InputNumber step={0.1} style={{ width: 130 }} aria-label={c.TenChiSo} />
                      </Form.Item>
                    ),
                  },
                  { title: 'Đơn vị', dataIndex: 'DonVi', render: (d) => d ?? '' },
                  {
                    title: 'Tham chiếu', key: 'tc',
                    render: (_, c) => c.GioiHanDuoi != null || c.GioiHanTren != null
                      ? `${c.GioiHanDuoi != null ? Number(c.GioiHanDuoi) : ''} – ${c.GioiHanTren != null ? Number(c.GioiHanTren) : ''}` : '',
                  },
                  { title: '', key: 'dg', render: (_, c) => danhGia(chiSo?.[c.MaChiSo], c.GioiHanDuoi, c.GioiHanTren) },
                ]} />
            )}
            {!laXetNghiem && (
              <Form.Item name="mo_ta" label="Mô tả">
                <Input.TextArea autoSize={{ minRows: 4, maxRows: 14 }} />
              </Form.Item>
            )}
            {laXetNghiem && (
              <Form.Item name="nhan_xet" label="Nhận xét"
                rules={coChiSo ? undefined : [{ required: true, whitespace: true, message: 'Vui lòng nhập nhận xét kết quả' }]}>
                <Input.TextArea autoSize={{ minRows: 2, maxRows: 6 }} placeholder="VD: Bạch cầu tăng, ưu thế trung tính" />
              </Form.Item>
            )}
            <Form.Item name="ket_luan" label="Kết luận"
              rules={laXetNghiem ? undefined : [{ required: true, whitespace: true, message: 'Vui lòng nhập kết luận' }]}>
              <Input.TextArea autoSize={{ minRows: 2, maxRows: 6 }} />
            </Form.Item>

            {p.LoaiDV === 'NOI_SOI' && (
              <Card size="small" title="Thông tin nội soi" style={{ marginBottom: 16 }}>
                <Row gutter={16}>
                  {dung(p.YeuCauNhinAn) && (
                    <Col xs={24} md={12}>
                      <Form.Item name="da_nhin_an" valuePropName="checked" style={{ marginBottom: 8 }}
                        rules={[{ validator: (_, v) => v ? Promise.resolve() : Promise.reject(new Error('Chưa nhịn ăn thì hãy hoãn phiếu')) }]}>
                        <Checkbox>Bệnh nhân đã nhịn ăn</Checkbox>
                      </Form.Item>
                    </Col>
                  )}
                  <Col xs={24} md={12}>
                    <Form.Item name="da_ky_dong_y" valuePropName="checked" style={{ marginBottom: 8 }}
                      rules={[{ validator: (_, v) => v ? Promise.resolve() : Promise.reject(new Error('Bệnh nhân phải ký cam kết đồng ý')) }]}>
                      <Checkbox>Đã ký cam kết đồng ý</Checkbox>
                    </Form.Item>
                  </Col>
                  <Col xs={24}>
                    <Form.Item name="co_sinh_thiet" valuePropName="checked" style={{ marginBottom: 8 }}>
                      <Checkbox>Có sinh thiết</Checkbox>
                    </Form.Item>
                  </Col>
                  {coSinhThiet && (
                    <>
                      <Col xs={10} md={8}>
                        <Form.Item name="so_mau_sinh_thiet" label="Số mẫu" rules={[{ required: true, message: 'Nhập số mẫu' }]}>
                          <InputNumber min={1} max={20} style={{ width: '100%' }} />
                        </Form.Item>
                      </Col>
                      <Col xs={14} md={16}>
                        <Form.Item name="vi_tri_sinh_thiet" label="Vị trí" rules={[{ required: true, whitespace: true, message: 'Nhập vị trí' }]}>
                          <Input maxLength={255} placeholder="VD: Hang vị" />
                        </Form.Item>
                      </Col>
                    </>
                  )}
                </Row>
              </Card>
            )}

            {!dieuChinh && !chiXem && (
              <Card size="small" title={`Gửi kèm cho ${p.BacSiChiDinh}`} style={{ marginBottom: 16 }}>
                <Form.Item name="loi_nhan" label="Lời nhắn (không bắt buộc)" style={{ marginBottom: 8 }}>
                  <Input.TextArea autoSize={{ minRows: 2, maxRows: 6 }} maxLength={1000}
                    placeholder="VD: Nghi sỏi niệu quản trái, đề nghị chụp thêm" />
                </Form.Item>
                <Form.Item name="khan_cap" valuePropName="checked" style={{ marginBottom: 0 }}>
                  <Checkbox>Khẩn – cần bác sĩ xem ngay</Checkbox>
                </Form.Item>
              </Card>
            )}

            {dieuChinh && !chiXem && (
              <Form.Item name="ly_do_dieu_chinh" label="Lý do điều chỉnh"
                rules={[{ required: true, whitespace: true, message: 'Vui lòng nhập lý do điều chỉnh' }]}
                extra="Bản cũ được lưu lại; bác sĩ điều trị nhận thông báo kèm lý do.">
                <Input maxLength={255} placeholder="VD: Nhập nhầm giá trị WBC" />
              </Form.Item>
            )}
          </Form>

          <div>
            <Typography.Title level={5}>Tệp đính kèm</Typography.Title>
            {!chiXem && batBuocAnh && tep.length === 0 && (
              <Alert type="warning" showIcon style={{ marginBottom: 8 }}
                title={`Cần tải lên ít nhất một ảnh ${p?.LoaiDV === 'NOI_SOI' ? 'nội soi' : 'chụp'} trước khi trả kết quả`} />
            )}
            {tep.length > 0 && <DsTep ds={tep} onXoa={chiXem ? undefined : xoaTep} />}
            {!chiXem && (
              <Upload accept=".jpg,.jpeg,.png,.pdf" multiple showUploadList={false} disabled={tep.length >= 10}
                beforeUpload={(f) => { if (kiemTraTep(f)) themTepNgay(f); return false }}>
                <Button icon={<UploadOutlined />} disabled={tep.length >= 10} style={{ marginTop: 8 }}>
                  {dieuChinh ? 'Bổ sung ảnh / PDF' : 'Tải ảnh / PDF lên'}
                </Button>
                <Typography.Text type="secondary" style={{ marginInlineStart: 8, fontSize: 12 }}>
                  JPG, PNG, PDF · tối đa 10 tệp, mỗi tệp 20 MB · bác sĩ chỉ định và bệnh nhân xem được sau khi trả kết quả
                </Typography.Text>
              </Upload>
            )}
            {chiXem && tep.length === 0 && <Typography.Text type="secondary">Không có tệp</Typography.Text>}
          </div>

          {kq && <GuiBacSi p={p} onDaGui={tai} />}

          {lichSu.length > 0 && (
            <Collapse size="small" items={[{
              key: 'ls', label: <><HistoryOutlined /> Các bản trước ({lichSu.length})</>,
              children: (
                <Flex vertical gap={12}>
                  {lichSu.map((l) => <BanCu key={l.PhienBan} ban={l} mau={p.MauChiSo} />)}
                </Flex>
              ),
            }]} />
          )}
        </Flex>
      )}
    </Drawer>
  )
}

function BanCu({ ban, mau }: { ban: NonNullable<ChiTietPhieuCls['KetQua']>['LichSu'][number]; mau: ChiTietPhieuCls['MauChiSo'] }) {
  let nd: { MoTa?: string | null; KetLuan?: string | null; NhanXet?: string | null; ChiSo?: { MaChiSo: number; GiaTri: number | string }[] } = {}
  try {
    nd = JSON.parse(ban.NoiDungCu)
  } catch { /* nội dung hỏng: chỉ hiện lý do */ }
  const tenChiSo = new Map(mau.map((m) => [m.MaChiSo, m]))
  return (
    <div style={{ borderLeft: '3px solid #d9d9d9', paddingLeft: 12 }}>
      <Typography.Text strong>Bản {ban.PhienBan}</Typography.Text>
      <Typography.Text type="secondary"> · sửa bởi {ban.NguoiSua} lúc {dayjs(ban.ThoiGian).format('HH:mm DD/MM')} · {ban.LyDoDieuChinh}</Typography.Text>
      {(nd.ChiSo ?? []).length > 0 && (
        <div>{nd.ChiSo!.map((c) => `${tenChiSo.get(c.MaChiSo)?.TenChiSo ?? c.MaChiSo}: ${Number(c.GiaTri)}`).join(' · ')}</div>
      )}
      {nd.MoTa && <div style={{ whiteSpace: 'pre-line' }}>{nd.MoTa}</div>}
      {nd.NhanXet && <div>Nhận xét: {nd.NhanXet}</div>}
      {nd.KetLuan && <div>Kết luận: {nd.KetLuan}</div>}
      {!nd.MoTa && !nd.NhanXet && !nd.KetLuan && !(nd.ChiSo ?? []).length && <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="Không có nội dung" />}
    </div>
  )
}
