// Hàm gọi API: trợ lý sức khỏe (UC14.1).
import { goi, layToken, LoiApi, loiTuPhanHoi, query } from './goi'
import type { ChuDeKienThuc, HoiThoaiTroLy, MucKienThuc, MucKienThucNhap, TinNhanTroLy } from './kieu-tro-ly'

type KetQuaGui = { MaHT: number; TinNhan: TinNhanTroLy }

/**
 * Gửi câu hỏi và nhận câu trả lời dạng luồng sự kiện (SSE): onChu nhận từng đoạn chữ khi mô hình đang viết; kết quả
 * cuối là tin nhắn đã hoàn chỉnh (thay cho phần hiện dần). Câu trả lời bằng luật, tra cứu không có đoạn nào, chỉ có kết quả.
 */
async function guiTroLyLuong(noi_dung: string, ma_bn: number | undefined, onChu: (doan: string) => void): Promise<KetQuaGui> {
  const token = layToken()
  let res: Response
  try {
    res = await fetch('/api/tro-ly/tin-nhan/luong', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: JSON.stringify({ noi_dung, ma_bn }),
    })
  } catch {
    throw new LoiApi('Không kết nối được máy chủ, vui lòng thử lại', 0)
  }
  if (!res.ok) throw await loiTuPhanHoi(res, token)
  if (!res.body) throw new LoiApi('Trình duyệt không hỗ trợ nhận câu trả lời dạng luồng', 0)

  const doc = res.body.pipeThrough(new TextDecoderStream()).getReader()
  let dem = ''
  for (;;) {
    const { value, done } = await doc.read()
    if (done) break
    dem += value
    // Mỗi sự kiện kết thúc bằng một dòng trống: "event: ten\ndata: {...}\n\n"
    let cuoi: number
    while ((cuoi = dem.indexOf('\n\n')) >= 0) {
      const khoi = dem.slice(0, cuoi)
      dem = dem.slice(cuoi + 2)
      const ten = /^event: (.*)$/m.exec(khoi)?.[1]
      const duLieu = /^data: (.*)$/m.exec(khoi)?.[1]
      if (!ten || duLieu === undefined) continue
      const d = JSON.parse(duLieu)
      if (ten === 'chu') onChu(d.t)
      else if (ten === 'xong') return d as KetQuaGui
      else if (ten === 'loi') throw new LoiApi(d.detail ?? 'Trợ lý đang gặp sự cố, vui lòng thử lại', 500)
    }
  }
  throw new LoiApi('Mất kết nối khi trợ lý đang trả lời, vui lòng thử lại', 0)
}

export const apiTroLy = {
  hoiThoaiTroLy: (ma_bn?: number) => goi<HoiThoaiTroLy>(`/tro-ly${query({ ma_bn })}`),
  /** Các tin cũ hơn tin "truoc" của cuộc trò chuyện (mỗi lần một trang) */
  tinCuTroLy: (maHt: number, truoc: number) =>
    goi<{ TinNhan: TinNhanTroLy[]; ConTinCu: boolean }>(`/tro-ly/${maHt}/tin-cu${query({ truoc })}`),
  guiTroLy: (noi_dung: string, ma_bn?: number) => goi<KetQuaGui>('/tro-ly/tin-nhan', 'POST', { noi_dung, ma_bn }),
  guiTroLyLuong,
  troLyMoi: (ma_bn?: number) => goi<HoiThoaiTroLy>('/tro-ly/moi', 'POST', { ma_bn }),
  /** UC14.2: "Hỏi AI về kết quả này" của một lần khám đã hoàn tất */
  giaiThichLuot: (maLk: number) => goi<KetQuaGui>(`/tro-ly/luot-kham/${maLk}`, 'POST'),

  // Kho kiến thức của trợ lý (quản trị viên)
  dsKienThuc: (loc: { chu_de?: ChuDeKienThuc; tu_khoa?: string }) =>
    goi<{ ds: MucKienThuc[]; tim_theo_nghia: boolean }>(`/kien-thuc${query(loc)}`),
  themKienThuc: (b: MucKienThucNhap) => goi<{ ma_kt: number }>('/kien-thuc', 'POST', b),
  suaKienThuc: (ma: number, b: MucKienThucNhap) => goi(`/kien-thuc/${ma}`, 'PUT', b),
  doiTrangThaiKienThuc: (ma: number, hoat_dong: boolean) => goi(`/kien-thuc/${ma}/trang-thai`, 'POST', { hoat_dong }),
  dongBoKienThuc: () => goi<{ so_luong: number }>('/kien-thuc/dong-bo', 'POST'),
  thuTimKienThuc: (q: string) =>
    goi<{ MaKT: number; ChuDe: ChuDeKienThuc; TieuDe: string; Diem: number }[]>(`/kien-thuc/tim${query({ q })}`),
}
