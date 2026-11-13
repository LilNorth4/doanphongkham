import { ArrowLeftOutlined, ClockCircleOutlined, PhoneFilled } from '@ant-design/icons'
import { ConfigProvider } from 'antd'
import type { ThemeConfig } from 'antd'
import type { CSSProperties, ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { useManHinhNho } from '@/hooks/manHinh'
import { ANH } from '@/lib/anh'
import { docHotline, useHotline } from '@/lib/lienHe'

interface Props {
  tieuDe: string
  moTa?: ReactNode
  rong?: boolean // biểu mẫu nhiều trường (đăng ký) cần khung rộng hơn
  /** Giao diện riêng trang đăng nhập: thương hiệu Việt Bắc Care, nền ảnh phối cảnh phòng khám, ô nhập theo bộ màu mới */
  dangNhap?: boolean
  children: ReactNode
}

const NEN_DANG_NHAP = {
  '--dn-trai': `url(${ANH.dangNhapTrai})`,
  '--dn-phai': `url(${ANH.dangNhapPhai})`,
  '--dn-mo': `url(${ANH.dangNhapMo})`,
} as CSSProperties

/** Bộ màu riêng thẻ đăng nhập: chỉ áp cho các thành phần bên trong thẻ, không ảnh hưởng trang khác. */
const GIAO_DIEN_DANG_NHAP: ThemeConfig = {
  token: {
    colorPrimary: '#0866C6',
    colorText: '#0F2747',
    colorBorder: '#D8E2EF',
    borderRadiusLG: 12,
    controlHeightLG: 50,
    controlHeight: 44,
  },
  components: {
    Input: { colorBgContainer: '#F8FAFC', activeBg: '#FFFFFF', hoverBg: '#FFFFFF', activeShadow: '0 0 0 3px rgba(8, 102, 198, 0.14)' },
    Button: { primaryShadow: '0 8px 18px rgba(8, 102, 198, 0.28)', fontWeight: 600 },
    Form: { labelColor: '#0F2747', verticalLabelPadding: '0 0 6px', itemMarginBottom: 18 },
  },
}

/** Logo trên thẻ trắng: biểu tượng dấu cộng y tế và tên phòng khám hai dòng. */
function LogoThe() {
  return (
    <Link to="/gioi-thieu" className="auth-logo" aria-label="Về trang giới thiệu">
      <span className="auth-logo-o" aria-hidden>
        <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3.2" strokeLinecap="round">
          <path d="M12 5v14M5 12h14" />
        </svg>
      </span>
      <span className="auth-logo-dong1">Phòng khám đa khoa</span>
      <span className="auth-logo-dong2">Việt Bắc</span>
    </Link>
  )
}

/** Logo thương hiệu trang đăng nhập: dấu cộng xanh ôm vòng cung cyan, tên Việt Bắc Care. */
function LogoThuongHieu() {
  return (
    <Link to="/gioi-thieu" className="dn-logo" aria-label="Việt Bắc Care - về trang giới thiệu">
      <svg className="dn-logo-hinh" width="52" height="52" viewBox="0 0 52 52" aria-hidden>
        <defs>
          <linearGradient id="dn-cong" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#2F8CF0" />
            <stop offset="1" stopColor="#0866C6" />
          </linearGradient>
          <linearGradient id="dn-cung" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#16B8D5" />
            <stop offset="1" stopColor="#22C38E" />
          </linearGradient>
        </defs>
        <path d="M20 6h12v12h12v12H32v12H20V30H8V18h12z" fill="url(#dn-cong)" />
        <path d="M5 33c6 12 26 16 40 4" fill="none" stroke="url(#dn-cung)" strokeWidth="4.5" strokeLinecap="round" />
      </svg>
      <span className="dn-logo-chu">
        <span className="dn-logo-ten">Việt Bắc <b>Care</b></span>
        <span className="dn-logo-phu">Phòng khám Đa khoa Việt Bắc</span>
      </span>
    </Link>
  )
}

/**
 * Bố cục chung cho đăng nhập, đăng ký, xác thực, khôi phục mật khẩu: ảnh phòng khám phủ toàn màn hình, thẻ biểu mẫu
 * trắng ở giữa có logo, tiêu đề căn giữa; hotline và giờ làm việc dưới thẻ.
 */
export default function AuthLayout({ tieuDe, moTa, rong, dangNhap, children }: Props) {
  const nho = useManHinhNho()
  const hotline = useHotline()
  const lopThe = ['auth-the', rong && 'auth-the-rong', dangNhap && 'dn-the'].filter(Boolean).join(' ')
  const noiDung = <ConfigProvider componentSize={nho ? 'large' : undefined}>{children}</ConfigProvider>
  return (
    <div className={dangNhap ? 'auth-trang dn-trang' : 'auth-trang'} style={dangNhap ? NEN_DANG_NHAP : { '--anh-nen': `url(${ANH.nenDangNhap})` } as CSSProperties}>
      <main className="auth-noi-dung">
        <div className={lopThe}>
          <Link to="/gioi-thieu" className="auth-ve-gioi-thieu"><ArrowLeftOutlined /> Trang giới thiệu</Link>
          {dangNhap ? <LogoThuongHieu /> : <LogoThe />}
          <div className="auth-tieu-de">
            <h1>{tieuDe}</h1>
            {moTa && <p>{moTa}</p>}
          </div>
          {/* Cỡ large = chữ 16px: iOS không tự phóng to trang khi chạm vào ô nhập */}
          {dangNhap ? <ConfigProvider theme={GIAO_DIEN_DANG_NHAP}>{noiDung}</ConfigProvider> : noiDung}
        </div>
        {dangNhap ? (
          <div className="dn-chan">
            <span className="dn-chan-hotline"><PhoneFilled aria-hidden /> Hotline: {docHotline(hotline)}</span>
            <span className="dn-chan-gach" aria-hidden />
            <span><ClockCircleOutlined aria-hidden /> Thứ 2 – Thứ 7: 7h00 – 11h30, 13h30 – 17h00</span>
          </div>
        ) : (
          <small className="auth-chan">Hotline {docHotline(hotline)} · Thứ 2 – Thứ 7: 7h00–11h30, 13h30–17h00</small>
        )}
      </main>
    </div>
  )
}
