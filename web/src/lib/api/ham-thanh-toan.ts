// Hàm gọi API: hóa đơn, momo, hoàn tiền, đánh giá, góp ý, thống kê.
import { goi, query } from './goi'
import type { BaoCaoDanhGia, BieuMauDanhGia, BieuMauTuDo, CamXuc, CotTieuChi, DanhGia, DongGopY, LoaiGopY, LuotChoDanhGia, MucDoNghiemTrong, PhieuGopY, TrangThaiGopY } from './kieu-danh-gia'
import type { LichHen } from './kieu-dat-lich'
import type { ChiTietLuotThongKe, DongHoaDon, DongPhieuHoan, GiaoDichMoMo, GiaoDichVNPay, HinhThucThu, HoaDon, HoaDonChoXacMinh, KetQuaThongKe, LenhMoMo, LuaChonVNPay, LocLuotThongKe, LoaiThongKe, LuotThongKe, LyDoHoan, PhieuHoan, ThuChiThongKe, TongQuan } from './kieu-thanh-toan'

export const apiThanhToan = {
  // Hóa đơn, thanh toán MoMo
  dsHoaDon: (loc: { trang_thai?: 'CHUA_THANH_TOAN' | 'DA_THANH_TOAN' | 'DA_HUY'; ngay?: string; tu_khoa?: string }) =>
    goi<DongHoaDon[]>(`/thanh-toan/hoa-don${query(loc)}`),
  soChoThanhToan: () => goi<{ so_luong: number }>('/thanh-toan/hoa-don/so-cho'),
  hoaDon: (maHd: number) => goi<HoaDon>(`/thanh-toan/hoa-don/${maHd}`),
  thuHoaDon: (maHd: number, b: { hinh_thuc: HinhThucThu; tien_khach_dua?: number | null }) =>
    goi<HoaDon>(`/thanh-toan/hoa-don/${maHd}/thu`, 'POST', b),
  momoTaiQuay: (maHd: number) => goi<LenhMoMo>(`/thanh-toan/hoa-don/${maHd}/momo`, 'POST'),
  hoaDonCuaToi: () => goi<DongHoaDon[]>('/thanh-toan/cua-toi'),
  hoaDonCuaToiChiTiet: (maHd: number) => goi<HoaDon>(`/thanh-toan/cua-toi/${maHd}`),
  momoCuaToi: (maHd: number) => goi<LenhMoMo>(`/thanh-toan/cua-toi/${maHd}/momo`, 'POST'),
  trangThaiMoMo: (maDon: string) => goi<GiaoDichMoMo>(`/thanh-toan/momo/${encodeURIComponent(maDon)}`),
  ketQuaMoMo: (thamSo: Record<string, string>) => goi<GiaoDichMoMo>('/thanh-toan/momo/ket-qua', 'POST', thamSo),
  vnpayTaiQuay: (maHd: number) => goi<LenhMoMo>(`/thanh-toan/hoa-don/${maHd}/vnpay`, 'POST'),
  /** nganHang: mã chọn trong hộp chọn ngân hàng; bỏ trống thì chọn trên trang VNPay */
  vnpayCuaToi: (maHd: number, nganHang?: string | null) =>
    goi<LenhMoMo>(`/thanh-toan/cua-toi/${maHd}/vnpay`, 'POST', { ngan_hang: nganHang ?? null }),
  luaChonVNPay: () => goi<LuaChonVNPay>('/thanh-toan/vnpay/ngan-hang'),
  trangThaiVNPay: (ma: string) => goi<GiaoDichVNPay>(`/thanh-toan/vnpay/${encodeURIComponent(ma)}`),
  ketQuaVNPay: (thamSo: Record<string, string>) => goi<GiaoDichVNPay>('/thanh-toan/vnpay/ket-qua', 'POST', thamSo),
  /** Trang kết quả khi chưa đăng nhập: máy chủ kiểm chữ ký VNPay, không cần phiên */
  ketQuaVNPayCongKhai: (thamSo: Record<string, string>) =>
    goi<GiaoDichVNPay>('/thanh-toan/vnpay/ket-qua-cong-khai', 'POST', thamSo),
  huyHoaDon: (maHd: number, ly_do: string) => goi<HoaDon>(`/thanh-toan/hoa-don/${maHd}/huy`, 'POST', { ly_do }),
  dsChoXacMinhBhyt: () => goi<HoaDonChoXacMinh[]>('/thanh-toan/hoa-don/cho-xac-minh-bhyt'),
  xacMinhBhyt: (maHd: number) => goi<{ TrangThaiBHYT: LichHen['TrangThaiBHYT']; ly_do: string | null; so_tien_hoan: string | number }>(
    `/thanh-toan/hoa-don/${maHd}/xac-minh-bhyt`, 'POST'),

  // Hoàn tiền
  dsPhieuHoan: (loc: { trang_thai?: string[]; tu_khoa?: string }) => goi<DongPhieuHoan[]>(`/hoan-tien${query(loc)}`),
  soPhieuHoanCho: () => goi<{ so_luong: number }>('/hoan-tien/so-cho'),
  phieuHoan: (ma: number) => goi<PhieuHoan>(`/hoan-tien/${ma}`),
  lapPhieuHoan: (b: { ma_bl?: number; ma_hd?: number; ly_do: LyDoHoan; ghi_chu?: string; so_tien: number }) =>
    goi<{ ma_pht: number }>('/hoan-tien', 'POST', b),
  duyetPhieuHoan: (ma: number, dong_y: boolean, ly_do?: string) => goi(`/hoan-tien/${ma}/duyet`, 'POST', { dong_y, ly_do }),
  chiPhieuHoan: (ma: number, b: { hinh_thuc: HinhThucThu; ngan_hang?: string; so_tai_khoan?: string; ten_tai_khoan?: string }) =>
    goi<PhieuHoan>(`/hoan-tien/${ma}/hoan`, 'POST', b),

  // Đánh giá sau khám, báo cáo đánh giá
  danhGiaCuaToi: () => goi<{ ChoDanhGia: LuotChoDanhGia[]; DaDanhGia: DanhGia[] }>('/danh-gia/cua-toi'),
  bieuMauDanhGia: (maLk: number) => goi<BieuMauDanhGia>(`/danh-gia/luot/${maLk}`),
  bieuMauTuDo: () => goi<BieuMauTuDo>('/danh-gia/tu-do'),
  guiDanhGiaTuDo: (b: { diem_dich_vu: Partial<Record<CotTieuChi, number>>; nhan_vien: { ma_nv: number; diem: number; nhan_xet?: string | null }[]
    gop_y?: string | null }) => goi<{ ma_dg: number }>('/danh-gia/tu-do', 'POST', b),
  guiDanhGia: (maLk: number, b: { diem_bac_si: number; nhan_xet_bac_si?: string; nhan_xet_dich_vu?: string;
    diem: Partial<Record<CotTieuChi, number>> }, anh: File[]) => {
    const f = new FormData()
    f.append('diem_bac_si', String(b.diem_bac_si))
    if (b.nhan_xet_bac_si) f.append('nhan_xet_bac_si', b.nhan_xet_bac_si)
    if (b.nhan_xet_dich_vu) f.append('nhan_xet_dich_vu', b.nhan_xet_dich_vu)
    Object.entries(b.diem).forEach(([cot, d]) => { if (d) f.append(cot, String(d)) })
    anh.forEach((a) => f.append('anh', a))
    return goi<{ ma_dg: number }>(`/danh-gia/luot/${maLk}`, 'POST', f)
  },
  baoCaoDanhGia: (loc: { tu_ngay: string; den_ngay: string; ma_ck?: number; ma_bs?: number }) =>
    goi<BaoCaoDanhGia>(`/danh-gia/bao-cao${query(loc)}`),
  dsDanhGia: (loc: { tu_ngay: string; den_ngay: string; ma_ck?: number; ma_bs?: number; chu_de?: string; cam_xuc?: CamXuc }) =>
    goi<DanhGia[]>(`/danh-gia${query(loc)}`),
  phanTichDanhGia: () => goi<{ so_luong: number; con_lai: number }>('/danh-gia/phan-tich', 'POST'),

  // Góp ý, khiếu nại
  guiGopY: (b: { loai: LoaiGopY; chu_de: string; ma_lk?: number; noi_dung: string }, tep: File[]) => {
    const f = new FormData()
    f.append('loai', b.loai)
    f.append('chu_de', b.chu_de)
    if (b.ma_lk) f.append('ma_lk', String(b.ma_lk))
    f.append('noi_dung', b.noi_dung)
    tep.forEach((t) => f.append('tep', t))
    return goi<{ ma_phieu: number; ma_so_phieu: string; han_phan_hoi: string }>('/gop-y', 'POST', f)
  },
  gopYCuaToi: () => goi<DongGopY[]>('/gop-y/cua-toi'),
  luotKhamGopY: () =>
    goi<{ MaLK: number; MaLichHen: string; NgayKham: string; BacSi: string; TenCK: string | null }[]>('/gop-y/cua-toi/luot-kham'),
  phieuGopYCuaToi: (ma: number) => goi<PhieuGopY>(`/gop-y/cua-toi/${ma}`),
  boSungGopY: (ma: number, noi_dung: string) => goi(`/gop-y/cua-toi/${ma}/bo-sung`, 'POST', { noi_dung }),
  haiLongGopY: (ma: number) => goi(`/gop-y/cua-toi/${ma}/hai-long`, 'POST'),
  dsGopY: (loc: { loai?: LoaiGopY; trang_thai?: TrangThaiGopY[]; chu_de?: string; muc_do?: MucDoNghiemTrong; qua_han?: boolean;
    tu_khoa?: string }) => goi<DongGopY[]>(`/gop-y${query(loc)}`),
  soGopYCho: () => goi<{ so_luong: number; qua_han: number }>('/gop-y/so-cho'),
  chuDeGopY: () => goi<string[]>('/gop-y/chu-de'),
  phieuGopY: (ma: number) => goi<PhieuGopY>(`/gop-y/${ma}`),
  tiepNhanGopY: (ma: number) => goi(`/gop-y/${ma}/tiep-nhan`, 'POST'),
  phanHoiGopY: (ma: number, noi_dung: string) => goi(`/gop-y/${ma}/phan-hoi`, 'POST', { noi_dung }),
  ghiChuGopY: (ma: number, noi_dung: string) => goi(`/gop-y/${ma}/ghi-chu`, 'POST', { noi_dung }),

  // Thống kê
  tongQuan: () => goi<TongQuan>('/thong-ke/tong-quan'),
  thongKe: (loai: LoaiThongKe, loc: { tu_ngay: string; den_ngay: string; ma_ck?: number; ma_bs?: number; kenh?: string }) =>
    goi<KetQuaThongKe>(`/thong-ke/${loai}${query(loc)}`),
  luotThongKe: (loc: LocLuotThongKe) => goi<LuotThongKe[]>(`/thong-ke/chi-tiet/luot-kham${query(loc)}`),
  chiTietLuotThongKe: (maLk: number) => goi<ChiTietLuotThongKe>(`/thong-ke/chi-tiet/luot-kham/${maLk}`),
  thuChiThongKe: (loc: { tu_ngay: string; den_ngay: string; ma_ck?: number; ma_bs?: number; kenh?: string; hinh_thuc?: string }) =>
    goi<ThuChiThongKe[]>(`/thong-ke/chi-tiet/thu-chi${query(loc)}`),
}
