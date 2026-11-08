import { Input, theme, type InputRef } from 'antd'
import { useEffect, useRef, useState, type ClipboardEvent, type KeyboardEvent } from 'react'

const SO_O = 6
/** Cùng chữ số tới ô kế tiếp trong khoảng này (ms) là bản lặp của bộ gõ, không phải người gõ lần hai. */
const KHOANG_LAP_MS = 60

type Props = {
  value?: string
  /** Gọi khi đã đủ 6 chữ số (như Input.OTP của antd), để trang tự xác nhận ngay khi nhập xong. */
  onChange?: (ma: string) => void
  size?: 'small' | 'middle' | 'large'
  disabled?: boolean
  status?: '' | 'error' | 'warning'
}

const chiSo = (s: string) => s.replace(/\D/g, '')
const tachO = (ma?: string) => Array.from({ length: SO_O }, (_, i) => chiSo(ma ?? '')[i] ?? '')

/**
 * Ô nhập mã OTP 6 chữ số tự viết (thay Input.OTP của antd): mỗi lần gõ chỉ nhận đúng một chữ số rồi sang ô kế
 * tiếp, kể cả khi bật bộ gõ tiếng Việt (Unikey, bàn phím VIE) vốn làm Input.OTP nhận đôi ký tự và nhảy hai ô.
 * Hỗ trợ dán cả mã, Backspace lùi ô, phím mũi tên; điện thoại hiện bàn phím số và gợi ý điền mã (one-time-code).
 */
export default function OtpSo({ value, onChange, size = 'large', disabled, status }: Props) {
  const { token } = theme.useToken()
  const [o, setOState] = useState<string[]>(() => tachO(value))
  // Bản mới nhất của các ô: gõ nhanh, phím sau chạy trước khi giao diện vẽ lại vẫn đọc đúng số phím trước vừa ghi
  const moiNhat = useRef(o)
  const setO = (moi: string[]) => {
    moiNhat.current = moi
    setOState(moi)
  }
  const ref = useRef<(InputRef | null)[]>([])

  // Trang đặt lại mã (VD xóa sau khi nhập sai) thì hiện theo
  useEffect(() => { setO(tachO(value)) }, [value]) // eslint-disable-line react-hooks/exhaustive-deps

  const focus = (i: number) => {
    const el = ref.current[Math.max(0, Math.min(SO_O - 1, i))]?.input
    el?.focus()
    el?.select()
  }

  const capNhat = (moi: string[]) => {
    setO(moi)
    const ma = moi.join('')
    if (ma.length === SO_O) onChange?.(ma)
  }

  /** Ghi các chữ số từ ô i trở đi (gõ một số hoặc dán / tự điền cả mã). */
  const ghi = (i: number, chuoi: string) => {
    const so = chiSo(chuoi)
    if (!so) return
    const moi = [...moiNhat.current]
    so.slice(0, SO_O - i).split('').forEach((c, k) => { moi[i + k] = c })
    capNhat(moi)
    focus(Math.min(i + so.length, SO_O - 1))
  }

  const nhap = (i: number, giaTri: string) => {
    const so = chiSo(giaTri)
    if (so.length > 1 && giaTri.length >= SO_O) return ghi(0, so) // trình duyệt tự điền cả mã vào một ô
    if (!so) {
      // Ô bị xóa (hoặc bộ gõ đẩy ký tự không phải số): để trống, đứng yên
      const moi = [...moiNhat.current]
      moi[i] = ''
      setO(moi)
      return
    }
    // Bỏ số cũ đang có trong ô (gõ đè), giữ đúng các chữ số vừa gõ: một số thì sang ô kế tiếp,
    // gõ nhanh dồn vào một ô thì chia lần lượt sang các ô sau. Số cũ không bao giờ bị đẩy sang ô bên cạnh.
    const cu = moiNhat.current[i]
    const vuaGo = cu && so.length > 1 && so.startsWith(cu) ? so.slice(cu.length) : so
    if (vuaGo.length > 1) return ghi(i, vuaGo)
    ghiMotSo(i, vuaGo || so[so.length - 1])
  }

  // Lần ghi gần nhất: bộ gõ tiếng Việt (Unikey, VIE) có lúc gửi lại đúng ký tự vừa gõ sang ô kế tiếp ngay sau khi
  // con trỏ nhảy ô ("9" thành "99"); cùng chữ số tới ô ngay sau trong vài chục mili giây là bản lặp, bỏ qua
  const vuaGhi = useRef<{ o: number; so: string; luc: number } | null>(null)

  /** Ghi đúng một chữ số vào ô i rồi sang ô kế tiếp. */
  const ghiMotSo = (i: number, so: string) => {
    const g = vuaGhi.current
    if (g && g.so === so && g.o === i - 1 && performance.now() - g.luc < KHOANG_LAP_MS) return
    vuaGhi.current = { o: i, so, luc: performance.now() }
    const moi = [...moiNhat.current]
    moi[i] = so
    capNhat(moi)
    if (i < SO_O - 1) focus(i + 1)
  }

  /**
   * Mọi cách nhập một chữ số (bàn phím máy tính, bộ gõ tiếng Việt, bàn phím điện thoại) đều đi qua đúng một chỗ: sự kiện
   * beforeinput gốc của trình duyệt (onBeforeInput của React là sự kiện giả lập, không nhận được). Không bắt thêm ở
   * keydown: hai chỗ cùng ghi thì bộ gõ chèn lại ký tự vào ô mới, một số chiếm hai ô.
   */
  const ghiMotSoRef = useRef(ghiMotSo)
  ghiMotSoRef.current = ghiMotSo
  useEffect(() => {
    const go: (() => void)[] = []
    ref.current.forEach((r, i) => {
      const el = r?.input
      if (!el) return
      const nghe = (e: InputEvent) => {
        if (e.inputType === 'insertText' && e.data && /^\d$/.test(e.data) && !e.isComposing) {
          e.preventDefault()
          ghiMotSoRef.current(i, e.data)
        }
      }
      el.addEventListener('beforeinput', nghe)
      go.push(() => el.removeEventListener('beforeinput', nghe))
    })
    return () => go.forEach((f) => f())
  }, [])

  const phim = (i: number, e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Backspace' && !moiNhat.current[i] && i > 0) {
      e.preventDefault()
      const moi = [...moiNhat.current]
      moi[i - 1] = ''
      setO(moi)
      focus(i - 1)
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault()
      focus(i - 1)
    } else if (e.key === 'ArrowRight') {
      e.preventDefault()
      focus(i + 1)
    }
  }

  const dan = (i: number, e: ClipboardEvent<HTMLInputElement>) => {
    e.preventDefault()
    ghi(i, e.clipboardData.getData('text'))
  }

  const coChu = size === 'large' ? 20 : 16
  return (
    <div style={{ display: 'flex', gap: 8, justifyContent: 'center', maxWidth: '100%' }} role="group" aria-label="Mã OTP 6 chữ số">
      {o.map((c, i) => (
        <Input
          key={i}
          ref={(el) => { ref.current[i] = el }}
          value={c}
          size={size}
          disabled={disabled}
          status={status}
          inputMode="numeric"
          pattern="[0-9]*"
          autoComplete={i === 0 ? 'one-time-code' : 'off'}
          aria-label={`Chữ số thứ ${i + 1}`}
          onChange={(e) => nhap(i, e.target.value)}
          onKeyDown={(e) => phim(i, e)}
          onPaste={(e) => dan(i, e)}
          onFocus={(e) => e.target.select()}
          style={{ width: size === 'large' ? 48 : 40, textAlign: 'center', fontSize: coChu, fontWeight: 600, padding: 0, color: token.colorText }}
        />
      ))}
    </div>
  )
}
