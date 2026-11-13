// Hàm gọi API: lịch làm việc, danh mục, sơ đồ mặt bằng.
import { goi, query } from './goi'
import type { CaLam, CaLamViec, ChiTietCa, DangKyCa, KetQuaTaoCa, LoaiYeuCauDoiCa, PhongKham, TrangThaiDangKyCa, YeuCauDoiCa } from './kieu-dat-lich'
import type { BenhIcd, ChuyenKhoaQuanLy, DichVuQuanLy, DoanDuong, DuongDi, LoaiDiem, LoaiPhong, MauChiSo, PhongQuanLy, SoDoMatBang, ThongTinPhongKham, ThuocQuanLy } from './kieu-quan-tri'

export const apiQuanTri = {
  // Lịch làm việc
  dsCa: (loc: { tu_ngay: string; den_ngay: string; ma_bs?: number; ma_ck?: number }) =>
    goi<CaLamViec[]>(`/lich-lam-viec/ca${query(loc)}`),
  chiTietCa: (maCa: number) => goi<ChiTietCa>(`/lich-lam-viec/ca/${maCa}`),
  phongChoBacSi: (loc: { ma_bs: number; ngay?: string; ca_lam?: CaLam }) =>
    goi<PhongKham[]>(`/lich-lam-viec/phong${query(loc)}`),
  taoCa: (b: { ma_bs: number; ma_phong: number; ca_lam: CaLam[]; tu_ngay: string; den_ngay: string; thu: number[];
    thoi_luong: number }) => goi<KetQuaTaoCa>('/lich-lam-viec/ca', 'POST', b),
  doiPhongCa: (maCa: number, ma_phong: number) => goi(`/lich-lam-viec/ca/${maCa}/phong`, 'PUT', { ma_phong }),
  huyCa: (maCa: number, ly_do: string) =>
    goi<{ so_lich_huy: number; da_xoa: boolean }>(`/lich-lam-viec/ca/${maCa}/huy`, 'POST', { ly_do }),
  khoaKhungGio: (ma_kg: number[], ly_do: string) =>
    goi<{ so_luong: number }>('/lich-lam-viec/khung-gio/khoa', 'POST', { ma_kg, ly_do }),
  moKhungGio: (ma_kg: number[]) => goi<{ so_luong: number }>('/lich-lam-viec/khung-gio/mo', 'POST', { ma_kg }),
  dangKyCaCuaToi: () => goi<DangKyCa[]>('/lich-lam-viec/dang-ky/cua-toi'),
  dangKyCa: (b: { ngay: string; ca_lam: CaLam; ghi_chu?: string }) =>
    goi<{ ma_dk: number }>('/lich-lam-viec/dang-ky', 'POST', b),
  huyDangKyCa: (maDk: number) => goi(`/lich-lam-viec/dang-ky/${maDk}/huy`, 'POST'),
  dsDangKyCa: (loc: { trang_thai?: TrangThaiDangKyCa[]; ma_bs?: number }) =>
    goi<DangKyCa[]>(`/lich-lam-viec/dang-ky${query(loc)}`),
  soDangKyChoDuyet: () => goi<{ so_luong: number }>('/lich-lam-viec/dang-ky/cho-duyet'),
  duyetDangKyCa: (maDk: number, b: { ma_phong: number; thoi_luong: number }) =>
    goi<{ ma_ca: number }>(`/lich-lam-viec/dang-ky/${maDk}/duyet`, 'POST', b),
  tuChoiDangKyCa: (maDk: number, ly_do: string) => goi(`/lich-lam-viec/dang-ky/${maDk}/tu-choi`, 'POST', { ly_do }),
  // Xin nghỉ / đổi ca (UC4.5)
  yeuCauDoiCaCuaToi: () => goi<YeuCauDoiCa[]>('/lich-lam-viec/yeu-cau/cua-toi'),
  guiYeuCauDoiCa: (b: { ma_ca: number; loai: LoaiYeuCauDoiCa; ngay_moi?: string; ca_moi?: CaLam; ly_do: string }) =>
    goi<{ ma_yc: number }>('/lich-lam-viec/yeu-cau', 'POST', b),
  rutYeuCauDoiCa: (maYc: number) => goi(`/lich-lam-viec/yeu-cau/${maYc}/rut`, 'POST'),
  dsYeuCauDoiCa: (loc: { trang_thai?: TrangThaiDangKyCa[] }) =>
    goi<YeuCauDoiCa[]>(`/lich-lam-viec/yeu-cau${query(loc)}`),
  duyetYeuCauDoiCa: (maYc: number) =>
    goi<{ so_chuyen: number; so_huy: number; ma_ca_moi: number | null }>(`/lich-lam-viec/yeu-cau/${maYc}/duyet`, 'POST'),
  tuChoiYeuCauDoiCa: (maYc: number, ly_do: string) => goi(`/lich-lam-viec/yeu-cau/${maYc}/tu-choi`, 'POST', { ly_do }),

  // Quản trị danh mục (gói 3)
  qlChuyenKhoa: () => goi<ChuyenKhoaQuanLy[]>('/quan-ly/chuyen-khoa'),
  themChuyenKhoa: (b: { ten_ck: string; mo_ta?: string | null; phi_kham: number }) =>
    goi<{ ma_ck: number }>('/quan-ly/chuyen-khoa', 'POST', b),
  suaChuyenKhoa: (ma: number, b: { ten_ck: string; mo_ta?: string | null; phi_kham: number }) =>
    goi(`/quan-ly/chuyen-khoa/${ma}`, 'PUT', b),
  xoaChuyenKhoa: (ma: number) => goi(`/quan-ly/chuyen-khoa/${ma}`, 'DELETE'),
  doiAnhChuyenKhoa: (ma: number, anh: File) => {
    const f = new FormData()
    f.append('anh', anh)
    return goi<{ AnhDaiDien: string }>(`/quan-ly/chuyen-khoa/${ma}/anh`, 'POST', f)
  },
  dsTang: () => goi<{ MaTang: number; SoTang: number; TenTang: string }[]>('/quan-ly/tang'),
  qlPhong: () => goi<PhongQuanLy[]>('/quan-ly/phong'),
  themPhong: (b: { ma_so_phong: string; ten_phong: string; ma_tang: number; loai_phong: LoaiPhong; ma_ck?: number | null }) =>
    goi<{ ma_phong: number }>('/quan-ly/phong', 'POST', b),
  suaPhong: (ma: number, b: { ma_so_phong: string; ten_phong: string; ma_tang: number; loai_phong: LoaiPhong; ma_ck?: number | null }) =>
    goi(`/quan-ly/phong/${ma}`, 'PUT', b),
  qlDichVu: () => goi<DichVuQuanLy[]>('/quan-ly/dich-vu'),
  themDichVu: (b: Record<string, unknown>) => goi<{ ma_dv: number }>('/quan-ly/dich-vu', 'POST', b),
  suaDichVu: (ma: number, b: Record<string, unknown>) => goi(`/quan-ly/dich-vu/${ma}`, 'PUT', b),
  luuRangBuoc: (ma: number, ma_dv_truoc: number[]) => goi(`/quan-ly/dich-vu/${ma}/rang-buoc`, 'PUT', { ma_dv_truoc }),
  dsMauChiSo: (maDv: number) => goi<MauChiSo[]>(`/quan-ly/dich-vu/${maDv}/chi-so`),
  themChiSo: (maDv: number, b: Record<string, unknown>) => goi(`/quan-ly/dich-vu/${maDv}/chi-so`, 'POST', b),
  suaChiSo: (ma: number, b: Record<string, unknown>) => goi(`/quan-ly/chi-so/${ma}`, 'PUT', b),
  qlThuoc: () => goi<ThuocQuanLy[]>('/quan-ly/thuoc'),
  themThuoc: (b: Record<string, unknown>) => goi<{ ma_thuoc: number }>('/quan-ly/thuoc', 'POST', b),
  suaThuoc: (ma: number, b: Record<string, unknown>) => goi(`/quan-ly/thuoc/${ma}`, 'PUT', b),
  xoaThuoc: (ma: number) => goi(`/quan-ly/thuoc/${ma}`, 'DELETE'),
  qlIcd: (tu_khoa?: string) => goi<BenhIcd[]>(`/quan-ly/icd${query({ tu_khoa })}`),
  themIcd: (ma_icd: string, ten_benh: string) => goi('/quan-ly/icd', 'POST', { ma_icd, ten_benh }),
  suaIcd: (ma: string, ten_benh: string) => goi(`/quan-ly/icd/${encodeURIComponent(ma)}`, 'PUT', { ten_benh }),
  xoaIcd: (ma: string) => goi(`/quan-ly/icd/${encodeURIComponent(ma)}`, 'DELETE'),
  /** Ngừng / mở lại một mục danh mục. */
  doiTrangThaiDanhMuc: (loai: 'chuyen-khoa' | 'phong' | 'dich-vu' | 'chi-so' | 'thuoc' | 'icd', ma: number | string,
    hoat_dong: boolean) => goi(`/quan-ly/${loai}/${encodeURIComponent(ma)}/trang-thai`, 'POST', { hoat_dong }),
  thongTinPhongKham: () => goi<ThongTinPhongKham>('/quan-ly/thong-tin'),
  luuThongTinPhongKham: (b: Record<string, unknown>) => goi('/quan-ly/thong-tin', 'PUT', b),

  // Sơ đồ mặt bằng
  soDoMatBang: () => goi<SoDoMatBang>('/quan-ly/mat-bang'),
  themTang: (b: { so_tang: number; ten_tang: string; ti_le: number }) =>
    goi<{ ma_tang: number }>('/quan-ly/mat-bang/tang', 'POST', b),
  suaTang: (ma: number, b: { so_tang: number; ten_tang: string; ti_le: number }) => goi(`/quan-ly/mat-bang/tang/${ma}`, 'PUT', b),
  xoaTang: (ma: number) => goi(`/quan-ly/mat-bang/tang/${ma}`, 'DELETE'),
  doiAnhTang: (ma: number, anh: File) => {
    const f = new FormData()
    f.append('anh', anh)
    return goi<{ AnhMatBang: string }>(`/quan-ly/mat-bang/tang/${ma}/anh`, 'POST', f)
  },
  themDiem: (b: { ma_tang: number; ten_diem?: string; loai_diem: LoaiDiem; x: number; y: number; ma_phong?: number | null }) =>
    goi<{ ma_diem: number }>('/quan-ly/mat-bang/diem', 'POST', b),
  suaDiem: (ma: number, b: { ten_diem?: string; loai_diem: LoaiDiem; x: number; y: number; ma_phong?: number | null }) =>
    goi(`/quan-ly/mat-bang/diem/${ma}`, 'PUT', b),
  xoaDiem: (ma: number) => goi(`/quan-ly/mat-bang/diem/${ma}`, 'DELETE'),
  themDoan: (b: { ma_diem_dau: number; ma_diem_cuoi: number; loai_doan?: DoanDuong['LoaiDoan']; do_dai?: number }) =>
    goi<{ ma_doan: number }>('/quan-ly/mat-bang/doan', 'POST', b),
  suaDoDai: (ma: number, do_dai: number) => goi(`/quan-ly/mat-bang/doan/${ma}`, 'PUT', { do_dai }),
  xoaDoan: (ma: number) => goi(`/quan-ly/mat-bang/doan/${ma}`, 'DELETE'),
  chiDuong: (tu: number, den: number, tranh_cau_thang?: boolean) =>
    goi<DuongDi>(`/quan-ly/mat-bang/chi-duong${query({ tu, den, tranh_cau_thang })}`),
}
