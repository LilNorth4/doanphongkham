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
    bc.doan('Một lượt khám ngoại trú đi qua nhiều bộ phận nối tiếp nhau (đặt lịch, tiếp đón, khám, cận lâm sàng, kê đơn, '
            'thanh toán); khi các bước này làm bằng điện thoại và giấy tờ, bệnh nhân phải chờ lâu, bác sĩ khó xem tiền sử, '
            'thu ngân dễ tính sai tiền bảo hiểm và quản lý thiếu số liệu.')
    bc.doan('Hiện đã có một số hệ thống giải quyết từng phần của bài toán. BookingCare [3] và YouMed [4] là nền tảng '
            'đặt khám trực tuyến phổ biến ở Việt Nam: người dùng tìm bác sĩ, cơ sở y tế theo chuyên khoa và đặt lịch qua '
            'web hoặc ứng dụng di động; YouMed còn cho trả phí trực tuyến và xem kết quả, toa thuốc ở các cơ sở có liên '
            'kết. Đây là nền tảng trung gian kết nối nhiều cơ sở, phần nghiệp vụ bên trong phòng khám do phần mềm riêng '
            'của cơ sở đảm nhận. OpenEMR [5] là phần mềm mã nguồn mở quản lý hồ sơ sức khỏe điện tử và phòng khám, có '
            'lịch hẹn, cổng bệnh nhân, kê đơn điện tử và thanh toán bảo hiểm, nhưng được xây dựng cho quy trình và bảo hiểm '
            'của Mỹ. {B:he-thong-lien-quan} so sánh các hệ thống này với hệ thống của đồ án ở những chức năng chính.')
    bc.bang('So sánh với các hệ thống liên quan', ['Chức năng', 'BookingCare', 'YouMed', 'OpenEMR', 'Đồ án'], [
        ['Đặt lịch trực tuyến', 'Có', 'Có', 'Có (cổng bệnh nhân)', 'Có'],
        ['Tiếp đón, hàng chờ, khám, kê đơn tại phòng khám', 'Không', 'Không (do phần mềm của cơ sở)', 'Có', 'Có'],
        ['Thanh toán trực tuyến', 'Không nêu', 'Có', 'Có', 'Có (MoMo, VNPay)'],
        ['Tính bảo hiểm y tế Việt Nam', 'Không', 'Không nêu', 'Không (bảo hiểm Mỹ)', 'Có (mô phỏng thẻ)'],
        ['Chỉ đường giữa các phòng cận lâm sàng', 'Không nêu', 'Không nêu', 'Không nêu', 'Có'],
        ['Trợ lý AI cho bệnh nhân', 'Có', 'Không nêu', 'Không nêu', 'Có (chạy trên máy chủ)'],
    ], [4.6, 2.3, 2.6, 2.6, 2.9], ma='he-thong-lien-quan')
    bc.doan('Bảng chỉ ghi các chức năng mà trang giới thiệu chính thức của từng hệ thống có nêu tại thời điểm tra cứu; '
            '“Không nêu” nghĩa là không tìm thấy thông tin, không khẳng định hệ thống đó không có. Từ so sánh trên, đồ án '
            'hướng tới một hệ thống quản lý trọn một lượt khám, từ lúc bệnh nhân đặt lịch đến khi thanh toán, trên cùng '
            'một nền tảng cho cả bệnh nhân và nhân viên của một phòng khám, theo quy định khám bệnh và bảo hiểm y tế của '
            'Việt Nam.')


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
            'đường trên sơ đồ mặt bằng, và trợ lý sức khỏe dùng mô hình ngôn ngữ chạy ngay trên máy chủ của phòng khám, '
            'không gửi câu hỏi hay hồ sơ của bệnh nhân ra dịch vụ bên ngoài. '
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
            'kê. Mỗi dịch vụ có một nhóm API REST riêng làm hợp đồng với bên gọi và có quyền truy cập riêng; ứng dụng web '
            'chỉ gọi dịch vụ qua các API này. Mỗi chức năng được gắn một quyền, và máy chủ luôn kiểm tra quyền của người '
            'gọi trước khi xử lý.')
    bc.doan('Cần nói rõ mức áp dụng SOA của đồ án. Các tiêu chí đạt được là: chia dịch vụ theo nghiệp vụ, hợp đồng '
            'tường minh bằng REST/JSON, liên kết lỏng giữa giao diện và máy chủ, các dịch vụ bên ngoài (MoMo, VNPay, '
            'email, SMS, mô hình AI) được bọc sau một lớp riêng nên thay được nhà cung cấp mà không sửa nghiệp vụ. Phần '
            'chưa đạt là các dịch vụ chạy chung một tiến trình Spring Boot, dùng chung một cơ sở dữ liệu và gọi nhau '
            'trực tiếp trong cùng một giao dịch, nên không triển khai hay mở rộng riêng từng dịch vụ được. Nói cách khác, '
            'hệ thống là một khối thống nhất chia mô-đun theo dịch vụ (modular monolith). Cách làm này được chọn vì phòng '
            'khám chỉ có một máy chủ, và các thao tác như hoàn tất khám rồi lập hóa đơn cần nằm trong một giao dịch để '
            'không lệch dữ liệu; tách thành các dịch vụ chạy riêng là hướng phát triển khi quy mô lớn hơn.')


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
        ['Trợ lý AI', 'Ollama, Qwen2.5 7B [11], bge-m3 [12]', 'Sinh câu trả lời, tìm tài liệu theo ngữ nghĩa'],
        ['Phân tích đánh giá', 'Claude [13] (tùy chọn), Qwen2.5 7B', 'Phân loại cảm xúc, chủ đề của đánh giá, góp ý'],
        ['Thanh toán', 'VNPay, MoMo [14]', 'Thanh toán hóa đơn trực tuyến'],
        ['Triển khai', 'Docker Compose', 'Bốn container: db, backend, web, ollama'],
        ['Mô hình hóa', 'BPMN 2.0 [15], UML 2.5 [16], draw.io', 'Sơ đồ quy trình, use case, lớp, tuần tự, triển khai'],
    ], [3.0, 5.4, 6.6], ma='cong-nghe')
    bc.doan('Các sơ đồ được sinh bằng script Python ra tệp draw.io và ảnh PNG, nên lưu được cùng mã nguồn và dựng lại '
            'chính xác khi thay đổi. Spring Boot được chọn thay Node.js, Django vì giao dịch và khóa dòng hợp với nghiệp vụ nhiều '
            'ràng buộc; Qwen2.5 7B và bge-m3 được chọn vì hỗ trợ tiếng Việt [11], [12] và vừa card đồ họa 6 GB.')


# ------------------------------------------------------------------ 1.3
def bao_mat(bc):
    bc.tieu_muc('Các kỹ thuật bảo mật')
    bc.doan('Mật khẩu được lưu bằng PBKDF2 [17]: lặp HMAC-SHA256 nhiều lần trên mật khẩu kèm muối ngẫu nhiên riêng, khiến '
            'việc dò mật khẩu chậm đi nhiều lần. Thanh toán trực tuyến dùng chữ ký HMAC [18] với khóa bí mật để chống sửa '
            'tham số qua trình duyệt; kết quả chỉ được tin khi đến qua kênh máy chủ – máy chủ (IPN). Các API tốn tài nguyên '
            'được giới hạn tần suất theo cửa sổ trượt. Danh sách OWASP Top 10 [19] được dùng làm khung đối chiếu khi '
            'kiểm tra bảo mật.')
    bc.doan('Theo Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 [20] và Nghị định 356/2025/NĐ-CP [21], dữ liệu sức khỏe là '
            'dữ liệu cá nhân nhạy cảm; cách hệ thống áp dụng các kỹ thuật trên được trình bày ở mục 4.5.')


# ------------------------------------------------------------------ 1.4
def do_thi(bc):
    bc.tieu_muc('Đồ thị và bài toán tìm đường trong phòng khám')
    bc.doan('Mặt bằng phòng khám được biểu diễn thành đồ thị có trọng số G = (V, E, w): đỉnh là cửa phòng, hành lang, cầu '
            'thang; cạnh là đoạn đường đi được; trọng số là thời gian đi. Thuật toán Dijkstra [22] tìm đường ngắn nhất với '
            'độ phức tạp O((|V| + |E|) log |V|) khi dùng hàng đợi ưu tiên. Chọn thứ tự đi nhiều phòng cận lâm sàng là biến thể của bài toán người du '
            'lịch có thêm thời gian chờ và ràng buộc thứ tự (NP-khó): khi số phòng nhỏ có thể duyệt vét cạn kết hợp nhánh '
            'cận, khi lớn thì dùng thuật toán tham lam [23]; cách áp dụng ở mục 4.4.')


# ------------------------------------------------------------------ 1.5
def tri_tue_nhan_tao(bc):
    bc.tieu_muc('Mô hình ngôn ngữ lớn và truy xuất tài liệu')
    bc.doan('Mô hình ngôn ngữ lớn (LLM) sinh câu trả lời bằng ngôn ngữ tự nhiên nhưng có thể sinh thông tin không có căn '
            'cứ (hiện tượng ảo giác – hallucination). Kỹ thuật RAG [24] tìm các đoạn tài liệu liên quan (so khớp véc-tơ '
            'nhúng bằng độ tương đồng cosin) rồi đưa kèm câu hỏi để mô hình trả lời dựa trên tài liệu. '
            'Đồ án dùng Qwen2.5 7B [11] chạy qua Ollama và mô hình nhúng bge-m3 [12] trên máy chủ (mục 3.4).')

