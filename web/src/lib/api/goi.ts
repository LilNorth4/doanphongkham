// Gọi API backend Spring Boot. Token phiên lưu trong localStorage, gửi qua header Authorization.

export class LoiApi extends Error {
  status: number
  /** Tên trường nhập gây lỗi (VD "cccd") do backend trả về, để báo đỏ ngay dưới ô đó. */
  truong?: string
  constructor(thongBao: string, status: number, truong?: string) {
    super(thongBao)
    this.status = status
    this.truong = truong
  }
}

const KHOA_TOKEN = 'phongkham.token'
export const SU_KIEN_HET_PHIEN = 'phongkham:het-phien'

/** Phiên "ghi nhớ đăng nhập" nằm trong localStorage; không ghi nhớ thì sessionStorage (đóng trình duyệt là hết). */
export function layToken(): string | null {
  try {
    return sessionStorage.getItem(KHOA_TOKEN) ?? localStorage.getItem(KHOA_TOKEN)
  } catch {
    return null
  }
}

export function luuToken(token: string | null, ghiNho = true) {
  try {
    localStorage.removeItem(KHOA_TOKEN)
    sessionStorage.removeItem(KHOA_TOKEN)
    if (token) (ghiNho ? localStorage : sessionStorage).setItem(KHOA_TOKEN, token)
  } catch {
    /* trình duyệt chặn lưu trữ: phiên chỉ còn trong bộ nhớ đến khi tải lại trang */
  }
}

export async function goi<T>(duong: string, phuongThuc: 'GET' | 'POST' | 'PUT' | 'DELETE' = 'GET', duLieu?: unknown): Promise<T> {
  const token = layToken()
  let res: Response
  try {
    res = await fetch(`/api${duong}`, {
      method: phuongThuc,
      headers: {
        // FormData (tải file): để trình duyệt tự đặt Content-Type kèm boundary
        ...(duLieu !== undefined && !(duLieu instanceof FormData) ? { 'Content-Type': 'application/json' } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: duLieu instanceof FormData ? duLieu : duLieu !== undefined ? JSON.stringify(duLieu) : undefined,
    })
  } catch {
    throw new LoiApi('Không kết nối được máy chủ, vui lòng thử lại', 0)
  }
  if (!res.ok) throw await loiTuPhanHoi(res, token)
  return res.json() as Promise<T>
}

/** Đổi phản hồi lỗi của backend thành LoiApi; hết phiên (401) thì xóa token và báo cho khung ứng dụng. */
export async function loiTuPhanHoi(res: Response, token: string | null): Promise<LoiApi> {
  const body = await res.json().catch(() => ({}))
  // Backend trả lỗi dạng {"detail": "thông báo"}
  // Không có detail: thường là máy chủ chưa chạy/đang khởi động lại (proxy trả 5xx), không phải do dữ liệu
  const thongBao = typeof body.detail === 'string' ? body.detail
    : res.status >= 500 ? 'Máy chủ đang tạm ngừng hoặc gặp lỗi, vui lòng thử lại sau ít phút'
      : res.status === 404 ? 'Máy chủ không có chức năng này, hãy kiểm tra backend đã cập nhật chưa'
        : 'Dữ liệu gửi lên không hợp lệ'
  if (res.status === 401 && token) {
    luuToken(null)
    window.dispatchEvent(new Event(SU_KIEN_HET_PHIEN))
  }
  return new LoiApi(thongBao, res.status, typeof body.truong === 'string' ? body.truong : undefined)
}

type GiaTriQuery = string | number | boolean | string[] | null | undefined

export function query(thamSo: Record<string, GiaTriQuery>) {
  const q = new URLSearchParams()
  Object.entries(thamSo).forEach(([k, v]) => {
    if (Array.isArray(v)) v.forEach((x) => q.append(k, x))
    else if (v !== undefined && v !== null && v !== '' && v !== false) q.set(k, String(v))
  })
  const s = q.toString()
  return s ? `?${s}` : ''
}
