// Gọi API backend Spring Boot (thư mục backend/). Mã chia theo nhóm chức năng trong thư mục api/:
// kieu-*.ts là kiểu dữ liệu, ham-*.ts là hàm gọi API, goi.ts là phần gửi yêu cầu, token phiên.
// Nơi dùng chỉ cần import từ "@/lib/api" như trước.
export { LoiApi, SU_KIEN_HET_PHIEN, layToken, luuToken } from './api/goi'
export type * from './api/kieu-chung'
export type * from './api/kieu-dat-lich'
export type * from './api/kieu-quan-tri'
export type * from './api/kieu-kham'
export type * from './api/kieu-thanh-toan'
export type * from './api/kieu-danh-gia'
export type * from './api/kieu-tro-ly'

import { apiTaiKhoan } from './api/ham-tai-khoan'
import { apiDatLich } from './api/ham-dat-lich'
import { apiThanhToan } from './api/ham-thanh-toan'
import { apiQuanTri } from './api/ham-quan-tri'
import { apiTroLy } from './api/ham-tro-ly'

export const api = { ...apiTaiKhoan, ...apiDatLich, ...apiThanhToan, ...apiQuanTri, ...apiTroLy }
