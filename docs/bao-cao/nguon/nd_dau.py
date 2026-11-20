"""Bìa, lời cảm ơn, mở đầu."""

TEN_DE_TAI = 'Phát triển hệ thống quản lý đặt lịch và khám bệnh cho bệnh nhân tại phòng khám đa khoa'


def bia_loi_cam_on(bc):
    bc.bia_va_loi_cam_on({
        'ho_ten': 'Nguyễn Việt Bắc',
        'thay_bia': {
            'BÁO CÁO DỰ ÁN': 'ĐỒ ÁN TỐT NGHIỆP',
            'HỌC PHẦN HỌC MÁY': 'NGÀNH CÔNG NGHỆ THÔNG TIN',
            'Tìm hiểu mô hình YOLOv8 và ứng dụng trong bài toán phát hiện đồ vật trong gia đình': TEN_DE_TAI,
            'Tên nhóm:': 'Lớp:',
            'NHÓM 02': 'CNTT K22A CN',
            'Phạm Quang Duy (#)': 'Nguyễn Việt Bắc',
            'Nguyễn Việt Bắc': 'MSSV: DTC235200060',
            'Ninh Xuân Chiến': None,
            'TS. Ngô Hữu Huy': 'TS. Hà Thị Thanh',
        },
    }, {
        'doan': [
            'Lời đầu tiên, em xin gửi lời biết ơn sâu sắc đến TS. Hà Thị Thanh, giảng viên Bộ môn Khoa học máy tính, '
            'người đã tận tình hướng dẫn, góp ý và định hướng cho em trong suốt quá trình thực hiện đồ án tốt nghiệp.',
            'Em xin chân thành cảm ơn các thầy cô giáo Khoa Công nghệ Thông tin, Trường Đại học Công nghệ Thông tin và '
            'Truyền thông – Đại học Thái Nguyên đã truyền đạt cho em những kiến thức nền tảng về phân tích, thiết kế và '
            'phát triển phần mềm trong những năm học vừa qua. Đó là cơ sở để em hoàn thành đề tài này.',
            'Em cũng xin cảm ơn gia đình và bạn bè đã luôn động viên, hỗ trợ em trong quá trình học tập. Do thời gian '
            'và kinh nghiệm còn hạn chế, đồ án không tránh khỏi thiếu sót; em rất mong nhận được ý kiến đóng góp của '
            'các thầy cô để sản phẩm được hoàn thiện hơn.',
        ],
        'ngay': 'Thái Nguyên, ngày …… tháng …… năm 2026',
    })


def mo_dau(bc):
    bc.tieu_de_khong_so('MỞ ĐẦU')
    bc.doan('**1. Lý do chọn đề tài.** Tại nhiều phòng khám đa khoa tư nhân hiện nay, việc đặt lịch khám vẫn chủ yếu '
            'qua điện thoại hoặc bệnh nhân đến trực tiếp lấy số. Lễ tân ghi lịch vào sổ hoặc bảng tính, bác sĩ ghi hồ '
            'sơ bệnh án trên giấy, phiếu chỉ định cận lâm sàng và hóa đơn được chuyển tay giữa các bộ phận. Cách làm '
            'này dẫn tới tình trạng bệnh nhân phải chờ lâu vào giờ cao điểm, dễ trùng lịch, khó tra cứu lại lịch sử khám '
            'và gần như không có số liệu để quản lý điều hành. Trong khi đó, Luật Khám bệnh, chữa bệnh năm 2023 [1] và '
            'Thông tư 46/2018/TT-BYT [2] đã đặt ra lộ trình triển khai hồ sơ bệnh án điện tử, còn người bệnh ngày càng quen '
            'với việc đặt dịch vụ trực tuyến. Vì vậy, em chọn đề tài **“' + TEN_DE_TAI + '”** nhằm số hóa toàn bộ '
            'quy trình từ đặt lịch, tiếp đón, khám bệnh, cận lâm sàng đến thanh toán và thống kê.')
    bc.doan('**2. Mục tiêu của đề tài.** Nghiên cứu quy trình nghiệp vụ thực tế tại phòng khám đa khoa; phân tích, thiết '
            'kế và xây dựng hệ thống phần mềm gồm thành phần máy chủ cung cấp Web API và ứng dụng web cho bốn nhóm người '
            'dùng là bệnh nhân, lễ tân, bác sĩ (khám bệnh và cận lâm sàng) và quản trị viên. Hệ thống cần hỗ trợ bệnh '
            'nhân đặt lịch theo khung giờ; hỗ trợ bác sĩ quản lý ca làm việc, khám bệnh, kê đơn, lưu hồ sơ bệnh án điện '
            'tử; cung cấp cho quản trị viên công cụ quản lý danh mục, phân quyền và thống kê lượt khám, doanh thu; đồng '
            'thời tích hợp một trợ lý AI dạng chatbot hỗ trợ bệnh nhân. Sản phẩm phải ổn định, bảo mật thông tin y tế và '
            'được triển khai thử nghiệm trên máy chủ Apache.')
    bc.doan('**3. Đối tượng và phạm vi nghiên cứu.** Đối tượng là quy trình đặt lịch và khám bệnh ngoại trú của một '
            'phòng khám đa khoa có các chuyên khoa Nội tổng quát, Nhi, Tai Mũi Họng, Da liễu, Tiêu hóa và các phòng cận '
            'lâm sàng (xét nghiệm, X-quang, siêu âm, nội soi). Phạm vi đồ án gồm: quản lý tài khoản và phân quyền, danh '
            'mục, lịch làm việc, đặt lịch, tiếp đón và hàng chờ, khám bệnh, cận lâm sàng, thanh toán (tiền mặt, ví MoMo, '
            'cổng VNPay ở môi trường thử nghiệm), hồ sơ sức khỏe cá nhân, đánh giá – góp ý, thống kê và trợ lý AI. Kết '
            'nối với cổng giám định BHYT thật, bệnh án nội trú và quản lý kho dược nằm ngoài phạm vi.')
    bc.doan('**4. Phương pháp thực hiện.** Đề tài kết hợp phương pháp khảo sát (tìm hiểu quy trình, biểu mẫu tại phòng '
            'khám), phương pháp phân tích – thiết kế hướng đối tượng với ngôn ngữ UML và ký pháp BPMN, phương pháp phát '
            'triển lặp theo từng gói chức năng, và phương pháp kiểm thử hồi quy bằng kịch bản tự động gọi trực tiếp Web '
            'API sau mỗi lần thay đổi mã nguồn.')
    bc.doan('**5. Bố cục báo cáo.** Ngoài phần mở đầu và kết luận, báo cáo gồm bốn chương. Chương 1 trình bày cơ sở lý '
            'thuyết và các công nghệ chính sử dụng trong đồ án. Chương 2 trình bày kết quả khảo sát và phân tích hệ '
            'thống: quy trình nghiệp vụ, yêu cầu chức năng, phi chức năng, sơ đồ và đặc tả use case. Chương 3 trình bày '
            'thiết kế hệ thống: kiến trúc phần mềm, cấu trúc dữ liệu, các luồng xử lý chính và giao diện. Chương 4 trình '
            'bày việc triển khai: cài đặt, cấu hình bảo mật, dữ liệu thử nghiệm, kết quả kiểm thử và hướng dẫn sử dụng.')
