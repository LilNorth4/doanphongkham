"""Chương 1. Cơ sở lý thuyết – trình bày ngắn gọn các công nghệ chính và nền tảng của hai tính năng thông minh."""


def viet(bc):
    bc.chuong_moi('Tổng quan và cơ sở lý thuyết')
    tong_quan(bc)
    phan_tich_bai_toan(bc)
    giai_phap(bc)
    bc.muc('Cơ sở lý thuyết')
    soa_rest(bc)
    cong_nghe(bc)
    bao_mat(bc)
    do_thi(bc)
    tri_tue_nhan_tao(bc)


def tong_quan(bc):
    bc.muc('Tổng quan bài toán')
    bc.doan('Tại phòng khám đa khoa, một lượt khám ngoại trú đi qua nhiều bộ phận nối tiếp nhau: đặt lịch, tiếp đón, '
            'khám bệnh, làm xét nghiệm hoặc chẩn đoán hình ảnh, kê đơn và thanh toán. Ở nhiều phòng khám, các bước này '
            'vẫn làm bằng điện thoại, sổ sách và giấy tờ chuyển tay. Bệnh nhân không biết giờ nào còn trống, đến nơi phải '
            'chờ lâu và tự hỏi đường đến các phòng; bác sĩ khó xem lại tiền sử, dị ứng; thu ngân tính tiền bảo hiểm bằng '
            'tay dễ sai; quản lý không có số liệu kịp thời để điều hành.')
    bc.doan('Các ứng dụng đặt lịch trên thị trường thường chỉ giải quyết khâu hẹn giờ, còn phần mềm quản lý phòng khám '
            'thương mại thì chi phí cao và ít hỗ trợ bệnh nhân tự phục vụ. Vì vậy cần một hệ thống quản lý trọn một lượt '
            'khám, từ lúc bệnh nhân đặt lịch đến khi thanh toán, trên cùng một nền tảng cho cả bệnh nhân và nhân viên.')


def phan_tich_bai_toan(bc):
    bc.muc('Phân tích bài toán và yêu cầu hệ thống')
    bc.doan('Bài toán đặt ra là xây dựng hệ thống web giúp phòng khám quản lý lịch làm việc của bác sĩ, cho bệnh nhân '
            'đặt lịch trực tuyến và số hóa toàn bộ lượt khám. Hệ thống phục vụ năm nhóm người dùng: bệnh nhân, lễ tân, '
            'bác sĩ khám bệnh, bác sĩ cận lâm sàng và quản trị viên.')
    bc.doan('Dữ liệu đầu vào của hệ thống gồm lịch làm việc của bác sĩ, thông tin bệnh nhân và thẻ bảo hiểm y tế, yêu cầu '
            'đặt lịch, nội dung khám (sinh hiệu, chẩn đoán, chỉ định, đơn thuốc), kết quả cận lâm sàng và các khoản thanh '
            'toán. Kết quả mà hệ thống tạo ra là lịch hẹn đã xác nhận, số thứ tự và thời gian chờ dự kiến, hồ sơ bệnh án điện tử, đơn '
            'thuốc, hóa đơn đã trừ phần bảo hiểm và các báo cáo thống kê.')
    bc.doan('Để giải quyết bài toán, hệ thống phải đáp ứng các yêu cầu chính:')
    bc.gach([
        'Không để hai người đặt trùng một khung giờ; lịch hẹn tự hủy hoặc chuyển khi bác sĩ nghỉ.',
        'Xếp hàng chờ, báo thời gian chờ và gợi ý thứ tự đi các phòng cận lâm sàng sao cho xong sớm nhất.',
        'Hỗ trợ bác sĩ ghi hồ sơ, cảnh báo khi kê thuốc bệnh nhân bị dị ứng; hồ sơ đã hoàn tất không được sửa.',
        'Tự tính tiền và phần bảo hiểm chi trả, cho thanh toán tại quầy hoặc trực tuyến.',
        'Cung cấp thống kê kịp thời cho quản lý và trợ lý AI trả lời câu hỏi sức khỏe của bệnh nhân.',
    ])
    bc.doan('Ngoài ra hệ thống phải bảo vệ dữ liệu sức khỏe (chỉ người có quyền mới xem được, mọi lượt xem đều được ghi '
            'lại), chạy được trên một máy chủ của phòng khám và dùng được trên cả điện thoại lẫn máy tính.')


def giai_phap(bc):
    bc.muc('Giải pháp đề xuất')
    bc.doan('Đồ án đề xuất xây dựng hệ thống theo kiến trúc hướng dịch vụ gồm ba phần: máy chủ xử lý nghiệp vụ (Web API), '
            'ứng dụng web dùng chung cho mọi vai trò và cơ sở dữ liệu MySQL. Một lượt khám được xử lý theo trình tự:')
    bc.so_thu_tu([
        'Quản trị viên lập lịch làm việc, hệ thống tự sinh các khung giờ khám.',
        'Bệnh nhân chọn bác sĩ, khung giờ và đặt lịch; lễ tân duyệt hoặc đặt lịch hộ.',
        'Khi bệnh nhân đến, lễ tân check-in, kiểm tra thẻ bảo hiểm và cấp số thứ tự.',
        'Bác sĩ khám, chỉ định cận lâm sàng; hệ thống gợi ý thứ tự đi các phòng và chỉ đường.',
        'Bác sĩ xem kết quả, kê đơn có cảnh báo thuốc rồi hoàn tất; hệ thống tự lập hóa đơn.',
        'Bệnh nhân thanh toán tại quầy hoặc qua MoMo, VNPay; sau đó xem hồ sơ, đánh giá và hỏi trợ lý AI.',
    ])
    bc.doan('Hai tính năng thông minh được bổ sung: gợi ý tuyến đi giữa các phòng cận lâm sàng dựa trên thuật toán tìm '
            'đường trên sơ đồ mặt bằng, và trợ lý sức khỏe dùng mô hình ngôn ngữ chạy ngay trên máy chủ của phòng khám. '
            'Cơ sở lý thuyết của các thành phần trên được trình bày ở mục tiếp theo.')


# ------------------------------------------------------------------ 1.1
def soa_rest(bc):
    bc.tieu_muc('Kiến trúc hướng dịch vụ và RESTful API')
    bc.doan('Kiến trúc hướng dịch vụ (SOA) chia phần mềm thành các dịch vụ có ranh giới rõ ràng, mỗi dịch vụ đóng gói một '
            'nhóm nghiệp vụ và chỉ giao tiếp qua hợp đồng tường minh; nhờ liên kết lỏng, bên trong một dịch vụ có thể thay '
            'đổi mà không ảnh hưởng bên gọi [6]. Hợp đồng thường là API theo phong cách REST: mỗi thực thể là một tài '
            'nguyên có URI riêng, phương thức HTTP và mã trạng thái dùng đúng ngữ nghĩa, dữ liệu trao đổi bằng JSON, máy chủ '
            'không giữ trạng thái giữa các yêu cầu. Quyền truy cập được gán theo vai trò (RBAC).')
    bc.doan('Trong đồ án, phần máy chủ được chia thành 11 dịch vụ nghiệp vụ như đặt lịch, khám bệnh, thanh toán, thống '
            'kê. Các dịch vụ chạy chung một tiến trình nhưng tách riêng mã nguồn và quyền truy cập, giao tiếp với giao diện '
            'web qua API dạng REST. Mỗi chức năng được gắn một quyền, và máy chủ luôn kiểm tra quyền của người gọi trước '
            'khi xử lý.')


# ------------------------------------------------------------------ 1.2
def cong_nghe(bc):
    bc.tieu_muc('Các công nghệ xây dựng hệ thống')
    bc.doan('{B:cong-nghe} tóm tắt công nghệ dùng cho từng thành phần. Tiêu chí lựa chọn là đáp ứng đề cương (MySQL, '
            'Apache), ổn định, phổ biến và có thể triển khai toàn bộ trên một máy chủ của phòng khám.')
    bc.bang('Các công nghệ sử dụng trong hệ thống', ['Thành phần', 'Công nghệ', 'Vai trò'], [
        ['Backend', 'Java 21, Spring Boot 4.1 [7]', 'REST API, kiểm tra quyền, giao dịch, tác vụ định kỳ'],
        ['Cơ sở dữ liệu', 'MySQL 8.4 [8], Flyway', '59 bảng, 18 trigger; quản lý phiên bản cấu trúc CSDL'],
        ['Client Web', 'React 19, TypeScript, Vite, Ant Design [9]', 'Giao diện một trang cho năm vai trò'],
        ['Máy chủ web', 'Apache HTTP Server 2.4 [10]', 'Phục vụ tệp tĩnh, reverse proxy /api, header bảo mật'],
        ['Trợ lý AI', 'Ollama, Qwen2.5 7B [17], bge-m3 [19], Claude [20]', 'Sinh câu trả lời, tìm tài liệu theo ngữ nghĩa'],
        ['Thanh toán', 'VNPay, MoMo [12]', 'Thanh toán hóa đơn trực tuyến'],
        ['Triển khai', 'Docker Compose', 'Bốn container: db, backend, web, ollama'],
        ['Mô hình hóa', 'BPMN 2.0 [22], UML 2.5 [21], draw.io', 'Sơ đồ quy trình, use case, lớp, tuần tự, triển khai'],
    ], [3.0, 5.4, 6.6], ma='cong-nghe')
    bc.doan('Các sơ đồ được sinh bằng script Python ra tệp draw.io và ảnh PNG, nên lưu được cùng mã nguồn và dựng lại '
            'chính xác khi thay đổi.')


# ------------------------------------------------------------------ 1.3
def bao_mat(bc):
    bc.tieu_muc('Các kỹ thuật bảo mật')
    bc.doan('Mật khẩu được lưu bằng PBKDF2 [11]: lặp HMAC-SHA256 nhiều lần trên mật khẩu kèm muối ngẫu nhiên riêng, khiến '
            'việc dò mật khẩu chậm đi nhiều lần. Thanh toán trực tuyến dùng chữ ký HMAC [13] với khóa bí mật để chống sửa '
            'tham số qua trình duyệt; kết quả chỉ được tin khi đến qua kênh máy chủ – máy chủ (IPN). Các API tốn tài nguyên '
            'được giới hạn tần suất theo cửa sổ trượt. OWASP Top 10 [14] được dùng làm khung đối chiếu khi kiểm tra bảo mật.')
    bc.doan('Hệ thống áp dụng các kỹ thuật trên như sau: mật khẩu được băm bằng PBKDF2-SHA256 với 100.000 vòng lặp, token '
            'phiên chỉ lưu ở dạng băm, giao dịch VNPay và MoMo được ký bằng HMAC, mỗi tài khoản hỏi trợ lý tối đa 20 câu '
            'mỗi phút. Dữ liệu y tế là dữ liệu nhạy cảm theo Nghị định '
            '13/2023/NĐ-CP [5] nên mọi lượt xem, sửa hồ sơ bệnh án đều được ghi nhật ký.')


# ------------------------------------------------------------------ 1.4
def do_thi(bc):
    bc.tieu_muc('Đồ thị và bài toán tìm đường trong phòng khám')
    bc.doan('Mặt bằng phòng khám được biểu diễn thành đồ thị có trọng số G = (V, E, w): đỉnh là cửa phòng, hành lang, cầu '
            'thang; cạnh là đoạn đường đi được; trọng số là thời gian đi. Thuật toán Dijkstra [15] tìm đường ngắn nhất với '
            'độ phức tạp O((|V| + |E|) log |V|). Chọn thứ tự đi nhiều phòng cận lâm sàng là biến thể của bài toán người du '
            'lịch có thêm thời gian chờ và ràng buộc thứ tự (NP-khó): khi số phòng nhỏ có thể duyệt vét cạn kết hợp nhánh '
            'cận, khi lớn thì dùng thuật toán tham lam [16].')
    bc.doan('Sơ đồ mặt bằng của phòng khám trong đồ án gồm 21 điểm nút và 22 đoạn đường trên hai tầng. Vì một bệnh nhân hiếm '
            'khi phải đi quá tám phòng, hệ thống dùng phương pháp nhánh cận để tìm thứ tự tốt nhất và chỉ chuyển sang '
            'thuật toán tham lam khi số phòng lớn hơn.')


# ------------------------------------------------------------------ 1.5
def tri_tue_nhan_tao(bc):
    bc.tieu_muc('Mô hình ngôn ngữ lớn và truy xuất tài liệu')
    bc.doan('Mô hình ngôn ngữ lớn (LLM) sinh câu trả lời bằng ngôn ngữ tự nhiên nhưng có thể “bịa” khi thiếu căn cứ. Kỹ '
            'thuật RAG [18] tìm các đoạn tài liệu liên quan (so khớp véc-tơ nhúng bằng độ tương đồng cosin) rồi đưa kèm câu '
            'hỏi để mô hình trả lời dựa trên tài liệu. Kỹ thuật gọi công cụ (tool use) [20] cho phép mô hình yêu cầu ứng dụng '
            'chạy một hàm tra cứu dữ liệu thật, ứng dụng quyết định hàm nào được gọi.')
    bc.doan('Trợ lý sức khỏe trong đồ án dùng mô hình Qwen2.5 7B chạy ngay trên máy chủ và mô hình nhúng bge-m3 cho kho 55 bài '
            'kiến thức y tế; thông tin '
            'định danh được che trước khi gửi mô hình; dấu hiệu cấp cứu luôn kiểm tra bằng bộ luật; khi mô hình không phản '
            'hồi, trợ lý trả lời bằng luật.')
