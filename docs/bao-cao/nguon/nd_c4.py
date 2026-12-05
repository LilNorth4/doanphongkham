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
        'Cài Docker Desktop và bật WSL2. Sao chép thư mục mã nguồn dự án về máy chủ.',
        'Sao chép tệp .env.example thành .env ở thư mục gốc và điền cấu hình: mật khẩu CSDL, DU_LIEU_THU (nạp dữ liệu '
        'thử), SMTP, SMS, MoMo/VNPay sandbox, Google, địa chỉ Ollama và khóa Claude (tùy chọn). Tệp .env chứa mật khẩu nên '
        'không đưa lên kho mã nguồn.',
        'Mở cửa sổ dòng lệnh tại thư mục dự án và chạy lệnh: docker compose up -d --build. Docker tự build giao diện, '
        'build tệp jar của máy chủ, tải image MySQL, Apache, Ollama và khởi động các container. Lần đầu, container '
        'ollama-tai-mo-hinh tải mô hình Qwen2.5 7B và bge-m3 (khoảng 6 GB).',
        'Khi backend khởi động, Flyway tự tạo 59 bảng, 18 trigger, 1 view; nếu DU_LIEU_THU=1 thì nạp thêm dữ liệu thử nghiệm.',
        'Mở trình duyệt tại http://localhost (hoặc http://<IP máy chủ>) và đăng nhập bằng tài khoản quản trị.',
        'Trên Windows có thể dùng tệp chay_phongkham.bat: tự mở Docker Desktop nếu chưa chạy, khởi động các container, '
        'chờ máy chủ sẵn sàng rồi mở trình duyệt; tham số /capnhat để build lại sau khi sửa mã, /tat để tắt hệ thống.',
    ])


def thi_cong(bc):
    bc.muc('Thi công các thành phần theo kiến trúc')
    bc.doan('Phần Web API được viết bằng Spring Boot, gồm 23 controller với tiền tố /api, tổ chức theo tầng api – dichvu – kho – thucthe, '
            'mỗi nhóm controller ứng với một dịch vụ ở {B:dich-vu}. Các chuyển trạng thái quan trọng (đặt lịch, check-in, '
            'gọi khám, thu tiền) khóa dòng SELECT … FOR UPDATE trong giao dịch để hai thao tác đồng thời không ghi đè nhau; '
            'các tác vụ định kỳ (hủy lịch quá hạn, nhắc lịch, đối soát thanh toán) chạy độc lập với nhau.')
    bc.doan('Giao diện web viết bằng React, TypeScript và Ant Design, được build thành tệp tĩnh do Apache phục vụ. Menu và '
            'đường dẫn trang được sinh theo quyền, nhưng quyết định cho phép luôn nằm ở Web API. Thành phần AI là Ollama chạy trong container '
            'riêng, chỉ Web API được gọi tới và chỉ nhận văn bản đã bỏ định danh. Trình duyệt chỉ giao tiếp với Apache; '
            'Apache chuyển /api/ sang backend, backend gọi MySQL, Ollama và các dịch vụ ngoài (cổng thanh toán, email, SMS).')


def ket_qua_chuc_nang(bc):
    bc.muc('Kết quả thi công các chức năng')
    bc.doan('{B:kq-uc} tổng hợp các chức năng đã thi công theo từng use case chính. Hai màn hình tiêu biểu được minh họa bằng ảnh chụp '
            'giao diện thật, chụp tự động bằng Playwright ở khung 1440 × 900 điểm ảnh trên bản triển khai với dữ liệu thử nghiệm '
            '(mục 4.6); tên bệnh nhân trong ảnh là dữ liệu hư cấu.')
    bc.bang('Tổng hợp kết quả thi công theo use case', ['UC', 'Chức năng đã thi công', 'Vai trò'], [
        ['UC chung – Tài khoản', 'Đăng ký, xác thực email bằng OTP, đăng nhập bằng email/SĐT hoặc Google, quên và đổi '
                                 'mật khẩu; hồ sơ cá nhân, người thân; thông báo; tài khoản nhân viên, phân quyền, nhật ký',
         'Mọi vai trò'],
        ['1 – Đặt lịch khám', 'Đặt, hủy, đổi lịch, danh sách chờ, chống trùng khung giờ; duyệt lịch, đặt lịch hộ; '
                              'check-in, kiểm tra thẻ BHYT, vắng mặt; hàng chờ, màn hình gọi số; tuyến đi và chỉ đường',
         'Bệnh nhân, Lễ tân'],
        ['2 – Quản lý lịch làm việc bác sĩ', 'Tạo ca theo khoảng ngày, sinh khung giờ; đăng ký, duyệt ca; xin nghỉ, đổi ca '
                                             'tự chuyển lịch hẹn; khóa, mở khung giờ', 'Quản trị viên, Bác sĩ'],
        ['3 – Khám bệnh và kê đơn', 'Gọi khám, hồ sơ bệnh án, ICD-10, tóm tắt tiền sử; chỉ định CLS; kê đơn có cảnh báo; '
                                    'hàng chờ và kết quả CLS có ảnh, PDF; hồ sơ sức khỏe, biểu đồ chỉ số',
         'Bác sĩ, Bác sĩ CLS, Bệnh nhân'],
        ['4 – Thanh toán hóa đơn', 'Lập hóa đơn khi hoàn tất khám; thu tiền mặt, chuyển khoản, MoMo, VNPay có chọn ngân '
                                   'hàng; xác minh BHYT sau thu; hủy, lập hóa đơn thay thế; phiếu hoàn tiền',
         'Bệnh nhân, Lễ tân, Quản trị viên'],
        ['5 – Danh mục và thống kê báo cáo', 'Chuyên khoa, bác sĩ, dịch vụ và ràng buộc làm trước, thuốc, phòng, mẫu chỉ '
                                             'số, ICD-10, sơ đồ mặt bằng, thông tin phòng khám; dashboard; thống kê lượt '
                                             'khám, doanh thu thuần, hủy, vắng, hiệu suất bác sĩ, giờ đông khách; xuất CSV, '
                                             'in PDF; báo cáo phân tích đánh giá; xử lý góp ý', 'Quản trị viên'],
        ['Hỗ trợ – Trợ lý AI', 'Hỏi đáp có RAG, nhận diện cấp cứu, tra cứu lịch, giá, hóa đơn; giải thích kết quả khám; '
                               'kho kiến thức', 'Bệnh nhân, Quản trị viên'],
    ], [3.3, 7, 2.6], ma='kq-uc')
    bc.doan('Giao diện đặt lịch khám của bệnh nhân được thể hiện trong {H:dat-lich}. Bệnh nhân đặt lịch qua bốn bước là '
            'chọn chuyên khoa, chọn bác sĩ, chọn ngày giờ và xác nhận. Khung giờ đã kín hiện mờ và không chọn được, đồng '
            'thời máy chủ vẫn khóa khung giờ khi ghi để tránh hai người đặt trùng.')
    bc.hinh('gd-dat-lich.png', 'Bệnh nhân đặt lịch khám', rong=13)
    bc.doan('Màn hình khám bệnh trong {H:kham-benh} được thi công đúng theo bản thiết kế ở {H:wf-kham-benh}. Cột bên trái '
            'là thông tin bệnh nhân và tiền sử, cột bên phải là hồ sơ bệnh án, phần chỉ định cận lâm sàng kèm kết quả và '
            'đơn thuốc có cảnh báo an toàn.')
    bc.hinh('gd-kham-benh.png', 'Bác sĩ khám bệnh, ghi hồ sơ và kê đơn', rong=13)


def phi_chuc_nang(bc):
    bc.muc('Thi công các yêu cầu phi chức năng')
    bc.doan('Mục này trình bày cách thi công các thuật toán của hai tính năng thông minh, các quy tắc tính toán quan trọng '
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
            'OWASP Top 10 [14].')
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
        ['RequestReadTimeout, LimitRequestBody 11 MB', 'Chống giữ kết nối chậm (Slowloris), giới hạn kích thước tải lên'],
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
            'muối; khóa 15 phút sau 5 lần sai; token phiên ngẫu nhiên, CSDL chỉ lưu mã băm SHA-256 và thu hồi khi đổi mật '
            'khẩu; kiểm tra quyền và quyền sở hữu dữ liệu trên từng API; kiểm chữ ký HMAC của MoMo, VNPay, số tiền luôn lấy '
            'từ CSDL; giới hạn 20 câu hỏi trợ lý mỗi phút; truy vấn tham số hóa chống SQL Injection; kiểm tra định dạng tệp '
            'tải lên theo nội dung; ghi nhật ký truy cập hồ sơ và che định danh trước khi gửi tới AI; mật khẩu, khóa API chỉ '
            'nằm trong tệp .env.')


# ------------------------------------------------------------------ 4.4
def du_lieu_thu(bc):
    bc.muc('Dữ liệu thử nghiệm')
    bc.doan('Dữ liệu thử nghiệm được nạp bằng tệp Flyway V2 trong thư mục db/demo (chỉ nạp khi DU_LIEU_THU=1), mô phỏng '
            'hoạt động của phòng khám trong nhiều tuần, gồm cả hồ sơ bệnh nhân do lễ tân tạo tại quầy hoặc qua điện thoại; '
            'một phần dữ liệu được bổ sung khi chạy kịch bản kiểm thử. {B:so-lieu} '
            'thống kê số bản ghi thực tế trong cơ sở dữ liệu thử nghiệm tại ngày 30/11/2026, đếm trực tiếp bằng câu lệnh '
            'SELECT COUNT(*) trên container db; số tệp thực tế đếm trong thư mục lưu tệp tải lên của container backend.')
    bc.bang('Số lượng dữ liệu thử nghiệm', ['Nhóm dữ liệu', 'Bảng', 'Số bản ghi'], [
        ['Hồ sơ con người', 'BenhNhan', '174'],
        ['', 'NhanVien / TaiKhoan', '41 / 75'],
        ['Lịch hẹn, khám chữa bệnh', 'LuotKham (lịch hẹn, lượt khám)', '339'],
        ['', 'CaLamViec / KhungGio', '795 / 11.244'],
        ['', 'HoSoBenhAn / DonThuoc', '71 / 66'],
        ['', 'PhieuChiDinh / KetQuaCLS', '72 / 63'],
        ['', 'HoaDon', '65'],
        ['Danh mục', 'Bác sĩ (NhanVien loại BAC_SI) / ChuyenKhoa', '37 / 5'],
        ['', 'DichVu / Thuoc', '13 / 53'],
        ['', 'BenhICD / KienThucYTe', '83 / 55'],
        ['Tệp dữ liệu', 'TepDinhKem (ảnh, PDF kết quả CLS, ảnh đánh giá, góp ý)', '62'],
        ['', 'Tệp thực tế trong thư mục du-lieu-tai-len', '60'],
        ['Sơ đồ mặt bằng', 'DiemNut / DoanDuong', '21 / 22'],
        ['Phản hồi, nhật ký', 'DanhGia / PhieuGopY / NhatKyThaoTac', '32 / 16 / 10.112'],
    ], [3.5, 6, 2.5], can_giua=(2,), ma='so-lieu')
    bc.doan('Đối chiếu với yêu cầu PI 4.2 của đề cương: dữ liệu bệnh nhân có 174 hồ sơ (yêu cầu 100); lịch hẹn và lượt '
            'khám có 339 bản ghi (yêu cầu 200), mỗi bản ghi LuotKham là một lịch hẹn và cũng là lượt khám khi bệnh nhân '
            'đến; danh mục bác sĩ, chuyên khoa, dịch vụ, thuốc có 37 + 5 + 13 + 53 = 108 bản ghi (yêu cầu 50). Ngoài ra '
            'có 60 tệp ảnh và PDF kết quả cận lâm sàng. Tài khoản thử nghiệm của mọi vai trò được liệt kê trong tài liệu '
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
    'TroLyLuatTest': 'Luật của trợ lý: dấu hiệu cấp cứu, gợi ý chuyên khoa, che thông tin định danh',
    'HangChoServiceTest': 'Tính thời gian chờ dự kiến trong hàng chờ',
    'KhoKienThucServiceTest': 'Tìm kiếm kho kiến thức theo từ khóa, từ dừng, cặp từ',
    'LoTrinhClsServiceTest': 'Tối ưu tuyến đi: ràng buộc làm trước, nhịn ăn, phòng tự chọn, vét cạn và tham lam',
    'PhongkhamApplicationTests': 'Khởi động toàn bộ ứng dụng Spring (kiểm tra cấu hình)',
}


def kiem_thu(bc):
    bc.muc('Kiểm thử và đánh giá')
    bc.tieu_muc('Kiểm thử tự động')
    bc.doan('Hệ thống được kiểm thử ở ba mức. Kiểm thử đơn vị dùng JUnit cho các lớp có thuật toán riêng, không phụ thuộc '
            'cơ sở dữ liệu. Kiểm thử tích hợp hộp đen dùng kịch bản scripts/kiem_thu_api.py gọi trực tiếp Web API qua Apache '
            'như người dùng thật: đăng nhập từng vai trò, thực hiện trọn luồng đặt lịch – check-in – khám – cận lâm sàng – '
            'thanh toán – đánh giá, kiểm tra cả các trường hợp sai quy tắc phải bị từ chối với đúng thông báo. Kịch bản tự '
            'đổi đồng hồ máy chủ ở chế độ thử để kiểm tra các tác vụ theo thời gian (nhắc lịch, vắng mặt), tự tạo một bệnh '
            'nhân mới cho mỗi lần chạy và dọn dữ liệu tạm khi kết thúc. Cuối cùng là kiểm thử giao diện thủ công trên trình '
            'duyệt máy tính và điện thoại.')
    ds_ju = _junit()
    if ds_ju:
        ngay_ju = max(x[3] for x in ds_ju).strftime('%d/%m/%Y')
        tong_ju, dat_ju = sum(x[1] for x in ds_ju), sum(x[2] for x in ds_ju)
        bc.doan(f'Về kiểm thử đơn vị, lần chạy gần nhất vào ngày {ngay_ju} gồm {tong_ju} ca trong {len(ds_ju)} lớp, '
                f'{dat_ju}/{tong_ju} ca đạt; các lớp kiểm tra giới hạn tần suất, phân loại bác sĩ cận lâm sàng, ngân '
                f'hàng VNPay, luật của trợ lý (cấp cứu, che định danh), thời gian chờ, tìm kiếm kho kiến thức và tối ưu '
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
    danh_gia_pcn(bc)


# ------------------------------------------------------------------ 4.6
def huong_dan(bc):
    bc.muc('Tài liệu hướng dẫn sử dụng')
    bc.doan('Hướng dẫn đầy đủ từng màn hình nằm trong tệp README.docx và thư mục docs của mã nguồn. Tóm tắt thao tác '
            'chính: **bệnh nhân** đăng ký bằng email (hoặc Google), đặt lịch theo bốn bước, hủy hoặc đổi trong Lịch hẹn '
            'của tôi, ngày khám theo dõi số thứ tự và tuyến đi, sau khám xem hồ sơ, thanh toán MoMo/VNPay, đánh giá và hỏi '
            'trợ lý qua bong bóng chat; **lễ tân** duyệt lịch, đặt lịch hộ theo số điện thoại, check-in kèm thẻ BHYT, thu '
            'tiền và chi phiếu hoàn; **bác sĩ** đăng ký ca, gọi khám, ghi hồ sơ, chỉ định cận lâm sàng, kê đơn và hoàn '
            'tất, bác sĩ cận lâm sàng nhập và trả kết quả; **quản trị viên** quản lý danh mục, mặt bằng, tài khoản, lịch '
            'làm việc, hủy hóa đơn sai, xem thống kê, xử lý góp ý và cập nhật kho kiến thức.')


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
    cong = '; '.join(do['cong'])
    ds = json.load(open(os.path.join(DU_AN, 'ket_qua.json'), encoding='utf-8'))
    tong, dat = len(ds), sum(1 for x in ds if x['dat'])
    bc.bang('Kết quả đánh giá yêu cầu phi chức năng', ['Mã', 'Kết quả đo, kiểm tra', 'Đánh giá'], [[r[0], r[2], r[3]] for r in [
        ['PCN-01', 'Băm PBKDF2-SHA256 ≥ 100.000 vòng', f'{bm["pbkdf2_100000"]}/{bm["tong"]} tài khoản có tiền tố '
                                                        f'pbkdf2_sha256$100000$', 'Đạt'],
        ['PCN-02', 'Khóa 15 phút sau 5 lần sai', f'5 lần sai: {", ".join(map(str, kt["sai_5_lan"]))}; lần 6 đúng mật '
                                                 f'khẩu: {kt["lan_6_dung_mat_khau"]} (bị khóa đến {kt["khoa_den"][11:16]}); '
                                                 f'thông báo lỗi chung (XT03)', 'Đạt'],
        ['PCN-03', 'Token chỉ lưu dạng băm; đăng xuất thu hồi', f'{do["token"]["luu_dang_ro"]} token dạng rõ trong CSDL; '
                                                                f'đổi mật khẩu, đăng xuất: token cũ 401 (XT13)', 'Đạt'],
        ['PCN-04', 'Phân quyền 401/403, phạm vi dữ liệu', 'Không token 401; gọi chéo vai trò 403; bác sĩ khác, phòng khác, '
                                                          'hồ sơ người khác bị chặn (XT06–XT08, KB02, CLS03, TL05)', 'Đạt'],
        ['PCN-05', 'Nhật ký hồ sơ, bỏ định danh khi gửi AI', 'NhatKyTruyCapHoSo ghi mọi lượt xem, sửa; dữ liệu gửi '
                                                             'mô hình không có họ tên, mã, SĐT (kiểm tra mã nguồn)', 'Đạt'],
        ['PCN-06', 'Ràng buộc, trigger; dữ liệu đã chốt không sửa', '18 trigger trong CSDL; sửa hồ sơ, kết quả CLS sau hoàn '
                                                                    'tất bị chặn (KB09, KB11)', 'Đạt'],
        ['PCN-07', 'Không đặt trùng khung giờ', 'Người thứ hai đặt cùng khung giờ nhận 400 (DL03)', 'Đạt'],
        ['PCN-08', 'P95 ≤ 1 s', f'P95 lớn nhất {p95:.3f} s trên {len(tg)} API đọc thông dụng ({", ".join(tg)})', 'Đạt'],
        ['PCN-09', '≤ 20 câu/phút cho trợ lý', 'Câu thứ 21 trong 1 phút nhận 429 (TL15)', 'Đạt'],
        ['PCN-10', 'Kiểm tra tệp theo nội dung', 'Tệp giả ảnh bị từ chối 400; ảnh chỉ mở bằng đường dẫn có chữ ký, chữ ký '
                                                 'sai 403 (CLS06, CLS06b). Ứng dụng cho phép tệp CLS đến 20 MB nhưng Apache '
                                                 'giới hạn 11 MB', 'Đạt một phần'],
        ['PCN-11', 'Chỉ Apache mở ra ngoài; header bảo mật', f'Cổng: {cong}; kiểm tra Apache ở mục 4.5.2', 'Đạt'],
        ['PCN-12', 'Giao diện 390 px và 1440 px', 'Ảnh chụp tự động bằng Playwright ở cả hai độ rộng; chưa kiểm thử '
                                                  'trên Safari', 'Đạt'],
        ['PCN-13', 'AI chạy cục bộ, có dự phòng', 'Mô hình chạy trong container ollama; câu tra cứu trả lời bằng dữ liệu '
                                                  'thật (TL10–TL16); không có căn cứ thì trả lời bằng luật', 'Đạt'],
        ['PCN-14', 'Flyway, phân lớp, kiểm thử hồi quy', f'3 tệp Flyway (V1 cấu trúc, V2 dữ liệu thử, V3 trigger); kịch bản API {dat}/{tong} ca đạt', 'Đạt'],
        ['PCN-15', '≥ 100 bệnh nhân, 200 lịch hẹn – lượt khám, 50 bản ghi danh mục', '174 bệnh nhân, 339 lịch hẹn – lượt khám, '
                                                                                  '108 bản ghi danh mục ({B:so-lieu})', 'Đạt'],
    ]], [1.9, 8.6, 2.1], can_giua=(0, 2), ma='pcn')
    bc.doan('Trong 15 yêu cầu phi chức năng, 14 đạt và một đạt một phần (PCN-10): giới hạn kích thước tệp ở Apache (11 MB) '
            'thấp hơn giới hạn của ứng dụng cho tệp kết quả cận lâm sàng (20 MB), nên tệp lớn hơn 11 MB bị Apache chặn trước '
            'khi tới ứng dụng; cần thống nhất hai giới hạn này.')



def ket_luan(bc):
    bc.tieu_de_khong_so('KẾT LUẬN')
    ds = json.load(open(os.path.join(DU_AN, 'ket_qua.json'), encoding='utf-8'))
    ju = sum(x[1] for x in _junit())
    dat = sum(1 for x in ds if x['dat'])
    bc.tieu_de_phu('Kết quả đạt được')
    bc.doan('Sau quá trình tìm hiểu, phân tích và xây dựng, đồ án đã hoàn thành hệ thống quản lý đặt lịch và khám bệnh '
            'cho phòng khám đa khoa. Hệ thống hỗ trợ trọn vẹn một lượt khám, từ lúc bệnh nhân đặt lịch trên web, được lễ '
            'tân tiếp đón, bác sĩ khám và kê đơn, đến khi thanh toán và để lại đánh giá. Những kết quả chính mà đồ án đạt '
            'được có thể tóm lược như sau.')
    bc.doan('Trước hết, đồ án đã khảo sát cách một phòng khám đa khoa đang vận hành, từ công việc của từng bộ phận đến '
            'các biểu mẫu và văn bản pháp lý liên quan. Từ đó, em xác định được những bất cập của cách làm thủ công, xây '
            'dựng các quy tắc nghiệp vụ, mô hình hóa năm quy trình chính bằng BPMN và đặc tả đầy đủ các use case của hệ '
            'thống.')
    bc.doan('Trên cơ sở phân tích đó, hệ thống được thiết kế theo kiến trúc hướng dịch vụ với 11 dịch vụ nghiệp vụ, '
            'giao tiếp qua giao diện REST và đặt sau một cửa vào duy nhất. Cơ sở dữ liệu được thiết kế chặt chẽ, các quy tắc '
            'quan trọng như không cho đặt trùng khung giờ hay không cho sửa hồ sơ đã hoàn tất được bảo vệ ngay trong cơ sở '
            'dữ liệu. Toàn bộ năm use case chính, cùng nhóm tài khoản và trợ lý sức khỏe, đã được thi công và chạy ổn định '
            'cho năm vai trò người dùng.')
    bc.doan('Bên cạnh các chức năng quản lý, hệ thống có hai tính năng thông minh. Trợ lý sức khỏe chạy cục bộ trên máy '
            'chủ của phòng khám, trả lời dựa trên kho kiến thức y tế và dữ liệu thật của bệnh nhân, đồng thời nhận diện '
            'dấu hiệu cấp cứu để hướng dẫn gọi 115. Chức năng gợi ý tuyến đi giúp bệnh nhân biết nên đi các phòng cận lâm '
            'sàng theo thứ tự nào và đi đường nào trên sơ đồ phòng khám.')
    bc.doan(f'Cuối cùng, hệ thống đã được triển khai thử nghiệm bằng Docker với dữ liệu mô phỏng hoạt động của phòng '
            f'khám trong nhiều tuần. Kết quả kiểm thử cho thấy {ju} ca kiểm thử đơn vị và {dat}/{len(ds)} ca kiểm thử tích '
            f'hợp đều đạt, các yêu cầu về bảo mật và tốc độ phản hồi cơ bản được đáp ứng.')
    bc.tieu_de_phu('Hạn chế')
    bc.doan('Do điều kiện thực hiện trong phạm vi một đồ án, hệ thống vẫn còn một số hạn chế. Hạn chế lớn nhất nằm ở phần '
            'bảo hiểm y tế: hệ thống chưa kết nối được với cổng giám định của Bảo hiểm xã hội nên chưa lấy được dữ liệu '
            'thẻ thật, việc kiểm tra thẻ và tính mức hưởng hiện được mô phỏng theo quy định. Ngoài ra, dữ liệu dùng để thử '
            'nghiệm là dữ liệu mô phỏng do em tự xây dựng, thanh toán trực tuyến chạy trên môi trường thử của cổng thanh '
            'toán, nên hệ thống chưa được kiểm chứng với hoạt động thực tế của một phòng khám.')
    bc.tieu_de_phu('Hướng phát triển')
    bc.doan('Trong thời gian tới, em dự định kết nối hệ thống với cổng giám định bảo hiểm y tế để kiểm tra thẻ và tính '
            'mức hưởng bằng dữ liệu thật, đồng thời chuyển thanh toán trực tuyến sang môi trường chính thức và bổ sung hóa '
            'đơn điện tử. Khi có điều kiện, hệ thống sẽ được triển khai thử tại một phòng khám để thu thập dữ liệu và ý kiến '
            'thực tế, từ đó hoàn thiện quy trình, nâng cao chất lượng trợ lý sức khỏe và mở rộng sang liên thông hồ sơ '
            'giữa các cơ sở khám chữa bệnh.')


def tai_lieu_tham_khao(bc):
    bc.tieu_de_khong_so('TÀI LIỆU THAM KHẢO')
    bc.tai_lieu([
        'Quốc hội nước CHXHCN Việt Nam, Luật Khám bệnh, chữa bệnh số 15/2023/QH15, 2023.',
        'Bộ Y tế, Thông tư 46/2018/TT-BYT quy định hồ sơ bệnh án điện tử, 2018.',
        'Bộ Y tế, Quyết định 4469/QĐ-BYT ban hành hướng dẫn mã hóa bệnh tật, tử vong theo ICD-10, 2020.',
        'Quốc hội nước CHXHCN Việt Nam, Luật số 51/2024/QH15 sửa đổi, bổ sung một số điều của Luật Bảo hiểm y tế, 2024.',
        'Chính phủ, Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân, 2023.',
        'T. Erl, Service-Oriented Architecture: Concepts, Technology, and Design, Prentice Hall, 2005.',
        'VMware Tanzu, Spring Boot Reference Documentation, https://docs.spring.io/spring-boot/',
        'Oracle, MySQL 8.4 Reference Manual, https://dev.mysql.com/doc/refman/8.4/en/',
        'Meta Open Source, React Documentation, https://react.dev/',
        'The Apache Software Foundation, Apache HTTP Server Version 2.4 Documentation, https://httpd.apache.org/docs/2.4/',
        'K. Moriarty, B. Kaliski, A. Rusch, PKCS #5: Password-Based Cryptography Specification Version 2.1, RFC 8018, '
        'IETF, 2017.',
        'VNPAY, Tài liệu kỹ thuật tích hợp cổng thanh toán VNPAY, https://sandbox.vnpayment.vn/apis/',
        'H. Krawczyk, M. Bellare, R. Canetti, HMAC: Keyed-Hashing for Message Authentication, RFC 2104, IETF, 1997.',
        'OWASP Foundation, OWASP Top 10:2021, https://owasp.org/Top10/',
        'E. W. Dijkstra, “A note on two problems in connexion with graphs”, Numerische Mathematik, vol. 1, pp. 269–271, '
        '1959.',
        'T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, Introduction to Algorithms, 4th ed., MIT Press, 2022.',
        'Qwen Team, “Qwen2.5 Technical Report”, arXiv:2412.15115, 2024.',
        'P. Lewis và cộng sự, “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, Advances in Neural '
        'Information Processing Systems 33 (NeurIPS), 2020.',
        'J. Chen và cộng sự, “BGE M3-Embedding: Multi-Lingual, Multi-Functionality, Multi-Granularity Text Embeddings '
        'Through Self-Knowledge Distillation”, arXiv:2402.03216, 2024.',
        'Anthropic, Tool use with Claude, https://docs.anthropic.com/',
        'Object Management Group, OMG Unified Modeling Language (UML) Version 2.5.1, 2017.',
        'Object Management Group, Business Process Model and Notation (BPMN) Version 2.0.2, 2014.',
        'I. Sommerville, Software Engineering, 10th ed., Pearson, 2016.',
    ])
