"""Chương 3. Thiết kế hệ thống (PI 2.1, 2.2, 2.3)."""


def viet(bc):
    bc.chuong_moi('Thiết kế hệ thống')
    bc.doan('Chương này trình bày thiết kế kiến trúc phần mềm theo mô hình hướng dịch vụ, thiết kế cấu trúc dữ liệu (sơ '
            'đồ lớp thực thể và sơ đồ cơ sở dữ liệu), thiết kế các luồng xử lý chính bằng sơ đồ tuần tự và thiết kế giao '
            'diện của các màn hình chính.')
    kien_truc(bc)
    du_lieu(bc)
    chuc_nang(bc)
    giao_dien(bc)


# ------------------------------------------------------------------ 3.1
def kien_truc(bc):
    bc.muc('Thiết kế kiến trúc phần mềm')
    bc.tieu_muc('Kiến trúc tổng thể hướng dịch vụ')
    bc.doan('Hệ thống được thiết kế theo kiến trúc hướng dịch vụ gồm bốn tầng (Hình 3.1). Tầng trình bày là ứng dụng web '
            'React chạy trên trình duyệt của máy tính hoặc điện thoại và màn hình gọi số tại khu chờ. Tầng cổng dịch vụ '
            'là Apache HTTP Server, điểm vào duy nhất từ bên ngoài. Tầng dịch vụ là ứng dụng Spring Boot, được chia thành '
            '12 dịch vụ nghiệp vụ; mỗi dịch vụ gồm một hoặc vài controller công bố hợp đồng REST/JSON và các lớp service '
            'chứa quy tắc nghiệp vụ. Tầng dữ liệu gồm cơ sở dữ liệu MySQL và kho tệp tải lên. Hệ thống còn sử dụng các '
            'dịch vụ bên ngoài: mô hình ngôn ngữ (Ollama, Claude), cổng thanh toán (MoMo, VNPay), email, SMS và đăng nhập '
            'Google.')
    bc.hinh('sd-kien-truc-soa.png', 'Sơ đồ thành phần UML thể hiện kiến trúc hướng dịch vụ của hệ thống')
    bc.doan('Các dịch vụ chỉ giao tiếp với tầng trình bày qua hợp đồng REST: giao diện không truy cập trực tiếp cơ sở dữ '
            'liệu và không chứa quy tắc nghiệp vụ. Nhờ liên kết lỏng này, cùng một dịch vụ được dùng chung cho nhiều giao '
            'diện; ví dụ dịch vụ Đặt lịch phục vụ cả trang đặt lịch của bệnh nhân và trang đặt lịch hộ của lễ tân. Bảng '
            '3.1 liệt kê các dịch vụ cùng tiền tố API và số lượng điểm cuối (endpoint) – tổng cộng 247 điểm cuối.')
    bc.bang('Các dịch vụ của hệ thống và hợp đồng API', ['Dịch vụ', 'Controller', 'Tiền tố API', 'Số API'], [
        ['Xác thực, phân quyền', 'XacThucController, QuanLyTaiKhoanController, HoSoController', '/api/auth, /api/quan-ly,'
                                                                                               ' /api/ho-so', '39'],
        ['Danh mục, mặt bằng', 'DanhMucController', '/api/quan-ly', '44'],
        ['Lịch làm việc', 'LichLamViecController, YeuCauDoiCaController', '/api/lich-lam-viec', '21'],
        ['Đặt lịch, người thân', 'DatLichController, NguoiThanController', '/api, /api/nguoi-than', '17'],
        ['Tiếp đón, hàng chờ', 'LeTanController, HangChoController', '/api/le-tan, /api', '21'],
        ['Khám bệnh, hồ sơ', 'KhamBenhController, BacSiThongBaoController', '/api', '25'],
        ['Cận lâm sàng', 'CanLamSangController, TepController', '/api/cls, /api/tep', '11'],
        ['Thanh toán, hoàn tiền', 'ThanhToanController, ThuNganController, HoanTienController', '/api/thanh-toan, '
                                                                                               '/api/thu-ngan, '
                                                                                               '/api/hoan-tien', '31'],
        ['Thống kê, đánh giá, góp ý', 'ThongKeController, DanhGiaController, GopYController', '/api/thong-ke, '
                                                                                            '/api/danh-gia, /api/gop-y',
         '26'],
        ['Trợ lý AI', 'TroLyController, KienThucController', '/api/tro-ly, /api/kien-thuc', '10'],
        ['Thông báo, tác vụ định kỳ', 'ThongBaoService, TacVuDinhKy (không công bố API)', '–', '–'],
    ], [3, 5, 4, 1.3], can_giua=(3,))
    bc.tieu_muc('Kiến trúc phân lớp bên trong dịch vụ')
    bc.doan('Bên trong ứng dụng Spring Boot, mã nguồn được tổ chức theo kiến trúc phân lớp [3] (Hình 3.2). Mỗi yêu cầu '
            'HTTP trước tiên đi qua XacThucInterceptor: bộ chặn đọc token Bearer, tra phiên đăng nhập (chỉ lưu mã băm '
            'SHA-256 của token), nạp danh sách quyền của người dùng và so với quyền khai báo bằng chú thích @CanQuyen trên '
            'phương thức controller. Controller chỉ nhận và kiểm tra dữ liệu đầu vào rồi gọi service; service chứa toàn '
            'bộ quy tắc nghiệp vụ và chạy trong giao dịch (@Transactional); repository và lớp TruyVan truy cập cơ sở dữ '
            'liệu. Mọi lỗi được lớp XuLyLoi chuyển thành JSON thống nhất dạng {"detail": "..."} với mã HTTP tương ứng.')
    bc.hinh('sd-kien-truc-phan-lop.png', 'Kiến trúc phân lớp của thành phần máy chủ', rong=12)
    bc.bang('Tổ chức mã nguồn thành phần máy chủ', ['Gói', 'Số lớp', 'Vai trò'], [
        ['api', '23', 'Controller: nhận yêu cầu HTTP, kiểm tra quyền, gọi service'],
        ['dichvu', '42', 'Service: quy tắc nghiệp vụ, giao dịch, ghi nhật ký'],
        ['kho', '13', 'Repository Spring Data JPA'],
        ['thucthe', '13', 'Entity ánh xạ các bảng chính'],
        ['xacthuc', '4', 'Interceptor, chú thích @CanQuyen, cấu hình web'],
        ['chung', '25', 'Tiện ích: băm mật khẩu, lưu ảnh an toàn, gọi Ollama/Claude, MoMo, VNPay, xử lý lỗi'],
    ], [2, 1.3, 8], can_giua=(1,))
    bc.tieu_muc('Kiến trúc thành phần giao diện')
    bc.doan('Ứng dụng web được tổ chức theo thư mục: lib/ chứa lớp gọi API có khai báo kiểu, quản lý phiên đăng nhập và '
            'hằng số kiểm tra trùng với máy chủ; layouts/ chứa khung trang và thanh điều hướng thay đổi theo quyền; '
            'components/ chứa thành phần dùng lại như chọn khung giờ, chuông thông báo, bảng tự chuyển thành thẻ trên điện '
            'thoại; pages/ chứa các trang theo vai trò (bệnh nhân, lễ tân, bác sĩ, cận lâm sàng, quản trị). Bảng định tuyến '
            'gắn mỗi đường dẫn với quyền cần có; trang chỉ được tải khi người dùng mở tới (lazy loading).')


# ------------------------------------------------------------------ 3.2
def du_lieu(bc):
    bc.muc('Thiết kế cấu trúc dữ liệu')
    bc.tieu_muc('Sơ đồ lớp thực thể')
    bc.doan('Hình 3.3 là sơ đồ lớp thực thể gồm 20 lớp trung tâm của bài toán và quan hệ giữa chúng. Tài khoản gắn với '
            'một vai trò và có thể là hồ sơ nhân viên hoặc bệnh nhân. Bác sĩ có nhiều ca làm việc; mỗi ca được chia thành '
            'nhiều khung giờ; mỗi khung giờ có tối đa một lượt khám còn hiệu lực. Lượt khám là lớp trung tâm: gắn với bệnh '
            'nhân, có một hồ sơ bệnh án (kèm một đơn thuốc), nhiều phiếu chỉ định cận lâm sàng (mỗi phiếu một kết quả), '
            'hóa đơn và đánh giá.')
    bc.tieu_muc('Sơ đồ cơ sở dữ liệu')
    bc.doan('Từ sơ đồ lớp, cơ sở dữ liệu được thiết kế gồm 59 bảng, chia thành tám nhóm (Bảng 3.3). Các sơ đồ cơ sở dữ '
            'liệu dưới đây được sinh trực tiếp từ các tệp Flyway của hệ thống nên khớp hoàn toàn với cấu trúc đang chạy. '
            'Hình 3.4 là sơ đồ tổng quát: mọi bảng xếp theo nhóm, mỗi khóa ngoại là một đường nối kiểu chân chim (đầu '
            'nhiều ở bảng con, đầu một ở bảng cha). Hình 3.5 và Hình 3.6 là sơ đồ chi tiết của hai nhóm trung tâm (lịch làm '
            'việc – đặt lịch; khám bệnh – cận lâm sàng) với đầy đủ cột, kiểu dữ liệu, khóa chính (PK) và khóa ngoại (FK) '
            'kèm bảng được tham chiếu.')
    bc.hinh_ngang(('sd-lop-thuc-the.png', 'Sơ đồ lớp thực thể của hệ thống'),
                  ('sd-erd-tong-quat.png', 'Sơ đồ cơ sở dữ liệu tổng quát (59 bảng)'),
                  ('sd-erd-lich-dat-lich.png', 'Sơ đồ cơ sở dữ liệu nhóm lịch làm việc và đặt lịch'),
                  ('sd-erd-kham-cls.png', 'Sơ đồ cơ sở dữ liệu nhóm khám bệnh và cận lâm sàng'))
    bc.bang('Các nhóm bảng trong cơ sở dữ liệu', ['Nhóm', 'Các bảng'], [
        ['Tài khoản, phân quyền', 'VaiTro, Quyen, VaiTroQuyen, VaiTroNhomChucNang, TaiKhoan, TaiKhoanBoQuyen, MaOTP, '
                                  'PhienDangNhap, NhatKyThaoTac'],
        ['Danh mục, cấu hình', 'ThongTinPhongKham, ChuyenKhoa, Tang, Phong, DiemNut, DoanDuong, DichVu, RangBuocDichVu, '
                               'MauChiSo, Thuoc, BenhICD, CauHoiThuongGap'],
        ['Con người', 'NhanVien, BenhNhan, NguoiThan, TheBHYT'],
        ['Lịch làm việc, đặt lịch', 'DangKyCa, CaLamViec, KhungGio, YeuCauDoiCa, LuotKham, LuotGoiSo, DangKyCho'],
        ['Khám bệnh, hồ sơ', 'HoSoBenhAn, GhiChuHoSo, NhatKyTruyCapHoSo, TomTatTienSu, DonThuoc, ChiTietDonThuoc'],
        ['Cận lâm sàng', 'PhieuChiDinh, KetQuaCLS, KetQuaChiSo, LichSuKetQua, GuiKetQuaCLS, TepDinhKem'],
        ['Thanh toán', 'BienLaiTamThu, HoaDon, ChiTietHoaDon, GiaoDichMoMo, GiaoDichVNPay, PhieuHoanTien'],
        ['Thông báo, đánh giá, AI', 'ThongBao, GuiThongBao, DanhGia, DanhGiaNhanVien, PhieuGopY, TraoDoiGopY, HoiThoai, '
                                    'TinNhan, KienThucYTe'],
    ], [3, 9])
    bc.tieu_muc('Mô tả chi tiết một số bảng chính')
    chi_tiet = [
        ('LuotKham – lượt khám (lịch hẹn)', [
            ['MaLK, MaLichHen', 'INT, VARCHAR UNIQUE', 'Mã nội bộ và mã đọc cho bệnh nhân (VD LH2610090001)'],
            ['MaBN, MaBS, MaKG', 'INT, khóa ngoại', 'Bệnh nhân, bác sĩ, khung giờ'],
            ['KenhDat', 'ENUM', 'Kênh đặt lịch'],
            ['TrangThai', 'ENUM', 'Chín trạng thái của vòng đời lượt khám'],
            ['SoLanDoi', 'TINYINT', 'Số lần đổi lịch, CHECK 0–2'],
            ['SoThuTu, ThuTuHangCho', 'SMALLINT, DECIMAL', 'Số thứ tự và khóa sắp xếp hàng chờ'],
            ['MaThe, TrangThaiBHYT, MucHuong', 'VARCHAR, ENUM, TINYINT', 'Thẻ BHYT dùng cho lượt khám'],
            ['ThoiGianChoDuKien', 'SMALLINT', 'Phút chờ dự kiến'],
            ['KGHieuLuc', 'INT, cột sinh, UNIQUE', 'Bằng MaKG khi chưa hủy: mỗi khung giờ một lượt khám ở mức CSDL'],
        ]),
        ('HoSoBenhAn – hồ sơ bệnh án', [
            ['MaHSBA', 'INT, khóa chính', 'Mã hồ sơ'],
            ['MaLK', 'INT, UNIQUE, khóa ngoại', 'Mỗi lượt khám một hồ sơ'],
            ['Mach, HuyetAp, NhietDo, CanNang, ChieuCao', 'Số', 'Sinh hiệu'],
            ['TrieuChung, KhamLamSang, ChanDoan', 'TEXT', 'Nội dung khám'],
            ['MaICD', 'VARCHAR, khóa ngoại', 'Mã bệnh theo ICD-10'],
            ['NgayTaiKham', 'DATE', 'Ngày hẹn tái khám'],
            ['TrangThai', 'ENUM', 'NHAP hoặc HOAN_TAT; trigger chặn sửa khi đã hoàn tất'],
        ]),
        ('HoaDon – hóa đơn', [
            ['MaHD, MaSoHoaDon', 'INT, VARCHAR UNIQUE', 'Mã hóa đơn'],
            ['MaLK', 'INT, khóa ngoại', 'Lượt khám'],
            ['TongTien, BHYTChiTra, DaTamThu', 'DECIMAL', 'Các khoản tiền'],
            ['ConPhaiThu', 'DECIMAL, cột sinh', 'TongTien – BHYTChiTra – DaTamThu'],
            ['HinhThuc', 'ENUM', 'TIEN_MAT, CHUYEN_KHOAN, MOMO, VNPAY'],
            ['TrangThai', 'ENUM', 'CHUA_THANH_TOAN, DA_THANH_TOAN, DA_HUY; trigger chặn sửa hóa đơn đã thanh toán'],
            ['LKHieuLuc', 'INT, cột sinh, UNIQUE', 'Mỗi lượt khám chỉ một hóa đơn còn hiệu lực'],
        ]),
    ]
    for ten, dong in chi_tiet:
        bc.bang('Cấu trúc bảng ' + ten, ['Cột', 'Kiểu, ràng buộc', 'Ý nghĩa'], dong, [3, 3, 5])
    bc.tieu_muc('Ràng buộc toàn vẹn và trigger')
    bc.doan('Ngoài khóa chính, khóa ngoại và ràng buộc CHECK, cơ sở dữ liệu có 18 trigger kiểm tra các quy tắc mà ràng buộc '
            'thông thường không biểu diễn được (Bảng 3.7). Thiết kế này bảo đảm dữ liệu luôn đúng nghiệp vụ ngay cả khi có '
            'người sửa trực tiếp trong cơ sở dữ liệu.')
    bc.bang('Các trigger chính', ['Trigger', 'Quy tắc được bảo vệ'], [
        ['trg_LuotKham_bi', 'Ngày khám, bác sĩ lấy theo khung giờ; tối đa 3 lịch chưa hoàn thành'],
        ['trg_LuotKham_bu', 'Chỉ cho chuyển trạng thái lượt khám theo đúng vòng đời'],
        ['trg_PhieuChiDinh_bu', 'Vòng đời phiếu: chờ thanh toán → chờ thực hiện → đang thực hiện → có kết quả'],
        ['trg_HoaDon_bu, trg_ChiTietHoaDon_*', 'Hóa đơn đã thanh toán không được sửa, chỉ được hủy'],
        ['trg_HoSoBenhAn_bu, trg_DonThuoc_*, trg_ChiTietDonThuoc_*', 'Hồ sơ, đơn thuốc đã hoàn tất không được sửa'],
        ['trg_GhiChuHoSo_bi', 'Chỉ bác sĩ điều trị bổ sung ghi chú sau khi hồ sơ hoàn tất'],
        ['trg_KetQuaCLS_bi, trg_KetQuaCLS_bu, trg_KetQuaChiSo_bu', 'Chỉ nhập kết quả khi phiếu đang thực hiện; không sửa '
                                                                    'sau khi lượt khám hoàn tất'],
        ['trg_DanhGia_bi', 'Chỉ đánh giá lượt khám đã thanh toán, trong 7 ngày'],
        ['trg_DangKyCho_bi', 'Mỗi bệnh nhân tối đa 2 đăng ký chờ còn hiệu lực'],
    ], [5, 7])


# ------------------------------------------------------------------ 3.3
def chuc_nang(bc):
    bc.muc('Thiết kế chức năng')
    bc.tieu_muc('Luồng đặt lịch khám')
    bc.doan('Hình 3.7 mô tả luồng đặt lịch. Điểm quan trọng là chống đặt trùng khi nhiều người cùng chọn một khung giờ: '
            'DatLichService đọc khung giờ bằng câu lệnh SELECT … FOR UPDATE để khóa dòng trong giao dịch, kiểm tra trạng '
            'thái, không trùng giờ và tối đa 3 lịch chưa hoàn thành, sau đó mới ghi lượt khám ở trạng thái Chờ xác nhận và giữ khung giờ; lễ tân nhận thông báo để duyệt. Nếu hai giao dịch vẫn chen '
            'nhau, ràng buộc UNIQUE trên cột KGHieuLuc khiến giao dịch sau thất bại và người dùng nhận thông báo khung giờ '
            'không còn trống.')
    bc.hinh('sd-tt-dat-lich.png', 'Sơ đồ tuần tự chức năng đặt lịch khám')
    bc.tieu_muc('Luồng khám bệnh và kê đơn')
    bc.doan('Hình 3.8 mô tả luồng khám bệnh. Khi bác sĩ gọi khám, hệ thống chuyển lượt khám sang Đang khám, ghi lượt gọi '
            'số cho màn hình khu chờ và trả về hồ sơ, lịch sử, tóm tắt tiền sử. Khi kê đơn, lớp CanhBaoThuoc so khớp hoạt '
            'chất của thuốc với dị ứng đã ghi nhận và với các thuốc khác trong đơn để sinh cảnh báo dị ứng, trùng hoạt chất. Khi hoàn '
            'tất, hồ sơ chuyển trạng thái HOAN_TAT (từ đó trigger không cho sửa) và hóa đơn được lập tự động.')
    bc.hinh('sd-tt-kham-benh.png', 'Sơ đồ tuần tự chức năng khám bệnh và kê đơn')
    bc.tieu_muc('Luồng hỏi đáp với trợ lý sức khỏe AI')
    bc.doan('Hình 3.9 mô tả luồng xử lý một câu hỏi của trợ lý sức khỏe. Câu hỏi được lưu, che thông tin định danh, sau '
            'đó bộ luật kiểm tra dấu hiệu cấp cứu và gợi ý chuyên khoa. Câu hỏi được nhúng thành véc-tơ bằng bge-m3 để tìm '
            'các đoạn kiến thức gần nhất (RAG). Mô hình chỉ được gọi khi có căn cứ (luật nhận ra triệu chứng, câu hỏi về '
            'kết quả hoặc kho kiến thức có đoạn liên quan); ngược lại hệ thống trả lời bằng luật để tránh bịa thông tin. '
            'Câu trả lời được chuẩn hóa: chuyên khoa gợi ý được thay bằng chuyên khoa có thật tại phòng khám, chỉ giữ một '
            'câu lưu ý tham khảo ở cuối.')
    bc.hinh('sd-tt-tro-ly-ai.png', 'Sơ đồ tuần tự chức năng hỏi đáp với trợ lý AI')
    bc.tieu_muc('Thuật toán xếp hàng chờ và tính thời gian chờ')
    bc.doan('Mỗi lượt khám đã check-in có khóa sắp xếp ThuTuHangCho. Theo quy tắc xếp hàng, bệnh nhân quay lại sau cận lâm sàng được '
            'xếp đầu hàng, sau đó là đối tượng ưu tiên, cuối cùng là các bệnh nhân còn lại theo thời điểm xếp hàng (bằng '
            'giờ hẹn nếu đến đúng giờ, bằng thời điểm check-in nếu đến muộn). Thời gian chờ dự kiến của người thứ k trong '
            'hàng được tính bằng tổng thời lượng dự kiến của những người đứng trước:')
    bc.doan('T_chờ(k) = Σ_{i<k} T_i,  với T_i = T (bình thường) hoặc 0,5 × T (lượt quay lại sau cận lâm sàng).')
    bc.doan('Trong đó T là thời lượng trung bình của 30 lượt hoàn tất gần nhất của bác sĩ. Tác vụ định kỳ cập nhật '
            'thời gian chờ mỗi phút và gửi thông báo “sắp đến lượt” một lần khi bệnh nhân còn tối đa 2 người phía trước.')
    bc.tieu_muc('Thuật toán chỉ đường và gợi ý thứ tự cận lâm sàng')
    bc.doan('Sơ đồ mặt bằng được biểu diễn thành đồ thị: mỗi điểm nút là phòng, hành lang, cầu thang hoặc thang máy; mỗi '
            'đoạn đường có trọng số là thời gian di chuyển (đi bộ 1 m/giây, cầu thang 30 giây mỗi tầng, thang máy 60 giây). '
            'Thuật toán Dijkstra tìm đường đi ngắn nhất từ vị trí hiện tại tới phòng cần đến. Với nhiều phiếu chỉ '
            'định, dịch vụ LoTrinhClsService sắp xếp theo ba mức ưu tiên: dịch vụ cần nhịn ăn làm trước, dịch vụ có thời '
            'gian trả kết quả dài làm sớm, cùng mức thì chọn phòng có tổng thời gian di chuyển, chờ và thực hiện nhỏ nhất; '
            'thứ tự được tính lại sau mỗi phòng bệnh nhân đã làm xong.')


# ------------------------------------------------------------------ 3.4
def giao_dien(bc):
    bc.muc('Thiết kế giao diện')
    bc.doan('Giao diện được thiết kế theo nguyên tắc: một bảng màu xanh thống nhất, thanh điều hướng trên cùng chỉ hiện '
            'các mục mà người dùng có quyền, các thao tác chính đặt ở vị trí dễ thấy, biểu mẫu báo lỗi ngay tại trường '
            'nhập. Thiết kế được làm theo từng vòng: phác thảo bố cục, dựng nguyên mẫu (prototype) bằng chính các thành '
            'phần Ant Design rồi tinh chỉnh theo phản hồi khi chạy thử. Các hình dưới đây là nguyên mẫu đã hoàn thiện của '
            'các màn hình chính.')
    ds = [
        ('Màn hình dành cho khách và bệnh nhân', [
            ('gd-dat-lich.png', 'Giao diện đặt lịch khám (bước chọn chuyên khoa)'),
            ('gd-lich-hen-cua-toi.png', 'Giao diện lịch hẹn của tôi'),
            ('gd-tro-ly-ai.png', 'Giao diện trợ lý sức khỏe AI'),
        ]),
        ('Màn hình dành cho lễ tân', [
            ('gd-le-tan-lich-hen.png', 'Giao diện quản lý lịch hẹn, tiếp đón'),
            ('gd-thanh-toan.png', 'Giao diện thu ngân – thanh toán hóa đơn'),
        ]),
        ('Màn hình dành cho bác sĩ', [
            ('gd-kham-benh.png', 'Giao diện khám bệnh, ghi hồ sơ và kê đơn'),
        ]),
        ('Màn hình dành cho quản trị viên', [
            ('gd-thong-ke.png', 'Giao diện dashboard và thống kê'),
        ]),
    ]
    for ten, hinh in ds:
        bc.tieu_muc(ten)
        for f, cap in hinh:
            bc.hinh(f, cap, rong=13)
    bc.tieu_muc('Giao diện trên điện thoại')
    bc.doan('Giao diện đáp ứng màn hình nhỏ: thanh điều hướng thu gọn thành menu, bảng chuyển thành danh sách thẻ, nút '
            'bấm đủ lớn cho thao tác chạm. Bệnh nhân dùng trình duyệt trên điện thoại để đặt lịch, theo dõi lượt khám và '
            'thanh toán mà không cần cài thêm ứng dụng.')
    bc.hinh('gd-dien-thoai.png', 'Giao diện trên điện thoại: trang chủ (trái) và đặt lịch khám (phải)', rong=11)
