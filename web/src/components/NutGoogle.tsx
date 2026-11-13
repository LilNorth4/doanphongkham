import { useEffect, useRef, useState } from 'react'
import { api } from '@/lib/api'

// Kiểu tối thiểu của Google Identity Services (https://accounts.google.com/gsi/client)
interface GoogleId {
  initialize: (cfg: { client_id: string; callback: (r: { credential: string }) => void; ux_mode?: 'popup' }) => void
  renderButton: (el: HTMLElement, opt: Record<string, string | number>) => void
}
declare global {
  interface Window {
    google?: { accounts: { id: GoogleId } }
  }
}

const SCRIPT_GSI = 'https://accounts.google.com/gsi/client'
const RONG_TOI_DA = 400 // Google giới hạn chiều rộng nút 400px

let taiScript: Promise<void> | null = null
function napGoogle(): Promise<void> {
  taiScript ??= new Promise<void>((resolve, reject) => {
    const s = document.createElement('script')
    s.src = SCRIPT_GSI
    s.async = true
    s.onload = () => resolve()
    s.onerror = () => {
      taiScript = null
      reject(new Error('Không tải được Google'))
    }
    document.head.appendChild(s)
  })
  return taiScript
}

let clientId: Promise<string> | null = null
function layClientId(): Promise<string> {
  clientId ??= api.cauHinh().then((c) => c.google_client_id ?? '').catch(() => {
    clientId = null
    return ''
  })
  return clientId
}

type Props = {
  /** signin_with: "Đăng nhập bằng Google", signup_with: "Đăng ký bằng Google" */
  kieu: 'signin_with' | 'signup_with'
  onCredential: (credential: string) => void
  /** Gọi khi phòng khám đã bật Google (có Client ID) và nút đã hiện */
  onSanSang?: () => void
  /** Hình dáng nút (chỉ giao diện): mặc định bo tròn hai đầu; trang đăng nhập dùng khung chữ nhật bo góc */
  hinhDang?: 'pill' | 'rectangular'
}

/** Nút Google chính chủ; phòng khám chưa cấu hình GOOGLE_CLIENT_ID thì không hiện gì. */
export default function NutGoogle({ kieu, onCredential, onSanSang, hinhDang = 'pill' }: Props) {
  const khung = useRef<HTMLDivElement>(null)
  const goiLai = useRef(onCredential)
  const sanSang = useRef(onSanSang)
  const [loi, setLoi] = useState(false)

  useEffect(() => {
    goiLai.current = onCredential
    sanSang.current = onSanSang
  })

  useEffect(() => {
    let huy = false
    layClientId().then(async (id) => {
      if (!id || huy) return
      await napGoogle()
      const el = khung.current
      if (huy || !el || !window.google) return
      window.google.accounts.id.initialize({
        client_id: id,
        ux_mode: 'popup',
        callback: (r) => goiLai.current(r.credential),
      })
      el.replaceChildren() // hiệu ứng chạy lại (đổi trang nhanh) không vẽ chồng thêm một nút nữa
      window.google.accounts.id.renderButton(el, {
        type: 'standard', theme: 'outline', size: 'large', shape: hinhDang, text: kieu,
        logo_alignment: 'center', locale: 'vi', width: Math.min(el.clientWidth || RONG_TOI_DA, RONG_TOI_DA),
      })
      sanSang.current?.()
    }).catch(() => { if (!huy) setLoi(true) })
    return () => { huy = true }
  }, [kieu, hinhDang])

  if (loi) return null
  return <div ref={khung} style={{ display: 'flex', justifyContent: 'center', width: '100%' }} />
}

/** Đọc email trong ID token Google (chỉ để hiển thị/điền sẵn; backend mới là nơi xác minh token). */
export function emailTuCredential(credential: string): string {
  try {
    const phan = credential.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const json = new TextDecoder().decode(Uint8Array.from(atob(phan), (c) => c.charCodeAt(0)))
    return String((JSON.parse(json) as { email?: string }).email ?? '')
  } catch {
    return ''
  }
}
