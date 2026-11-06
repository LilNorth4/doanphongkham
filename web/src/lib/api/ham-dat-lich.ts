// Hàm gọi API: tin nhắn đặt lịch, tra cứu lịch, bệnh nhân, lễ tân, bác sĩ, người thân, tạm thu, cls.
import { goi, query } from './goi'
import type { BacSi, BenhNhan, DangKyCho, KhungGio, LichHen, LuotHomNay, LuotTuCheckIn, ManHinhGoiSo, NgayTrong, NhapTheBhyt, TheBHYT, TraCuuBhyt, TrangThaiLichHen } from './kieu-dat-lich'
import type { CanhBaoThuoc, ChiTietPhieuCls, DayChiSo, DichVuCls, DongHoSoSucKhoe, HangChoCls, KetQuaThemNguoiThan, LanKham, LienKetChoLeTan, LuotChoKham, LuotDaKham, LuotKhamChiTiet, LuuHoSoBenhAn, NguoiThan, NhapKetQuaCls, TepKetQua, ThuocDanhMuc } from './kieu-kham'
import type { ThongTinPhongKham } from './kieu-quan-tri'
import type { BienLai, DongBienLai, HinhThucThu, KenhNhanTin, LuotChoTamThu, TinNhan, TrangThaiYeuCau, YeuCauDatLich } from './kieu-thanh-toan'

export const apiDatLich = {
  // Đặt lịch qua tin nhắn (UC13.11, UC7.14)
  dsYeuCauDatLich: (trang_thai: TrangThaiYeuCau) => goi<YeuCauDatLich[]>(`/le-tan/yeu-cau-dat-lich${query({ trang_thai })}`),
  soYeuCauDatLich: () => goi<{ so_luong: number }>('/le-tan/yeu-cau-dat-lich/so-cho'),
  yeuCauDatLich: (maYc: number) => goi<YeuCauDatLich & { TinNhan: TinNhan[] }>(`/le-tan/yeu-cau-dat-lich/${maYc}`),
  traLoiYeuCau: (maYc: number, noi_dung: string) =>
    goi<YeuCauDatLich & { TinNhan: TinNhan[] }>(`/le-tan/yeu-cau-dat-lich/${maYc}/tra-loi`, 'POST', { noi_dung }),
  dongYeuCau: (maYc: number, ly_do: string) =>
    goi<YeuCauDatLich & { TinNhan: TinNhan[] }>(`/le-tan/yeu-cau-dat-lich/${maYc}/dong`, 'POST', { ly_do }),
  nhanTinThu: (b: { kenh: KenhNhanTin; ma_nguoi_dung: string; ten_hien_thi?: string; noi_dung: string }) =>
    goi<{ ma_yc: number | null; tra_loi: string }>('/dev/nhan-tin', 'POST', b),
  hoiThoaiThu: (kenh: KenhNhanTin, ma_nguoi_dung: string) => goi<TinNhan[]>(`/dev/nhan-tin${query({ kenh, ma_nguoi_dung })}`),
  // Đặt lịch: tra cứu chung
  dsBacSi: (ma_ck?: number) => goi<BacSi[]>(`/dat-lich/bac-si${query({ ma_ck })}`),
  ngayTrong: (loc: { ma_ck?: number; ma_bs?: number }) => goi<NgayTrong[]>(`/dat-lich/ngay-trong${query(loc)}`),
  khungGio: (loc: { ngay: string; ma_ck?: number; ma_bs?: number; vang_lai?: boolean; ma_bn?: number; bo_qua?: number }) =>
    goi<KhungGio[]>(`/dat-lich/khung-gio${query(loc)}`),

  // Bệnh nhân
  datLich: (b: { ma_kg: number; ly_do?: string; trieu_chung?: string; ma_bn?: number }) =>
    goi<{ ma_lk: number }>('/lich-hen', 'POST', b),
  lichHenCuaToi: () => goi<LichHen[]>('/lich-hen/cua-toi'),
  luotHomNay: () => goi<LuotHomNay[]>('/lich-hen/hom-nay'),
  dsTangGoiSo: () => goi<ManHinhGoiSo['Tang'][]>('/man-hinh-goi-so/tang'),
  manHinhGoiSo: (tang: number, sau?: number) => goi<ManHinhGoiSo>(`/man-hinh-goi-so${query({ tang, sau })}`),
  dsTuCheckIn: (ma: string) => goi<LuotTuCheckIn[]>(`/check-in${query({ ma })}`),
  tuCheckIn: (maLk: number, b: { ma: string; trieu_chung?: string; khong_dung_bhyt: boolean }) =>
    goi<{ so_thu_tu: number; MaLK: number }>(`/check-in/${maLk}`, 'POST', b),
  huyLich: (maLk: number, ly_do: string) => goi(`/lich-hen/${maLk}/huy`, 'POST', { ly_do }),
  doiLich: (maLk: number, ma_kg: number) => goi(`/lich-hen/${maLk}/doi`, 'POST', { ma_kg }),
  dsDangKyCho: () => goi<DangKyCho[]>('/danh-sach-cho'),
  dangKyCho: (b: { ma_ck: number; ngay: string; buoi: DangKyCho['Buoi']; ma_bs?: number; ly_do?: string; ma_bn?: number }) =>
    goi<{ ma_dkc: number }>('/danh-sach-cho', 'POST', b),
  nhanCho: (maDkc: number) => goi<{ ma_lk: number }>(`/danh-sach-cho/${maDkc}/nhan`, 'POST'),
  huyCho: (maDkc: number) => goi(`/danh-sach-cho/${maDkc}/huy`, 'POST'),

  // Lễ tân
  dsLichHen: (loc: { ngay?: string; trang_thai?: TrangThaiLichHen[]; ma_bs?: number; tu_khoa?: string }) =>
    goi<LichHen[]>(`/le-tan/lich-hen${query(loc)}`),
  soChoXacNhan: () => goi<{ so_luong: number }>('/le-tan/cho-xac-nhan'),
  datLichHo: (b: { ma_bn: number; ma_kg: number; kenh: 'DIEN_THOAI' | 'TIN_NHAN' | 'TAI_QUAY'; ly_do?: string; trieu_chung?: string; ma_yc?: number }) =>
    goi<{ ma_lk: number }>('/le-tan/lich-hen', 'POST', b),
  duyetLich: (maLk: number) => goi(`/le-tan/lich-hen/${maLk}/duyet`, 'POST'),
  huyLichThay: (maLk: number, ly_do: string) => goi(`/le-tan/lich-hen/${maLk}/huy`, 'POST', { ly_do }),
  checkIn: (maLk: number, ma_the?: string) =>
    goi<{ so_thu_tu: number; TrangThaiBHYT: LichHen['TrangThaiBHYT']; MucHuong: number | null; ly_do_bhyt: string | null }>(
      `/le-tan/lich-hen/${maLk}/check-in`, 'POST', { ma_the }),
  vangMat: (maLk: number) => goi(`/le-tan/lich-hen/${maLk}/vang-mat`, 'POST'),
  timBenhNhan: (loc: { sdt?: string; cccd?: string }) => goi<BenhNhan[]>(`/le-tan/benh-nhan${query(loc)}`),
  themBenhNhan: (b: { ho_ten: string; sdt: string; ngay_sinh?: string; gioi_tinh?: 'NAM' | 'NU'; cccd?: string;
    dia_chi?: string; nguoi_lien_he?: string; sdt_nguoi_lien_he?: string; the_bhyt?: NhapTheBhyt | null }) =>
    goi<{ ma_bn: number }>('/le-tan/benh-nhan', 'POST', b),
  theBhyt: (maBn: number) => goi<TheBHYT[]>(`/le-tan/benh-nhan/${maBn}/the-bhyt`),
  luuTheBhyt: (maBn: number, b: NhapTheBhyt) => goi<{ ma_the: string }>(`/le-tan/benh-nhan/${maBn}/the-bhyt`, 'POST', b),
  traCuuBhyt: (so_the: string) => goi<TraCuuBhyt>(`/le-tan/bhyt/tra-cuu${query({ so_the })}`),

  // Bác sĩ
  lichKham: (ngay?: string, ma_bs?: number) => goi<LichHen[]>(`/bac-si/lich-kham${query({ ngay, ma_bs })}`),
  hangChoKham: () => goi<LuotChoKham[]>('/kham/hang-cho'),
  goiKham: (maLk: number) => goi(`/kham/${maLk}/goi`, 'POST'),
  boQuaLuot: (maLk: number) => goi(`/kham/${maLk}/bo-qua`, 'POST'),
  lichSuKham: (tu_ngay?: string, den_ngay?: string, tu_khoa?: string) =>
    goi<LuotDaKham[]>(`/kham/lich-su${query({ tu_ngay, den_ngay, tu_khoa })}`),
  chiTietKham: (maLk: number) => goi<LuotKhamChiTiet>(`/kham/${maLk}`),
  daXemKetQuaCls: (maLk: number) => goi<{ so_luong: number }>(`/kham/${maLk}/ket-qua-cls/da-xem`, 'POST'),
  lanKhamTruoc: (maLk: number, maLkCu: number) => goi<LanKham>(`/kham/${maLk}/lan-truoc/${maLkCu}`),
  luuHoSoBenhAn: (maLk: number, b: LuuHoSoBenhAn) => goi(`/kham/${maLk}/ho-so`, 'PUT', b),
  kiemTraDon: (maLk: number, ma_thuoc: number[]) =>
    goi<CanhBaoThuoc[]>(`/kham/${maLk}/kiem-tra-don`, 'POST', { ma_thuoc }),
  chiDinhCls: (maLk: number, ma_dv: number[], yeu_cau?: string) =>
    goi<{ ma_pcd: number[] }>(`/kham/${maLk}/chi-dinh`, 'POST', { ma_dv, yeu_cau }),
  huyChiDinh: (maPcd: number, ly_do: string) => goi(`/kham/chi-dinh/${maPcd}/huy`, 'POST', { ly_do }),
  hoanTatKham: (maLk: number) => goi(`/kham/${maLk}/hoan-tat`, 'POST'),
  xacNhanKetQuaCls: (maLk: number) => goi(`/kham/${maLk}/xac-nhan-ket-qua-cls`, 'POST'),
  ghiChuHoSo: (maLk: number, noi_dung: string) => goi(`/kham/${maLk}/ghi-chu`, 'POST', { noi_dung }),
  phanHoiTomTat: (maLk: number, phan_hoi: 'HUU_ICH' | 'CHUA_CHINH_XAC') =>
    goi(`/kham/${maLk}/tom-tat/phan-hoi`, 'POST', { phan_hoi }),
  timIcd: (tu_khoa?: string) => goi<{ MaICD: string; TenBenh: string }[]>(`/kham/danh-muc/icd${query({ tu_khoa })}`),
  dsThuoc: () => goi<ThuocDanhMuc[]>('/kham/danh-muc/thuoc'),
  dsDichVuCls: () => goi<DichVuCls[]>('/kham/danh-muc/dich-vu-cls'),

  // Hồ sơ sức khỏe của bệnh nhân
  hoSoSucKhoe: (ma_bn?: number) => goi<DongHoSoSucKhoe[]>(`/ho-so-suc-khoe${query({ ma_bn })}`),
  chiSoSucKhoe: (ma_bn?: number) => goi<DayChiSo[]>(`/ho-so-suc-khoe/chi-so${query({ ma_bn })}`),

  // Người thân (UC1.7)
  dsNguoiThan: () => goi<NguoiThan[]>('/nguoi-than'),
  themNguoiThan: (b: { ho_ten: string; ngay_sinh: string; gioi_tinh?: 'NAM' | 'NU'; quan_he: string; sdt?: string | null
    cccd?: string | null; dia_chi?: string | null }) => goi<KetQuaThemNguoiThan>('/nguoi-than', 'POST', b),
  xacNhanOtpNguoiThan: (maBn: number, ma_otp: string) => goi(`/nguoi-than/${maBn}/otp`, 'POST', { ma_otp }),
  guiLaiOtpNguoiThan: (maBn: number) => goi<{ sdt_an?: string; otp_thu?: string }>(`/nguoi-than/${maBn}/gui-lai-otp`, 'POST'),
  suaNguoiThan: (maBn: number, b: { quan_he: string; sdt?: string | null; dia_chi?: string | null }) =>
    goi(`/nguoi-than/${maBn}`, 'PUT', b),
  huyNguoiThan: (maBn: number) => goi(`/nguoi-than/${maBn}`, 'DELETE'),
  lienKetChoLeTan: (maBn: number) => goi<LienKetChoLeTan[]>(`/le-tan/benh-nhan/${maBn}/lien-ket-cho`),
  xacNhanLienKet: (maBn: number, maTk: number) => goi(`/le-tan/benh-nhan/${maBn}/lien-ket/${maTk}/xac-nhan`, 'POST'),
  chiTietHoSoSucKhoe: (maLk: number) => goi<LanKham>(`/ho-so-suc-khoe/${maLk}`),

  // Thu tạm thu cận lâm sàng
  dsChoTamThu: (tu_khoa?: string) => goi<LuotChoTamThu[]>(`/thu-ngan/tam-thu${query({ tu_khoa })}`),
  soChoTamThu: () => goi<{ so_luong: number }>('/thu-ngan/tam-thu/so-cho'),
  tamThu: (b: { ma_lk: number; ma_pcd: number[]; hinh_thuc: HinhThucThu; tien_khach_dua?: number | null }) =>
    goi<BienLai>('/thu-ngan/tam-thu', 'POST', b),
  dsBienLai: (ngay?: string) => goi<DongBienLai[]>(`/thu-ngan/bien-lai${query({ ngay })}`),
  bienLai: (maBl: number) => goi<BienLai>(`/thu-ngan/bien-lai/${maBl}`),
  taiKhoanNhan: () => goi<Pick<ThongTinPhongKham, 'MaNganHang' | 'SoTaiKhoan' | 'TenTaiKhoan'>>('/thu-ngan/tai-khoan-nhan'),

  // Cận lâm sàng
  hangChoCls: () => goi<HangChoCls>('/cls/hang-cho'),
  soChoCls: () => goi<{ so_luong: number }>('/cls/hang-cho/so-cho'),
  chiTietPhieuCls: (maPcd: number) => goi<ChiTietPhieuCls>(`/cls/phieu/${maPcd}`),
  batDauCls: (maPcd: number) => goi(`/cls/phieu/${maPcd}/bat-dau`, 'POST'),
  hoanCls: (maPcd: number, ly_do: string) => goi(`/cls/phieu/${maPcd}/hoan`, 'POST', { ly_do }),
  traKetQuaCls: (maPcd: number, b: NhapKetQuaCls) => goi<{ ma_kq: number }>(`/cls/phieu/${maPcd}/ket-qua`, 'POST', b),
  capNhatKetQuaCls: (maPcd: number, b: NhapKetQuaCls) => goi(`/cls/phieu/${maPcd}/ket-qua`, 'PUT', b),
  guiBacSiCls: (maPcd: number, b: { loi_nhan: string; khan_cap: boolean }) => goi(`/cls/phieu/${maPcd}/gui-bac-si`, 'POST', b),
  themTepCls: (maPcd: number, tep: File, mo_ta?: string) => {
    const f = new FormData()
    f.append('tep', tep)
    if (mo_ta) f.append('mo_ta', mo_ta)
    return goi<TepKetQua>(`/cls/phieu/${maPcd}/tep`, 'POST', f)
  },
  xoaTepCls: (maTep: number) => goi(`/cls/tep/${maTep}`, 'DELETE'),
}
