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
            'điểm cuối – tổng cộng 246 điểm cuối nghiệp vụ. Tầng dịch vụ trên sơ đồ có 11 ô ứng với 11 mô-đun trong bảng: '
            '10 mô-đun công bố API qua 22 controller, mô-đun thứ 11 (thông báo, tác vụ định kỳ) không có API. Mã nguồn còn '
            'controller thứ 23 là TacVuThuController với 2 điểm cuối dưới /api/dev, chỉ bật ở chế độ thử (đổi giờ máy chủ, '
            'đọc hộp thư giả lập) và bị Apache chặn với truy cập từ Internet, nên không tính vào bảng.')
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
    bc.doan('Bên trong ứng dụng Spring Boot, mã nguồn được tổ chức theo kiến trúc phân lớp [28]. '
            'Mỗi yêu cầu HTTP trước tiên đi qua XacThucInterceptor để xác thực và kiểm tra quyền; controller chỉ nhận, kiểm '
            'tra dữ liệu đầu vào rồi gọi service; service chứa toàn bộ quy tắc nghiệp vụ và chạy trong giao dịch; '
            'repository và lớp TruyVan truy cập CSDL. Mọi lỗi được lớp XuLyLoi chuyển thành JSON thống nhất dạng '
            '{"detail": "..."} với mã HTTP tương ứng.')
    bc.doan('{H:trien-khai} là sơ đồ triển khai. Vùng công khai chỉ có container web (Apache), phục vụ bản build tĩnh của '
            'client và chuyển tiếp /api tới container backend bằng mod_proxy [10]. Vùng nội bộ là một mạng Docker gồm '
            'backend, db và ollama; db và ollama chỉ mở cổng trên 127.0.0.1 cho quản trị viên của máy chủ. Người dùng từ '
            'Internet truy cập qua tên miền được Cloudflare Tunnel chuyển về máy chủ với kết nối HTTPS. Trong mạng nội bộ của '
            'phòng khám, máy trạm gọi thẳng Apache ở cổng 80 bằng HTTP vì cấu hình hiện tại chưa có chứng chỉ TLS; đây là '
            'hạn chế được nêu ở phần kết luận. Kho tệp tải lên nằm trong volume của backend, ngoài thư mục gốc của Apache: '
            'tệp chỉ mở được qua API bằng đường dẫn có chữ ký.')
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
        ['KenhDat', 'ENUM', 'UNG_DUNG, WEB, DIEN_THOAI, TIN_NHAN, TAI_QUAY (hiện dùng WEB, DIEN_THOAI, TAI_QUAY)'],
        ['TrangThai', 'ENUM', 'Mười trạng thái của vòng đời lượt khám ({H:trang-thai-luot-kham})'],
        ['SoLanDoi', 'TINYINT', 'Số lần đổi lịch, CHECK 0–2'],
        ['SoThuTu, ThuTuHangCho', 'SMALLINT, DECIMAL(16,3)', 'Số thứ tự (UNIQUE theo bác sĩ, ngày) và khóa sắp xếp hàng '
                                                             'chờ'],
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
        ['TrangThai', 'ENUM', 'Vòng đời phiếu ({B:tt-phieu-chi-dinh}); CHECK phiếu hủy phải có lý do'],
        ['MaBL', 'INT, khóa ngoại, NULL', 'Biên lai tạm thu (chỉ có ở phiếu thu trước theo cách làm cũ)'],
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
        ['TrangThai, MaHDGoc', 'ENUM, khóa ngoại', 'Trạng thái ({B:tt-hoa-don}); hóa đơn thay thế trỏ về hóa đơn gốc đã '
                                                   'hủy'],
        ['MaThuNgan, NgayThanhToan', 'INT khóa ngoại, DATETIME', 'CHECK hóa đơn Đã thanh toán phải có hình thức, ngày thu '
                                                                 'và người thu (trừ MoMo, VNPay)'],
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
    bc.tieu_muc('Ràng buộc toàn vẹn và trigger')
    bc.doan('Sơ đồ cơ sở dữ liệu được sinh trực tiếp từ các tệp Flyway nên khớp hoàn toàn với cấu trúc đang chạy. '
            '59 bảng chia thành tám nhóm: tài khoản – phân quyền, danh mục – cấu hình, con người, lịch làm việc – đặt '
            'lịch, khám bệnh – hồ sơ, cận lâm sàng, thanh toán, thông báo – đánh giá – AI; sơ đồ của từng nhóm ở mục 3.2.3.')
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
    bc.tieu_muc('Sơ đồ cơ sở dữ liệu theo nhóm')
    bc.doan('Hai sơ đồ dưới đây vẽ mọi bảng của hai nhóm trung tâm với khóa chính, toàn '
            'bộ khóa ngoại và bội số của mỗi quan hệ (bảng thuộc nhóm khác vẽ nét đứt, các cột thường được gộp thành dòng '
            '“… cột khác”; cột đầy đủ của bảng LuotKham ở mục 3.2.4): lịch làm việc – đặt lịch '
            '({H:erd-lich-dat-lich}) và khám bệnh – cận lâm sàng ({H:erd-kham-cls}); bảng của nhóm tài khoản và thanh toán '
            'có cùng tên, cùng quan hệ với các lớp ở mục 3.1. Khóa ngoại cho phép NULL được vẽ bội số 0..1 ở phía bảng '
            'được tham chiếu, ví dụ lượt khám không dùng thẻ BHYT thì cột MaThe để trống; khóa ngoại có ràng buộc UNIQUE được vẽ 0..1 ở phía bảng chứa khóa, ví dụ mỗi lượt khám có không hoặc một hồ sơ '
            'bệnh án.')
    bc.hinh('sd-erd-lich-dat-lich.png', 'Sơ đồ cơ sở dữ liệu nhóm lịch làm việc và đặt lịch')
    bc.hinh('sd-erd-kham-cls.png', 'Sơ đồ cơ sở dữ liệu nhóm khám bệnh và cận lâm sàng')
    bc.doan('Ở sơ đồ lớp, giao dịch trực tuyến được gộp thành một lớp GiaoDichThanhToan có thuộc tính congThanhToan '
            '(MOMO hoặc VNPAY). Khi ánh xạ sang cơ sở dữ liệu, lớp này được tách thành hai bảng GiaoDichMoMo và '
            'GiaoDichVNPay vì hai cổng trả về các trường đối soát khác nhau (mã đơn, chữ ký, mã ngân hàng, định dạng ngày); '
            'cả hai cùng quan hệ nhiều – một với HoaDon như liên kết trên sơ đồ lớp.')
    bc.tieu_muc('Đặc tả bảng lượt khám')
    bc.doan('Bảng LuotKham là bảng tham gia nhiều quy tắc nghiệp vụ nhất. Cột Kiểu, ràng buộc lấy từ tệp tạo '
            'bảng V1__tao_bang.sql; các cột chỉ để lưu vết (người tạo, thời điểm cập nhật) được lược bớt.')
    for ten, ma, hang in [b for b in CHI_TIET_BANG if b[1] == 'bang-luot-kham']:
        bc.bang(f'Đặc tả bảng {ten}', ['Cột', 'Kiểu, ràng buộc', 'Ý nghĩa'], hang, [4.2, 3.8, 6.5], ma=ma)
    bc.tieu_muc('Vòng đời trạng thái')
    trang_thai(bc)


# ------------------------------------------------------------------ 3.3
def trang_thai(bc):
    bc.doan('Vòng đời của lượt khám được thể hiện trong {H:trang-thai-luot-kham}. Mỗi lịch hẹn tương ứng với một lượt khám. Lịch '
            'đặt trên web bắt đầu ở Chờ xác nhận, lịch do lễ tân đặt hộ bắt đầu ở Đã xác nhận. Từ Đang khám, lượt khám có '
            'thể đi vòng Chờ cận lâm sàng → Đã có kết quả → Đang khám nhiều lần nếu bác sĩ chỉ định thêm dịch vụ sau khi đọc '
            'kết quả. Lượt khám kết thúc ở Hoàn thành, Đã hủy (bị hủy, bị từ chối hoặc quá giờ chưa duyệt), Vắng mặt (quá giờ '
            'hẹn 30 phút chưa check-in) hoặc Không hoàn tất (đã đến nhưng hết ngày chưa xong). Mọi chuyển trạng thái khác '
            'đều bị trigger trg_LuotKham_bu từ chối.')
    bc.hinh('sd-trang-thai-luot-kham.png', 'Sơ đồ trạng thái của lượt khám', rong=13)
    bc.doan('Phiếu chỉ định và hóa đơn cũng có vòng đời riêng do trigger trg_PhieuChiDinh_bu, trg_HoaDon_bu bảo vệ. '
            'Phiếu chỉ định đi Chờ thực hiện → Đang thực hiện → Có kết quả; phiếu đang làm có thể hoãn về cuối hàng, phiếu '
            'chưa làm có thể bị bác sĩ hủy kèm lý do. Hóa đơn được lập ở Chưa thanh toán khi bác sĩ hoàn tất lượt khám, '
            'chuyển Đã thanh toán khi thu tại quầy hoặc khi MoMo, VNPay gửi xác nhận hợp lệ, và chỉ quản trị viên hủy được '
            '(kèm lý do, hệ thống lập hóa đơn thay thế). Mọi chuyển trạng thái khác đều bị từ chối.')
    bc.doan('Hóa đơn đã thanh toán không được sửa tiền, chi tiết hóa đơn chỉ thêm, sửa, xóa được khi hóa đơn còn Chưa '
            'thanh toán. Phiếu hoàn tiền đi Chờ hoàn → Đã hoàn hoặc Từ chối; giao dịch MoMo, VNPay đi Chờ thanh toán → '
            'Thành công hoặc Thất bại và không đổi được nữa dù cổng gửi kết quả nhiều lần.')


def luong(bc):
    bc.muc('Phân tích chi tiết từng chức năng')
    bc.doan('Mục này dùng sơ đồ tuần tự để mô tả cách các thành phần phối hợp khi thực hiện các chức năng chính; '
            'tạo ca làm việc và thống kê có luồng đơn giản, đã nêu trong đặc tả ở mục 2.6. Trên mỗi sơ đồ, giao diện gửi yêu cầu tới controller, controller chuyển cho lớp dịch vụ xử lý '
            'nghiệp vụ, lớp dịch vụ đọc ghi cơ sở dữ liệu rồi trả kết quả ngược lại.')
    bc.tieu_muc('Chức năng đặt lịch khám')
    bc.doan('{H:tt-dat-lich} mô tả chức năng đặt lịch. Bệnh nhân chọn chuyên khoa, bác sĩ và ngày, hệ thống trả về các '
            'khung giờ còn trống. Khi bệnh nhân xác nhận, hệ thống khóa khung giờ đó lại, kiểm tra không trùng giờ và '
            'không quá 3 lịch chưa khám, rồi mới ghi lịch hẹn ở trạng thái Chờ xác nhận và báo cho lễ tân duyệt. Nhờ khóa '
            'khung giờ, hai người cùng chọn một giờ thì chỉ một người đặt được.')
    bc.hinh('sd-tt-dat-lich.png', 'Sơ đồ tuần tự chức năng đặt lịch khám', rong=15)
    bc.tieu_muc('Chức năng khám bệnh và kê đơn')
    bc.doan('{H:tt-kham-benh} mô tả một lượt khám. Bác sĩ gọi bệnh nhân tiếp theo, hệ thống chuyển lượt khám sang Đang '
            'khám và hiện hồ sơ, tiền sử. Khi bác sĩ chọn thuốc, hệ thống đối chiếu với dị ứng của bệnh nhân và các thuốc '
            'khác trong đơn để cảnh báo; cảnh báo mức cao thì bác sĩ phải ghi lý do mới được lưu. Khi bác sĩ hoàn tất, hồ '
            'sơ bị khóa không cho sửa và hóa đơn được lập tự động.')
    bc.hinh('sd-tt-kham-benh.png', 'Sơ đồ tuần tự chức năng khám bệnh và kê đơn', rong=15)
    bc.tieu_muc('Chức năng chỉ định và trả kết quả cận lâm sàng')
    bc.doan('Khi bác sĩ chỉ định cận lâm sàng, hệ thống kiểm tra lượt khám đang khám, chưa kê đơn, đã có chẩn '
            'đoán sơ bộ và dịch vụ chưa được chỉ định; tính phần BHYT chi trả của từng phiếu rồi ghi phiếu ở trạng thái '
            'Chờ thực hiện, chuyển lượt khám sang Chờ cận lâm sàng. Sau đó lớp LoTrinhClsService đọc hàng chờ các phòng và '
            'sơ đồ mặt bằng để tính thứ tự đi gợi ý (thuật toán trình bày ở chương 4) và thông báo cho bệnh nhân.')
    bc.doan('Ở phía phòng cận lâm sàng, bác sĩ cận lâm sàng chỉ bắt đầu được phiếu thuộc phòng '
            'mình phụ trách; khi trả kết quả, hệ thống so từng chỉ số với khoảng tham chiếu để đánh dấu cao, thấp, ghi kết '
            'quả, chuyển phiếu sang Có kết quả và báo bác sĩ chỉ định. Nếu đó là phiếu cuối cùng của lượt khám, lượt khám '
            'chuyển Đã có kết quả và bệnh nhân được báo quay lại phòng khám.')
    bc.tieu_muc('Chức năng thanh toán trực tuyến')
    bc.doan('{H:tt-thanh-toan-vnpay} mô tả thanh toán qua VNPay. Số tiền luôn lấy từ hóa đơn trong cơ sở dữ liệu, không '
            'lấy từ giao diện. Hệ thống tạo đường dẫn thanh toán có chữ ký rồi chuyển bệnh nhân sang trang VNPay. Hóa đơn '
            'chỉ chuyển sang Đã thanh toán khi VNPay gửi xác nhận trực tiếp về máy chủ với chữ ký và số tiền đúng; nếu xác '
            'nhận chưa tới, máy chủ tự hỏi lại VNPay.')
    bc.hinh('sd-tt-thanh-toan-vnpay.png', 'Sơ đồ tuần tự chức năng thanh toán qua VNPay', rong=15)
    bc.tieu_muc('Chức năng hỏi đáp với trợ lý sức khỏe AI')
    bc.doan('{H:tt-tro-ly-ai} mô tả cách trợ lý trả lời một câu hỏi. Câu hỏi về thông tin phòng khám, lịch hẹn, lịch '
            'trống, giá, hóa đơn được trả lời bằng dữ liệu thật mà không gọi mô hình. Với câu hỏi sức khỏe, hệ thống tìm các '
            'đoạn kiến thức liên quan, bộ luật đánh giá mức khẩn và chuyên khoa, rồi mới gọi mô hình Qwen2.5 chạy bằng '
            'Ollama trong máy chủ; tin nhắn gửi mô hình chỉ có tuổi, giới tính, dị ứng của người được hỏi, không có họ tên '
            'hay số điện thoại. Nếu không có căn cứ hoặc mô hình không phản hồi, trợ lý trả lời bằng luật; dấu hiệu cấp '
            'cứu luôn được trả mức CAP_CUU kèm nút gọi 115.')
    bc.hinh('sd-tt-tro-ly-ai.png', 'Sơ đồ tuần tự chức năng hỏi đáp với trợ lý AI', rong=15)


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
    bc.doan('Lớp BaoHiemYTe giải mã số thẻ 15 ký tự (mã đối tượng, mã mức hưởng 1–5, mã tỉnh, mã số BHXH). Mỗi dòng của '
            'hóa đơn (phí khám, một dịch vụ CLS, một loại thuốc) được tính như sau:')
    bc.doan('Thành tiền = Đơn giá × Số lượng;  BHYT = min(Thành tiền, Giá BHYT × Số lượng × Tỉ lệ hưởng);  '
            'Bệnh nhân trả = Thành tiền − BHYT')
    bc.doan('Trong đó Đơn giá là giá dịch vụ của phòng khám, Giá BHYT là mức giá quỹ thanh toán cho dịch vụ, thuốc đó. Tỉ '
            'lệ hưởng là 100% với mức 1, 2; 95% với mức 3; 80% với mức 4. Mức 5 được quỹ trả cả phần ngoài phạm vi, nên '
            'BHYT bằng toàn bộ thành tiền. Dòng không có giá BHYT (dịch vụ, thuốc ngoài danh mục) thì người bệnh trả toàn '
            'bộ. Riêng mức 3 và 4, theo Luật Bảo hiểm y tế sửa đổi [26] và Nghị định 188/2025/NĐ-CP [27], nếu chi phí trong '
            'phạm vi BHYT của một lần khám (tổng các min(Thành tiền, Giá BHYT × Số lượng)) thấp hơn 15% lương cơ sở thì '
            'quỹ trả 100%. Lương cơ sở được lấy theo ngày khám: 2.340.000 đồng trước ngày 01/7/2026 và 2.530.000 đồng từ '
            'ngày đó theo Nghị định 161/2026/NĐ-CP [29], tức ngưỡng 351.000 đồng và 379.500 đồng. Số tiền được chốt vào '
            'chi tiết hóa đơn tại thời điểm lập.')
    bc.doan('Ví dụ trong dữ liệu thử nghiệm, bệnh nhân có thẻ mức 4 (80%) khám ngày 05/11/2026 (ngưỡng 379.500 đồng): '
            'hóa đơn HD2611050115 có chi phí trong phạm vi BHYT 186.500 đồng, dưới ngưỡng, nên quỹ trả 100% phần đó, bệnh '
            'nhân trả 143.500 đồng; hóa đơn HD2611050116 có phạm vi BHYT 456.500 đồng, vượt ngưỡng, nên áp dụng 80%, bệnh '
            'nhân trả 369.800 đồng. Cả hai khớp với số hệ thống đã lưu.')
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
    bc.doan('Giao diện được thiết kế theo hai bước. Bước một vẽ khung (wireframe) các màn hình chính bằng draw.io, chỉ '
            'dùng thang xám để chốt bố cục và luồng thao tác. Bước hai dựng nguyên mẫu bằng các thành phần Ant Design '
            '(chương 1): mỗi vùng trên khung được chọn sẵn một thành phần tương ứng (Steps, Table, Form, Card…) nên khi cài '
            'đặt không phải thiết kế lại. Bố cục chung gồm thanh điều hướng trên cùng, chuông thông báo và thẻ (Card) chứa '
            'bảng hoặc biểu mẫu; trạng thái hiển thị bằng nhãn có màu kèm chữ.')
    bc.doan('Năm vai trò dùng chung bố cục, chỉ khác menu theo quyền; máy chủ vẫn kiểm tra quyền ở từng API nên ẩn menu '
            'không phải cơ chế bảo mật. Trên màn hình nhỏ, thanh điều hướng thu gọn thành menu và bảng chuyển thành danh '
            'sách thẻ.')
    bc.doan('Màn hình đặt lịch khám ({H:wf-dat-lich}) là khung được vẽ làm mẫu; các màn hình khác dùng bố cục chung '
            'và được trình diễn trực tiếp trên hệ thống. Bệnh nhân chọn người khám là '
            'bản thân hoặc một người thân đã liên kết, sau đó đi qua bốn bước chuyên khoa, bác sĩ, ngày giờ và xác nhận. '
            'Dải ngày hiển thị 30 ngày tới kèm số chỗ còn trống, ngày đã kín được làm mờ. Khung giờ được chia theo buổi '
            'sáng và chiều, khung giờ đã có người đặt hiện chữ “Đã kín” và không chọn được. Phía dưới là tóm tắt lịch hẹn và các nút điều hướng.')
    bc.hinh('sd-wf-dat-lich.png', 'Wireframe màn hình đặt lịch khám', rong=15.5)


def lop_thuc_the(bc):
    bc.muc('Sơ đồ lớp tổng quát')
    bc.doan('Mô hình miền có 27 lớp thực thể trung tâm và một kiểu liệt kê; mỗi lớp ánh xạ sang một bảng cùng tên trong cơ sở dữ liệu (mục '
            '3.2). Tên lớp viết tiếng Việt không dấu kiểu PascalCase, trùng với tên bảng, để việc đối chiếu sơ đồ lớp, sơ đồ '
            'cơ sở dữ liệu và mã nguồn được thuận tiện. Các lớp chia thành sáu nhóm: người dùng – phân quyền, danh mục, '
            'lịch làm việc – đặt lịch, khám bệnh – cận lâm sàng, thanh toán, phản hồi – thông báo – AI. Trên sơ đồ lớp, mỗi lớp gồm ba ngăn tên, thuộc tính chính và các '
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
    bc.doan('Sơ đồ lớp được tách thành ba nhóm để đọc được trên bản in, ghi đủ thuộc tính, kiểu và bội số: '
            'tài khoản – lịch làm việc – đặt lịch ({H:lop-tai-khoan-lich}), khám bệnh – cận lâm sàng ({H:lop-kham-benh}), '
            'thanh toán – đánh giá – thông báo – trợ lý ({H:lop-thanh-toan-tuong-tac}).')
    bc.hinh('sd-lop-tai-khoan-lich.png', 'Sơ đồ lớp chi tiết nhóm tài khoản, lịch làm việc và đặt lịch')
    bc.hinh('sd-lop-kham-benh.png', 'Sơ đồ lớp chi tiết nhóm khám bệnh và cận lâm sàng')
    bc.hinh('sd-lop-thanh-toan-tuong-tac.png', 'Sơ đồ lớp chi tiết nhóm thanh toán, đánh giá, thông báo và trợ lý')


