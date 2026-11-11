import { theme } from 'antd'
import { useEffect, useRef, useState } from 'react'
import { suKienGoAnToan } from '@/lib/boGo'

const SO_O = 6

type Props = {
  value?: string
  /** Gọi mỗi lần mã thay đổi (dùng được trong Form.Item) */
  onChange?: (ma: string) => void
  /** Gọi một lần khi vừa đủ 6 chữ số, để trang tự xác nhận ngay */
  onXong?: (ma: string) => void
  size?: 'small' | 'middle' | 'large'
  disabled?: boolean
  status?: '' | 'error' | 'warning'
  autoFocus?: boolean
}

const chiSo = (s?: string) => (s ?? '').replace(/\D/g, '').slice(0, SO_O)

/**
 * Ô nhập mã OTP 6 chữ số. Chỉ có MỘT ô nhập thật (trong suốt, phủ lên 6 ô); 6 ô chỉ để hiển thị.
 * Không nhảy con trỏ giữa các ô nên mọi bộ gõ (Unikey, Vietnamese Telex/VNI của Windows, Pinyin...) đều không làm
 * số bị lặp hay nhảy lùi; gõ, xóa, dán cả mã, điện thoại tự điền mã từ tin nhắn (one-time-code) đều là thao tác gốc
 * của trình duyệt. Đang ghép chữ thì không lọc nội dung, bộ gõ chốt chữ rồi mới giữ lại chữ số.
 */
export default function OtpSo({ value, onChange, onXong, size = 'large', disabled, status, autoFocus }: Props) {
  const { token } = theme.useToken()
  const [chu, setChu] = useState(() => chiSo(value)) // nội dung ô thật (lúc ghép chữ có thể còn ký tự lạ)
  const [focus, setFocus] = useState(false)
  const dangGhep = useRef(false)
  const daXong = useRef<string | null>(null)
  const oRef = useRef<HTMLInputElement>(null)

  // Trang đặt lại mã (VD xóa sau khi nhập sai) thì hiện theo
  useEffect(() => {
    if (!dangGhep.current && chiSo(value) !== chiSo(chu)) {
      setChu(chiSo(value))
      if (chiSo(value).length < SO_O) daXong.current = null // xóa mã sai: gõ lại đúng mã đó vẫn tự xác nhận
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [value])

  const chot = (raw: string) => {
    const ma = chiSo(raw)
    setChu(ma)
    if (ma !== chiSo(value)) onChange?.(ma)
    if (ma.length === SO_O && daXong.current !== ma) {
      daXong.current = ma
      onXong?.(ma)
    } else if (ma.length < SO_O) {
      daXong.current = null
    }
  }
  const suKien = suKienGoAnToan(dangGhep, setChu, chot)

  // Con trỏ luôn ở cuối: mã OTP chỉ gõ tiếp hoặc xóa lùi
  const veCuoi = () => {
    const el = oRef.current
    if (el && !dangGhep.current && el.selectionStart !== el.value.length) el.setSelectionRange(el.value.length, el.value.length)
  }

  const so = chiSo(chu)
  const oDangNhap = Math.min(so.length, SO_O - 1)
  const rong = size === 'large' ? 48 : size === 'small' ? 34 : 40
  const cao = size === 'large' ? 48 : size === 'small' ? 32 : 40
  const mauVien = status === 'error' ? token.colorError : status === 'warning' ? token.colorWarning : token.colorBorder

  return (
    <div className="otp-so" style={{ position: 'relative', display: 'flex', gap: 8, justifyContent: 'center', maxWidth: '100%' }}>
      {Array.from({ length: SO_O }, (_, i) => {
        const dangO = focus && !disabled && i === oDangNhap
        return (
          <div key={i} aria-hidden
            style={{
              width: rong, height: cao, display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: size === 'large' ? 20 : 16, fontWeight: 600, color: token.colorText,
              background: disabled ? token.colorBgContainerDisabled : token.colorBgContainer,
              border: `1px solid ${dangO ? token.colorPrimary : mauVien}`, borderRadius: token.borderRadiusLG,
              boxShadow: dangO ? `0 0 0 2px ${token.colorPrimaryBg}` : undefined,
              transition: 'border-color .15s, box-shadow .15s',
            }}>
            {so[i] ?? (dangO ? <span className="otp-so-con-tro" /> : '')}
          </div>
        )
      })}
      <input
        ref={oRef}
        className="otp-so-o-that"
        value={chu}
        disabled={disabled}
        autoFocus={autoFocus}
        inputMode="numeric"
        pattern="[0-9]*"
        autoComplete="one-time-code"
        aria-label="Mã OTP 6 chữ số"
        {...suKien}
        onFocus={() => { setFocus(true); veCuoi() }}
        onBlur={() => setFocus(false)}
        onSelect={veCuoi}
        onPaste={(e) => { e.preventDefault(); chot(e.clipboardData.getData('text')) }}
      />
    </div>
  )
}
