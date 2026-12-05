/**
 * Ảnh minh họa dùng trên giao diện, gom một chỗ để dễ thay.
 *
 * Ảnh nằm trong web/public/anh/ (ảnh miễn phí từ Pexels/Unsplash, lưu sẵn để demo không cần Internet).
 * Ảnh có người dùng bác sĩ, bệnh nhân người châu Á cho sát thực tế phòng khám Việt Nam (Pexels: 4225925, 4227090,
 * 32486496, 38618415, 15641079, 4031323, 8376271, 29995617, 8376185, 7446656, 8313446).
 * Thay ảnh: chép file mới vào web/public/anh/ rồi đổi tên file tương ứng ở đây.
 */
const anh = (ten: string) => `/anh/${ten}.jpg`

export const ANH = {
  // Banner trình chiếu đầu trang chủ (tự đổi sau 5 giây, thêm bớt ảnh tùy ý) và nền cột giới thiệu trang đăng nhập
  banner: [anh('banner-1'), anh('banner-2'), anh('banner-3')],
  nenDangNhap: anh('nen-dang-nhap'),
  // Nền riêng trang đăng nhập (cắt từ ảnh thiết kế): khẩu hiệu bên trái, quầy tiếp đón bên phải, nền giữa đã làm mờ.
  // Đổi ảnh thì đổi cả hậu tố -2, -3... để trình duyệt không dùng lại ảnh cũ đã lưu tạm
  dangNhapTrai: '/anh/dang-nhap-trai-2.webp',
  dangNhapPhai: '/anh/dang-nhap-phai-3.webp',
  dangNhapMo: '/anh/dang-nhap-mo-2.webp',

  // Thẻ "Vì sao chọn chúng tôi" trên trang chủ bệnh nhân
  tanTinh: anh('tan-tinh'),
  bacSi: anh('bac-si'),
  thietBi: anh('thiet-bi'),
  datLichNhanh: anh('dat-lich-nhanh'),

  // Ảnh chuyên khoa, khóa theo MaCK (bảng ChuyenKhoa); chuyên khoa chưa có ảnh dùng ảnh mặc định
  chuyenKhoa: {
    1: anh('ck-noi-tong-quat'),
    2: anh('ck-nhi'),
    3: anh('ck-tai-mui-hong'),
    4: anh('ck-da-lieu'),
    5: anh('ck-tieu-hoa'),
  } as Record<number, string>,
  chuyenKhoaMacDinh: anh('ck-mac-dinh'),
}

/** Ảnh quản trị viên tải lên (ChuyenKhoa.AnhDaiDien) được ưu tiên hơn ảnh minh họa có sẵn. */
export const anhChuyenKhoa = (maCk: number, anhTaiLen?: string | null) =>
  anhTaiLen || ANH.chuyenKhoa[maCk] || ANH.chuyenKhoaMacDinh
