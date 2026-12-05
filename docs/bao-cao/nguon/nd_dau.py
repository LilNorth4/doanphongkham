"""Bìa, lời cam đoan, lời cảm ơn, danh mục từ viết tắt, mở đầu."""

TEN_DE_TAI = 'Phát triển hệ thống quản lý đặt lịch và khám bệnh cho bệnh nhân tại phòng khám đa khoa'
HO_TEN = 'Nguyễn Việt Bắc'
NAM = '2026'


def bia_loi_cam_on(bc):
    bc.bia_va_loi_cam_on({
        'ho_ten': HO_TEN,
        'thay_bia': {
            'BÁO CÁO DỰ ÁN': 'ĐỒ ÁN TỐT NGHIỆP',
            'HỌC PHẦN HỌC MÁY': 'NGÀNH CÔNG NGHỆ THÔNG TIN',
            'Tìm hiểu mô hình YOLOv8 và ứng dụng trong bài toán phát hiện đồ vật trong gia đình': TEN_DE_TAI,
            'Tên nhóm:': 'Lớp:',
            'NHÓM 02': 'CNTT K22A CN',
            'Phạm Quang Duy (#)': HO_TEN,
            'Nguyễn Việt Bắc': 'MSSV: DTC235200060',
            'Ninh Xuân Chiến': None,
            'TS. Ngô Hữu Huy': 'TS. Hà Thị Thanh',
        },
    }, {
        'doan': [
            'Lời đầu tiên, em xin gửi lời biết ơn sâu sắc đến TS. Hà Thị Thanh, giảng viên Bộ môn Khoa học máy tính, '
            'người đã tận tình hướng dẫn, góp ý về quy trình nghiệp vụ, cách tổ chức hệ thống và cách trình bày báo cáo '
            'trong suốt quá trình thực hiện đồ án tốt nghiệp.',
            'Em xin chân thành cảm ơn Ban Giám hiệu Trường Đại học Công nghệ Thông tin và Truyền thông – Đại học Thái '
            'Nguyên, các thầy cô Khoa Công nghệ Thông tin đã truyền đạt cho em những kiến thức nền tảng về phân tích, '
            'thiết kế và phát triển phần mềm trong những năm học vừa qua. Đó là cơ sở để em hoàn thành đề tài này.',
            'Em cũng xin cảm ơn gia đình và bạn bè đã luôn động viên, hỗ trợ em trong quá trình học tập. Do thời gian '
            'và kinh nghiệm còn hạn chế, đồ án không tránh khỏi thiếu sót; em rất mong nhận được ý kiến đóng góp của '
            'các thầy cô để sản phẩm được hoàn thiện hơn.',
        ],
        'ngay': 'Thái Nguyên, ngày …… tháng …… năm ' + NAM,
    })
    bc.loi_cam_doan(HO_TEN, NAM)


TU_VIET_TAT = [
    ('API', 'Application Programming Interface – Giao diện lập trình ứng dụng'),
    ('BHYT', 'Bảo hiểm y tế'),
    ('BHXH', 'Bảo hiểm xã hội'),
    ('BPMN', 'Business Process Model and Notation – Ký pháp mô hình hóa quy trình nghiệp vụ'),
    ('CCCD', 'Căn cước công dân'),
    ('CLO', 'Course Learning Outcome – Chuẩn đầu ra học phần'),
    ('CLS', 'Cận lâm sàng (xét nghiệm, chẩn đoán hình ảnh, nội soi)'),
    ('CSDL', 'Cơ sở dữ liệu'),
    ('CSV', 'Comma-Separated Values – Tệp dữ liệu phân tách bằng dấu phẩy'),
    ('ERD', 'Entity Relationship Diagram – Sơ đồ thực thể liên kết'),
    ('GVHD', 'Giáo viên hướng dẫn'),
    ('HMAC', 'Hash-based Message Authentication Code – Mã xác thực thông điệp dựa trên hàm băm'),
    ('HSBA', 'Hồ sơ bệnh án'),
    ('HTTP', 'Hypertext Transfer Protocol – Giao thức truyền siêu văn bản'),
    ('ICD-10', 'International Classification of Diseases, 10th revision – Bảng phân loại quốc tế bệnh tật'),
    ('IPN', 'Instant Payment Notification – Cổng thanh toán báo kết quả trực tiếp tới máy chủ'),
    ('JPA', 'Jakarta Persistence API – Đặc tả ánh xạ đối tượng – quan hệ của Java'),
    ('JSON', 'JavaScript Object Notation – Định dạng trao đổi dữ liệu dạng văn bản'),
    ('LLM', 'Large Language Model – Mô hình ngôn ngữ lớn'),
    ('MH', 'Màn hình (mã màn hình trong thiết kế giao diện)'),
    ('ORM', 'Object-Relational Mapping – Ánh xạ đối tượng – quan hệ'),
    ('OTP', 'One-Time Password – Mật khẩu dùng một lần'),
    ('P50, P95', 'Phân vị thứ 50, thứ 95 của thời gian phản hồi'),
    ('PBKDF2', 'Password-Based Key Derivation Function 2 – Hàm dẫn xuất khóa từ mật khẩu'),
    ('PI', 'Performance Indicator – Chỉ số đánh giá năng lực'),
    ('QR', 'Quick Response code – Mã vạch hai chiều'),
    ('RAG', 'Retrieval-Augmented Generation – Sinh câu trả lời có truy xuất tài liệu'),
    ('RBAC', 'Role-Based Access Control – Kiểm soát truy cập theo vai trò'),
    ('REST', 'Representational State Transfer – Kiểu kiến trúc cho dịch vụ Web'),
    ('SMS', 'Short Message Service – Tin nhắn ngắn'),
    ('SOA', 'Service-Oriented Architecture – Kiến trúc hướng dịch vụ'),
    ('SQL', 'Structured Query Language – Ngôn ngữ truy vấn có cấu trúc'),
    ('UC', 'Use Case – Ca sử dụng'),
    ('UML', 'Unified Modeling Language – Ngôn ngữ mô hình hóa thống nhất'),
]


def mo_dau(bc):
    bc.tieu_de_khong_so('MỞ ĐẦU')
    bc.tieu_de_phu('Lý do chọn đề tài')
    bc.doan('Một lượt khám ở phòng khám đa khoa đi qua nhiều bộ phận nối tiếp nhau: đặt lịch, tiếp đón và kiểm tra thẻ '
            'bảo hiểm y tế, khám bệnh, làm cận lâm sàng ở các phòng khác nhau, đọc kết quả, kê đơn rồi thanh toán. Mỗi '
            'bước sinh ra một chứng từ, và kết quả của bước trước là điều kiện để bước sau bắt đầu. Khi các bước này chủ '
            'yếu dựa vào điện thoại, sổ sách và giấy tờ chuyển tay, bệnh nhân không biết khung giờ nào còn trống hay mình '
            'còn phải chờ bao lâu, bác sĩ khó xem lại tiền sử và dị ứng, còn ban quản lý không có số liệu tức thời để điều '
            'hành.')
    bc.doan('Trong khi đó, Luật Khám bệnh, chữa bệnh năm 2023 [1] và Thông tư 46/2018/TT-BYT [2] đã đặt ra lộ trình '
            'triển khai hồ sơ bệnh án điện tử; người bệnh cũng ngày càng quen với việc đặt dịch vụ và thanh toán trực '
            'tuyến. Từ những lý do trên, em chọn đề tài **“' + TEN_DE_TAI + '”**. Hệ thống số hóa toàn bộ lượt khám '
            'trên một nền tảng chung, đồng thời bổ sung hai tính năng hỗ trợ: gợi ý tuyến đi giữa các phòng cận lâm sàng '
            'và trợ lý sức khỏe AI chạy ngay trên máy chủ của phòng khám.')
    bc.tieu_de_phu('Mục tiêu nghiên cứu')
    bc.doan('Đề tài hướng tới bốn mục tiêu, cụ thể hóa từ mục 5 của đề cương đã được phê duyệt:')
    bc.so_thu_tu([
        'Khảo sát, phân tích quy trình đặt lịch và khám bệnh ngoại trú tại phòng khám đa khoa, từ khâu lập lịch làm '
        'việc, đặt lịch, tiếp đón, khám và cận lâm sàng đến thanh toán, thống kê.',
        'Thiết kế và xây dựng hệ thống theo kiến trúc hướng dịch vụ (SOA), gồm Web API và ứng dụng Web cho bệnh nhân, '
        'lễ tân, bác sĩ, bác sĩ cận lâm sàng và quản trị viên.',
        'Tích hợp tính năng thông minh: trợ lý sức khỏe dạng chatbot dùng mô hình ngôn ngữ lớn kết hợp truy xuất tài '
        'liệu (RAG), và gợi ý thứ tự đi các phòng cận lâm sàng có chỉ đường trên sơ đồ mặt bằng.',
        'Triển khai thử nghiệm trên máy chủ Apache có cấu hình bảo mật, tạo dữ liệu thử nghiệm đủ số lượng và đánh giá '
        'kết quả bằng kiểm thử tự động và đo các yêu cầu phi chức năng.',
    ])
    bc.tieu_de_phu('Đối tượng và phạm vi nghiên cứu')
    bc.doan('Đối tượng nghiên cứu là quy trình khám bệnh ngoại trú của một phòng khám đa khoa có năm chuyên khoa (Nội tổng '
            'quát, Nhi, Tai Mũi Họng, Da liễu, Tiêu hóa) và bốn loại phòng cận lâm sàng (xét nghiệm, X-quang, siêu âm, '
            'nội soi), với năm nhóm người dùng: bệnh nhân, lễ tân, bác sĩ khám bệnh, bác sĩ cận lâm sàng và quản trị viên. '
            'Phạm vi nghiên cứu gồm:')
    bc.gach([
        'Nghiệp vụ: tài khoản và phân quyền, danh mục, lịch làm việc, đặt lịch, tiếp đón và hàng chờ, khám bệnh, cận lâm '
        'sàng kèm gợi ý tuyến đi, thanh toán và hoàn tiền, hồ sơ sức khỏe cá nhân, đánh giá – góp ý, thống kê.',
        'Thanh toán trực tuyến: ví MoMo và cổng VNPay ở môi trường thử nghiệm (sandbox); kiểm tra thẻ BHYT được mô phỏng '
        'bằng dữ liệu, chưa kết nối cổng giám định thật của Bảo hiểm xã hội.',
        'Trợ lý AI: hỏi đáp sức khỏe, tra cứu lịch hẹn, lịch trống, giá và hóa đơn, giải thích kết quả khám; trợ lý chỉ '
        'mang tính tham khảo, không chẩn đoán thay bác sĩ.',
        'Nền tảng và dữ liệu thử nghiệm: ứng dụng Web chạy trên máy tính và trình duyệt điện thoại, triển khai bằng '
        'Docker sau Apache; tối thiểu 100 hồ sơ bệnh nhân, 200 bản ghi lịch hẹn và lượt khám, 50 bản ghi danh mục bác '
        'sĩ, chuyên khoa, dịch vụ, thuốc.',
    ])
    bc.doan('Bệnh án nội trú, quản lý kho dược và liên thông dữ liệu với cơ sở y tế khác nằm ngoài phạm vi đề tài.')
    bc.tieu_de_phu('Các điều chỉnh so với đề cương')
    bc.doan('Một số nội dung của đề cương được điều chỉnh cho khớp với bài toán thực tế của phòng khám:')
    bc.gach([
        'Thành phần client (PI 3.2, 4.1): mục tiêu của đề cương nhắc tới ứng dụng Web và Mobile; hệ thống dùng một ứng '
        'dụng Web đáp ứng (responsive) cho mọi vai trò, bệnh nhân dùng trực tiếp trên trình duyệt điện thoại mà không '
        'cần cài đặt, đúng yêu cầu chi tiết của PI 3.2.',
        'Thiết kế giao diện (PI 2.3): bản thiết kế khung (wireframe) của các màn hình chính được vẽ bằng draw.io – công '
        'cụ thiết kế tương đương Figma – trước khi dựng bằng các thành phần Ant Design.',
    ])
    bc.tieu_de_phu('Phương pháp nghiên cứu')
    bc.doan('Khảo sát trình tự công việc của từng bộ phận, biểu mẫu đang dùng, văn bản quy định và hệ thống tương tự; mô '
            'hình hóa quy trình bằng BPMN và thiết kế bằng UML, sơ đồ sinh bằng script để luôn khớp mã nguồn; phát triển '
            'lặp theo từng gói chức năng (Spring Boot, React, MySQL, Ollama) và đóng gói bằng Docker Compose sau Apache; '
            'kiểm thử đơn vị các thuật toán, kiểm thử hồi quy tự động qua Web API và đo các yêu cầu phi chức năng.')
    bc.doan('Đồ án được thực hiện trong 10 tuần (28/9/2026 – 7/12/2026) theo tiến độ trong đề cương.')
    bc.tieu_de_phu('Cấu trúc báo cáo')
    bc.doan('Ngoài Mở đầu, Kết luận và Tài liệu tham khảo, báo cáo gồm bốn chương: **Chương 1** giới thiệu tổng quan, phân tích bài toán, giải pháp đề xuất và cơ sở lý thuyết; '
            '**Chương 2** khảo sát, mô hình hóa quy trình, xác định yêu cầu và đặc tả use case; **Chương 3** thiết kế lớp '
            'thực thể, cơ sở dữ liệu, kiến trúc SOA, phân tích chi tiết từng chức năng bằng sơ đồ tuần tự và giao diện; **Chương 4** trình bày cài đặt, kết quả thi công, bảo vệ '
            'hệ thống, dữ liệu thử nghiệm, kiểm thử và hướng dẫn sử dụng.')
