"""Chương 3. Thiết kế hệ thống (PI 2.1, 2.2, 2.3)."""


def viet(bc):
    bc.chuong_moi('Thiết kế hệ thống')
    lop_thuc_the(bc)
    du_lieu(bc)
    kien_truc(bc)
    luong(bc)
    giao_dien(bc)


# ------------------------------------------------------------------ 3.1
def kien_truc(bc):
    bc.muc('Kiến trúc hướng dịch vụ (SOA)')
    bc.doan('Hệ thống gồm bốn tầng. Tầng trình bày là ứng dụng React một trang, build thành tệp tĩnh, chạy trên trình '
            'duyệt máy tính, điện thoại và màn hình gọi số. Tầng cổng dịch vụ là Apache, điểm vào duy nhất từ bên ngoài. '
            'Tầng dịch vụ là ứng dụng Spring Boot với 11 dịch vụ nghiệp vụ. Tầng dữ liệu gồm MySQL và kho tệp tải lên. Kiến '
            'trúc dựa trên các nguyên tắc và quyết định thiết kế chính sau:')
    bc.gach([
        '**Một cửa vào công khai.** Trình duyệt chỉ giao tiếp với Apache; Web API, CSDL và Ollama không mở cổng ra ngoài.',
        '**Hợp đồng tường minh, liên kết lỏng.** Mỗi dịch vụ công bố API REST/JSON có tiền tố riêng; giao diện không truy '
        'cập CSDL và không chứa quy tắc nghiệp vụ, nên cùng một dịch vụ phục vụ nhiều giao diện (dịch vụ Đặt lịch phục vụ '
        'trang của bệnh nhân, trang đặt lịch hộ của lễ tân và công cụ tra cứu của trợ lý AI).',
        '**Các dịch vụ chung tiến trình.** Ở quy mô một phòng khám, 11 dịch vụ chạy trong một ứng dụng Spring Boot, dùng '
        'chung giao dịch CSDL; đánh đổi là không mở rộng độc lập từng dịch vụ, bù lại tránh được giao dịch phân tán.',
        '**Dịch vụ ngoài được bọc riêng.** Mỗi dịch vụ bên ngoài (Ollama, Claude, MoMo, VNPay, Google, email, SMS) được '
        'bọc trong một lớp ở gói chung; lỗi của dịch vụ ngoài không làm dừng nghiệp vụ: trợ lý lùi về trả lời bằng luật, '
        'thanh toán trực tuyến lỗi thì vẫn thu tại quầy.',
        '**Kết quả thanh toán chỉ tin kênh máy chủ.** Kết quả trên trình duyệt chỉ để hiển thị; hóa đơn chỉ chuyển Đã '
        'thanh toán khi cổng gọi IPN có chữ ký đúng hoặc máy chủ tự hỏi lại cổng.',
    ])
    bc.tieu_muc('Sơ đồ thành phần và sơ đồ triển khai')
    bc.doan('{H:kien-truc-soa} là sơ đồ thành phần của hệ thống; {B:dich-vu} liệt kê các dịch vụ cùng tiền tố API và số '
            'điểm cuối – tổng cộng 246 điểm cuối nghiệp vụ, chưa tính 2 điểm cuối chỉ bật ở chế độ thử.')
    bc.hinh('sd-kien-truc-soa.png', 'Sơ đồ thành phần UML thể hiện kiến trúc hướng dịch vụ của hệ thống')
    bc.bang('Các dịch vụ của hệ thống và hợp đồng API', ['Dịch vụ', 'Controller', 'Tiền tố API', 'Số API'], [
        ['Xác thực, tài khoản, phân quyền', 'XacThucController, QuanLyTaiKhoanController, HoSoController',
         '/api/auth, /api/quan-ly, /api/ho-so', '39'],
        ['Danh mục, mặt bằng', 'DanhMucController', '/api/quan-ly', '44'],
        ['Lịch làm việc', 'LichLamViecController, YeuCauDoiCaController', '/api/lich-lam-viec', '21'],
        ['Đặt lịch, người thân', 'DatLichController, NguoiThanController', '/api/lich-hen, /api/dat-lich, '
                                                                           '/api/nguoi-than', '17'],
        ['Tiếp đón, hàng chờ, tuyến đi', 'LeTanController, HangChoController', '/api/le-tan, /api/lich-hen/hom-nay, '
                                                                             '/api/man-hinh-goi-so', '21'],
        ['Khám bệnh, hồ sơ', 'KhamBenhController, BacSiThongBaoController', '/api/kham, /api/ho-so-suc-khoe', '25'],
        ['Cận lâm sàng', 'CanLamSangController, TepController', '/api/cls, /api/tep', '11'],
        ['Thanh toán, hoàn tiền', 'ThanhToanController, ThuNganController, HoanTienController', '/api/thanh-toan, '
                                                                                               '/api/thu-ngan, '
                                                                                               '/api/hoan-tien', '32'],
        ['Thống kê, đánh giá, góp ý', 'ThongKeController, DanhGiaController, GopYController', '/api/thong-ke, '
                                                                                            '/api/danh-gia, /api/gop-y',
         '26'],
        ['Trợ lý AI', 'TroLyController, KienThucController', '/api/tro-ly, /api/kien-thuc', '10'],
        ['Thông báo, tác vụ định kỳ', 'ThongBaoService, TacVuDinhKy (không công bố API)', '–', '–'],
    ], [3.2, 5, 4, 1.2], can_giua=(3,), ma='dich-vu')
    bc.doan('Bên trong ứng dụng Spring Boot, mã nguồn được tổ chức theo kiến trúc phân lớp [23] ({H:kien-truc-phan-lop}). '
            'Mỗi yêu cầu HTTP trước tiên đi qua XacThucInterceptor để xác thực và kiểm tra quyền; controller chỉ nhận, kiểm '
            'tra dữ liệu đầu vào rồi gọi service; service chứa toàn bộ quy tắc nghiệp vụ và chạy trong giao dịch; '
            'repository và lớp TruyVan truy cập CSDL. Mọi lỗi được lớp XuLyLoi chuyển thành JSON thống nhất dạng '
            '{"detail": "..."} với mã HTTP tương ứng.')
    bc.hinh('sd-kien-truc-phan-lop.png', 'Kiến trúc phân lớp của thành phần máy chủ', rong=12)
    bc.doan('{H:trien-khai} là sơ đồ triển khai. Vùng công khai chỉ có container web (Apache), phục vụ bản build tĩnh của '
            'client và chuyển tiếp /api tới container backend bằng mod_proxy [10]. Vùng nội bộ là một mạng Docker gồm '
            'backend, db và ollama; db và ollama chỉ mở cổng trên 127.0.0.1 cho quản trị viên của máy chủ. Người dùng từ '
            'Internet truy cập qua tên miền được Cloudflare Tunnel chuyển về máy chủ với kết nối HTTPS. Kho tệp tải lên nằm '
            'trong volume của backend, ngoài thư mục gốc của Apache: tệp chỉ mở được qua API bằng đường dẫn có chữ ký.')
    bc.hinh('sd-trien-khai.png', 'Sơ đồ triển khai UML của hệ thống')


# ------------------------------------------------------------------ 3.2
CHI_TIET_BANG = [
    ('TaiKhoan – tài khoản đăng nhập', 'bang-tai-khoan', [
        ['MaTK', 'INT, khóa chính', 'Mã tài khoản'],
        ['Email, SDT', 'VARCHAR, UNIQUE', 'Đăng nhập bằng một trong hai; CHECK ít nhất một trường có giá trị'],
        ['MatKhauHash', 'VARCHAR(255)', 'Chuỗi pbkdf2_sha256$vòng_lặp$muối$mã_băm'],
        ['GoogleId', 'VARCHAR(64), UNIQUE', 'Mã người dùng Google khi đăng nhập bằng Google'],
        ['MaVaiTro', 'INT, khóa ngoại', 'Vai trò của tài khoản'],
        ['TrangThai', 'ENUM', 'CHUA_KICH_HOAT, HOAT_DONG, BI_KHOA'],
        ['SoLanSai, KhoaDen', 'TINYINT, DATETIME', 'Đếm lần đăng nhập sai và thời điểm hết khóa tạm'],
        ['PhaiDoiMatKhau', 'BOOLEAN', 'Mật khẩu tạm, buộc đổi ở lần đăng nhập đầu'],
    ]),
    ('KhungGio – khung giờ khám', 'bang-khung-gio', [
        ['MaKG', 'INT, khóa chính', 'Mã khung giờ'],
        ['MaCa', 'INT, khóa ngoại (xóa theo ca)', 'Ca làm việc sinh ra khung giờ'],
        ['NgayKham, GioBatDau, GioKetThuc', 'DATE, TIME', 'CHECK giờ kết thúc sau giờ bắt đầu; UNIQUE (MaCa, GioBatDau)'],
        ['TrangThai', 'ENUM', 'TRONG, DA_DAT, DANG_GIU_CHO (giữ chỗ cho danh sách chờ), DA_KHOA'],
        ['LyDoKhoa, MaNguoiKhoa', 'VARCHAR, khóa ngoại', 'Lý do và người khóa khung giờ'],
    ]),
    ('LuotKham – lượt khám (lịch hẹn)', 'bang-luot-kham', [
        ['MaLK, MaLichHen', 'INT, VARCHAR UNIQUE', 'Mã nội bộ và mã đọc cho bệnh nhân (ví dụ LH2610090001)'],
        ['MaBN, MaBS, MaKG', 'INT, khóa ngoại', 'Bệnh nhân, bác sĩ, khung giờ; trigger lấy ngày khám, bác sĩ theo khung giờ'],
        ['KenhDat', 'ENUM', 'Kênh đặt lịch: web, điện thoại, tại quầy'],
        ['TrangThai', 'ENUM', 'Chín trạng thái của vòng đời lượt khám'],
        ['SoLanDoi', 'TINYINT', 'Số lần đổi lịch, CHECK 0–2'],
        ['SoThuTu, ThuTuHangCho', 'SMALLINT, DECIMAL', 'Số thứ tự và khóa sắp xếp hàng chờ'],
        ['MaThe, TrangThaiBHYT, MucHuong', 'VARCHAR, ENUM, TINYINT', 'Thẻ BHYT dùng cho lượt khám và mức hưởng'],
        ['ThoiGianChoDuKien', 'SMALLINT', 'Phút chờ dự kiến'],
        ['KGHieuLuc', 'INT, cột sinh, UNIQUE', 'Bằng MaKG khi lượt khám còn hiệu lực, NULL khi đã hủy: mỗi khung giờ một '
                                              'lượt khám ở mức CSDL'],
    ]),
    ('HoSoBenhAn – hồ sơ bệnh án', 'bang-hsba', [
        ['MaHSBA', 'INT, khóa chính', 'Mã hồ sơ'],
        ['MaLK', 'INT, UNIQUE, khóa ngoại', 'Mỗi lượt khám một hồ sơ'],
        ['Mach, HuyetAp, NhietDo, CanNang, ChieuCao', 'Số', 'Sinh hiệu'],
        ['TrieuChung, KhamLamSang, ChanDoanSoBo', 'TEXT', 'Nội dung khám, chẩn đoán sơ bộ trước khi có kết quả CLS'],
        ['MaICD, ChanDoan', 'VARCHAR khóa ngoại, TEXT', 'Chẩn đoán xác định theo ICD-10'],
        ['ThoiDiemXacNhanCls', 'DATETIME', 'Bác sĩ đã xác nhận xem đủ kết quả CLS; NULL khi có phiếu mới'],
        ['TrangThai', 'ENUM', 'NHAP hoặc HOAN_TAT; CHECK hồ sơ hoàn tất phải có chẩn đoán; trigger chặn sửa khi đã hoàn tất'],
    ]),
    ('PhieuChiDinh – phiếu chỉ định cận lâm sàng', 'bang-pcd', [
        ['MaPCD', 'INT, khóa chính', 'Mỗi dịch vụ một phiếu'],
        ['MaLK, MaDV, MaPhong, MaBSChiDinh', 'INT, khóa ngoại', 'Lượt khám, dịch vụ, phòng thực hiện, bác sĩ chỉ định'],
        ['GiaDichVu, GiaBHYT, BHYTChiTra', 'DECIMAL(12,0)', 'Chi phí chốt lúc chỉ định; CHECK 0 ≤ BHYTChiTra ≤ GiaDichVu'],
        ['BenhNhanTra', 'DECIMAL, cột sinh', 'GiaDichVu − BHYTChiTra'],
        ['TrangThai', 'ENUM', 'Vòng đời phiếu; CHECK phiếu hủy phải có lý do'],
        ['ThoiDiemVaoHangCho', 'DATETIME', 'Thứ tự trong hàng chờ của phòng CLS (có chỉ mục theo phòng, trạng thái)'],
        ['ThuTuGoiY, ThoiGianChoDuKien', 'TINYINT, SMALLINT', 'Thứ tự đi gợi ý và phút chờ dự kiến tại phòng'],
        ['MaBSThucHien, ThoiDiemBatDau, ThoiDiemCoKetQua', 'INT, DATETIME', 'Người thực hiện và mốc thời gian'],
    ]),
    ('HoaDon – hóa đơn', 'bang-hoa-don', [
        ['MaHD, MaSoHoaDon', 'INT, VARCHAR UNIQUE', 'Mã hóa đơn'],
        ['MaLK', 'INT, khóa ngoại', 'Lượt khám'],
        ['TongTien, BHYTChiTra, DaTamThu', 'DECIMAL', 'Các khoản tiền'],
        ['ConPhaiThu', 'DECIMAL, cột sinh', 'TongTien − BHYTChiTra − DaTamThu'],
        ['ChoHoanBHYT, SoTienHoanBHYT', 'BOOLEAN, DECIMAL', 'Thu theo giá dịch vụ khi thẻ chưa xác minh, chờ hoàn'],
        ['HinhThuc', 'ENUM', 'TIEN_MAT, CHUYEN_KHOAN, MOMO, VNPAY'],
        ['TrangThai, MaHDGoc', 'ENUM, khóa ngoại', 'Trạng thái; hóa đơn thay thế trỏ về hóa đơn gốc đã hủy'],
        ['LKHieuLuc', 'INT, cột sinh, UNIQUE', 'Mỗi lượt khám chỉ một hóa đơn còn hiệu lực'],
    ]),
    ('GiaoDichVNPay – giao dịch thanh toán VNPay', 'bang-vnpay', [
        ['MaGD, MaThamChieu', 'INT, VARCHAR(50) UNIQUE', 'Mã tham chiếu gửi VNPay (vnp_TxnRef), duy nhất để IPN đến '
                                                          'nhiều lần vẫn an toàn'],
        ['MaHD, SoTien', 'INT khóa ngoại, DECIMAL', 'Hóa đơn và số tiền; CHECK SoTien ≥ 5.000'],
        ['TrangThai', 'ENUM', 'CHO_THANH_TOAN, THANH_CONG, THAT_BAI'],
        ['DuongDanThanhToan, NgayTaoVNPay, HetHan', 'VARCHAR, CHAR(14), DATETIME', 'URL đã ký, thời điểm tạo theo định dạng '
                                                                                   'VNPay, hạn thanh toán'],
        ['MaGiaoDichVNPay, MaNganHang, MaPhanHoi, TrangThaiVNPay', 'VARCHAR', 'Dữ liệu VNPay trả về để đối soát'],
    ]),
]


def du_lieu(bc):
    bc.muc('Thiết kế cơ sở dữ liệu')
    bc.tieu_muc('Nguyên tắc thiết kế')
    bc.doan('Hệ thống dùng MySQL 8.4 với một schema phongkham gồm 59 bảng, 18 trigger và 1 view; mọi bảng dùng bộ máy '
            'InnoDB và bảng mã utf8mb4. Cấu trúc được quản lý bằng Flyway qua ba tệp: V1 tạo bảng và danh mục ban đầu, V2 '
            '(thư mục demo) nạp dữ liệu thử nghiệm, V3 tạo trigger. Thiết kế tuân theo các nguyên tắc sau.')
    bc.gach([
        '**Ánh xạ trực tiếp từ sơ đồ lớp.** Mỗi lớp thực thể là một bảng cùng tên; thuộc tính là cột; liên kết là khóa '
        'ngoại ở phía bội số nhiều; quan hệ nhiều – nhiều là bảng liên kết có thuộc tính (VaiTroQuyen, RangBuocDichVu, '
        'NguoiThan).',
        '**Khóa chính thay thế, khóa tự nhiên duy nhất.** Mọi bảng có khóa chính số tự tăng; các mã đọc được như mã lịch '
        'hẹn, số hóa đơn, email, số điện thoại được bảo vệ bằng UNIQUE.',
        '**Chốt giá tại thời điểm phát sinh** để đổi bảng giá không làm sai các hóa đơn cũ.',
        '**Cột sinh cho tính duy nhất có điều kiện.** MySQL không có chỉ mục duy nhất có điều kiện; cột sinh KGHieuLuc '
        '(LuotKham) và LKHieuLuc (HoaDon) chỉ mang giá trị khi bản ghi còn hiệu lực, kết hợp UNIQUE để mỗi khung giờ có '
        'một lượt khám, mỗi lượt khám có một hóa đơn còn hiệu lực, mà vẫn giữ các bản ghi đã hủy làm lịch sử.',
        '**Không xóa dữ liệu nghiệp vụ.** Danh mục đã dùng chỉ chuyển Ngừng hoạt động; hóa đơn sai bị hủy và thay bằng '
        'hóa đơn mới trỏ về hóa đơn gốc; kết quả CLS điều chỉnh lưu phiên bản cũ trong LichSuKetQua.',
        '**Sơ đồ mặt bằng là dữ liệu.** Tầng, điểm nút, đoạn đường nằm trong ba bảng Tang, DiemNut, DoanDuong; quản trị '
        'viên vẽ trên giao diện, thuật toán chỉ đường đọc trực tiếp từ đây.',
    ])
    bc.tieu_muc('Sơ đồ thực thể liên kết và các bảng chính')
    bc.doan('Sơ đồ cơ sở dữ liệu được sinh trực tiếp từ các tệp Flyway nên khớp hoàn toàn với cấu trúc đang chạy. '
            '59 bảng chia thành tám nhóm: tài khoản – phân quyền, danh mục – cấu hình, con người, lịch làm việc – đặt '
            'lịch, khám bệnh – hồ sơ, cận lâm sàng, thanh toán, thông báo – đánh giá – AI. {H:erd-tong-quat} là sơ đồ '
            'ERD tổng quát gồm 33 thực thể chính; mỗi bảng ghi khóa chính (PK), khóa ngoại (FK) kèm bảng được tham '
            'chiếu và vài cột quan trọng, mỗi quan hệ là một đường nối kiểu chân chim. Các khóa ngoại chỉ để lưu vết '
            'người thao tác và các bảng phụ (nhật ký, OTP, mặt bằng) không vẽ để sơ đồ dễ đọc.')
    bc.hinh_ngang(('sd-erd-tong-quat.png', 'Sơ đồ ERD tổng quát của cơ sở dữ liệu (33 thực thể chính)'))
    bc.doan('Để bảo đảm toàn vẹn dữ liệu khi nhiều người thao tác cùng lúc, các quy tắc nghiệp vụ quan trọng được biểu diễn bằng ràng buộc '
            'của cơ sở dữ liệu thay vì chỉ kiểm tra ở tầng ứng dụng, vì kiểu “kiểm tra rồi mới ghi” có thể để lọt hai yêu '
            'cầu đến gần như đồng thời. Ngoài khóa chính, khóa ngoại và CHECK, cơ sở dữ liệu có 18 trigger ({B:trigger}). '
            'Các thao tác cần đọc nhiều bảng trước khi ghi, như đặt lịch hay check-in, khóa dòng bằng SELECT … FOR UPDATE '
            'trong cùng giao dịch; nếu hai giao dịch vẫn chen nhau, ràng buộc UNIQUE trên cột sinh khiến giao dịch sau thất '
            'bại. Tầng dịch vụ vẫn kiểm tra trước để trả thông báo dễ hiểu; trigger là lớp bảo vệ cuối cùng.')
    bc.bang('Các trigger trong cơ sở dữ liệu', ['Trigger', 'Quy tắc được bảo vệ'], [
        ['trg_LuotKham_bi', 'Ngày khám, bác sĩ lấy theo khung giờ; tối đa 3 lịch chưa hoàn thành'],
        ['trg_LuotKham_bu', 'Chỉ cho chuyển trạng thái lượt khám theo đúng vòng đời; đổi khung giờ thì cập nhật lại ngày, '
                            'bác sĩ'],
        ['trg_PhieuChiDinh_bu', 'Vòng đời phiếu chỉ định; không sửa chi phí sau khi phiếu đã vào hàng chờ'],
        ['trg_HoaDon_bu, trg_ChiTietHoaDon_bi/bu/bd', 'Hóa đơn đã thanh toán hoặc đã hủy không được sửa, không thêm, xóa '
                                                       'dòng'],
        ['trg_HoSoBenhAn_bu, trg_DonThuoc_bi/bd, trg_ChiTietDonThuoc_bi/bu', 'Hồ sơ, đơn thuốc đã hoàn tất không được sửa'],
        ['trg_GhiChuHoSo_bi', 'Chỉ bác sĩ điều trị bổ sung ghi chú sau khi hồ sơ hoàn tất'],
        ['trg_KetQuaCLS_bi, trg_KetQuaCLS_bu, trg_KetQuaChiSo_bu', 'Chỉ nhập kết quả khi phiếu đang thực hiện; không sửa '
                                                                    'sau khi lượt khám hoàn tất'],
        ['trg_DanhGia_bi', 'Chỉ đánh giá lượt khám đã thanh toán, trong 7 ngày'],
        ['trg_DangKyCho_bi', 'Mỗi bệnh nhân tối đa 2 đăng ký chờ còn hiệu lực'],
    ], [5.5, 6.5], ma='trigger')


# ------------------------------------------------------------------ 3.3
def trang_thai(bc):
    bc.doan('Vòng đời của lượt khám được thể hiện trong {H:trang-thai-luot-kham}. Mỗi lịch hẹn tương ứng với một lượt khám. Lịch '
            'đặt trên web bắt đầu ở Chờ xác nhận, lịch do lễ tân đặt hộ bắt đầu ở Đã xác nhận. Từ Đang khám, lượt khám có '
            'thể đi vòng Chờ cận lâm sàng → Đã có kết quả → Đang khám nhiều lần nếu bác sĩ chỉ định thêm dịch vụ sau khi đọc '
            'kết quả. Lượt khám kết thúc ở Hoàn thành, Đã hủy (bị hủy, bị từ chối hoặc quá giờ chưa duyệt), Vắng mặt (quá giờ '
            'hẹn 30 phút chưa check-in) hoặc Không hoàn tất (đã đến nhưng hết ngày chưa xong). Mọi chuyển trạng thái khác '
            'đều bị trigger trg_LuotKham_bu từ chối.')
    bc.hinh('sd-trang-thai-luot-kham.png', 'Sơ đồ trạng thái của lượt khám', rong=13)
    bc.doan('Phiếu chỉ định, hóa đơn, phiếu hoàn tiền và giao dịch trực tuyến cũng có vòng đời riêng được trigger '
            'bảo vệ: phiếu chỉ định đi Chờ thực hiện → Đang thực hiện → Có kết quả (hoãn thì quay về Chờ thực hiện, hủy khi '
            'chưa làm); hóa đơn đi Chưa thanh toán → Đã thanh toán → Đã hủy kèm hóa đơn thay thế; phiếu hoàn tiền đi Chờ '
            'hoàn → Đã hoàn hoặc Từ chối; giao dịch MoMo/VNPay đi Chờ thanh toán → Thành công hoặc Thất bại và không đổi '
            'được nữa dù cổng gửi kết quả nhiều lần.')


def luong(bc):
    bc.muc('Phân tích chi tiết từng chức năng')
    bc.doan('Mục này dùng sơ đồ tuần tự để mô tả cách các thành phần phối hợp khi thực hiện năm use case chính và chức '
            'năng trợ lý AI. Trên mỗi sơ đồ, giao diện gửi yêu cầu tới controller, controller chuyển cho lớp dịch vụ xử lý '
            'nghiệp vụ, lớp dịch vụ đọc ghi cơ sở dữ liệu rồi trả kết quả ngược lại.')
    bc.tieu_muc('Chức năng đặt lịch khám')
    bc.doan('{H:tt-dat-lich} mô tả chức năng đặt lịch. Bệnh nhân chọn chuyên khoa, bác sĩ và ngày, hệ thống trả về các '
            'khung giờ còn trống. Khi bệnh nhân xác nhận, hệ thống khóa khung giờ đó lại, kiểm tra không trùng giờ và '
            'không quá 3 lịch chưa khám, rồi mới ghi lịch hẹn ở trạng thái Chờ xác nhận và báo cho lễ tân duyệt. Nhờ khóa '
            'khung giờ, hai người cùng chọn một giờ thì chỉ một người đặt được.')
    bc.hinh('sd-tt-dat-lich.png', 'Sơ đồ tuần tự chức năng đặt lịch khám', rong=11.5)
    bc.tieu_muc('Chức năng tạo ca làm việc cho bác sĩ')
    bc.doan('{H:tt-tao-ca} mô tả việc quản trị viên tạo ca làm việc. Quản trị viên chọn bác sĩ, phòng, khoảng ngày và '
            'buổi. Hệ thống kiểm tra ngày hợp lệ, sau đó với từng ngày và buổi kiểm tra bác sĩ và phòng chưa có ca, tạo ca '
            'làm việc và tự sinh các khung giờ khám. Ngày nào không tạo được thì được báo lại kèm lý do; bác sĩ nhận thông '
            'báo về lịch mới.')
    bc.hinh('sd-tt-tao-ca.png', 'Sơ đồ tuần tự chức năng tạo ca làm việc', rong=13)
    bc.tieu_muc('Chức năng khám bệnh và kê đơn')
    bc.doan('{H:tt-kham-benh} mô tả một lượt khám. Bác sĩ gọi bệnh nhân tiếp theo, hệ thống chuyển lượt khám sang Đang '
            'khám và hiện hồ sơ, tiền sử. Khi bác sĩ chọn thuốc, hệ thống đối chiếu với dị ứng của bệnh nhân và các thuốc '
            'khác trong đơn để cảnh báo; cảnh báo mức cao thì bác sĩ phải ghi lý do mới được lưu. Khi bác sĩ hoàn tất, hồ '
            'sơ bị khóa không cho sửa và hóa đơn được lập tự động.')
    bc.hinh('sd-tt-kham-benh.png', 'Sơ đồ tuần tự chức năng khám bệnh và kê đơn', rong=12)
    bc.tieu_muc('Chức năng thanh toán trực tuyến')
    bc.doan('{H:tt-thanh-toan-vnpay} mô tả thanh toán qua VNPay. Số tiền luôn lấy từ hóa đơn trong cơ sở dữ liệu, không '
            'lấy từ giao diện. Hệ thống tạo đường dẫn thanh toán có chữ ký rồi chuyển bệnh nhân sang trang VNPay. Hóa đơn '
            'chỉ chuyển sang Đã thanh toán khi VNPay gửi xác nhận trực tiếp về máy chủ với chữ ký và số tiền đúng; nếu xác '
            'nhận chưa tới, máy chủ tự hỏi lại VNPay.')
    bc.hinh('sd-tt-thanh-toan-vnpay.png', 'Sơ đồ tuần tự chức năng thanh toán qua VNPay', rong=13)
    bc.tieu_muc('Chức năng thống kê báo cáo')
    bc.doan('{H:tt-thong-ke} mô tả chức năng thống kê. Quản trị viên chọn loại thống kê và khoảng thời gian; hệ thống kiểm '
            'tra quyền xem thống kê, kiểm tra khoảng thời gian không quá một năm rồi tổng hợp số liệu theo ngày, chuyên '
            'khoa. Kết quả hiển thị dạng biểu đồ, bảng và có thể xuất ra tệp CSV.')
    bc.hinh('sd-tt-thong-ke.png', 'Sơ đồ tuần tự chức năng thống kê', rong=13)
    bc.tieu_muc('Chức năng hỏi đáp với trợ lý sức khỏe AI')
    bc.doan('{H:tt-tro-ly-ai} mô tả cách trợ lý trả lời một câu hỏi. Thông tin cá nhân trong câu hỏi được che đi; bộ luật '
            'kiểm tra dấu hiệu cấp cứu và gợi ý chuyên khoa trước. Hệ thống tìm các bài kiến thức liên quan rồi mới gọi mô '
            'hình để trả lời dựa trên các bài đó; nếu không có căn cứ hoặc mô hình không phản hồi, trợ lý trả lời bằng luật.')
    bc.hinh('sd-tt-tro-ly-ai.png', 'Sơ đồ tuần tự chức năng hỏi đáp với trợ lý AI', rong=11.5)


def thuat_toan(bc):
    bc.tieu_muc('Thuật toán xếp hàng chờ và tính thời gian chờ')
    bc.doan('Mỗi lượt khám đã check-in có khóa sắp xếp ThuTuHangCho kiểu thập phân. Khi check-in, hệ thống khóa các lượt '
            'khám của bác sĩ trong ngày (SELECT … FOR UPDATE) rồi gán khóa bằng giá trị lớn nhất cộng 1, nên bệnh nhân '
            'đứng cuối hàng và hai lễ tân không cấp trùng số. Khi bệnh nhân có đủ kết quả cận lâm sàng, khóa được đặt nhỏ '
            'hơn người đứng đầu trong số những người chờ lần đầu, nhưng lớn hơn những người đã quay lại trước đó (cộng thêm '
            '0,001), để giữ đúng thứ tự giữa các bệnh nhân quay lại. Người bị bỏ qua nhận khóa lớn nhất cộng 1. Dùng khóa '
            'thập phân giúp chèn vào giữa hàng mà không phải đánh số lại cả hàng.')
    bc.doan('Thời gian chờ dự kiến của người thứ k trong hàng bằng tổng thời lượng dự kiến của những người đứng trước:')
    bc.doan('T_chờ(k) = Σ_{i<k} T_i,  với T_i = T (khám lần đầu) hoặc 0,5 × T (quay lại đọc kết quả)')
    bc.doan('trong đó T là thời lượng trung bình của 30 lượt hoàn tất gần nhất của bác sĩ. Tác vụ định kỳ cập nhật thời '
            'gian chờ mỗi phút và gửi thông báo “sắp đến lượt” một lần khi bệnh nhân còn tối đa 2 người phía trước.')
    bc.tieu_muc('Tính chi phí bảo hiểm y tế và cảnh báo thuốc')
    bc.doan('Lớp BaoHiemYTe giải mã số thẻ 15 ký tự (mã đối tượng, mã mức hưởng 1–5, mã tỉnh, mã số BHXH). Với mỗi khoản '
            'phí (khám, dịch vụ CLS, thuốc):')
    bc.doan('BHYT = min(Giá dịch vụ, Giá BHYT × Số lượng × Tỉ lệ hưởng),  Bệnh nhân trả = Giá dịch vụ − BHYT')
    bc.doan('Tỉ lệ hưởng là 100% với mức 1, 2 và 5; 95% với mức 3; 80% với mức 4; mức 3, 4 được nâng lên 100% khi tổng chi '
            'phí một lần khám dưới 15% lương cơ sở. Dịch vụ không có giá BHYT thì người bệnh trả toàn bộ; số tiền được chốt '
            'tại thời điểm phát sinh.')
    bc.doan('Lớp CanhBaoThuoc tách hoạt chất của mỗi thuốc, bỏ dấu tiếng Việt và so khớp với dị ứng của bệnh nhân, có bảng '
            'ánh xạ nhóm thuốc (Penicillin, Cephalosporin, Sulfamid, NSAID, Aspirin) sang hoạt chất vì dị ứng thường ghi '
            'theo nhóm. Trùng dị ứng là cảnh báo mức CAO, bác sĩ phải nhập lý do để tiếp tục; hai thuốc chung hoạt chất là '
            'cảnh báo mức THUONG.')
    bc.tieu_muc('Thuật toán chỉ đường và tối ưu tuyến đi cận lâm sàng')
    bc.doan('Sơ đồ mặt bằng được nạp thành đồ thị như mục 1.4.4. Trọng số mỗi đoạn tính bằng giây: đoạn đi bộ lấy theo độ dài '
            '(tốc độ khoảng 1 m/giây), đoạn cầu thang 30 giây mỗi tầng, đoạn thang máy 60 giây; khi người bệnh chọn Tránh '
            'cầu thang, các đoạn cầu thang bị loại khỏi đồ thị. Thuật toán Dijkstra cho thời gian đi ngắn nhất giữa hai '
            'điểm; kết quả được nhớ theo điểm xuất phát để dùng lại trong cùng một lần tính.')
    bc.doan('Lớp ToiUuTuyenDi mô phỏng một thứ tự đi: bắt đầu từ vị trí gần nhất hệ thống biết (phòng CLS vừa làm, quầy '
            'thu ngân hoặc quầy tiếp đón), đi lần lượt các phòng cận lâm sàng, về phòng khám nhận kết quả rồi ra quầy thu '
            'ngân. Tại mỗi phòng, đến lúc t thì phải chờ max(0, C − t), với C là tổng thời gian thực hiện của những người '
            'đang chờ ở phòng đó – vì những người đứng trước vẫn được làm trong lúc bệnh nhân đang ở phòng khác. Kết quả của '
            'một dịch vụ có sau khi làm xong cộng thời gian trả kết quả; về phòng khám sớm hơn thì phải chờ kết quả. Các '
            'thứ tự được so sánh lần lượt theo: thời điểm xong cả tuyến cộng phạt nhịn ăn (dịch vụ nhịn ăn bắt đầu muộn bao '
            'nhiêu giây thì cộng 0,5 lần chừng ấy), tổng thời gian đi bộ, dịch vụ trả kết quả lâu làm trước, mã phiếu nhỏ '
            'trước.')
    bc.doan('Ràng buộc cứng là dịch vụ phải làm trước (bảng RangBuocDichVu) giữ đúng thứ tự; phòng chưa có bác sĩ phụ trách '
            'xếp xuống cuối. Với tối đa 8 phòng, thuật toán duyệt vét cạn mọi thứ tự hợp lệ (8! = 40.320) có cắt nhánh: dừng '
            'một nhánh ngay khi thời điểm hiện tại đã không tốt hơn tuyến tốt nhất. Nhiều hơn 8 phòng thì dùng thuật toán '
            'tham lam: mỗi bước chọn dịch vụ nhịn ăn trước, rồi phòng xong sớm nhất (đi + chờ + làm). Khi bệnh nhân tự chọn '
            'một phòng để đi trước, thuật toán cố định phòng đó ở vị trí đầu, tối ưu phần còn lại và trả về độ chênh so với '
            'tuyến tốt nhất; nếu phòng đó vi phạm ràng buộc làm trước thì trả lý do không thể đi.')


# ------------------------------------------------------------------ 3.4
def giao_dien(bc):
    bc.muc('Thiết kế giao diện')
    bc.doan('Giao diện được thiết kế dưới dạng nguyên mẫu dựng trực tiếp bằng các thành phần Ant Design (chương 1), nên '
            'mỗi vùng của thiết kế ứng với một thành phần có sẵn khi thi công. Bố cục chung gồm thanh điều hướng trên cùng '
            'chỉ hiện các mục người dùng có quyền, chuông thông báo và tên người dùng; nội dung chính là thẻ (Card) chứa '
            'bảng hoặc biểu mẫu. Trạng thái nghiệp vụ hiển thị bằng nhãn (Tag) có màu kèm chữ, nên vẫn đọc được khi in trắng '
            'đen. Biểu mẫu báo lỗi ngay tại trường nhập, lỗi từ máy chủ hiện đúng thông báo của quy tắc bị vi phạm.')
    bc.doan('Năm vai trò dùng chung bố cục, chỉ khác menu. Menu của bệnh nhân gồm Trang chủ, Đặt lịch, Lịch hẹn (lịch của '
            'tôi, sơ đồ phòng khám), Hồ sơ (hồ sơ sức khỏe, hóa đơn, người thân) và Đánh giá – góp ý; nút Hỏi trợ lý sức '
            'khỏe nổi ở góc màn hình. Lễ tân có Đặt lịch hộ, Tiếp đón, Thu ngân, Lịch làm việc. Bác sĩ có Khám bệnh và Lịch '
            'làm việc; bác sĩ cận lâm sàng có Hàng chờ cận lâm sàng. Quản trị viên có thêm Danh mục, Tài khoản, Phân quyền, '
            'Mặt bằng, Thống kê, Kho kiến thức. Phía máy chủ vẫn kiểm tra quyền ở từng API, nên việc ẩn menu chỉ là lớp hỗ '
            'trợ sử dụng, không phải cơ chế bảo mật. Trên màn hình nhỏ, thanh điều hướng thu gọn thành menu và bảng chuyển '
            'thành danh sách thẻ.')
    bc.doan('Bộ thiết kế gồm 18 màn hình chính (giới thiệu – đăng nhập, trang chủ, đặt lịch, lịch hẹn, sơ đồ '
            'phòng khám, hồ sơ sức khỏe, hóa đơn, trợ lý của bệnh nhân; tiếp đón, đặt lịch hộ, thu ngân của lễ tân; hàng '
            'chờ, khám bệnh, cận lâm sàng của bác sĩ; danh mục, lịch làm việc, thống kê, kho kiến thức của quản trị viên), '
            'phủ đủ năm use case chính. Các màn hình quản lý danh mục đơn giản dùng lại mẫu bảng và biểu mẫu chung nên '
            'không thiết kế riêng.')
    bc.doan('Các màn hình chính được thiết kế khung (wireframe) bằng draw.io trước khi thi công; '
            'bản thiết kế chỉ dùng thang xám để tập trung vào bố cục và luồng thao tác. Năm màn hình gắn với năm use case '
            'chính được trình bày dưới đây, các màn hình còn lại dùng bố cục chung đã nêu. Ảnh chụp các màn hình sau khi '
            'thi công được trình bày ở mục 4.3.')
    bc.doan('Màn hình đặt lịch khám ({H:wf-dat-lich}) phục vụ use case đặt lịch. Đầu tiên bệnh nhân chọn người khám là '
            'bản thân hoặc một người thân đã liên kết, sau đó đi qua bốn bước chuyên khoa, bác sĩ, ngày giờ và xác nhận. '
            'Dải ngày hiển thị 30 ngày tới kèm số chỗ còn trống, ngày đã kín được làm mờ. Khung giờ được chia theo buổi '
            'sáng và chiều, khung giờ đã có người đặt hiện chữ “Đã kín” và không chọn được. Đây chỉ là lớp chống trùng ở '
            'giao diện, còn máy chủ vẫn khóa khung giờ khi ghi dữ liệu. Phía dưới là phần tóm tắt lịch hẹn đang chọn cùng '
            'các nút quay lại, tiếp tục và xác nhận đặt lịch.')
    bc.hinh('sd-wf-dat-lich.png', 'Wireframe màn hình đặt lịch khám', rong=15.5)
    bc.doan('Màn hình quản lý lịch hẹn của lễ tân ({H:wf-le-tan-lich-hen}) có ô tìm kiếm theo tên, số điện thoại hoặc '
            'mã lịch hẹn và bộ lọc theo bác sĩ. Lịch hẹn được chia thành hai thẻ là lịch chờ xác nhận và lịch theo ngày, '
            'có lọc nhanh theo trạng thái. Bảng lịch hẹn sắp theo giờ, mỗi dòng có nhãn trạng thái và nút thao tác thay '
            'đổi theo trạng thái đó: lịch chờ xác nhận có nút duyệt và từ chối, lịch đã xác nhận có nút check-in. Khi '
            'check-in, lễ tân nhập và kiểm tra thẻ BHYT rồi cấp số thứ tự ngay trên hộp thoại.')
    bc.hinh('sd-wf-le-tan-lich-hen.png', 'Wireframe màn hình lễ tân quản lý lịch hẹn và tiếp đón', rong=13)
    bc.doan('Màn hình khám bệnh và kê đơn ({H:wf-kham-benh}) là nơi bác sĩ làm việc nhiều nhất. Thanh trên cùng cho biết '
            'bệnh nhân, mã lịch hẹn, số thứ tự và trạng thái lượt khám. Cột bên trái hiển thị thông tin bệnh nhân, trong '
            'đó dị ứng được làm nổi bật, cùng bản tóm tắt tiền sử và các lần khám trước. Phần chính là hồ sơ bệnh án gồm '
            'sinh hiệu, triệu chứng, chẩn đoán sơ bộ, chẩn đoán ICD-10, lời dặn và ngày tái khám; ô chẩn đoán ICD-10 bị khóa '
            'khi bác sĩ chưa xác nhận kết quả cận lâm sàng. Bên dưới là phần chỉ định cận lâm sàng với kết quả trả về, chỉ '
            'số bất thường có mũi tên chỉ hướng, và phần đơn thuốc có cảnh báo dị ứng, trùng hoạt chất. Nút hoàn tất lượt '
            'khám sẽ khóa hồ sơ và lập hóa đơn.')
    bc.hinh('sd-wf-kham-benh.png', 'Wireframe màn hình khám bệnh, ghi hồ sơ và kê đơn', rong=15.5)
    bc.doan('Màn hình thu ngân ({H:wf-hoa-don}) cho phép tìm hóa đơn theo tên, số điện thoại, mã lịch hẹn hoặc mã hóa '
            'đơn. Hóa đơn được chia thành các thẻ chờ thanh toán, đã thanh toán, BHYT chờ xác minh và đã hủy; bảng hóa đơn '
            'cho thấy tổng tiền, phần BHYT, tạm thu và số còn phải thu. Khi thanh toán, hộp thoại liệt kê từng khoản mục '
            'với phần BHYT trả và phần bệnh nhân trả, lễ tân chọn hình thức tiền mặt, chuyển khoản QR, ví MoMo hoặc VNPay '
            'rồi ghi nhận và in hóa đơn.')
    bc.hinh('sd-wf-hoa-don.png', 'Wireframe màn hình thu ngân thanh toán hóa đơn', rong=13)
    bc.doan('Trang quản trị ({H:wf-thong-ke}) mở đầu bằng bốn chỉ số tổng quan là lượt khám hôm nay, doanh thu thuần '
            'trong ngày và trong tháng, tỉ lệ hủy và vắng mặt. Tiếp theo là biểu đồ lượt bệnh nhân đến khám trong 7 ngày và '
            'danh sách việc cần xử lý. Phần thống kê chi tiết gồm lượt khám, doanh thu và hoàn tiền, hủy và vắng mặt, hiệu '
            'suất bác sĩ, thời gian chờ và giờ đông khách, có bộ lọc theo khoảng thời gian, chuyên khoa, bác sĩ cùng nút '
            'xuất CSV và in PDF.')
    bc.hinh('sd-wf-thong-ke.png', 'Wireframe trang quản trị và thống kê', rong=15.5)


def lop_thuc_the(bc):
    bc.muc('Sơ đồ lớp tổng quát')
    bc.doan('Mô hình miền có 27 lớp thực thể trung tâm và một kiểu liệt kê; mỗi lớp ánh xạ sang một bảng cùng tên trong cơ sở dữ liệu (mục '
            '3.2). Tên lớp viết tiếng Việt không dấu kiểu PascalCase, trùng với tên bảng, để việc đối chiếu sơ đồ lớp, sơ đồ '
            'cơ sở dữ liệu và mã nguồn được thuận tiện. Các lớp chia thành sáu nhóm: người dùng – phân quyền, danh mục, '
            'lịch làm việc – đặt lịch, khám bệnh – cận lâm sàng, thanh toán, phản hồi – thông báo – AI. {H:lop-tong-quat} là sơ đồ lớp tổng quát: mỗi lớp gồm ba ngăn tên, thuộc tính chính và các '
            'thao tác nghiệp vụ (ứng với phương thức của tầng dịch vụ, ví dụ LuotKham.datLich() do DatLichService thực '
            'hiện); liên kết ghi bội số, quan hệ hợp thành (hình thoi đặc) thể hiện phần không tồn tại độc lập như hồ sơ '
            'bệnh án của lượt khám, chi tiết của đơn thuốc, tin nhắn của hội thoại; GiaoDichThanhToan gộp giao dịch MoMo và '
            'VNPay. Toàn bộ cột của từng bảng được thể hiện trên sơ đồ cơ sở dữ liệu ở mục 3.2.2.')
    bc.doan('Mô hình có bốn đặc điểm chính:')
    bc.gach([
        '**Tách tài khoản khỏi hồ sơ.** TaiKhoan giữ thông tin đăng nhập và vai trò; NhanVien, BenhNhan giữ hồ sơ. Một '
        'bệnh nhân có thể chưa có tài khoản (lễ tân tạo hồ sơ khi đặt lịch hộ); một tài khoản quản lý thêm tối đa 5 hồ sơ '
        'người thân.',
        '**Lượt khám là trung tâm.** Hồ sơ bệnh án, phiếu chỉ định, hóa đơn, đánh giá đều gắn với một LuotKham; mỗi '
        'LuotKham giữ một KhungGio, khung giờ thuộc một CaLamViec của bác sĩ tại một phòng.',
        '**Chi phí được chốt tại thời điểm phát sinh.** PhieuChiDinh, chi tiết đơn thuốc và HoaDon lưu giá dịch vụ, giá '
        'BHYT và phần BHYT chi trả lúc chỉ định, kê đơn, thay vì tham chiếu giá hiện tại trong danh mục.',
        '**Vòng đời tường minh.** Các thuộc tính trạng thái của LuotKham, PhieuChiDinh, HoSoBenhAn, HoaDon là kiểu liệt '
        'kê với tập chuyển tiếp cố định, được bảo vệ bằng trigger (mục 3.2).',
    ])
    bc.hinh_ngang(('sd-lop-tong-quat.png', 'Sơ đồ lớp tổng quát của hệ thống'))


