import { EditOutlined, PauseCircleOutlined, ReloadOutlined, SoundOutlined } from '@ant-design/icons'
import { Alert, App, Badge, Button, Card, Flex, Result, Space, Tabs, Tag, Tooltip, Typography, type TableProps } from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useState } from 'react'
import BangThichUng from '@/components/BangThichUng'
import { api, LoiApi, type HangChoCls as DuLieuHangCho, type PhieuChoCls, type PhieuDaXongCls } from '@/lib/api'
import { SU_KIEN_SO_CLS, TRANG_THAI_LICH_HEN } from '@/lib/hangSo'
import { dung, thongTinBn } from './hang-cho/chung'
import HoanPhieu from './hang-cho/HoanPhieu'
import NhapKetQua from './hang-cho/NhapKetQua'

/**
 * Gói 14: bác sĩ cận lâm sàng xem hàng chờ của phòng mình (BR11), gọi bệnh nhân, hoãn khi chưa sẵn sàng,
 * nhập và trả kết quả; kết quả trong ngày vẫn điều chỉnh được khi lượt khám chưa hoàn tất (UC14.7).
 */
export default function HangChoCls() {
  const { message } = App.useApp()
  const [du, setDu] = useState<DuLieuHangCho | null>(null)
  const [loi, setLoi] = useState<string | null>(null)
  const [dangTai, setDangTai] = useState(false)
  const [tab, setTab] = useState('cho')
  const [moPhieu, setMoPhieu] = useState<number | null>(null)
  const [phieuHoan, setPhieuHoan] = useState<PhieuChoCls | null>(null)

  const tai = useCallback(async () => {
    setDangTai(true)
    try {
      const d = await api.hangChoCls()
      setDu(d)
      setLoi(null)
      window.dispatchEvent(new CustomEvent(SU_KIEN_SO_CLS, {
        detail: d.DangCho.filter((p) => p.TrangThai === 'CHO_THUC_HIEN').length,
      }))
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Không tải được hàng chờ')
    } finally {
      setDangTai(false)
    }
  }, [])

  useEffect(() => { tai() }, [tai])
  useEffect(() => {
    const id = setInterval(tai, 20_000)
    return () => clearInterval(id)
  }, [tai])

  const batDau = async (p: PhieuChoCls) => {
    try {
      await api.batDauCls(p.MaPCD)
      message.success(`Đã gọi ${p.HoTen} vào làm ${p.TenDV}`)
      setMoPhieu(p.MaPCD)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không gọi được bệnh nhân')
    } finally {
      tai()
    }
  }

  if (loi && !du) return <Result status="warning" title={loi} extra={<Button onClick={tai}>Thử lại</Button>} />

  const dangCho = du?.DangCho ?? []
  const tiepTheo = dangCho.find((p) => p.TrangThai === 'CHO_THUC_HIEN' && !p.CanLamTruoc)
  // Phòng có ca trực mà người đăng nhập không phải người trực: chỉ xem, không gọi / trả kết quả (UC4.5)
  const khongTruc = !!du?.CaTruc && !du.CaTruc.LaToi

  const cotCho: TableProps<PhieuChoCls>['columns'] = [
    {
      title: '#', key: 'stt', width: 48,
      render: (_, p, i) => p.TrangThai === 'DANG_THUC_HIEN' ? <Badge status="processing" /> : i + 1 - dangCho.filter((x) => x.TrangThai === 'DANG_THUC_HIEN').length,
    },
    {
      title: 'Bệnh nhân', key: 'bn',
      render: (_, p) => (
        <div>
          <Typography.Text strong>{p.HoTen}</Typography.Text>
          <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{thongTinBn(p)} · {p.MaLichHen}</Typography.Text></div>
        </div>
      ),
    },
    {
      title: 'Dịch vụ', key: 'dv',
      render: (_, p) => (
        <div style={{ maxWidth: 340 }}>
          {p.TenDV}
          <Flex gap={4} wrap style={{ marginTop: 2 }}>
            {dung(p.YeuCauNhinAn) && <Tag color="orange">Cần nhịn ăn</Tag>}
            {p.CanLamTruoc && <Tooltip title="Dịch vụ cùng lượt phải xong trước (BR18)"><Tag color="red">Chờ {p.CanLamTruoc}</Tag></Tooltip>}
            {p.SoLanBoQua > 0 && <Tooltip title={p.GhiChu}><Tag>Đã hoãn {p.SoLanBoQua} lần</Tag></Tooltip>}
          </Flex>
          {p.YeuCau && <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>Yêu cầu: {p.YeuCau}</Typography.Text></div>}
        </div>
      ),
    },
    {
      title: 'Chỉ định', key: 'cd', responsive: ['lg'],
      render: (_, p) => (
        <div style={{ maxWidth: 260 }}>
          {p.BacSiChiDinh}
          {p.ChanDoanSoBo && <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{p.ChanDoanSoBo}</Typography.Text></div>}
        </div>
      ),
    },
    {
      title: 'Vào hàng', key: 'gio', responsive: ['md'],
      render: (_, p) => p.TrangThai === 'DANG_THUC_HIEN'
        ? <Tag color="geekblue">Đang làm từ {dayjs(p.ThoiDiemBatDau).format('HH:mm')}</Tag>
        : p.ThoiDiemVaoHangCho && (
          <div>
            {dayjs(p.ThoiDiemVaoHangCho).format('HH:mm')}
            <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>chờ {dayjs().diff(dayjs(p.ThoiDiemVaoHangCho), 'minute')} phút</Typography.Text></div>
          </div>
        ),
    },
    {
      title: '', key: 'thao_tac', align: 'right', fixed: 'right',
      render: (_, p) => (
        <Space size={4} wrap>
          {p.TrangThai === 'DANG_THUC_HIEN' ? (
            <Button type="primary" size="small" icon={<EditOutlined />} onClick={() => setMoPhieu(p.MaPCD)}>Nhập kết quả</Button>
          ) : (
            <Tooltip title={p.CanLamTruoc ? `Cần làm ${p.CanLamTruoc} trước` : undefined}>
              <Button type="primary" size="small" icon={<SoundOutlined />} disabled={!!p.CanLamTruoc} onClick={() => batDau(p)}>Gọi vào</Button>
            </Tooltip>
          )}
          <Button size="small" icon={<PauseCircleOutlined />} onClick={() => setPhieuHoan(p)}>Hoãn</Button>
        </Space>
      ),
    },
  ]

  const cotXong: TableProps<PhieuDaXongCls>['columns'] = [
    { title: 'Giờ trả', key: 'gio', width: 80, render: (_, p) => <Typography.Text strong>{dayjs(p.ThoiDiemCoKetQua).format('HH:mm')}</Typography.Text> },
    {
      title: 'Bệnh nhân', key: 'bn',
      render: (_, p) => <div>{p.HoTen}<div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{thongTinBn(p)} · {p.MaLichHen}</Typography.Text></div></div>,
    },
    { title: 'Dịch vụ', dataIndex: 'TenDV' },
    {
      title: 'Kết luận', key: 'kl', responsive: ['md'],
      render: (_, p) => <Typography.Text ellipsis style={{ maxWidth: 280 }}>{p.KetLuan ?? p.NhanXet ?? '—'}</Typography.Text>,
    },
    {
      title: 'Lượt khám', key: 'lk', responsive: ['lg'],
      render: (_, p) => (
        <Space size={4}>
          <Tag color={TRANG_THAI_LICH_HEN[p.TrangThaiLuot].mau}>{TRANG_THAI_LICH_HEN[p.TrangThaiLuot].ten}</Tag>
          {p.PhienBan > 1 && <Tag>Bản {p.PhienBan}</Tag>}
        </Space>
      ),
    },
    {
      title: '', key: 'thao_tac', align: 'right', fixed: 'right',
      render: (_, p) => (
        <Button size="small" onClick={() => setMoPhieu(p.MaPCD)}>{p.TrangThaiLuot === 'HOAN_THANH' ? 'Xem' : 'Xem / điều chỉnh'}</Button>
      ),
    },
  ]

  return (
    <Card>
      <Flex justify="space-between" align="center" wrap gap={12} style={{ marginBottom: 8 }}>
        <div>
          <Typography.Title level={4} style={{ margin: 0 }}>Hàng chờ cận lâm sàng</Typography.Title>
          {du && <Typography.Text type="secondary">Phòng {du.Phong.MaSoPhong} · {du.Phong.TenPhong}
            {du.CaTruc && ` · ${du.CaTruc.CaLam === 'SANG' ? 'ca sáng' : 'ca chiều'} trực: ${du.CaTruc.LaToi ? 'bạn' : du.CaTruc.HoTen}`}</Typography.Text>}
        </div>
        <Space wrap>
          <Button icon={<ReloadOutlined />} onClick={tai} loading={dangTai} aria-label="Làm mới" />
          <Button type="primary" icon={<SoundOutlined />} disabled={!tiepTheo || khongTruc} onClick={() => tiepTheo && batDau(tiepTheo)}>
            Gọi người tiếp theo
          </Button>
        </Space>
      </Flex>
      {khongTruc && (
        <Alert type="warning" showIcon style={{ marginBottom: 12 }}
          title={`${du!.CaTruc!.CaLam === 'SANG' ? 'Ca sáng' : 'Ca chiều'} nay phòng do ${du!.CaTruc!.HoTen} trực`}
          description="Bạn không có ca trực nên chỉ xem được hàng chờ và kết quả. Cần đổi ca thì gửi yêu cầu ở Lịch làm việc → Đăng ký ca." />
      )}

      <Tabs activeKey={tab} onChange={setTab} items={[
        {
          key: 'cho',
          label: <Badge count={dangCho.length} offset={[10, -2]} size="small" color="blue">Đang chờ</Badge>,
          children: (
            <BangThichUng soCotTieuDe={2} rowKey="MaPCD" size="middle" columns={cotCho} dataSource={dangCho} loading={dangTai && !du}
              locale={{ emptyText: 'Không có bệnh nhân chờ' }} pagination={false} scroll={{ x: 'max-content' }}
              rowClassName={(p) => (p.TrangThai === 'DANG_THUC_HIEN' ? 'ant-table-row-selected' : '')} />
          ),
        },
        {
          key: 'xong', label: `Đã trả hôm nay (${du?.DaXong.length ?? 0})`,
          children: (
            <BangThichUng soCotTieuDe={2} rowKey="MaPCD" size="middle" columns={cotXong} dataSource={du?.DaXong ?? []}
              locale={{ emptyText: 'Chưa trả kết quả nào hôm nay' }} pagination={{ pageSize: 30, hideOnSinglePage: true }}
              scroll={{ x: 'max-content' }} />
          ),
        },
      ]} />

      {moPhieu != null && (
        <NhapKetQua maPcd={moPhieu} onDong={() => setMoPhieu(null)} onXong={() => { setMoPhieu(null); tai() }} />
      )}
      {phieuHoan && <HoanPhieu p={phieuHoan} onDong={() => setPhieuHoan(null)} onXong={() => { setPhieuHoan(null); tai() }} />}
    </Card>
  )
}
