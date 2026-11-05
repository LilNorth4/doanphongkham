import { tuoi } from '@/lib/hangSo'

export const thongTinBn = (p: { GioiTinh: 'NAM' | 'NU' | null; NgaySinh: string | null }) =>
  [p.GioiTinh === 'NAM' ? 'Nam' : p.GioiTinh === 'NU' ? 'Nữ' : null,
    tuoi(p.NgaySinh) != null ? `${tuoi(p.NgaySinh)} tuổi` : null].filter(Boolean).join(' · ')

/** Cột BOOLEAN của MySQL trả về true / 1. */
export const dung = (v: unknown) => v === true || v === 1
