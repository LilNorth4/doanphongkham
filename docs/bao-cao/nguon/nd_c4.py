"""Chương 4. Triển khai (PI 4.1, 4.2), Kết luận, Tài liệu tham khảo."""
import collections
import datetime
import json
import os
import re

DU_AN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def viet(bc):
    bc.chuong_moi('Triển khai')
    bc.doan('Chương này trình bày môi trường và cách cài đặt hệ thống, cấu hình bảo mật trên máy chủ Apache, dữ liệu '
            'thử nghiệm, kết quả kiểm thử và hướng dẫn sử dụng cho từng nhóm người dùng.')
    moi_truong(bc)
    cai_dat(bc)
    bao_mat(bc)
    du_lieu_thu(bc)
    kiem_thu(bc)
    huong_dan(bc)


# ------------------------------------------------------------------ 4.1
def moi_truong(bc):
    bc.muc('Môi trường triển khai')
    bc.doan('Hệ thống được triển khai trên một máy chủ Windows chạy Docker Desktop. Toàn bộ thành phần chạy trong bốn '
            'container do Docker Compose quản lý; người dùng trong mạng nội bộ truy cập qua địa chỉ IP của máy chủ, '
            'người dùng từ Internet truy cập qua tên miền được Cloudflare Tunnel chuyển về máy chủ với kết nối HTTPS '
            '(Hình 4.1). Cơ sở dữ liệu chỉ mở cổng cho chính máy chủ (127.0.0.1:3307), không mở ra mạng ngoài.')
    bc.hinh('sd-trien-khai.png', 'Sơ đồ triển khai UML của hệ thống')
    bc.bang('Các container của hệ thống', ['Container', 'Image', 'Cổng', 'Vai trò'], [
        ['web', 'httpd:2.4-alpine (+ giao diện build bằng node:22)', '80', 'Apache: giao diện, reverse proxy /api, bảo mật'],
        ['backend', 'eclipse-temurin:21-jre (+ build bằng maven:3.9)', '8080 (nội bộ)', 'Spring Boot REST API'],
        ['db', 'mysql:8.4', '127.0.0.1:3307', 'Cơ sở dữ liệu, volume db_data'],
        ['ollama', 'ollama/ollama:0.12.6', '127.0.0.1:11434', 'Chạy mô hình Qwen2.5 7B và bge-m3 (GPU NVIDIA)'],
    ], [2, 5, 2.5, 5])
    bc.bang('Yêu cầu phần cứng, phần mềm', ['Thành phần', 'Yêu cầu'], [
        ['Máy chủ', 'CPU 4 nhân trở lên, RAM 16 GB, ổ trống 20 GB; card NVIDIA (khuyến nghị) để trợ lý AI trả lời nhanh'],
        ['Hệ điều hành', 'Windows 10/11 có WSL2 hoặc Linux'],
        ['Phần mềm', 'Docker Desktop (Docker Engine, Docker Compose)'],
        ['Máy người dùng', 'Trình duyệt Chrome, Edge, Firefox, Safari bản mới trên máy tính hoặc điện thoại'],
    ], [3, 9])


# ------------------------------------------------------------------ 4.2
def cai_dat(bc):
    bc.muc('Cài đặt hệ thống')
    bc.tieu_muc('Các bước cài đặt')
    bc.so_thu_tu([
        'Cài Docker Desktop và bật WSL2. Sao chép thư mục mã nguồn dự án về máy chủ.',
        'Sao chép tệp .env.example thành .env ở thư mục gốc và điền các giá trị cấu hình (Bảng 4.3). Tệp .env chứa mật '
        'khẩu nên không đưa lên kho mã nguồn.',
        'Mở cửa sổ dòng lệnh tại thư mục dự án và chạy lệnh: docker compose up -d --build. Docker tự build giao diện, '
        'build tệp jar của máy chủ, tải image MySQL, Apache, Ollama và khởi động các container. Lần đầu, container '
        'ollama-tai-mo-hinh tải mô hình Qwen2.5 7B và bge-m3 (khoảng 6 GB).',
        'Khi backend khởi động, Flyway tự tạo 59 bảng, 18 trigger; nếu DU_LIEU_THU=1 thì nạp thêm dữ liệu thử nghiệm.',
        'Mở trình duyệt tại http://localhost (hoặc http://<IP máy chủ>) và đăng nhập bằng tài khoản quản trị.',
        'Trên Windows có thể dùng tệp chay_phongkham.bat: tự mở Docker Desktop nếu chưa chạy, khởi động các container, '
        'chờ máy chủ sẵn sàng rồi mở trình duyệt; tham số /capnhat để build lại sau khi sửa mã, /tat để tắt hệ thống.',
    ])
    bc.tieu_muc('Cấu hình biến môi trường')
    bc.bang('Các biến môi trường chính', ['Biến', 'Ý nghĩa'], [
        ['DB_NAME, DB_PASSWORD', 'Tên và mật khẩu cơ sở dữ liệu MySQL'],
        ['DU_LIEU_THU', '1: nạp dữ liệu thử nghiệm khi tạo CSDL lần đầu'],
        ['CHE_DO_THU', '1: bật hộp thư giả lập (xem mã OTP), cho phép đổi giờ máy chủ để kiểm thử'],
        ['DIA_CHI_WEB', 'Địa chỉ công khai của web, dùng cho liên kết trong email và đường quay về sau thanh toán'],
        ['SMTP_HOST, SMTP_USER, SMTP_PASSWORD', 'Máy chủ gửi email thật; để trống thì email nằm trong hàng chờ'],
        ['SMS_NHA_CUNG_CAP, SMS_API_KEY', 'Nhà cung cấp SMS (eSMS, SpeedSMS) để gửi OTP, nhắc lịch'],
        ['MOMO_*, VNPAY_*', 'Thông tin kết nối ví MoMo và cổng VNPay (môi trường sandbox)'],
        ['GOOGLE_CLIENT_ID', 'Bật đăng nhập bằng Google'],
        ['LLM_URL, LLM_MODEL, LLM_NHUNG', 'Địa chỉ Ollama, mô hình trả lời và mô hình nhúng của trợ lý AI'],
        ['ANTHROPIC_API_KEY', 'Khóa Claude (tùy chọn) để trợ lý trả lời bằng Claude'],
    ], [4, 8])


# ------------------------------------------------------------------ 4.3
def bao_mat(bc):
    bc.muc('Triển khai máy chủ Apache với cấu hình bảo mật')
    bc.tieu_muc('Cấu hình Apache HTTP Server')
    bc.doan('Container web dùng image chính thức httpd:2.4-alpine. Khi build, Dockerfile bật các mô-đun mod_proxy, '
            'mod_proxy_http, mod_rewrite, mod_headers và nạp tệp cấu hình riêng web/apache/phongkham.conf. Các chỉ thị '
            'chính được tóm tắt trong Bảng 4.4; các chỉ thị bảo mật được chọn để giảm các rủi ro phổ biến theo danh sách '
            'OWASP Top 10.')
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
    ], [5, 7])
    bc.tieu_muc('Kiểm tra cấu hình sau khi triển khai')
    bc.doan('Sau khi triển khai, cấu hình được kiểm tra bằng các yêu cầu HTTP trực tiếp tới máy chủ; kết quả thực tế ghi '
            'trong Bảng 4.5.')
    bc.bang('Kết quả kiểm tra cấu hình Apache', ['Yêu cầu kiểm tra', 'Kết quả mong đợi', 'Kết quả thực tế'], [
        ['GET / – xem tiêu đề phản hồi', 'Server: Apache, không có số phiên bản; có các header bảo mật',
         'Đạt: "Server: Apache", đủ 4 header bảo mật'],
        ['GET /benh-nhan/dat-lich (đường dẫn React)', '200, trả về giao diện', 'Đạt: 200'],
        ['GET /api/danh-muc/chuyen-khoa', '200, dữ liệu từ backend qua proxy', 'Đạt: 200'],
        ['TRACE /', 'Bị từ chối', 'Đạt: 405'],
        ['GET /.env', 'Bị chặn', 'Đạt: 403'],
        ['GET /api/dev/... kèm header CF-Connecting-IP', 'Ẩn với truy cập từ Internet', 'Đạt: 404'],
    ], [5, 4, 4])
    bc.tieu_muc('Các biện pháp bảo mật ở tầng ứng dụng')
    bc.bang('Biện pháp bảo mật ở tầng ứng dụng', ['Rủi ro', 'Biện pháp trong hệ thống'], [
        ['Lộ mật khẩu', 'Băm PBKDF2-SHA256 có muối; mật khẩu tạm buộc đổi khi đăng nhập lần đầu'],
        ['Dò mật khẩu', 'Khóa 15 phút sau 5 lần sai; OTP 6 số hết hạn 5 phút, sai 5 lần thì vô hiệu'],
        ['Chiếm phiên', 'Token ngẫu nhiên, CSDL chỉ lưu mã băm SHA-256; thu hồi phiên khi đổi mật khẩu, khóa tài khoản'],
        ['Truy cập trái phép', 'Kiểm tra quyền trên từng API bằng @CanQuyen; kiểm tra quyền sở hữu hồ sơ (bệnh nhân, phòng phụ trách)'],
        ['SQL Injection', 'Truy vấn tham số hóa qua JPA và JdbcTemplate, không ghép chuỗi đầu vào'],
        ['Tải lên tệp độc hại', 'Kiểm tra định dạng ảnh/PDF bằng nội dung tệp, không tin phần mở rộng; giới hạn kích thước'],
        ['Lộ dữ liệu y tế', 'Ghi nhật ký mọi lượt truy cập hồ sơ; che thông tin định danh trước khi gửi tới AI'],
        ['Lộ cấu hình', 'Mật khẩu, khóa API đặt trong .env, không đưa vào mã nguồn; CSDL không mở ra mạng ngoài'],
    ], [3, 9])


# ------------------------------------------------------------------ 4.4
def du_lieu_thu(bc):
    bc.muc('Dữ liệu thử nghiệm')
    bc.doan('Dữ liệu thử nghiệm được tạo bằng tệp Flyway db/demo/V2__du_lieu_thu.sql (nạp khi DU_LIEU_THU=1) và bổ sung '
            'trong quá trình chạy kịch bản kiểm thử, mô phỏng hoạt động của phòng khám trong nhiều tuần. Bảng 4.7 thống '
            'kê số bản ghi thực tế trong cơ sở dữ liệu thử nghiệm tại ngày 16/11/2026 (đếm trực tiếp bằng câu lệnh '
            'SELECT COUNT(*)).')
    bc.bang('Số lượng dữ liệu thử nghiệm', ['Nhóm dữ liệu', 'Bảng', 'Số bản ghi'], [
        ['Hồ sơ con người', 'BenhNhan', '77'],
        ['', 'NhanVien', '41'],
        ['', 'TaiKhoan', '74'],
        ['Công việc khám chữa bệnh', 'LuotKham (lịch hẹn, lượt khám)', '272'],
        ['', 'CaLamViec', '774'],
        ['', 'KhungGio', '10.866'],
        ['', 'HoSoBenhAn', '67'],
        ['', 'DonThuoc', '62'],
        ['', 'PhieuChiDinh', '68'],
        ['', 'KetQuaCLS', '59'],
        ['', 'HoaDon', '61'],
        ['Tệp dữ liệu', 'TepDinhKem (ảnh, PDF kết quả CLS, ảnh đánh giá, góp ý)', '58'],
        ['', 'Tệp thực tế trong thư mục du-lieu-tai-len', '55'],
        ['Danh mục, tri thức', 'Thuoc / BenhICD / KienThucYTe', '53 / 83 / 127'],
        ['Phản hồi, nhật ký', 'DanhGia / PhieuGopY / NhatKyThaoTac', '30 / 14 / 7.830'],
    ], [3.5, 6, 2.5], can_giua=(2,))
    bc.doan('Đối chiếu với yêu cầu của đề cương: dữ liệu hồ sơ con người gồm 118 bản ghi (77 bệnh nhân và 41 nhân viên, '
            'vượt mức 100); dữ liệu công việc gồm 272 lượt khám và 774 ca làm việc (vượt mức 200); tệp dữ liệu thử nghiệm '
            'gồm 55 tệp ảnh và PDF với 58 bản ghi tệp đính kèm (vượt mức 50). Tài khoản thử nghiệm của mọi vai trò dùng '
            'chung mật khẩu Phongkham123.')


# ------------------------------------------------------------------ 4.5
def kiem_thu(bc):
    bc.muc('Kiểm thử')
    bc.tieu_muc('Phương pháp kiểm thử')
    bc.doan('Hệ thống được kiểm thử ở ba mức. Kiểm thử đơn vị dùng JUnit cho các lớp có thuật toán riêng: phân khoa bác sĩ, '
            'luật của trợ lý sức khỏe, hàng chờ, kho kiến thức và lộ trình cận lâm sàng. Kiểm thử tích hợp hộp đen dùng '
            'kịch bản scripts/kiem_thu_api.py gọi trực tiếp Web API như người dùng thật: đăng nhập từng vai trò, thực hiện '
            'trọn luồng đặt lịch – check-in – khám – cận lâm sàng – thanh toán – đánh giá, kiểm tra cả các trường hợp sai '
            'quy tắc phải bị từ chối với đúng thông báo. Kịch bản tự đổi đồng hồ máy chủ ở chế độ thử để kiểm tra các tác '
            'vụ theo thời gian (nhắc lịch, vắng mặt). Cuối cùng là kiểm thử giao diện thủ công trên trình duyệt máy tính và '
            'điện thoại theo tài liệu hướng dẫn kiểm thử.')
    duong = os.path.join(DU_AN, 'ket_qua.json')
    ds = json.load(open(duong, encoding='utf-8'))
    ngay = datetime.datetime.fromtimestamp(os.path.getmtime(duong)).strftime('%d/%m/%Y')
    nhom = collections.OrderedDict()
    for x in ds:
        nhom.setdefault(x['nhom'], [0, 0])
        nhom[x['nhom']][0] += 1
        nhom[x['nhom']][1] += 1 if x['dat'] else 0
    tong, dat = len(ds), sum(1 for x in ds if x['dat'])
    bc.tieu_muc('Kết quả kiểm thử tự động')
    bc.doan(f'Lần chạy kịch bản kiểm thử ngày {ngay} trên bản triển khai Apache gồm {tong} ca kiểm thử chia thành '
            f'{len(nhom)} nhóm; kết quả {dat}/{tong} ca đạt (Bảng 4.8).')
    dong = []
    for ten, (n, d) in sorted(nhom.items(), key=lambda kv: int(kv[0].split('.')[0])):
        dong.append([ten, str(n), str(d)])
    dong.append(['**Tổng cộng**', f'**{tong}**', f'**{dat}**'])
    bc.bang('Kết quả kiểm thử tự động theo nhóm chức năng', ['Nhóm chức năng', 'Số ca', 'Đạt'], dong, [8, 2, 2],
            can_giua=(1, 2))
    vi_du = [x for x in ds if x['ma'][:2] in ('DL', 'KB', 'TL')][:8] or ds[:8]
    bc.bang('Một số ca kiểm thử tiêu biểu', ['Mã', 'Mô tả', 'Kết quả ghi nhận', 'Đạt'],
            [[x['ma'], re.sub(r'\s*\(BR\d+\)', '', x['mo_ta']), x.get('ghi_chu', '').replace('[', '').replace(']', ''), 'Đạt' if x['dat'] else 'Không'] for x in vi_du],
            [1.3, 4.5, 6, 1.2], can_giua=(0, 3))


# ------------------------------------------------------------------ 4.6
def huong_dan(bc):
    bc.muc('Hướng dẫn sử dụng')
    bc.tieu_muc('Bệnh nhân')
    bc.so_thu_tu([
        'Đăng ký: mở trang chủ, chọn Đăng ký, nhập họ tên, email hoặc số điện thoại, mật khẩu; nhập mã OTP 6 số gửi về '
        'email để kích hoạt tài khoản.',
        'Đặt lịch: chọn Đặt lịch khám → chọn người khám → chuyên khoa → bác sĩ → ngày, khung giờ → nhập lý do → Xác '
        'nhận. Mã lịch hẹn hiện trong Lịch hẹn của tôi.',
        'Hủy, đổi lịch: vào Lịch hẹn của tôi, chọn lịch hẹn, chọn Hủy hoặc Đổi lịch (trước giờ khám ít nhất 4 giờ).',
        'Ngày khám: theo dõi số thứ tự và thời gian chờ dự kiến; xem sơ đồ chỉ đường đến phòng khám, phòng cận lâm sàng.',
        'Sau khám: xem hồ sơ sức khỏe, kết quả xét nghiệm, biểu đồ chỉ số; thanh toán hóa đơn qua MoMo hoặc VNPay trong '
        'mục Hóa đơn; đánh giá dịch vụ, gửi góp ý.',
        'Trợ lý sức khỏe: chọn Hỏi trợ lý sức khỏe, nhập câu hỏi về triệu chứng hoặc kết quả xét nghiệm.',
    ])
    bc.tieu_muc('Lễ tân')
    bc.so_thu_tu([
        'Đặt lịch hộ: chọn Đặt lịch hộ bệnh nhân, tìm hồ sơ theo số điện thoại (chưa có thì tạo mới), chọn khung giờ.',
        'Duyệt lịch: mở Tiếp đón → Lịch hẹn, lọc lịch chờ duyệt, chọn Duyệt hoặc Từ chối (nhập lý do).',
        'Tiếp đón: mở Tiếp đón → Lịch hẹn, tìm theo mã lịch hẹn hoặc tên; nhập thẻ BHYT nếu có, đánh dấu ưu tiên, chọn '
        'Check-in để cấp số thứ tự.',
        'Thu ngân: mở Thu ngân, chọn hóa đơn cần thu, chọn hình thức thanh toán, in hóa đơn.',
        'Màn hình gọi số: mở trên màn hình lớn tại khu chờ để hiển thị và đọc số thứ tự được gọi.',
    ])
    bc.tieu_muc('Bác sĩ')
    bc.so_thu_tu([
        'Lịch làm việc: xem lịch theo tuần, đăng ký ca, gửi yêu cầu xin nghỉ hoặc đổi ca.',
        'Khám bệnh: mở Lịch khám hôm nay, chọn Gọi khám; nhập sinh hiệu, triệu chứng, chẩn đoán ICD-10; chỉ định cận lâm '
        'sàng hoặc kê đơn; chọn Hoàn tất.',
        'Bác sĩ cận lâm sàng: mở Hàng chờ cận lâm sàng, gọi bệnh nhân, Bắt đầu thực hiện, nhập kết quả, tải ảnh/PDF và '
        'Trả kết quả.',
    ])
    bc.tieu_muc('Quản trị viên')
    bc.so_thu_tu([
        'Danh mục: quản lý chuyên khoa, bác sĩ, dịch vụ, thuốc, phòng, mẫu chỉ số, ICD-10, sơ đồ mặt bằng và thông tin '
        'phòng khám.',
        'Tài khoản và phân quyền: tạo tài khoản nhân viên (mật khẩu tạm gửi qua email), khóa/mở, đổi vai trò, bớt quyền '
        'của từng tài khoản; xem nhật ký thao tác.',
        'Lịch làm việc: tạo ca theo khoảng ngày, duyệt đăng ký ca và yêu cầu xin nghỉ, đổi ca.',
        'Thống kê: chọn khoảng thời gian, xem biểu đồ, xuất Excel hoặc in PDF; xem báo cáo phân tích đánh giá; xử lý góp '
        'ý trong 48 giờ.',
        'Trợ lý AI: thêm, sửa bài viết trong Kho kiến thức để trợ lý trả lời chính xác hơn.',
    ])
    bc.hinh('gd-kho-kien-thuc.png', 'Màn hình quản lý kho kiến thức của trợ lý AI', rong=13)


# ------------------------------------------------------------------ kết luận, tài liệu
def ket_luan(bc):
    bc.tieu_de_khong_so('KẾT LUẬN')
    bc.doan('**Kết quả đạt được.** Đồ án đã khảo sát và mô hình hóa 9 quy trình nghiệp vụ của phòng khám đa khoa bằng '
            'BPMN; xác định 23 nhóm yêu cầu chức năng, 11 yêu cầu phi chức năng; xây dựng sơ đồ use case với 15 gói chức '
            'năng, năm use case chính và đặc tả các use case thành phần. Về thiết kế, hệ thống có kiến trúc hướng dịch vụ '
            'với 12 dịch vụ công bố 247 điểm cuối REST API, cơ sở dữ liệu MySQL 59 bảng có 18 trigger bảo vệ quy tắc nghiệp '
            'vụ. Về sản phẩm, hệ thống đã thi công đầy đủ các chức năng chính: đặt lịch theo khung giờ chống trùng, tiếp '
            'đón và hàng chờ có thời gian chờ dự kiến, khám bệnh và hồ sơ bệnh án điện tử, kê đơn có cảnh báo dị ứng, cận '
            'lâm sàng có gợi ý lộ trình và chỉ đường, thanh toán có BHYT và ví điện tử, thống kê báo cáo; tích hợp trợ lý '
            'sức khỏe AI chạy mô hình ngôn ngữ ngay trên máy chủ với kỹ thuật RAG. Hệ thống được triển khai bằng Docker '
            'trên máy chủ Apache có cấu hình bảo mật cơ bản, có dữ liệu thử nghiệm đủ số lượng và vượt qua toàn bộ ca kiểm '
            'thử tự động.')
    bc.doan('**Hạn chế.** Hệ thống chưa có ứng dụng di động riêng, bệnh nhân dùng giao diện web trên trình duyệt điện '
            'thoại. Việc kiểm tra thẻ BHYT mới được mô phỏng, chưa kết nối cổng giám định thật của Bảo hiểm xã hội. Thanh '
            'toán MoMo, VNPay đang chạy ở môi trường thử nghiệm (sandbox). Trợ lý AI dùng mô hình 7B nên chất lượng câu trả '
            'lời phụ thuộc kho kiến thức và cần máy chủ có card đồ họa để phản hồi nhanh. Thiết kế giao diện được làm trực '
            'tiếp dưới dạng nguyên mẫu trên mã nguồn, chưa có bộ bản vẽ trên công cụ thiết kế chuyên dụng.')
    bc.doan('**Hướng phát triển.** Xây dựng ứng dụng di động cho bệnh nhân có thông báo đẩy và check-in bằng mã QR; kết '
            'nối cổng giám định BHYT và hóa đơn điện tử; đưa thanh toán ví điện tử sang môi trường thật; liên thông hồ sơ '
            'sức khỏe giữa các cơ sở; bổ sung chứng chỉ HTTPS trực tiếp trên Apache khi triển khai trên máy chủ riêng; mở '
            'rộng kho kiến thức và đánh giá định lượng độ chính xác của trợ lý AI.')


def tai_lieu_tham_khao(bc):
    bc.tieu_de_khong_so('TÀI LIỆU THAM KHẢO')
    bc.tai_lieu([
        'Quốc hội nước CHXHCN Việt Nam, Luật Khám bệnh, chữa bệnh số 15/2023/QH15, 2023.',
        'Bộ Y tế, Thông tư 46/2018/TT-BYT quy định hồ sơ bệnh án điện tử, 2018.',
        'I. Sommerville, Software Engineering, 10th ed., Pearson, 2016.',
        'T. Erl, Service-Oriented Architecture: Concepts, Technology, and Design, Prentice Hall, 2005.',
        'VMware Tanzu, Spring Boot Reference Documentation, https://docs.spring.io/spring-boot/',
        'Oracle, MySQL 8.4 Reference Manual, https://dev.mysql.com/doc/refman/8.4/en/',
        'Meta Open Source, React Documentation, https://react.dev/',
        'The Apache Software Foundation, Apache HTTP Server Version 2.4 Documentation, https://httpd.apache.org/docs/2.4/',
        'P. Lewis và cộng sự, “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks”, Advances in Neural '
        'Information Processing Systems 33 (NeurIPS), 2020.',
        'Object Management Group, OMG Unified Modeling Language (UML) Version 2.5.1, 2017.',
    ])
