import { CheckOutlined, SearchOutlined, TeamOutlined } from '@ant-design/icons'
import { Avatar, Button, Empty, Flex, Input, Rate, Segmented, Select, Tag, Typography, theme } from 'antd'
import { useMemo, useState } from 'react'
import type { BacSi } from '@/lib/api'
import AnhDaiDien from '@/components/AnhDaiDien'
import { khongDau } from '@/lib/timKiem'

/** Mã đại diện cho lựa chọn "Bác sĩ bất kỳ" trong chuyên khoa. */
export const BAT_KY = 0

type GioiTinhLoc = 'TAT_CA' | 'NAM' | 'NU'
type SapXep = 'TEN' | 'DANH_GIA' | 'KINH_NGHIEM'

const SAP_XEP: { value: SapXep; label: string }[] = [
  { value: 'TEN', label: 'Tên A → Z' },
  { value: 'DANH_GIA', label: 'Đánh giá cao nhất' },
  { value: 'KINH_NGHIEM', label: 'Nhiều kinh nghiệm nhất' },
]

function soSanh(kieu: SapXep) {
  return (a: BacSi, b: BacSi): number => {
    if (kieu === 'DANH_GIA') return Number(b.DiemDanhGiaTB ?? 0) - Number(a.DiemDanhGiaTB ?? 0) || b.SoLuotDanhGia - a.SoLuotDanhGia
    if (kieu === 'KINH_NGHIEM') return (b.SoNamKinhNghiem ?? 0) - (a.SoNamKinhNghiem ?? 0)
    return a.HoTen.localeCompare(b.HoTen, 'vi')
  }
}

/** Một dòng lựa chọn: viền nổi bật khi được chọn, nút "Chọn" ở bên phải. */
function DongChon({ chon, onChon, children }: { chon: boolean; onChon: () => void; children: React.ReactNode }) {
  const { token } = theme.useToken()
  return (
    <div role="button" tabIndex={0} onClick={onChon}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onChon() } }}
      className="dong-chon-bs"
      style={{
        display: 'flex', alignItems: 'center', gap: 16, padding: '14px 16px', cursor: 'pointer',
        border: `1px solid ${chon ? token.colorPrimary : token.colorBorderSecondary}`,
        borderRadius: token.borderRadiusLG, background: chon ? token.colorPrimaryBg : token.colorBgContainer,
        transition: 'border-color .15s, background .15s',
      }}>
      <div style={{ flex: 1, minWidth: 0 }}>{children}</div>
      <Button type={chon ? 'primary' : 'default'} icon={chon ? <CheckOutlined /> : undefined}
        onClick={(e) => { e.stopPropagation(); onChon() }}>
        {chon ? 'Đã chọn' : 'Chọn'}
      </Button>
    </div>
  )
}

function ThongTinBacSi({ b }: { b: BacSi }) {
  return (
    <Flex gap={14} align="flex-start">
      <div style={{ flex: 'none' }}><AnhDaiDien anh={b.AnhDaiDien} hoTen={b.HoTen} co={52} /></div>
      <div style={{ minWidth: 0 }}>
        <Flex gap={8} align="center" wrap>
          <Typography.Text strong style={{ fontSize: 15 }}>{b.HoTen}</Typography.Text>
          {b.HocHamHocVi && <Tag style={{ margin: 0 }}>{b.HocHamHocVi}</Tag>}
        </Flex>
        <Flex gap={12} align="center" wrap style={{ marginTop: 2 }}>
          {b.SoNamKinhNghiem != null && (
            <Typography.Text type="secondary">{b.SoNamKinhNghiem} năm kinh nghiệm</Typography.Text>
          )}
          <Flex align="center" gap={6}>
            <Rate disabled allowHalf value={Number(b.DiemDanhGiaTB ?? 0)} style={{ fontSize: 13 }} />
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              {b.SoLuotDanhGia ? `${Number(b.DiemDanhGiaTB).toFixed(1)} (${b.SoLuotDanhGia} đánh giá)` : 'Chưa có đánh giá'}
            </Typography.Text>
          </Flex>
        </Flex>
        {b.GioiThieu && (
          <Typography.Paragraph type="secondary" ellipsis={{ rows: 2, tooltip: b.GioiThieu }}
            style={{ margin: '4px 0 0', fontSize: 13 }}>
            {b.GioiThieu}
          </Typography.Paragraph>
        )}
      </div>
    </Flex>
  )
}

/** Bước 2 đặt lịch: toàn bộ bác sĩ của chuyên khoa, tìm theo tên/học vị/chuyên môn, lọc giới tính, sắp xếp. */
export default function ChonBacSi({ ds, tenCk, value, onChange }: {
  ds: BacSi[]; tenCk?: string; value: number | null; onChange: (maBs: number) => void
}) {
  const [tuKhoa, setTuKhoa] = useState('')
  const [gioiTinh, setGioiTinh] = useState<GioiTinhLoc>('TAT_CA')
  const [sapXep, setSapXep] = useState<SapXep>('TEN')

  const ketQua = useMemo(() => {
    const tk = khongDau(tuKhoa.trim())
    return [...ds]
      .filter((b) => gioiTinh === 'TAT_CA' || b.GioiTinh === gioiTinh)
      .filter((b) => !tk || khongDau(`${b.HoTen} ${b.HocHamHocVi ?? ''} ${b.GioiThieu ?? ''}`).includes(tk))
      .sort(soSanh(sapXep))
  }, [ds, tuKhoa, gioiTinh, sapXep])

  return (
    <Flex vertical gap={12}>
      <Flex gap={12} wrap align="center">
        <Input allowClear size="large" prefix={<SearchOutlined />} value={tuKhoa} onChange={(e) => setTuKhoa(e.target.value)}
          placeholder="Tìm bác sĩ theo tên, học vị hoặc chuyên môn (VD: hô hấp, dinh dưỡng)"
          style={{ flex: '1 1 320px' }} />
        <Segmented<GioiTinhLoc> size="large" value={gioiTinh} onChange={setGioiTinh}
          options={[{ value: 'TAT_CA', label: 'Tất cả' }, { value: 'NAM', label: 'Nam' }, { value: 'NU', label: 'Nữ' }]} />
        <Select<SapXep> size="large" value={sapXep} onChange={setSapXep} options={SAP_XEP} style={{ flex: '1 0 180px', maxWidth: 240 }}
          aria-label="Sắp xếp bác sĩ" />
      </Flex>

      <DongChon chon={value === BAT_KY} onChon={() => onChange(BAT_KY)}>
        <Flex gap={14} align="center">
          <Avatar size={52} icon={<TeamOutlined />} style={{ flex: 'none' }} />
          <div>
            <Typography.Text strong style={{ fontSize: 15 }}>Bác sĩ bất kỳ</Typography.Text>
            <div><Typography.Text type="secondary">
              Không cần chọn trước: xem lịch trống của tất cả bác sĩ {tenCk}, dễ có giờ sớm nhất
            </Typography.Text></div>
          </div>
        </Flex>
      </DongChon>

      <Typography.Text type="secondary">
        {tuKhoa || gioiTinh !== 'TAT_CA'
          ? `Tìm thấy ${ketQua.length} / ${ds.length} bác sĩ`
          : `${ds.length} bác sĩ chuyên khoa ${tenCk ?? ''}`}
      </Typography.Text>

      {ketQua.length === 0 ? (
        <Empty description="Không có bác sĩ phù hợp. Thử từ khóa khác hoặc chọn Bác sĩ bất kỳ." />
      ) : ketQua.map((b) => (
        <DongChon key={b.MaBS} chon={value === b.MaBS} onChon={() => onChange(b.MaBS)}>
          <ThongTinBacSi b={b} />
        </DongChon>
      ))}
    </Flex>
  )
}
