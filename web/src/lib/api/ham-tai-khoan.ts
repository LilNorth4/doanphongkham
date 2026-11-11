// Hàm gọi API: cấu hình, xác thực, hồ sơ cá nhân, thông báo.
import { goi, query } from './goi'
import type { CapNhatHoSo, ChuyenKhoa, DangKyBenhNhan, KetQuaGoogleCanXacThuc, HoSo, KhoaBacSi, NguoiDung, NhanVienMoi, TaiKhoan, VaiTroNhanVien } from './kieu-chung'
import type { NhapTheBhyt, ThongBao, TraCuuBhyt } from './kieu-dat-lich'
import type { BangPhanQuyen, ChiTietTaiKhoan, DuLieuBenhNhan, NhatKyThaoTac, NhatKyTruyCap, Phong, ThongTinLienHe } from './kieu-quan-tri'

export const apiTaiKhoan = {
  /** csdl chỉ có khi backend bật chế độ thử */
  cauHinh: () => goi<{ che_do_thu: boolean; csdl?: string; google_client_id?: string; vnpay?: boolean }>('/cau-hinh'),
  thongTinLienHe: () => goi<ThongTinLienHe>('/thong-tin-phong-kham'),

  dangKy: (b: DangKyBenhNhan) => goi<{ ma_tk: number }>('/auth/dang-ky', 'POST', b),
  /** OTP đúng: tài khoản được kích hoạt và đăng nhập luôn */
  xacThucEmail: (dinh_danh: string, ma_otp: string) =>
    goi<NguoiDung & { Token: string }>('/auth/xac-thuc-email', 'POST', { dinh_danh, ma_otp }),
  guiLaiMa: (dinh_danh: string) => goi('/auth/gui-lai-ma', 'POST', { dinh_danh }),
  dangNhap: (dinh_danh: string, mat_khau: string) =>
    goi<NguoiDung & { Token: string }>('/auth/dang-nhap', 'POST', { dinh_danh, mat_khau }),
  /** Tài khoản mới hoặc chưa xác thực: trả can_xac_thuc kèm email (đã gửi OTP) */
  dangNhapGoogle: (credential: string) =>
    goi<(NguoiDung & { Token: string }) | KetQuaGoogleCanXacThuc>('/auth/google', 'POST', { credential }),
  toi: () => goi<NguoiDung>('/auth/toi'),
  dangXuat: () => goi('/auth/dang-xuat', 'POST'),
  doiMatKhau: (mat_khau_cu: string, mat_khau_moi: string) =>
    goi('/auth/doi-mat-khau', 'POST', { mat_khau_cu, mat_khau_moi }),
  quenMatKhau: (dinh_danh: string) => goi('/auth/quen-mat-khau', 'POST', { dinh_danh }),
  datLaiMatKhau: (dinh_danh: string, ma_otp: string, mat_khau_moi: string) =>
    goi('/auth/dat-lai-mat-khau', 'POST', { dinh_danh, ma_otp, mat_khau_moi }),

  // Hồ sơ cá nhân
  hoSo: () => goi<HoSo>('/ho-so'),
  capNhatHoSo: (duLieu: CapNhatHoSo) => goi<HoSo>('/ho-so', 'PUT', duLieu),
  doiAnhDaiDien: (anh: File) => {
    const f = new FormData()
    f.append('anh', anh)
    return goi<{ AnhDaiDien: string }>('/ho-so/anh-dai-dien', 'POST', f)
  },
  xoaAnhDaiDien: () => goi('/ho-so/anh-dai-dien', 'DELETE'),
  luuTheBhytCuaToi: (b: NhapTheBhyt) => goi<HoSo>('/ho-so/the-bhyt', 'POST', b),
  traCuuBhytCuaToi: (so_the: string) => goi<TraCuuBhyt>(`/ho-so/bhyt/tra-cuu${query({ so_the })}`),

  dsTaiKhoan: (loc: { vai_tro?: string; trang_thai?: string; tu_khoa?: string }) =>
    goi<TaiKhoan[]>(`/tai-khoan${query(loc)}`),
  taoNhanVien: (b: NhanVienMoi) =>
    goi<{ ma_nv: number; mat_khau_tam: string }>('/tai-khoan/nhan-vien', 'POST', b),
  khoaTaiKhoan: (maTk: number, ly_do: string) => goi(`/tai-khoan/${maTk}/khoa`, 'POST', { ly_do }),
  moKhoaTaiKhoan: (maTk: number) => goi(`/tai-khoan/${maTk}/mo-khoa`, 'POST'),
  xoaTaiKhoan: (maTk: number) => goi(`/tai-khoan/${maTk}`, 'DELETE'),
  /** Xóa tài khoản bệnh nhân kèm mọi lượt khám, hóa đơn, đánh giá...; thống kê tính lại theo */
  xoaBenhNhanKemDuLieu: (maTk: number) =>
    goi<{ da_xoa: DuLieuBenhNhan }>(`/tai-khoan/${maTk}?kem_du_lieu=true`, 'DELETE'),
  duLieuBenhNhan: (maTk: number) => goi<DuLieuBenhNhan>(`/tai-khoan/${maTk}/du-lieu-benh-nhan`),
  capLaiMatKhau: (maTk: number) =>
    goi<{ mat_khau_tam: string }>(`/tai-khoan/${maTk}/cap-lai-mat-khau`, 'POST'),
  ganVaiTro: (maTk: number, b: { vai_tro: VaiTroNhanVien; khoa?: KhoaBacSi; ma_ck?: number; ma_phong_phu_trach?: number }) =>
    goi(`/tai-khoan/${maTk}/vai-tro`, 'POST', b),
  chiTietTaiKhoan: (maTk: number) => goi<ChiTietTaiKhoan>(`/tai-khoan/${maTk}`),
  suaNhanVien: (maTk: number, b: Partial<Record<'HoTen' | 'NgaySinh' | 'GioiTinh' | 'SDT' | 'Email' | 'DiaChi'
    | 'HocHamHocVi' | 'GioiThieu', string | null> & { SoNamKinhNghiem: number | null }>) =>
    goi(`/tai-khoan/${maTk}/nhan-vien`, 'PUT', b),
  thuHoiPhien: (maTk: number) => goi<{ so_phien: number }>(`/tai-khoan/${maTk}/thu-hoi-phien`, 'POST'),
  bangPhanQuyen: () => goi<BangPhanQuyen>('/phan-quyen'),
  luuPhanQuyen: (vaiTro: string, quyen: string[]) => goi(`/phan-quyen/${vaiTro}`, 'PUT', { quyen }),
  luuQuyenTaiKhoan: (maTk: number, quyen: string[]) => goi(`/phan-quyen/tai-khoan/${maTk}`, 'PUT', { quyen }),
  nhatKyThaoTac: (loc: { tu_ngay?: string; den_ngay?: string; hanh_dong?: string; tu_khoa?: string }) =>
    goi<NhatKyThaoTac[]>(`/nhat-ky/thao-tac${query(loc)}`),
  nhatKyTruyCap: (loc: { tu_ngay?: string; den_ngay?: string; thao_tac?: string; tu_khoa?: string; ngoai_dieu_tri?: boolean }) =>
    goi<NhatKyTruyCap[]>(`/nhat-ky/truy-cap-ho-so${query(loc)}`),
  dsChuyenKhoa: () => goi<ChuyenKhoa[]>('/danh-muc/chuyen-khoa'),
  dsPhong: () => goi<Phong[]>('/danh-muc/phong'),

  // Thông báo
  thongBao: () => goi<{ chua_doc: number; ds: ThongBao[] }>('/thong-bao'),
  docHetThongBao: () => goi('/thong-bao/doc-het', 'POST'),
  daDocThongBao: (maTb: number) => goi(`/thong-bao/${maTb}/da-doc`, 'POST'),
}
