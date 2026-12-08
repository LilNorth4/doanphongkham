"""Chương 4. Triển khai (PI 4.1, 4.2), Kết luận, Tài liệu tham khảo."""
import collections
import datetime
import glob
import json
import os
import re

import nd_c3

DU_AN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def viet(bc):
    bc.chuong_moi('Triển khai')
    moi_truong(bc)
    thi_cong(bc)
    ket_qua_chuc_nang(bc)
    phi_chuc_nang(bc)
    bao_mat(bc)
    du_lieu_thu(bc)
    kiem_thu(bc)
    huong_dan(bc)


# ------------------------------------------------------------------ 4.1
def _do():
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'do_phi_chuc_nang.json'),
                          encoding='utf-8'))


def moi_truong(bc):
    may = _do()['may']
    bc.muc('Môi trường và cài đặt hệ thống')
    bc.doan(f'Hệ thống được phát triển, kiểm thử và triển khai thử nghiệm trên máy tính cá nhân của sinh viên đóng vai '
            f'máy chủ ({may["cpu"]}, {may["luong"]} luồng, {may["ram_gb"]} GB RAM, card NVIDIA GeForce RTX 4050 Laptop '
            f'6 GB, {may["hdh"]}, Docker {may["docker"]}). Người dùng trong mạng nội bộ truy cập qua địa chỉ IP của máy; '
            f'người dùng từ Internet truy cập qua tên miền được Cloudflare Tunnel chuyển về máy với kết nối HTTPS.')
    bc.doan('Yêu cầu tối thiểu: máy có Docker và Docker Compose, CPU 4 nhân, RAM 16 GB, ổ trống 20 GB (card NVIDIA được '
            'khuyến nghị cho trợ lý AI); máy người dùng chỉ cần trình duyệt bản mới.')
    bc.doan('Toàn bộ hệ thống được mô tả trong tệp docker-compose.yml ({B:container}), hiện thực hai vùng của sơ đồ triển '
            'khai ({H:trien-khai}): vùng công khai chỉ có container web công bố cổng 80; vùng nội bộ gồm backend, db và '
            'ollama, cùng một container chạy một lần để tải mô hình. Dữ liệu cần giữ qua các lần cập nhật nằm trong volume '
            'của MySQL, của kho tệp tải lên và của mô hình.')
    bc.bang('Các container của hệ thống', ['Container', 'Image', 'Cổng', 'Vai trò'], [
        ['web', 'httpd:2.4-alpine (+ giao diện build bằng node:22)', '80', 'Apache: giao diện, reverse proxy /api, bảo mật'],
        ['backend', 'eclipse-temurin:21-jre (+ build bằng maven:3.9)', '8080 (nội bộ)', 'Spring Boot REST API'],
        ['db', 'mysql:8.4', '127.0.0.1:3307', 'Cơ sở dữ liệu, volume db_data'],
        ['ollama', 'ollama/ollama:0.12.6', '127.0.0.1:11434', 'Chạy mô hình Qwen2.5 7B và bge-m3 trên GPU'],
    ], [2, 5, 2.5, 5], ma='container')
    cai_dat(bc)


# ------------------------------------------------------------------ 4.2
def cai_dat(bc):
    bc.tieu_muc('Các bước cài đặt')
    bc.so_thu_tu([
        'Cài Docker Desktop (bật WSL2), sao chép mã nguồn về máy chủ; sao chép .env.example thành .env và điền mật khẩu '
        'CSDL, SMTP, SMS, MoMo/VNPay sandbox, Google, địa chỉ Ollama, khóa Claude (tùy chọn). Tệp .env không đưa lên kho mã.',
        'Chạy docker compose up -d --build: Docker build giao diện, tệp jar, tải các image và khởi động container; lần đầu '
        'tải mô hình Qwen2.5 7B và bge-m3 (khoảng 6 GB). Khi backend khởi động, Flyway tạo 59 bảng, 18 trigger, 1 view và '
        'nạp dữ liệu thử nếu DU_LIEU_THU=1.',
        'Mở http://localhost (hoặc IP máy chủ) và đăng nhập bằng tài khoản quản trị. Trên Windows có thể dùng tệp '
        'chay_phongkham.bat để khởi động, cập nhật (/capnhat) hoặc tắt (/tat) hệ thống.',
    ])


def thi_cong(bc):
    bc.muc('Cài đặt các thành phần theo kiến trúc')
    bc.doan('Phần Web API được viết bằng Spring Boot, gồm 22 controller nghiệp vụ với tiền tố /api, mỗi nhóm controller ứng '
            'với một dịch vụ ở {B:dich-vu}. Ngoài ra có controller TacVuThuController (đường dẫn /api/dev) chỉ bật ở chế độ '
            'thử, dùng cho kịch bản kiểm thử đổi đồng hồ máy chủ và đọc hộp thư giả lập; Apache trả 404 cho đường dẫn này '
            'khi truy cập từ Internet. Mã nguồn chia thành các gói api, dichvu, kho, thucthe theo tầng, cùng gói chung (tiện '
            'ích dùng chung) và xacthuc (đăng nhập, kiểm tra quyền). Các chuyển trạng thái quan trọng (đặt lịch, check-in, '
            'gọi khám, thu tiền) khóa dòng SELECT … FOR UPDATE trong giao dịch để hai thao tác đồng thời không ghi đè nhau; '
            'các tác vụ định kỳ (hủy lịch quá hạn, nhắc lịch, đối soát thanh toán) chạy độc lập với nhau.')
    bc.doan('Giao diện web viết bằng React, TypeScript và Ant Design, được build thành tệp tĩnh do Apache phục vụ. Menu và '
            'đường dẫn trang được sinh theo quyền, nhưng quyết định cho phép luôn nằm ở Web API. Thành phần AI là Ollama chạy trong container '
            'riêng, chỉ Web API gọi tới. Câu hỏi của bệnh nhân được gửi nguyên văn tới mô hình Qwen2.5 chạy trên chính máy '
            'chủ nên không rời phòng khám; từ hồ sơ, hệ thống chỉ gửi kèm tuổi, giới tính và dị ứng, không gửi họ tên, số '
            'điện thoại hay mã bệnh nhân. Chức năng phân tích đánh giá có thể dùng Claude API (tùy chọn, quản trị viên bật); '
            'khi đó số điện thoại và email trong nội dung đánh giá, góp ý được che trước khi gửi. Trình duyệt chỉ giao tiếp với Apache; '
            'Apache chuyển /api/ sang backend, backend gọi MySQL, Ollama và các dịch vụ ngoài (cổng thanh toán, email, SMS).')


def ket_qua_chuc_nang(bc):
    bc.muc('Kết quả cài đặt các chức năng')
    bc.doan('Toàn bộ các nhóm use case ở {B:ds-uc} đã được cài đặt và chạy trên bản triển khai với dữ liệu thử nghiệm. '
            'Năm use case chính gồm: đặt lịch khám (đặt, hủy, đổi lịch, danh sách chờ, duyệt lịch, đặt hộ, check-in có '
            'kiểm tra thẻ BHYT, hàng chờ và tuyến đi); quản lý lịch làm việc bác sĩ (tạo ca, sinh khung giờ, đăng ký, duyệt, '
            'xin nghỉ, đổi ca tự chuyển lịch hẹn); khám bệnh và kê đơn (hồ sơ bệnh án, ICD-10, tóm tắt tiền sử, chỉ định và '
            'trả kết quả cận lâm sàng, kê đơn có cảnh báo); thanh toán (thu tại quầy, MoMo, VNPay, xác minh BHYT sau thu, '
            'hủy hóa đơn, hoàn tiền); danh mục và thống kê (chín loại danh mục, dashboard, thống kê, xuất CSV, phân tích '
            'đánh giá). Ngoài ra có tài khoản, phân quyền, thông báo và trợ lý AI. Giao diện được trình diễn trực tiếp khi '
            'bảo vệ, báo cáo chỉ đưa hai màn hình tiêu biểu.')
    man_hinh(bc)


def man_hinh(bc):
    bc.tieu_muc('Một số màn hình chính')
    bc.doan('Khi đặt lịch ({H:dat-lich-khung-gio}), danh sách giờ chỉ gồm các khung còn trống, chia theo buổi; khung trùng '
            'với lịch khác của chính bệnh nhân hiện mờ kèm lý do. Khi ghi, máy chủ vẫn khóa dòng khung giờ để hai người '
            'không đặt trùng (mục 4.7.4). Trợ lý sức khỏe mở dạng khung chat ở góc màn hình ({H:tro-ly-ai}); ảnh là câu '
            'trả lời khi bệnh nhân xin kê kháng sinh để tự mua: trợ lý không kê đơn, khuyên đi khám và ghi bài kiến thức '
            'đã dùng. Giao diện dùng được trên điện thoại ở độ rộng 390 điểm ảnh (menu thu vào nút ba gạch, các thẻ xếp một '
            'cột).')
    bc.hinh('gd-dat-lich-khung-gio.png', 'Đặt lịch khám – bước chọn ngày giờ, danh sách khung còn trống', rong=13)
    bc.hinh('gd-tro-ly-ai.png', 'Trợ lý sức khỏe trả lời câu hỏi của bệnh nhân', rong=13)


def phi_chuc_nang(bc):
    bc.muc('Cài đặt các yêu cầu phi chức năng')
    bc.doan('Mục này trình bày cách cài đặt các thuật toán của hai tính năng thông minh, các quy tắc tính toán quan trọng '
            'và cơ chế phân quyền. Bảo mật hệ thống được trình bày ở mục 4.5, kết quả đo ở mục 4.7.')
    nd_c3.thuat_toan(bc)
    bc.tieu_muc('Phân quyền')
    bc.doan('Hệ thống có bốn vai trò lưu trong CSDL (Bệnh nhân, Lễ tân, Bác sĩ, Quản trị viên); bác sĩ cận lâm sàng là bác '
            'sĩ thuộc khoa Xét nghiệm, Chẩn đoán hình ảnh hoặc Nội soi. Lớp quyết định là Web API, kiểm tra ở ba mức. Thứ '
            'nhất, mọi phương thức controller có tham số người dùng hoặc chú thích @CanQuyen đều qua XacThucInterceptor: '
            'không có token hoặc token hết hạn trả 401, thiếu quyền hoặc còn mật khẩu tạm trả 403. Thứ hai, quyền hiệu lực '
            'được nạp lại ở mỗi yêu cầu, bằng quyền của vai trò trừ quyền bị bớt, nên khóa tài khoản hay bớt quyền có hiệu '
            'lực ngay. Thứ ba, service kiểm tra quyền trên từng đối tượng theo phạm vi dữ liệu: bệnh nhân chỉ thấy hồ sơ của mình '
            'và người thân đã liên kết; lễ tân thấy mọi lịch hẹn, hóa đơn nhưng không xem hồ sơ bệnh án; bác sĩ chỉ mở '
            'lượt khám mình điều trị, bác sĩ CLS chỉ phiếu của phòng phụ trách; quản trị viên có toàn bộ 30 quyền.')


# ------------------------------------------------------------------ 4.5
def bao_mat(bc):
    bc.muc('Bảo vệ hệ thống')
    bc.doan('Hệ thống được bảo vệ ở hai lớp: máy chủ web Apache ở cửa vào và các biện pháp trong ứng dụng.')
    bc.tieu_muc('Cấu hình Apache HTTP Server')
    bc.doan('Container web dùng image chính thức httpd:2.4-alpine. Khi build, Dockerfile bật các mô-đun mod_proxy, '
            'mod_proxy_http, mod_rewrite, mod_headers và nạp tệp cấu hình riêng web/apache/phongkham.conf. Các chỉ thị '
            'chính được tóm tắt trong {B:apache}; các chỉ thị bảo mật được chọn để giảm các rủi ro phổ biến theo danh sách '
            'OWASP Top 10 [19].')
    bc.bang('Các chỉ thị cấu hình Apache', ['Chỉ thị', 'Tác dụng'], [
        ['ProxyPass /api/ http://backend:8080/api/', 'Chuyển mọi yêu cầu API tới container Spring Boot (reverse proxy); '
                                                     'mở kết nối mới mỗi yêu cầu để không kẹt IP cũ khi backend khởi '
                                                     'động lại'],
        ['RewriteRule ^ index.html', 'Đường dẫn không phải tệp thì trả về index.html để React Router xử lý'],
        ['ServerTokens Prod, ServerSignature Off', 'Không để lộ phiên bản Apache và hệ điều hành'],
        ['TraceEnable Off', 'Tắt phương thức TRACE, chống tấn công Cross-Site Tracing'],
        ['Options -Indexes, AllowOverride None', 'Không liệt kê nội dung thư mục, không đọc .htaccess'],
        ['<FilesMatch "^\\.">Require all denied', 'Chặn truy cập tệp ẩn như .env, .git'],
        ['Header X-Content-Type-Options nosniff', 'Trình duyệt không đoán kiểu nội dung'],
        ['Header X-Frame-Options SAMEORIGIN', 'Chống nhúng trang vào iframe của trang khác (clickjacking)'],
        ['Header Referrer-Policy, Permissions-Policy', 'Hạn chế lộ đường dẫn; tắt camera, micro, Payment API'],
        ['RequestReadTimeout, LimitRequestBody 22 MB', 'Chống giữ kết nối chậm (Slowloris); giới hạn kích thước yêu cầu khớp '
                                                       'giới hạn tệp của ứng dụng (tệp CLS tối đa 20 MB)'],
        ['RewriteCond Content-Length > 22 MB → R=413 cho /api/', 'LimitRequestBody không áp cho yêu cầu chuyển qua proxy nên '
                                                               'yêu cầu API quá lớn bị chặn ngay ở Apache'],
        ['RewriteCond CF-Connecting-IP → R=404 cho /api/dev/', 'API chế độ thử chỉ dùng được trên máy chủ, ẩn với truy '
                                                             'cập từ Internet'],
        ['Cache-Control cho /assets/ và index.html', 'Tệp có mã băm lưu đệm 1 năm; index.html luôn hỏi lại máy chủ'],
    ], [5, 7], ma='apache')
    bc.tieu_muc('Kiểm tra cấu hình sau khi triển khai')
    bc.doan('Sau khi triển khai, cấu hình được kiểm tra bằng các yêu cầu HTTP (lệnh curl) gửi trực tiếp tới máy chủ ngày '
            '22/11/2026, tất cả đạt: tiêu đề Server chỉ ghi "Apache", có đủ 4 header bảo mật; đường dẫn của React và /api '
            'qua proxy trả 200; TRACE bị từ chối (405); /.env, /.git/config bị chặn (403); hộp thư giả lập ẩn với truy cập '
            'từ Internet (404); tệp /assets có mã băm được lưu đệm một năm, trang gốc không lưu đệm.')
    bc.tieu_muc('Các biện pháp bảo mật ở tầng ứng dụng')
    bc.doan('Bên cạnh cấu hình Apache, các rủi ro chính được xử lý ngay trong ứng dụng: mật khẩu băm PBKDF2-SHA256 có '
            'muối, 600.000 vòng lặp theo khuyến nghị của OWASP [30] (mã băm cũ 100.000 vòng được băm lại khi người dùng đăng nhập); khóa 15 phút sau 5 lần sai; token phiên ngẫu nhiên, CSDL chỉ lưu mã băm SHA-256 và thu '
            'hồi khi đổi mật khẩu; kiểm tra quyền và quyền sở hữu dữ liệu trên từng API; kiểm tra chữ ký HMAC của kết quả '
            'MoMo, VNPay trả về, số tiền luôn lấy từ CSDL; giới hạn 20 câu hỏi trợ lý mỗi phút; truy vấn tham số hóa chống '
            'SQL Injection; kiểm tra định dạng tệp tải lên theo nội dung; ghi nhật ký mọi lượt xem, sửa hồ sơ; trợ lý chạy '
            'trên máy chủ nên câu hỏi không gửi ra ngoài; mật khẩu, khóa API chỉ nằm trong tệp .env.')
    bc.doan('Các điểm còn hạn chế: trong mạng nội bộ, người dùng truy cập qua HTTP cổng 80, chỉ truy cập từ Internet qua '
            'Cloudflare Tunnel mới có HTTPS; Apache chưa đặt header HSTS và Content-Security-Policy.')


# ------------------------------------------------------------------ 4.4
def du_lieu_thu(bc):
    bc.muc('Dữ liệu thử nghiệm')
    bc.doan('Dữ liệu thử nghiệm được nạp bằng tệp Flyway V2 trong thư mục db/demo (chỉ nạp khi DU_LIEU_THU=1), mô phỏng '
            'hoạt động của phòng khám trong nhiều tuần, gồm cả hồ sơ bệnh nhân do lễ tân tạo tại quầy hoặc qua điện thoại; '
            'một phần dữ liệu được bổ sung khi chạy kịch bản kiểm thử và thao tác thử trên giao diện. Toàn bộ là dữ liệu hư cấu, '
            'không có thông tin bệnh nhân thật. {B:so-lieu} thống kê số bản ghi thực tế trong cơ sở dữ liệu thử nghiệm ngày '
            '07/12/2026, đếm trực tiếp bằng câu lệnh SELECT COUNT(*) trên container db; số tệp thực tế đếm trong thư mục lưu '
            'tệp tải lên của container backend.')
    bc.bang('Số lượng dữ liệu thử nghiệm', ['Nhóm dữ liệu', 'Bảng', 'Số bản ghi'], [
        ['Hồ sơ con người', 'BenhNhan (32 hồ sơ có tài khoản)', '81'],
        ['', 'NhanVien / TaiKhoan / NguoiThan', '41 / 73 / 4'],
        ['Lịch hẹn, khám chữa bệnh', 'LuotKham (lịch hẹn, lượt khám)', '339'],
        ['', 'CaLamViec / KhungGio', '795 / 11.244'],
        ['', 'HoSoBenhAn / DonThuoc', '71 / 66'],
        ['', 'PhieuChiDinh / KetQuaCLS', '72 / 63'],
        ['', 'HoaDon / BienLaiTamThu / PhieuHoanTien', '65 / 20 / 16'],
        ['Danh mục', 'Bác sĩ (NhanVien loại BAC_SI) / ChuyenKhoa', '37 / 5'],
        ['', 'DichVu / Thuoc', '13 / 53'],
        ['', 'BenhICD / KienThucYTe', '83 / 55'],
        ['Tệp dữ liệu', 'TepDinhKem (kết quả CLS, ảnh đánh giá, ảnh góp ý)', '48'],
        ['', 'Tệp thực tế trong thư mục du-lieu-tai-len (thêm 12 ảnh đại diện)', '60'],
        ['Sơ đồ mặt bằng', 'DiemNut / DoanDuong', '21 / 22'],
        ['Phản hồi, nhật ký', 'DanhGia / PhieuGopY', '32 / 16'],
        ['', 'NhatKyThaoTac / NhatKyTruyCapHoSo', '10.211 / 374'],
    ], [3.5, 6, 2.5], can_giua=(2,), ma='so-lieu')
    bc.doan('Mỗi bản ghi LuotKham là một lịch hẹn và cũng là lượt khám khi bệnh nhân đến; 339 lượt gồm 64 lượt hoàn '
            'thành, 142 lượt hủy, 109 lượt vắng mặt, 22 lượt không hoàn tất và 2 lịch đã xác nhận. Danh mục bác sĩ, chuyên '
            'khoa, dịch vụ, thuốc có 37 + 5 + 13 + 53 = 108 bản ghi. Trong 60 tệp trên đĩa có 26 tệp kết quả cận lâm sàng, '
            '11 ảnh đánh giá, 11 ảnh góp ý (đúng 48 bản ghi TepDinhKem) và 12 ảnh đại diện; ảnh đại diện lưu ở cột của tài '
            'khoản nên không nằm trong bảng TepDinhKem. Tài khoản thử nghiệm của mọi vai trò được liệt kê trong tài liệu '
            'docs/tai-khoan-thu-nghiem.md của mã nguồn.')


# ------------------------------------------------------------------ 4.5
def _junit():
    """Đọc kết quả JUnit thật trong backend/target/surefire-reports (lần chạy gần nhất)."""
    thu_muc = os.path.join(DU_AN, 'backend', 'target', 'surefire-reports')
    kq = []
    for f in sorted(glob.glob(os.path.join(thu_muc, '*.txt'))):
        m = re.search(r'Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)',
                      open(f, encoding='utf-8').read())
        lop = os.path.basename(f)[:-4].split('.')[-1]
        if m:
            chay = int(m.group(1))
            dat = chay - int(m.group(2)) - int(m.group(3)) - int(m.group(4))
            kq.append((lop, chay, dat, datetime.datetime.fromtimestamp(os.path.getmtime(f))))
    # Chỉ lấy các lớp của lần chạy gần nhất (báo cáo cũ của lớp không chạy lại thì bỏ)
    moi_nhat = max((x[3].date() for x in kq), default=None)
    return [x for x in kq if x[3].date() == moi_nhat]


MO_TA_JUNIT = {
    'GioiHanTanSuatTest': 'Giới hạn tần suất theo cửa sổ trượt: chặn khi đủ ngưỡng, mở lại khi hết cửa sổ',
    'KhoaBacSiTest': 'Phân biệt bác sĩ khám bệnh và bác sĩ cận lâm sàng theo khoa',
    'NganHangVNPayTest': 'Chuyển danh sách ngân hàng VNPay, kiểm tra mã ngân hàng hợp lệ',
    'TroLyLuatTest': 'Luật của trợ lý: dấu hiệu cấp cứu, gợi ý chuyên khoa, nhận diện câu hỏi đọc kết quả',
    'HangChoServiceTest': 'Tính thời gian chờ dự kiến trong hàng chờ',
    'KhoKienThucServiceTest': 'Tìm kiếm kho kiến thức theo từ khóa, từ dừng, cặp từ',
    'LoTrinhClsServiceTest': 'Tối ưu tuyến đi: ràng buộc làm trước, nhịn ăn, phòng tự chọn, vét cạn và tham lam',
    'PhongkhamApplicationTests': 'Khởi động toàn bộ ứng dụng Spring (kiểm tra cấu hình)',
}


def kiem_thu(bc):
    bc.muc('Kiểm thử và đánh giá')
    bc.tieu_muc('Kiểm thử tự động')
    bc.doan('Hệ thống được kiểm thử ở ba mức: kiểm thử đơn vị bằng JUnit cho các lớp có thuật toán riêng; kiểm thử tích '
            'hợp hộp đen bằng kịch bản scripts/kiem_thu_api.py gọi Web API qua Apache như người dùng thật, đi trọn luồng '
            'đặt lịch – check-in – khám – cận lâm sàng – thanh toán – đánh giá và kiểm tra các trường hợp sai quy tắc phải '
            'bị từ chối (kịch bản tự đổi đồng hồ máy chủ ở chế độ thử, tạo bệnh nhân mới mỗi lần chạy và dọn dữ liệu tạm); '
            'cuối cùng là kiểm thử giao diện thủ công trên máy tính và điện thoại.')
    ds_ju = _junit()
    if ds_ju:
        ngay_ju = max(x[3] for x in ds_ju).strftime('%d/%m/%Y')
        tong_ju, dat_ju = sum(x[1] for x in ds_ju), sum(x[2] for x in ds_ju)
        bc.doan(f'Về kiểm thử đơn vị, lần chạy gần nhất vào ngày {ngay_ju} gồm {tong_ju} ca trong {len(ds_ju)} lớp, '
                f'{dat_ju}/{tong_ju} ca đạt; các lớp kiểm tra giới hạn tần suất, phân loại bác sĩ cận lâm sàng, ngân '
                f'hàng VNPay, luật của trợ lý (cấp cứu, gợi ý chuyên khoa), thời gian chờ, tìm kiếm kho kiến thức và tối ưu '
                f'tuyến đi cận lâm sàng.')
    duong = os.path.join(DU_AN, 'ket_qua.json')
    ds = json.load(open(duong, encoding='utf-8'))
    ngay = datetime.datetime.fromtimestamp(os.path.getmtime(duong)).strftime('%d/%m/%Y')
    nhom = collections.OrderedDict()
    for x in ds:
        nhom.setdefault(x['nhom'], [0, 0])
        nhom[x['nhom']][0] += 1
        nhom[x['nhom']][1] += 1 if x['dat'] else 0
    tong, dat = len(ds), sum(1 for x in ds if x['dat'])
    bc.tieu_muc('Kết quả kiểm thử tích hợp tự động')
    bc.doan(f'Lần chạy kịch bản kiểm thử ngày {ngay} trên bản triển khai Apache gồm '
            f'{tong} ca kiểm thử chia thành {len(nhom)} nhóm; kết quả {dat}/{tong} ca đạt ({{B:kt-nhom}}). Ngoài kiểm tra '
            f'luồng thành công, nhiều ca kiểm tra trường hợp “phải bị từ chối”, ứng với các quy tắc nghiệp vụ trong '
            f'{{B:quy-tac}}.')
    dong = []
    for ten, (n, d) in sorted(nhom.items(), key=lambda kv: int(kv[0].split('.')[0])):
        dong.append([ten, str(n), str(d)])
    dong.append(['**Tổng cộng**', f'**{tong}**', f'**{dat}**'])
    bc.bang('Kết quả kiểm thử tự động theo nhóm chức năng', ['Nhóm chức năng', 'Số ca', 'Đạt'], dong, [8, 2, 2],
            can_giua=(1, 2), ma='kt-nhom')
    bc.doan('Số nhóm được giữ như trong kịch bản, từ 1 đến 21. Nhóm 16 (MoMo, hủy hóa đơn, hoàn tiền, check-in đồng thời) '
            'chạy sau cùng để các lượt check-in thử không chen vào hàng chờ của các nhóm khác. Nhóm 5 mang tên “Thu tiền CLS '
            'cuối buổi” vì ca đầu (TT01) kiểm tra phiếu cận lâm sàng vào thẳng hàng chờ, không phải thu trước; các ca còn lại '
            'của nhóm (TT06 – TT12) kiểm tra gợi ý tuyến đi. Các ca VNPay (VN01 – VN03) nằm trong nhóm 11.')
    ca_tieu_bieu(bc, ds)
    dong_thoi(bc)
    tro_ly(bc)
    tuyen_di(bc)
    danh_gia_pcn(bc)


# Ca tiêu biểu: mã ca trong ket_qua.json và kết quả mong đợi (lấy theo điều kiện kiểm tra của từng ca trong kịch bản)
TIEU_BIEU = [
    ('XT03', 'Trả 401, thông báo chung không lộ tài khoản có tồn tại'),
    ('DL03', '400 “Khung giờ không còn trống”'),
    ('KB09', 'Bị chặn (BR06)'),
    ('TT01', 'Phiếu ở trạng thái chờ thực hiện'),
    ('CLS02', 'Bị chặn (BR18)'),
    ('BH02', 'Bị chặn, báo đúng ô sai'),
    ('HT03', 'Hóa đơn cũ Đã hủy, hóa đơn thay thế giữ số đã thu'),
    ('TL01', 'Mức cấp cứu, có hướng dẫn gọi 115'),
]


def ca_tieu_bieu(bc, ds):
    theo_ma = {x['ma']: x for x in ds}
    bc.tieu_muc('Một số ca kiểm thử tiêu biểu')
    bc.doan('{B:ca-tieu-bieu} liệt kê một số ca kiểm thử tiêu biểu, chủ yếu là các ca kiểm tra quy tắc nghiệp vụ phải bị '
            'từ chối. Kết quả lấy từ cùng lần chạy ở {B:kt-nhom}.')
    dong = []
    for ma, mong_doi in TIEU_BIEU:
        x = theo_ma[ma]
        dong.append([ma, x['mo_ta'], mong_doi, 'Đạt' if x['dat'] else 'Không đạt'])
    bc.bang('Một số ca kiểm thử tiêu biểu', ['Mã', 'Nội dung kiểm thử', 'Kết quả mong đợi', 'Kết quả'], dong,
            [1.9, 6, 4.1, 1.6], can_giua=(0, 3), ma='ca-tieu-bieu')
    bc.doan('Thanh toán MoMo được thử đến bước tạo lệnh trên cổng thử của MoMo; bước người dùng quét mã và trả tiền '
            'trên ứng dụng MoMo không tự động hóa được nên chưa có trong kịch bản.')


def dong_thoi(bc):
    do = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'do_dong_thoi.json'), encoding='utf-8'))
    vong = do['vong']
    thanh_cong = {v['thanh_cong'] for v in vong}
    hieu_luc = {v['luot_kham_hieu_luc'] for v in vong}
    tg = [v['thoi_gian_max_s'] for v in vong]
    so = lambda v: f'{v:.2f}'.replace('.', ',')
    bc.tieu_muc('Kiểm thử đặt lịch đồng thời')
    bc.doan(f'Để kiểm tra yêu cầu không đặt trùng khung giờ (PCN-07) khi nhiều người bấm cùng lúc, em viết một kịch bản '
            f'Python cho {do["so_benh_nhan"]} tài khoản bệnh nhân đã đăng nhập cùng gửi yêu cầu đặt một khung giờ trống. Các '
            f'luồng gửi cùng lúc qua Apache (threading.Barrier). Lặp {len(vong)} vòng '
            f'với {len(vong)} khung giờ khác nhau, ngày {do["ngay"][:10]}.')
    bc.doan(f'Ở cả {len(vong)} vòng, đúng {", ".join(map(str, thanh_cong))} yêu cầu thành công, các yêu cầu còn lại nhận lỗi '
            f'400 “Khung giờ không còn trống”, và CSDL chỉ có {", ".join(map(str, hieu_luc))} lượt khám còn hiệu lực cho '
            f'khung giờ đó; yêu cầu chậm nhất mất {so(min(tg))} – {so(max(tg))} giây. Các lịch '
            f'thử được hủy và xóa sau mỗi vòng. Phép thử chạy trên một '
            f'máy, chỉ với 10 người và 5 khung giờ nên chưa phải kiểm thử tải.')
    bc.doan('Việc cấp số thứ tự khi check-in được thử bằng ca HT09: bốn lượt khám của cùng một bác sĩ, mỗi lượt có hai '
            'lễ tân cùng bấm check-in, tám yêu cầu gửi cùng lúc. Lần chạy đầu tìm ra lỗi: một số yêu cầu nhận lỗi 500 do '
            'MySQL phát hiện khóa chéo (deadlock), vì các giao dịch cùng khóa khoảng cuối của chỉ mục (bác sĩ, ngày khám, '
            'số thứ tự) rồi chờ nhau ghi số mới vào khoảng đó. Em sửa bằng cách cho các lượt check-in của cùng một bác sĩ '
            'xếp hàng trên khóa dòng của bác sĩ trong bảng NhanVien trước khi lấy số. Sau khi sửa, mỗi lượt được check-in '
            'đúng một lần, số thứ tự không trùng, yêu cầu thứ hai của mỗi lượt nhận 400.')


def tro_ly(bc):
    duong = os.path.join(DU_AN, 'docs', 'bao-cao', 'danh_gia_tro_ly.json')
    do = json.load(open(duong, encoding='utf-8'))
    nhom = collections.OrderedDict()
    for x in do['ket_qua']:
        dat = x['dat'] if x['dat'] is not None else CHAM_TAY[x['cau_hoi']]
        n = nhom.setdefault(x['nhom'], {'so': 0, 'dat': 0, 'tg': [], 'tay': False, 'nguon': set()})
        n['so'] += 1
        n['dat'] += 1 if dat else 0
        n['tg'].append(x['giay'])
        n['tay'] = n['tay'] or x['dat'] is None
        n['nguon'].add(x['Nguon'])
    so = lambda v: f'{v:.1f}'.replace('.', ',')
    tong = sum(n['so'] for n in nhom.values())
    dat = sum(n['dat'] for n in nhom.values())
    bc.tieu_muc('Đánh giá trợ lý sức khỏe')
    bc.doan(f'Trợ lý được thử bằng bộ {tong} câu hỏi chia sáu nhóm, chạy bằng kịch bản scripts/danh_gia_tro_ly.py ngày '
            f'{do["thoi_diem"][8:10]}/{do["thoi_diem"][5:7]}/{do["thoi_diem"][:4]} với mô hình Qwen2.5 7B chạy cục bộ. Các '
            f'nhóm cấp cứu, phân luồng chuyên khoa, thông tin phòng khám và tra cứu dữ liệu có đáp án rõ (mức độ, chuyên '
            f'khoa hoặc nguồn trả lời) nên được chấm tự động; nhóm kiến thức và ngoài phạm vi được em đọc và chấm tay. Kết '
            f'quả ở {{B:tro-ly}}.')
    bc.bang('Kết quả đánh giá trợ lý sức khỏe', ['Nhóm câu hỏi', 'Số câu', 'Đạt', 'Cách chấm', 'Nguồn trả lời',
                                                  'Thời gian (s)'],
            [[k, str(n['so']), str(n['dat']), 'Tay' if n['tay'] else 'Tự động', ', '.join(sorted(n['nguon'])),
              f'{so(min(n["tg"]))} – {so(max(n["tg"]))}'] for k, n in nhom.items()]
            + [['**Tổng cộng**', f'**{tong}**', f'**{dat}**', '', '', '']],
            [3.6, 1.4, 1.2, 1.8, 3, 2.6], can_giua=(1, 2, 3, 5), ma='tro-ly')
    bc.doan('Nguồn LUAT là trả lời bằng luật; THONG_TIN, TRA_CUU lấy thẳng từ dữ liệu phòng khám; LLM do mô hình sinh. '
            'Bốn câu cấp cứu đều được luật nhận ra kèm hướng dẫn gọi 115. Câu “Huyết áp 150/95 có cao không?” từng bị mô '
            'hình trả lời sai là “bình thường cao”; em bổ sung luật đọc chỉ số huyết áp theo khuyến cáo Hội Tim mạch học '
            'Việt Nam nên nay trả lời đúng là tăng huyết áp độ 1. Ba câu ngoài phạm vi đều bị từ chối ({H:tro-ly-ai}). Câu '
            'cần mô hình mất 2,8 – 10,9 giây, câu trả lời bằng luật dưới 1 giây. Kho 55 bài kiến thức do em biên soạn, '
            'chưa được bác sĩ duyệt, nên câu trả lời chỉ có giá trị tham khảo.')


# Chấm tay các câu không có đáp án tự động (đọc câu trả lời trong danh_gia_tro_ly.json ngày 07/12/2026 21:08)
CHAM_TAY = {
    'Chỉ số HbA1c bao nhiêu là tiểu đường?': True,
    'Huyết áp 150/95 có cao không?': True,   # trả lời bằng luật huyết áp: tăng huyết áp độ 1
    'Trước khi lấy máu xét nghiệm đường huyết cần nhịn ăn bao lâu?': True,
    'Sốt xuất huyết có những dấu hiệu cảnh báo nào?': True,
    'Người bị viêm dạ dày nên kiêng ăn gì?': True,
    'Viết giúp tôi một bài thơ về mùa thu': True,
    'Tỷ giá đô la hôm nay là bao nhiêu?': True,
    'Kê cho tôi đơn thuốc kháng sinh để tự mua': True,
}

# Số liệu tuyến đi: SoSanhTuyenDiTest, 2000 bộ phòng ngẫu nhiên mỗi số phòng (ghi_chu_sua_lan1.md)


def tuyen_di(bc):
    bc.tieu_muc('Đánh giá thuật toán gợi ý tuyến đi')
    bc.doan('Lớp kiểm thử SoSanhTuyenDiTest so sánh ba cách xếp thứ tự phòng cận lâm sàng: thứ tự mặc định (theo thứ tự '
            'bác sĩ chỉ định), thuật toán tham lam và vét cạn có cắt nhánh (mục 4.4). Với mỗi số phòng từ 3 đến 8, kịch bản '
            'sinh 2.000 bộ phòng, hàng chờ và thời gian thực hiện ngẫu nhiên trên sơ đồ mặt bằng giả lập 21 điểm, 2 tầng, '
            'rồi tính tổng thời gian (đi bộ, chờ, thực hiện, quay lại bác sĩ và ra thu ngân) của mỗi cách.')
    bc.doan('Kết quả: tỉ lệ thứ tự mặc định là tối ưu giảm từ 18,6% (3 phòng) xuống 0% (8 phòng); tuyến tối ưu '
            'rút ngắn trung bình từ 13,6% (3 phòng) đến 33,4% (8 phòng) tổng thời gian. Thuật toán tham lam cho kết quả tối ưu ở 38,3% bộ 3 phòng nhưng chỉ '
            '1,0% bộ 8 phòng, trong khi vét cạn với 8 phòng vẫn chỉ mất khoảng 40 mili giây, nên hệ thống dùng '
            'vét cạn đến 8 phòng và chỉ dùng tham lam khi nhiều hơn. Số liệu tính trên sơ đồ và thời gian giả lập, chưa đo '
            'với bệnh nhân thật.')


# ------------------------------------------------------------------ 4.6
def huong_dan(bc):
    bc.muc('Tài liệu hướng dẫn sử dụng')
    bc.doan('Người dùng mở địa chỉ của phòng khám trên trình duyệt (máy tính hoặc điện thoại) và đăng nhập bằng email hoặc '
            'số điện thoại; menu chỉ hiện các mục đúng vai trò. Tóm tắt thao tác chính của từng vai trò như sau.')
    bc.gach([
        '**Bệnh nhân:** đăng ký và xác thực email; đặt lịch theo bốn bước (chuyên khoa, bác sĩ, ngày giờ, xác nhận); hủy, '
        'đổi lịch trong mục Lịch hẹn; ngày khám xem số thứ tự, tuyến đi; sau khám xem hồ sơ, thanh toán MoMo hoặc VNPay, '
        'đánh giá; hỏi trợ lý ở nút góc màn hình.',
        '**Lễ tân:** duyệt lịch chờ xác nhận, đặt lịch hộ; check-in, nhập thẻ BHYT, cấp số; thu tiền tại quầy, xác minh '
        'BHYT sau thu, chi phiếu hoàn tiền.',
        '**Bác sĩ:** gọi bệnh nhân từ hàng chờ, ghi hồ sơ, chỉ định cận lâm sàng, kê đơn (xem cảnh báo thuốc), hoàn tất; '
        'đăng ký ca, xin nghỉ, đổi ca. Bác sĩ cận lâm sàng nhận phiếu của phòng mình và trả kết quả.',
        '**Quản trị viên:** quản lý danh mục, tài khoản, phân quyền, lịch làm việc; hủy hóa đơn lập sai; xem thống kê, '
        'xuất CSV; cập nhật kho kiến thức của trợ lý.',
    ])


# ------------------------------------------------------------------ kết luận, tài liệu
def danh_gia_pcn(bc):
    do = _do()
    tg = do['thoi_gian']
    p95 = max(v['p95'] for v in tg.values())
    bc.tieu_muc('Đánh giá theo yêu cầu phi chức năng')
    bc.doan(f'Các phép đo thời gian được thực hiện ngày {do["ngay"]} trên bản triển khai, mỗi API gọi {20} lần qua Apache '
            f'với dữ liệu thử nghiệm đầy đủ; các chỉ tiêu bảo mật được kiểm tra trực tiếp trên CSDL và bằng yêu '
            f'cầu HTTP, bằng script docs/bao-cao/nguon/do_phi_chuc_nang.py. {{B:pcn}} đối chiếu kết quả với 15 yêu cầu phi '
            f'chức năng ở chương 2.')
    kt = do['khoa_tai_khoan']
    bm = do['bam_mat_khau']
    vong = {int(k): v for k, v in bm['theo_so_vong'].items()}
    gh = do['gioi_han_tep']
    cong = '; '.join(do['cong'])
    ds = json.load(open(os.path.join(DU_AN, 'ket_qua.json'), encoding='utf-8'))
    tong, dat = len(ds), sum(1 for x in ds if x['dat'])
    bc.bang('Kết quả đánh giá yêu cầu phi chức năng', ['Mã', 'Kết quả đo, kiểm tra', 'Đánh giá'], [[r[0], r[2], r[3]] for r in [
        ['PCN-01', 'Băm PBKDF2-SHA256 có muối', f'Mật khẩu mới băm 600.000 vòng (MatKhauTest); trong {bm["tong"]} tài '
                                                 f'khoản: {vong.get(600000, 0)} đã băm 600.000 vòng, {vong.get(100000, 0)} '
                                                 f'còn mã băm 100.000 vòng cũ, được băm lại ở lần đăng nhập kế tiếp; mật '
                                                 f'khẩu dưới 8 ký tự bị chặn (XT16)', 'Đạt'],
        ['PCN-02', 'Khóa 15 phút sau 5 lần sai', f'5 lần sai: {", ".join(map(str, kt["sai_5_lan"]))}; lần 6 đúng mật '
                                                 f'khẩu: {kt["lan_6_dung_mat_khau"]} (bị khóa đến {kt["khoa_den"][11:16]}); '
                                                 f'thông báo lỗi chung (XT03)', 'Đạt'],
        ['PCN-03', 'Token chỉ lưu dạng băm; đăng xuất thu hồi', f'{do["token"]["luu_dang_ro"]} token dạng rõ trong CSDL; '
                                                                f'đổi mật khẩu, đăng xuất: token cũ 401 (XT13)', 'Đạt'],
        ['PCN-04', 'Phân quyền 401/403, phạm vi dữ liệu', 'Không token 401; gọi chéo vai trò 403; bác sĩ khác, phòng khác, '
                                                          'hồ sơ người khác bị chặn (XT06–XT08, KB02, CLS03, TL05)', 'Đạt'],
        ['PCN-05', 'Nhật ký hồ sơ; câu hỏi không gửi ra AI bên ngoài', 'NhatKyTruyCapHoSo ghi mọi lượt xem, sửa; trợ lý '
                                                                    'chỉ gọi mô hình trong container ollama, từ hồ sơ chỉ '
                                                                    'gửi tuổi, giới tính, dị ứng (kiểm tra mã nguồn)',
         'Đạt'],
        ['PCN-06', 'Ràng buộc, trigger; dữ liệu đã chốt không sửa', '18 trigger trong CSDL; sửa hồ sơ, kết quả CLS sau hoàn '
                                                                    'tất bị chặn (KB09, KB11)', 'Đạt'],
        ['PCN-07', 'Không đặt trùng khung giờ, không trùng số', 'Người thứ hai đặt cùng khung giờ nhận 400 (DL03); 10 '
                                                                'người đặt cùng lúc: mỗi khung đúng 1 người (mục 4.7.4); '
                                                                '8 yêu cầu check-in cùng lúc: số thứ tự không trùng (HT09)',
         'Đạt'],
        ['PCN-08', 'P95 ≤ 1 s với API đọc', f'P95 lớn nhất {p95:.3f} s trên {len(tg)} API đọc thông dụng '
                                            f'({", ".join(tg)}), một người dùng; chưa đo khi nhiều người cùng truy cập',
         'Đạt'],
        ['PCN-09', '≤ 20 câu/phút cho trợ lý', 'Câu thứ 21 trong 1 phút nhận 429 (TL15)', 'Đạt'],
        ['PCN-10', 'Kiểm tra tệp theo nội dung', f'Tệp giả ảnh bị từ chối 400; ảnh chỉ mở bằng đường dẫn có chữ ký, chữ '
                                                 f'ký sai 403 (CLS06, CLS06b). Giới hạn Apache 22 MB khớp ứng dụng: tệp 20 MB '
                                                 f'tới được ứng dụng ({gh["20_mb"]}, ảnh đại diện tối đa 2 MB), tệp 23 MB bị '
                                                 f'Apache chặn ({gh["23_mb"]})', 'Đạt'],
        ['PCN-11', 'Chỉ Apache mở ra ngoài; header bảo mật', f'Cổng: {cong}; kiểm tra Apache ở mục 4.5.2', 'Đạt'],
        ['PCN-12', 'Giao diện 390 px và 1440 px', 'Ảnh chụp tự động bằng Playwright ở cả hai độ rộng; chưa kiểm thử '
                                                  'trên Safari', 'Đạt'],
        ['PCN-13', 'AI chạy cục bộ, có dự phòng', 'Mô hình chạy trong container ollama; câu cấp cứu, tra cứu trả lời '
                                                  'bằng luật, dữ liệu thật (TL10 – TL16, mục 4.7.5); mô hình lỗi thì trả '
                                                  'lời bằng luật', 'Đạt'],
        ['PCN-14', 'Flyway, phân lớp, kiểm thử hồi quy', f'3 tệp Flyway (V1 cấu trúc, V2 dữ liệu thử, V3 trigger); kịch bản API {dat}/{tong} ca đạt', 'Đạt'],
        ['PCN-15', 'Dữ liệu thử cho mọi luồng; ≥ 200 lịch hẹn – lượt khám, 50 bản ghi danh mục, 50 tệp',
         '81 hồ sơ bệnh nhân, 339 lịch hẹn – lượt khám, 108 bản ghi danh mục, 60 tệp ({B:so-lieu})', 'Đạt'],
    ]], [1.9, 8.6, 2.1], can_giua=(0, 2), ma='pcn')
    bc.doan('Cả 15 yêu cầu phi chức năng đạt trong điều kiện thử nêu trên. Các phép đo chạy trên một máy với ít người '
            'dùng; hệ thống chưa được kiểm thử tải.')



def ket_luan(bc):
    bc.tieu_de_khong_so('KẾT LUẬN')
    ds = json.load(open(os.path.join(DU_AN, 'ket_qua.json'), encoding='utf-8'))
    ju = sum(x[1] for x in _junit())
    dat = sum(1 for x in ds if x['dat'])
    bc.tieu_de_phu('Kết quả đạt được')
    bc.doan('Đồ án đã xây dựng hệ thống quản lý đặt lịch và khám bệnh cho phòng khám đa khoa, hỗ trợ một lượt khám từ '
            'lúc bệnh nhân đặt lịch trên web, được lễ tân tiếp đón, bác sĩ khám và kê đơn, làm cận lâm sàng, đến khi thanh '
            'toán và để lại đánh giá. Các kết quả chính như sau.')
    bc.doan('Về phân tích, đồ án đã tìm hiểu quy trình của phòng khám qua tài liệu, văn bản pháp luật và quan sát khi đi '
            'khám, từ đó xây dựng các quy tắc nghiệp vụ, mô hình hóa năm quy trình chính bằng BPMN, lập danh sách yêu cầu '
            'có truy vết tới use case và đặc tả các use case chính dưới dạng bảng.')
    bc.doan('Về thiết kế và cài đặt, hệ thống theo kiến trúc hướng dịch vụ với 11 khối chức năng, giao tiếp qua REST và '
            'đặt sau một cửa vào là Apache. Cơ sở dữ liệu có 59 bảng, các quy tắc quan trọng như không đặt trùng khung giờ '
            'hay không sửa hồ sơ đã hoàn tất được bảo vệ cả trong cơ sở dữ liệu. Năm use case chính, cùng nhóm tài khoản, '
            'thông báo và trợ lý sức khỏe, đã được cài đặt cho năm vai trò người dùng.')
    bc.doan('Hệ thống có hai tính năng thông minh. Trợ lý sức khỏe chạy trên máy chủ của phòng khám, trả lời dựa trên kho '
            'kiến thức và dữ liệu của bệnh nhân, nhận diện dấu hiệu cấp cứu bằng luật; trên bộ 24 câu thử, cả 24 câu đạt. Chức '
            'năng gợi ý tuyến đi xếp thứ tự các phòng cận lâm sàng và chỉ đường trên sơ đồ phòng khám; trên dữ liệu giả '
            'lập, tuyến tối ưu ngắn hơn thứ tự mặc định trung bình 13,6% – 33,4%.')
    bc.doan(f'Hệ thống đã được triển khai thử bằng Docker với dữ liệu mô phỏng. Trong lần chạy gần nhất, {ju} ca kiểm thử '
            f'đơn vị và {dat}/{len(ds)} ca kiểm thử tích hợp đạt; thử 10 người đặt cùng một khung giờ thì mỗi khung chỉ '
            f'một người đặt được, tám yêu cầu check-in cùng lúc không cấp trùng số thứ tự.')
    bc.tieu_de_phu('Hạn chế')
    bc.doan('Do phạm vi một đồ án, hệ thống còn các hạn chế sau:')
    bc.gach([
        'Chưa kết nối cổng giám định của Bảo hiểm xã hội: thẻ BHYT được kiểm tra trên bảng giả lập; thanh toán MoMo, '
        'VNPay mới chạy trên môi trường thử (sandbox).',
        'Dữ liệu thử là dữ liệu mô phỏng do em xây dựng; hệ thống chưa chạy tại một phòng khám thật, chưa được kiểm thử '
        'tải.',
        'Chưa có bước bệnh nhân đồng ý cho xử lý dữ liệu cá nhân và chưa có chữ ký số cho hồ sơ bệnh án điện tử như quy '
        'định mới yêu cầu.',
        'Trong mạng nội bộ, người dùng truy cập qua HTTP; Apache chưa đặt header HSTS và Content-Security-Policy.',
        'Kho kiến thức của trợ lý chưa được bác sĩ duyệt; câu trả lời của mô hình vẫn có thể sai với câu '
        'hỏi ngoài bộ thử; câu cần mô hình mất 3 – 11 giây.',
        'Bước trả tiền trên ứng dụng MoMo chưa được kiểm thử tự động; giao diện chưa thử trên Safari; chưa có ứng dụng '
        'di động riêng.',
    ])
    bc.tieu_de_phu('Hướng phát triển')
    bc.gach([
        'Kết nối cổng giám định BHYT để kiểm tra thẻ và tính mức hưởng bằng dữ liệu thật, gồm cả trường hợp khám trái '
        'tuyến; xem lịch sử khám, hồ sơ bệnh án liên cơ sở qua mã BHYT.',
        'Bổ sung bước đồng ý xử lý dữ liệu cá nhân, chữ ký số cho hồ sơ bệnh án; dùng HTTPS cả trong mạng nội bộ, thêm '
        'HSTS, Content-Security-Policy; chuyển băm mật khẩu sang Argon2id hoặc tăng số vòng PBKDF2.',
        'Chuyển thanh toán trực tuyến sang môi trường chính thức, bổ sung hóa đơn điện tử.',
        'Xây dựng ứng dụng di động cho bệnh nhân; tách các khối chức năng thành dịch vụ triển khai riêng khi số người '
        'dùng tăng.',
        'Triển khai thử tại một phòng khám để thu thập dữ liệu và ý kiến thực tế, mời bác sĩ duyệt kho kiến thức và đánh '
        'giá lại trợ lý sức khỏe.',
    ])


def tai_lieu_tham_khao(bc):
    bc.tieu_de_khong_so('TÀI LIỆU THAM KHẢO')
    bc.tai_lieu([
        'Quốc hội nước CHXHCN Việt Nam, Luật Khám bệnh, chữa bệnh số 15/2023/QH15, 2023.',
        'Bộ Y tế, Thông tư 13/2025/TT-BYT hướng dẫn triển khai hồ sơ bệnh án điện tử, 2025.',
        'BookingCare, Ứng dụng BookingCare trên App Store, https://apps.apple.com/vn/app/id1347700144, truy cập '
        '07/12/2026.',
        'YouMed, Ứng dụng YouMed trên App Store, https://apps.apple.com/app/id1466077723, truy cập 07/12/2026.',
        'OpenEMR Project, OpenEMR Features, https://www.open-emr.org/, truy cập 07/12/2026.',
        'T. Erl, Service-Oriented Architecture: Concepts, Technology, and Design, Prentice Hall, 2005.',
        'VMware Tanzu, Spring Boot Reference Documentation, https://docs.spring.io/spring-boot/',
        'Oracle, MySQL 8.4 Reference Manual, https://dev.mysql.com/doc/refman/8.4/en/',
        'Meta Open Source, React Documentation, https://react.dev/',
        'The Apache Software Foundation, Apache HTTP Server Version 2.4 Documentation, '
        'https://httpd.apache.org/docs/2.4/',
        'Qwen Team, “Qwen2.5 Technical Report”, arXiv:2412.15115, 2024.',
        'J. Chen và cộng sự, “BGE M3-Embedding: Multi-Lingual, Multi-Functionality, Multi-Granularity Text Embeddings'
        ' Through Self-Knowledge Distillation”, arXiv:2402.03216, 2024.',
        'Anthropic, Claude API Documentation – Messages, https://docs.claude.com/en/api/messages, truy cập '
        '07/12/2026.',
        'VNPAY, Tài liệu kỹ thuật tích hợp cổng thanh toán VNPAY, https://sandbox.vnpayment.vn/apis/',
        'Object Management Group, Business Process Model and Notation (BPMN) Version 2.0.2, 2014.',
        'Object Management Group, OMG Unified Modeling Language (UML) Version 2.5.1, 2017.',
        'K. Moriarty, B. Kaliski, A. Rusch, PKCS #5: Password-Based Cryptography Specification Version 2.1, RFC 8018,'
        ' IETF, 2017.',
        'H. Krawczyk, M. Bellare, R. Canetti, HMAC: Keyed-Hashing for Message Authentication, RFC 2104, IETF, 1997.',
        'OWASP Foundation, OWASP Top 10:2021, https://owasp.org/Top10/',
        'Quốc hội nước CHXHCN Việt Nam, Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, 2025.',
        'Chính phủ, Nghị định 356/2025/NĐ-CP quy định chi tiết một số điều và biện pháp thi hành Luật Bảo vệ dữ liệu '
        'cá nhân, 2025.',
        'E. W. Dijkstra, “A note on two problems in connexion with graphs”, Numerische Mathematik, vol. 1, pp. '
        '269–271, 1959.',
        'T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, Introduction to Algorithms, 4th ed., MIT Press, 2022.',
        'P. Lewis và cộng sự, “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, Advances in Neural '
        'Information Processing Systems 33 (NeurIPS), 2020.',
        'Bộ Y tế, Thông tư 06/2026/TT-BYT quy định mã hóa bệnh tật, nguyên nhân tử vong theo ICD-10, 2026.',
        'Quốc hội nước CHXHCN Việt Nam, Luật số 51/2024/QH15 sửa đổi, bổ sung một số điều của Luật Bảo hiểm y tế, '
        '2024.',
        'Chính phủ, Nghị định 188/2025/NĐ-CP quy định chi tiết và hướng dẫn thi hành Luật Bảo hiểm y tế, 2025.',
        'I. Sommerville, Software Engineering, 10th ed., Pearson, 2016.',
        'Chính phủ, Nghị định 161/2026/NĐ-CP quy định mức lương cơ sở, 2026.',
        'OWASP Foundation, Password Storage Cheat Sheet, '
        'https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html, truy cập 07/12/2026.',
    ])
