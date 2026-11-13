import type { Dayjs } from 'dayjs'
import type { DichVuCls, LuotKhamChiTiet } from '@/lib/api'

export interface GiaTriForm {
  mach?: number | null
  huyet_ap?: string
  nhiet_do?: number | null
  can_nang?: number | null
  chieu_cao?: number | null
  trieu_chung?: string
  kham_lam_sang?: string
  chan_doan_so_bo?: string
  ma_icd?: string | null
  chan_doan?: string
  loi_dan?: string
  ngay_tai_kham?: Dayjs | null
  don_thuoc?: {
    ma_thuoc?: number; so_luong?: number; lieu_dung?: string; cach_dung?: string; so_ngay_dung?: number | null
    ly_do_canh_bao?: string
  }[]
}

/** Ước tính phần bệnh nhân trả cho một dịch vụ CLS theo BHYT của lượt khám (khớp KhamBenhService.chiDinh). */
export function phanBenhNhanTra(dv: DichVuCls, lk: LuotKhamChiTiet) {
  const gia = Number(dv.GiaDichVu)
  if (lk.TrangThaiBHYT !== 'HOP_LE' || dv.GiaBHYT == null) return gia
  return Math.max(gia - Math.round((Number(dv.GiaBHYT) * (lk.MucHuong ?? 0)) / 100), 0)
}
