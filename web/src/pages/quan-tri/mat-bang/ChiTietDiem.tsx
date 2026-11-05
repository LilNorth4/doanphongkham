import { DeleteOutlined } from '@ant-design/icons'
import { App, Button, Card, Flex, Form, Popconfirm, Select, Space, Tag, Typography } from 'antd'
import { useEffect, useState } from 'react'
import { api, type PhongQuanLy, type SoDoMatBang } from '@/lib/api'
import { TEN_LOAI_DIEM } from '@/lib/hangSo'
import { phutGiay, TEN_DOAN, thoiGianDoan, thongBaoLoi, type DiemCoTang, type GiaTriDiem } from './chung'
import FormDiem from './FormDiem'

/** Sửa / xóa điểm; điểm cầu thang, thang máy được nối sang điểm cùng loại ở tầng khác. */
export default function ChiTietDiem({ diem, soDo, moiDiem, dsPhong, onXong, onXoa }: {
  diem: DiemCoTang; soDo: SoDoMatBang; moiDiem: Map<number, DiemCoTang>; dsPhong: PhongQuanLy[]
  onXong: () => void; onXoa: () => void
}) {
  const { message } = App.useApp()
  const [form] = Form.useForm<GiaTriDiem>()
  const [sangTang, setSangTang] = useState<number>()
  useEffect(() => {
    form.setFieldsValue({ ten_diem: diem.TenDiem, loai_diem: diem.LoaiDiem, ma_phong: diem.MaPhong, x: diem.ToaDoX, y: diem.ToaDoY })
  }, [diem, form])

  const luu = async (v: GiaTriDiem) => {
    try {
      await api.suaDiem(diem.MaDiem, v)
      message.success('Đã lưu điểm')
      onXong()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }
  const xoa = async () => {
    try {
      await api.xoaDiem(diem.MaDiem)
      message.success('Đã xóa điểm')
      onXoa()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }
  const noiTang = async () => {
    if (!sangTang) return
    try {
      await api.themDoan({ ma_diem_dau: diem.MaDiem, ma_diem_cuoi: sangTang, loai_doan: diem.LoaiDiem as 'CAU_THANG' | 'THANG_MAY' })
      message.success('Đã nối sang tầng khác')
      setSangTang(undefined)
      onXong()
    } catch (e) {
      message.error(thongBaoLoi(e))
    }
  }

  const doanNoi = soDo.Doan.filter((d) => d.MaDiemDau === diem.MaDiem || d.MaDiemCuoi === diem.MaDiem)
  const laLienTang = diem.LoaiDiem === 'CAU_THANG' || diem.LoaiDiem === 'THANG_MAY'
  const ungVien = laLienTang ? [...moiDiem.values()].filter((d) => d.LoaiDiem === diem.LoaiDiem && d.MaTang !== diem.MaTang
    && !doanNoi.some((x) => x.MaDiemDau === d.MaDiem || x.MaDiemCuoi === d.MaDiem)) : []

  return (
    <Card size="small" title={diem.TenDiem} extra={<Tag color={TEN_LOAI_DIEM[diem.LoaiDiem].mau}>{TEN_LOAI_DIEM[diem.LoaiDiem].ten}</Tag>}>
      <FormDiem form={form} onFinish={luu}
        dsPhong={dsPhong.filter((p) => p.MaTang === diem.MaTang && (!p.CoTrenSoDo || p.MaPhong === diem.MaPhong))} />
      <Space>
        <Button type="primary" onClick={() => form.submit()}>Lưu</Button>
        <Popconfirm title="Xóa điểm này?" description={doanNoi.length ? `${doanNoi.length} đoạn đường nối vào điểm cũng bị xóa.` : undefined}
          okText="Xóa" okButtonProps={{ danger: true }} cancelText="Đóng" onConfirm={xoa}>
          <Button danger icon={<DeleteOutlined />}>Xóa</Button>
        </Popconfirm>
      </Space>
      <Typography.Title level={5} style={{ marginTop: 16 }}>Nối với ({doanNoi.length})</Typography.Title>
      {doanNoi.length === 0 ? <Typography.Text type="warning">Điểm chưa nối với điểm nào</Typography.Text> : (
        <Flex vertical gap={4}>
          {doanNoi.map((d) => {
            const kia = moiDiem.get(d.MaDiemDau === diem.MaDiem ? d.MaDiemCuoi : d.MaDiemDau)
            return (
              <div key={d.MaDoan} style={{ fontSize: 13 }}>
                {kia?.TenDiem}{kia && kia.MaTang !== diem.MaTang && ` (${kia.TenTang})`} ·{' '}
                <Typography.Text type="secondary">
                  {d.LoaiDoan === 'DI_BO' ? `${Number(d.DoDai)} m` : TEN_DOAN[d.LoaiDoan]} · {phutGiay(thoiGianDoan(d))}
                </Typography.Text>
              </div>
            )
          })}
        </Flex>
      )}
      {laLienTang && (
        <>
          <Typography.Title level={5} style={{ marginTop: 16 }}>
            Nối {diem.LoaiDiem === 'CAU_THANG' ? 'cầu thang' : 'thang máy'} sang tầng khác
          </Typography.Title>
          <Space.Compact style={{ width: '100%' }}>
            <Select style={{ flex: 1 }} placeholder={ungVien.length ? 'Chọn điểm ở tầng khác' : 'Không còn điểm cùng loại để nối'}
              value={sangTang} onChange={setSangTang} disabled={!ungVien.length}
              options={ungVien.map((d) => ({ value: d.MaDiem, label: `${d.TenTang} – ${d.TenDiem}` }))} />
            <Button type="primary" disabled={!sangTang} onClick={noiTang}>Nối</Button>
          </Space.Compact>
        </>
      )}
    </Card>
  )
}
