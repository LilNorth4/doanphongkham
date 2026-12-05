import { FileSearchOutlined } from '@ant-design/icons'
import {
  App, Button, Descriptions, Drawer, Empty, Flex, Segmented, Skeleton, Table, Tag, Typography, type TableColumnsType,
} from 'antd'
import dayjs from 'dayjs'
import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useManHinhNho } from '@/hooks/manHinh'
import {
  api, LoiApi, type ChiTietLuotThongKe, type LocLuotThongKe, type LuotThongKe, type NhomTrangThaiThongKe,
  type ThuChiThongKe,
} from '@/lib/api'
import { usePhien } from '@/lib/auth'
import { TEN_HINH_THUC, TEN_KENH, tien, TRANG_THAI_LICH_HEN } from '@/lib/hangSo'

/** Nhóm trạng thái lọc trong danh sách lượt khám (khớp cột của bảng thống kê). */
const NHOM: { value: NhomTrangThaiThongKe | 'TAT_CA'; label: string }[] = [
  { value: 'TAT_CA', label: 'Tất cả' }, { value: 'HOAN_THANH', label: 'Hoàn thành' },
  { value: 'DANG_XU_LY', label: 'Đang xử lý' }, { value: 'CHUA_DEN', label: 'Chưa đến' },
  { value: 'DA_HUY', label: 'Đã hủy' }, { value: 'VANG_MAT', label: 'Vắng mặt' }, { value: 'CO_BHYT', label: 'Có BHYT' },
]
/** Nhóm cố định của loại thống kê (thời gian chờ, giờ đông khách): không cho đổi trong danh sách. */
const NHOM_CO_DINH: NhomTrangThaiThongKe[] = ['DA_DEN', 'CO_THOI_GIAN_CHO']

const TEN_LOAI_THU_CHI: Record<ThuChiThongKe['Loai'], { ten: string; mau: string }> = {
  TAM_THU: { ten: 'Tạm thu', mau: 'cyan' }, HOA_DON: { ten: 'Hóa đơn', mau: 'green' }, HOAN_TIEN: { ten: 'Hoàn tiền', mau: 'red' },
}

/** Ngăn chi tiết của một dòng / ô thống kê: danh sách lượt khám, hoặc khoản thu - hoàn tiền (doanh thu). */
export type XemThongKe =
  | { kieu: 'luot'; tieuDe: string; loc: LocLuotThongKe }
  | { kieu: 'thu-chi'; tieuDe: string; loc: Parameters<typeof api.thuChiThongKe>[0] }

/** Ngăn bên phải: danh sách theo dòng đã bấm; bấm một dòng của danh sách mở chi tiết lượt khám. */
export default function NganChiTietThongKe({ xem, onClose }: { xem: XemThongKe | null; onClose: () => void }) {
  const nho = useManHinhNho()
  const [maLk, setMaLk] = useState<number | null>(null)
  return (
    <>
      <Drawer open={!!xem} onClose={onClose} size={nho ? '100%' : 980} title={xem?.tieuDe} destroyOnHidden>
        {/* key theo bộ lọc: bấm dòng / ô khác khi ngăn đang mở thì danh sách làm mới cả nhóm trạng thái đang chọn */}
        {xem?.kieu === 'luot' && <DsLuot key={JSON.stringify(xem.loc)} loc={xem.loc} onXem={setMaLk} />}
        {xem?.kieu === 'thu-chi' && <DsThuChi key={JSON.stringify(xem.loc)} loc={xem.loc} onXem={setMaLk} />}
      </Drawer>
      <ChiTietLuot maLk={maLk} onClose={() => setMaLk(null)} />
    </>
  )
}

function DsLuot({ loc, onXem }: { loc: LocLuotThongKe; onXem: (maLk: number) => void }) {
  const { message } = App.useApp()
  const coDinh = loc.nhom && NHOM_CO_DINH.includes(loc.nhom)
  const [nhom, setNhom] = useState<NhomTrangThaiThongKe | 'TAT_CA'>(coDinh ? 'TAT_CA' : loc.nhom ?? 'TAT_CA')
  const [ds, setDs] = useState<LuotThongKe[] | null>(null)
  const khoa = JSON.stringify({ ...loc, nhom: coDinh ? loc.nhom : nhom === 'TAT_CA' ? undefined : nhom })

  useEffect(() => {
    setDs(null)
    api.luotThongKe(JSON.parse(khoa)).then(setDs)
      .catch((e) => { setDs([]); message.error(e instanceof LoiApi ? e.message : 'Không tải được danh sách') })
  }, [khoa, message])

  const cot: TableColumnsType<LuotThongKe> = [
    {
      title: 'Ngày giờ', key: 'ngay', width: 120, render: (_, l) => (
        <div>
          {dayjs(l.NgayKham).format('DD/MM/YYYY')}
          <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{l.GioBatDau?.slice(0, 5) ?? '—'} · {l.MaLichHen}</Typography.Text></div>
        </div>
      ),
    },
    {
      title: 'Bệnh nhân', key: 'bn', render: (_, l) => (
        <div>{l.BenhNhan}<div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{l.SDT ?? ''}</Typography.Text></div></div>
      ),
    },
    {
      title: 'Bác sĩ', key: 'bs', responsive: ['md'], render: (_, l) => (
        <div>{l.BacSi}<div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{l.TenCK ?? ''}</Typography.Text></div></div>
      ),
    },
    {
      title: 'Trạng thái', key: 'tt', render: (_, l) => (
        <Flex vertical gap={2} align="start">
          <Tag color={TRANG_THAI_LICH_HEN[l.TrangThai]?.mau} style={{ margin: 0 }}>{TRANG_THAI_LICH_HEN[l.TrangThai]?.ten ?? l.TrangThai}</Tag>
          <Typography.Text type="secondary" style={{ fontSize: 12 }}>{TEN_KENH[l.KenhDat]}{l.TrangThaiBHYT === 'HOP_LE' ? ' · BHYT' : ''}</Typography.Text>
        </Flex>
      ),
    },
    {
      title: 'Chẩn đoán / lý do', key: 'cd', responsive: ['lg'], render: (_, l) => l.TrangThai === 'DA_HUY'
        ? <Typography.Text type="danger" style={{ fontSize: 13 }}>{l.LyDoHuy ?? 'Đã hủy'}</Typography.Text>
        : <Typography.Text style={{ fontSize: 13 }}>{l.MaICD && <Tag>{l.MaICD}</Tag>}{l.ChanDoan ?? l.LyDoKham ?? '—'}</Typography.Text>,
    },
    {
      title: 'Chờ / khám', key: 'phut', align: 'right', responsive: ['lg'],
      render: (_, l) => l.PhutCho == null && l.PhutKham == null ? '—' : `${l.PhutCho ?? '—'} / ${l.PhutKham ?? '—'} phút`,
    },
  ]

  return (
    <Flex vertical gap={12}>
      {!coDinh && <Segmented value={nhom} onChange={(v) => setNhom(v as typeof nhom)} options={NHOM} />}
      <Typography.Text type="secondary">
        {ds ? `${ds.length}${ds.length >= 500 ? '+ (chỉ hiện 500 lượt đầu)' : ''} lượt khám` : 'Đang tải...'} · bấm một dòng để xem chi tiết
      </Typography.Text>
      <Table<LuotThongKe> size="small" rowKey="MaLK" loading={!ds} dataSource={ds ?? []} columns={cot}
        pagination={{ pageSize: 20, hideOnSinglePage: true, showSizeChanger: false }} scroll={{ x: 'max-content' }}
        rowClassName="dong-bam-duoc" onRow={(l) => ({ onClick: () => onXem(l.MaLK) })}
        locale={{ emptyText: <Empty description="Không có lượt khám nào" /> }} />
    </Flex>
  )
}

function DsThuChi({ loc, onXem }: { loc: Parameters<typeof api.thuChiThongKe>[0]; onXem: (maLk: number) => void }) {
  const { message } = App.useApp()
  const [ds, setDs] = useState<ThuChiThongKe[] | null>(null)
  const khoa = JSON.stringify(loc)
  useEffect(() => {
    setDs(null)
    api.thuChiThongKe(JSON.parse(khoa)).then(setDs)
      .catch((e) => { setDs([]); message.error(e instanceof LoiApi ? e.message : 'Không tải được danh sách') })
  }, [khoa, message])
  const tong = (ds ?? []).reduce((t, r) => t + (r.Loai === 'HOAN_TIEN' ? -1 : 1) * Number(r.SoTien), 0)

  const cot: TableColumnsType<ThuChiThongKe> = [
    {
      title: 'Thời điểm', key: 'tg', render: (_, r) => (
        <div>{dayjs(r.ThoiDiem).format('HH:mm DD/MM/YYYY')}
          <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{r.MaSo}</Typography.Text></div></div>
      ),
    },
    { title: 'Loại', key: 'loai', render: (_, r) => <Tag color={TEN_LOAI_THU_CHI[r.Loai].mau}>{TEN_LOAI_THU_CHI[r.Loai].ten}</Tag> },
    {
      title: 'Bệnh nhân', key: 'bn', render: (_, r) => (
        <div>{r.BenhNhan}<div><Typography.Text type="secondary" style={{ fontSize: 12 }}>{r.MaLichHen} · {r.BacSi}</Typography.Text></div></div>
      ),
    },
    { title: 'Hình thức', key: 'ht', render: (_, r) => (r.HinhThuc ? TEN_HINH_THUC[r.HinhThuc as 'TIEN_MAT'] ?? r.HinhThuc : '—') },
    {
      title: 'Số tiền', key: 'tien', align: 'right',
      render: (_, r) => <Typography.Text type={r.Loai === 'HOAN_TIEN' ? 'danger' : undefined}>{r.Loai === 'HOAN_TIEN' ? '−' : ''}{tien(r.SoTien)}</Typography.Text>,
    },
  ]
  return (
    <Flex vertical gap={12}>
      <Typography.Text type="secondary">
        {ds ? `${ds.length} khoản · thuần ${tien(tong)}` : 'Đang tải...'} · bấm một dòng để xem lượt khám
      </Typography.Text>
      <Table<ThuChiThongKe> size="small" rowKey={(r) => `${r.Loai}-${r.MaSo}`} loading={!ds} dataSource={ds ?? []} columns={cot}
        pagination={{ pageSize: 20, hideOnSinglePage: true, showSizeChanger: false }} scroll={{ x: 'max-content' }}
        rowClassName="dong-bam-duoc" onRow={(r) => ({ onClick: () => onXem(r.MaLK) })}
        locale={{ emptyText: <Empty description="Không có khoản thu, hoàn nào" /> }} />
    </Flex>
  )
}

const gio = (t: string | null) => (t ? dayjs(t).format('HH:mm DD/MM/YYYY') : '—')

/** Chi tiết một lượt khám (dùng chung cho thống kê và báo cáo đánh giá). */
export function ChiTietLuot({ maLk, onClose }: { maLk: number | null; onClose: () => void }) {
  const nho = useManHinhNho()
  const navigate = useNavigate()
  const { message } = App.useApp()
  const { nguoiDung } = usePhien()
  const [ct, setCt] = useState<ChiTietLuotThongKe | null>(null)
  // Trang cha thường truyền hàm mới mỗi lần vẽ: giữ trong ref để không tải lại chi tiết liên tục
  const dong = useRef(onClose)
  useEffect(() => { dong.current = onClose })

  useEffect(() => {
    setCt(null)
    if (!maLk) return
    api.chiTietLuotThongKe(maLk).then(setCt)
      .catch((e) => { message.error(e instanceof LoiApi ? e.message : 'Không tải được lượt khám'); dong.current() })
  }, [maLk, message])

  const coHoSo = !!ct && (ct.ChanDoan != null || ['DANG_KHAM', 'CHO_CLS', 'DA_CO_KET_QUA', 'HOAN_THANH', 'KHONG_HOAN_TAT'].includes(ct.TrangThai))
  const xemHoSo = coHoSo && !!nguoiDung?.Quyen.includes('KHAM.XEM')

  return (
    <Drawer open={!!maLk} onClose={onClose} size={nho ? '100%' : 640} destroyOnHidden
      title={ct ? `Lịch hẹn ${ct.MaLichHen}` : 'Lượt khám'}
      extra={xemHoSo && <Button icon={<FileSearchOutlined />} onClick={() => navigate(`/bac-si/kham/${ct!.MaLK}`)}>Hồ sơ khám đầy đủ</Button>}>
      {!ct ? <Skeleton active /> : (
        <Flex vertical gap={16}>
          <Descriptions size="small" column={1} bordered items={[
            { key: 'tt', label: 'Trạng thái', children: <Tag color={TRANG_THAI_LICH_HEN[ct.TrangThai]?.mau}>{TRANG_THAI_LICH_HEN[ct.TrangThai]?.ten ?? ct.TrangThai}</Tag> },
            { key: 'bn', label: 'Bệnh nhân', children: <>{ct.BenhNhan}{ct.NgaySinh && ` · ${dayjs(ct.NgaySinh).format('DD/MM/YYYY')}`}{ct.GioiTinh && ` · ${ct.GioiTinh === 'NAM' ? 'Nam' : 'Nữ'}`}{ct.SDT && ` · ${ct.SDT}`}</> },
            { key: 'bs', label: 'Bác sĩ', children: `${ct.BacSi}${ct.TenCK ? ` · ${ct.TenCK}` : ''}` },
            { key: 'gio', label: 'Giờ khám', children: `${ct.GioBatDau?.slice(0, 5) ?? '—'}–${ct.GioKetThuc?.slice(0, 5) ?? ''} ${dayjs(ct.NgayKham).format('DD/MM/YYYY')}${ct.MaSoPhong ? ` · phòng ${ct.MaSoPhong}` : ''}` },
            { key: 'kenh', label: 'Kênh đặt', children: `${TEN_KENH[ct.KenhDat]} · đặt lúc ${gio(ct.NgayTao)}${ct.NguoiTao ? ` bởi ${ct.NguoiTao}` : ''}${ct.SoLanDoi ? ` · đổi ${ct.SoLanDoi} lần` : ''}` },
            ...(ct.ThoiDiemDuyet ? [{ key: 'duyet', label: 'Xác nhận', children: `${gio(ct.ThoiDiemDuyet)}${ct.NguoiDuyet ? ` · ${ct.NguoiDuyet}` : ''}` }] : []),
            { key: 'ld', label: 'Lý do khám', children: ct.LyDoKham ?? '—' },
            ...(ct.TrieuChungSoBo ? [{ key: 'tc', label: 'Triệu chứng khai', children: ct.TrieuChungSoBo }] : []),
            ...(ct.TrangThai === 'DA_HUY' ? [{ key: 'huy', label: 'Hủy', children: <Typography.Text type="danger">{ct.LyDoHuy ?? '—'} · {gio(ct.ThoiDiemHuy)}{ct.NguoiHuy ? ` · ${ct.NguoiHuy}` : ''}</Typography.Text> }] : []),
            ...(ct.ThoiDiemCheckIn ? [{ key: 'ci', label: 'Tiếp đón', children: `Check-in ${gio(ct.ThoiDiemCheckIn)}${ct.SoThuTu ? ` · số ${ct.SoThuTu}` : ''}${ct.PhutCho != null ? ` · chờ ${ct.PhutCho} phút` : ''}` }] : []),
            ...(ct.ThoiDiemBatDauKham ? [{ key: 'kham', label: 'Khám', children: `${gio(ct.ThoiDiemBatDauKham)} → ${gio(ct.ThoiDiemKetThucKham)}${ct.PhutKham != null ? ` · ${ct.PhutKham} phút` : ''}` }] : []),
            { key: 'bhyt', label: 'BHYT', children: ct.TrangThaiBHYT === 'HOP_LE' ? `Hợp lệ · hưởng ${ct.MucHuong ?? '—'}%${ct.MaThe ? ` · ${ct.MaThe}` : ''}` : ct.TrangThaiBHYT === 'KHONG_CO' || !ct.TrangThaiBHYT ? 'Không dùng' : ct.TrangThaiBHYT },
          ]} />

          {(ct.ChanDoan || ct.MaICD) && (
            <Descriptions size="small" column={1} bordered title="Kết luận" items={[
              { key: 'cd', label: 'Chẩn đoán', children: <>{ct.MaICD && <Tag>{ct.MaICD}</Tag>}{ct.ChanDoan}</> },
              ...(ct.LoiDan ? [{ key: 'ld', label: 'Lời dặn', children: ct.LoiDan }] : []),
              ...(ct.NgayTaiKham ? [{ key: 'tk', label: 'Tái khám', children: dayjs(ct.NgayTaiKham).format('DD/MM/YYYY') }] : []),
            ]} />
          )}

          {ct.ChiDinh.length > 0 && (
            <div>
              <Typography.Text strong>Cận lâm sàng ({ct.ChiDinh.length})</Typography.Text>
              <Table size="small" pagination={false} rowKey="MaPCD" dataSource={ct.ChiDinh} scroll={{ x: 'max-content' }} columns={[
                { title: 'Dịch vụ', dataIndex: 'TenDV' },
                { title: 'Giá', dataIndex: 'GiaDichVu', align: 'right', render: (v) => tien(v) },
                { title: 'Kết luận', dataIndex: 'KetLuan', render: (v) => v ?? '—' },
              ]} />
            </div>
          )}

          {ct.DonThuoc.length > 0 && (
            <div>
              <Typography.Text strong>Đơn thuốc ({ct.DonThuoc.length})</Typography.Text>
              <Table size="small" pagination={false} rowKey="TenThuoc" dataSource={ct.DonThuoc} scroll={{ x: 'max-content' }} columns={[
                { title: 'Thuốc', key: 't', render: (_, t) => <>{t.TenThuoc}{t.HamLuong && <Typography.Text type="secondary"> {t.HamLuong}</Typography.Text>}</> },
                { title: 'Số lượng', key: 'sl', render: (_, t) => `${t.SoLuong} ${t.DonViTinh}` },
                { title: 'Cách dùng', key: 'cd', render: (_, t) => [t.LieuDung, t.CachDung].filter(Boolean).join(' · ') || '—' },
              ]} />
            </div>
          )}

          {ct.HoaDon.length > 0 && (
            <div>
              <Typography.Text strong>Hóa đơn</Typography.Text>
              <Table size="small" pagination={false} rowKey="MaHD" dataSource={ct.HoaDon} scroll={{ x: 'max-content' }} columns={[
                { title: 'Số hóa đơn', dataIndex: 'MaSoHoaDon' },
                { title: 'Tổng', dataIndex: 'TongTien', align: 'right', render: (v) => tien(v) },
                { title: 'BHYT trả', dataIndex: 'BHYTChiTra', align: 'right', render: (v) => tien(v) },
                { title: 'Trạng thái', key: 'tt', render: (_, h) => `${h.TrangThai === 'DA_THANH_TOAN' ? 'Đã thanh toán' : h.TrangThai === 'DA_HUY' ? 'Đã hủy' : 'Chưa thanh toán'}${h.NgayThanhToan ? ` · ${gio(h.NgayThanhToan)}` : ''}` },
              ]} />
            </div>
          )}

          {ct.DanhGia && (
            <Descriptions size="small" column={1} bordered title="Đánh giá của bệnh nhân" items={[
              { key: 'diem', label: 'Điểm bác sĩ', children: ct.DanhGia.DiemBacSi != null ? `${ct.DanhGia.DiemBacSi} ★` : '—' },
              ...(ct.DanhGia.NhanXetBacSi ? [{ key: 'nx', label: 'Nhận xét bác sĩ', children: ct.DanhGia.NhanXetBacSi }] : []),
              ...(ct.DanhGia.NhanXetDichVu ? [{ key: 'dv', label: 'Nhận xét dịch vụ', children: ct.DanhGia.NhanXetDichVu }] : []),
            ]} />
          )}
        </Flex>
      )}
    </Drawer>
  )
}
