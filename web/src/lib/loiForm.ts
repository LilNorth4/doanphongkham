import type { FormInstance } from 'antd'
import { LoiApi } from '@/lib/api'

/**
 * Lỗi backend gắn với một trường nhập (trùng CCCD, sai định dạng ngày sinh...): báo đỏ ngay dưới ô đó
 * và cuộn tới ô để người dùng thấy cần sửa chỗ nào. Trả về true nếu đã gắn được vào ô trong form.
 * doiTen: tên trường backend khác tên ô trong form, VD { dinh_danh: 'gia_tri' }.
 */
export function ganLoiVaoForm(form: FormInstance, e: unknown, doiTen: Record<string, string> = {}): boolean {
  if (!(e instanceof LoiApi) || !e.truong) return false
  const truong = doiTen[e.truong] ?? e.truong
  // getFieldsValue() không tham số trả về mọi ô đang có trong form (kể cả ô chưa nhập)
  if (!(truong in form.getFieldsValue())) return false
  form.setFields([{ name: truong, errors: [e.message] }])
  form.scrollToField(truong, { behavior: 'smooth', block: 'center' })
  return true
}
