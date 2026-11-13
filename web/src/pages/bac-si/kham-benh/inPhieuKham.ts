import dayjs from 'dayjs'
import type { LuotKhamChiTiet, ThongTinLienHe } from '@/lib/api'
import { inTrang, thoat } from '@/lib/in'
import { tuoi } from '@/lib/hangSo'

export type LoaiIn = 'phieu' | 'don' | 'ca-hai'

/** Khổ A4 dọc, chữ to hơn phiếu thu; mỗi tờ (phiếu khám, đơn thuốc) sang trang riêng. */
const KIEU_PHIEU = `<style>
@page{size:A4 portrait;margin:15mm}
body{font-size:14px;margin:0}
.to{page-break-after:always}.to:last-child{page-break-after:auto}
.dau{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid #000;padding-bottom:6px;margin-bottom:6px}
.dau small{display:block}
h1{font-size:17px;margin:10px 0 2px}
.dong{margin:3px 0}.nhan{color:#444}
.muc{font-weight:700;margin:10px 0 4px;text-transform:uppercase;font-size:12px}
table{margin:4px 0}th{border-bottom:1px solid #000}
.ky{display:flex;justify-content:flex-end;margin-top:18px;text-align:center}
.ky div{min-width:200px}.ky .ten{margin-top:52px;font-weight:700}
.ghi{font-size:11px;color:#444;margin-top:12px}
</style>`

const gioiTinh = (g: string | null) => (g === 'NAM' ? 'Nam' : g === 'NU' ? 'Nữ' : '')
const dongNeuCo = (nhan: string, giaTri: string | number | null | undefined) =>
  giaTri == null || giaTri === '' ? '' : `<div class="dong"><span class="nhan">${nhan}:</span> ${thoat(giaTri)}</div>`

function dauTrang(pk: ThongTinLienHe | null, lk: LuotKhamChiTiet) {
  return `<div class="dau"><div><strong>${thoat(pk?.TenPhongKham ?? 'Phòng khám')}</strong>`
    + `<small>${thoat(pk?.DiaChi ?? '')}</small><small>${pk?.Hotline ? `Hotline: ${thoat(pk.Hotline)}` : ''}</small></div>`
    + `<div style="text-align:right"><small>Mã lịch hẹn: <strong>${thoat(lk.MaLichHen)}</strong></small>`
    + `<small>${thoat(lk.TenCK ?? '')} · Phòng ${thoat(lk.MaSoPhong)}</small></div></div>`
}

function thongTinBenhNhan(lk: LuotKhamChiTiet) {
  const bn = lk.BenhNhan
  const t = tuoi(bn.NgaySinh)
  return `<div class="dong"><span class="nhan">Họ tên:</span> <strong>${thoat(bn.HoTen.toUpperCase())}</strong>`
    + `${t != null ? ` · ${t} tuổi` : ''}${bn.GioiTinh ? ` · ${gioiTinh(bn.GioiTinh)}` : ''}</div>`
    + dongNeuCo('Ngày sinh', bn.NgaySinh ? dayjs(bn.NgaySinh).format('DD/MM/YYYY') : null)
    + dongNeuCo('Địa chỉ', bn.DiaChi)
    + dongNeuCo('Điện thoại', bn.SDT)
    + (lk.TrangThaiBHYT === 'HOP_LE' ? dongNeuCo('BHYT', `${lk.MaThe ?? ''} · mức hưởng ${lk.MucHuong ?? ''}%`) : '')
    + dongNeuCo('Dị ứng', bn.DiUng)
}

function chuKy(lk: LuotKhamChiTiet, ngay: dayjs.Dayjs) {
  return `<div class="ky"><div>Ngày ${ngay.format('DD')} tháng ${ngay.format('MM')} năm ${ngay.format('YYYY')}`
    + `<br><strong>Bác sĩ khám bệnh</strong><br><small>(Ký, ghi rõ họ tên)</small><div class="ten">${thoat(lk.BacSi)}</div></div></div>`
}

function phieuKham(lk: LuotKhamChiTiet, pk: ThongTinLienHe | null, ngay: dayjs.Dayjs) {
  const hs = lk.HoSo!
  const sinhHieu = [hs.Mach && `Mạch ${hs.Mach} l/ph`, hs.HuyetAp && `HA ${hs.HuyetAp} mmHg`, hs.NhietDo && `Nhiệt độ ${Number(hs.NhietDo)} °C`,
    hs.CanNang && `Cân nặng ${Number(hs.CanNang)} kg`, hs.ChieuCao && `Chiều cao ${Number(hs.ChieuCao)} cm`].filter(Boolean).join(' · ')
  const cls = lk.ChiDinh.filter((p) => p.TrangThai !== 'DA_HUY')
  const dongCls = cls.map((p, i) => `<tr><td>${i + 1}</td><td>${thoat(p.TenDV)}</td>`
    + `<td>${thoat(p.KetLuan ?? (p.ChiSo.length ? p.ChiSo.map((c) => `${c.TenChiSo}: ${Number(c.GiaTri)}${c.DonVi ? ` ${c.DonVi}` : ''}`
      + (c.DanhGia === 'CAO' ? ' ↑' : c.DanhGia === 'THAP' ? ' ↓' : '')).join('; ') : p.TrangThai === 'CO_KET_QUA' ? '' : 'Chưa có kết quả'))}</td></tr>`).join('')
  return `<div class="to">${dauTrang(pk, lk)}<h1 class="giua">PHIẾU KHÁM BỆNH</h1>
<div class="giua"><small>Ngày khám: ${dayjs(lk.NgayKham).format('DD/MM/YYYY')}</small></div>
<div class="muc">Thông tin bệnh nhân</div>${thongTinBenhNhan(lk)}
<div class="muc">Khám bệnh</div>
${dongNeuCo('Lý do khám', lk.LyDoKham)}${dongNeuCo('Sinh hiệu', sinhHieu)}${dongNeuCo('Triệu chứng', hs.TrieuChung)}
${dongNeuCo('Khám lâm sàng', hs.KhamLamSang)}${dongNeuCo('Chẩn đoán sơ bộ', hs.ChanDoanSoBo !== hs.ChanDoan ? hs.ChanDoanSoBo : null)}
${cls.length ? `<div class="muc">Cận lâm sàng</div><table><thead><tr><th>#</th><th>Dịch vụ</th><th>Kết quả / kết luận</th></tr></thead><tbody>${dongCls}</tbody></table>` : ''}
<div class="muc">Kết luận</div>
${dongNeuCo('Chẩn đoán', `${hs.MaICD ? `${hs.MaICD} – ` : ''}${hs.ChanDoan ?? hs.TenBenh ?? ''}`)}
${dongNeuCo('Lời dặn', hs.LoiDan)}${dongNeuCo('Hẹn tái khám', hs.NgayTaiKham ? dayjs(hs.NgayTaiKham).format('DD/MM/YYYY') : null)}
${chuKy(lk, ngay)}</div>`
}

function donThuoc(lk: LuotKhamChiTiet, pk: ThongTinLienHe | null, ngay: dayjs.Dayjs) {
  const hs = lk.HoSo!
  const dong = hs.DonThuoc.map((t, i) => `<tr><td>${i + 1}</td><td><strong>${thoat(t.TenThuoc)}</strong>${t.HamLuong ? ` ${thoat(t.HamLuong)}` : ''}`
    + `${t.HoatChat ? `<br><small>${thoat(t.HoatChat)}</small>` : ''}`
    + `<br><small>${thoat([t.LieuDung, t.CachDung, t.SoNgayDung ? `dùng ${t.SoNgayDung} ngày` : null].filter(Boolean).join(' · '))}</small></td>`
    + `<td class="so">${t.SoLuong} ${thoat(t.DonViTinh)}</td></tr>`).join('')
  return `<div class="to">${dauTrang(pk, lk)}<h1 class="giua">ĐƠN THUỐC</h1>
<div class="giua"><small>Ngày kê: ${ngay.format('DD/MM/YYYY')}</small></div>
${thongTinBenhNhan(lk)}
${dongNeuCo('Chẩn đoán', `${hs.MaICD ? `${hs.MaICD} – ` : ''}${hs.ChanDoan ?? hs.TenBenh ?? ''}`)}
<table><thead><tr><th>#</th><th>Thuốc, cách dùng</th><th class="so">Số lượng</th></tr></thead><tbody>${dong}</tbody></table>
${dongNeuCo('Lời dặn', hs.LoiDan)}${dongNeuCo('Hẹn tái khám', hs.NgayTaiKham ? dayjs(hs.NgayTaiKham).format('DD/MM/YYYY') : null)}
${chuKy(lk, ngay)}
<div class="ghi">Khám lại xin mang theo đơn này. Không tự ý dùng thêm thuốc khi chưa hỏi ý kiến bác sĩ.</div></div>`
}

/** In phiếu khám bệnh và/hoặc đơn thuốc của lượt khám (dữ liệu đã lưu trên máy chủ). Trả về lý do nếu không in được. */
export function inPhieuKham(lk: LuotKhamChiTiet, pk: ThongTinLienHe | null, loai: LoaiIn): string | null {
  if (!lk.HoSo) return 'Chưa có hồ sơ bệnh án để in'
  if (loai !== 'phieu' && lk.HoSo.DonThuoc.length === 0) return 'Lượt khám chưa kê đơn thuốc'
  const ngay = lk.HoSo.NgayHoanTat ? dayjs(lk.HoSo.NgayHoanTat) : dayjs()
  const to = [loai !== 'don' && phieuKham(lk, pk, ngay), loai !== 'phieu' && donThuoc(lk, pk, ngay)].filter(Boolean).join('')
  const tieuDe = `${loai === 'don' ? 'don-thuoc' : 'phieu-kham'}-${lk.MaLichHen}`
  return inTrang(tieuDe, KIEU_PHIEU + to) ? null : 'Trình duyệt không cho in'
}
