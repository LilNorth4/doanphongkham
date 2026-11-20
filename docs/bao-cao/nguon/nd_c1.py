"""Chương 1. Cơ sở lý thuyết – những công nghệ chính sử dụng trong đồ án."""


def viet(bc):
    bc.chuong_moi('Cơ sở lý thuyết')
    bc.doan('Chương này trình bày tổng quan bài toán quản lý phòng khám và các công nghệ chính được sử dụng để xây '
            'dựng hệ thống: kiến trúc hướng dịch vụ và REST API, nền tảng Spring Boot ở phía máy chủ, hệ quản trị cơ sở '
            'dữ liệu MySQL, thư viện React ở phía giao diện, máy chủ web Apache HTTP Server, nền tảng đóng gói Docker và '
            'kỹ thuật sinh câu trả lời có truy xuất tài liệu (RAG) dùng cho trợ lý AI.')

    bc.muc('Tổng quan bài toán quản lý phòng khám đa khoa')
    bc.tieu_muc('Hoạt động của một phòng khám đa khoa')
    bc.doan('Phòng khám đa khoa là cơ sở khám, chữa bệnh ngoại trú có từ hai chuyên khoa trở lên, thường kèm bộ phận cận '
            'lâm sàng như xét nghiệm và chẩn đoán hình ảnh. Một lượt khám điển hình đi qua nhiều bộ phận: bệnh nhân đặt '
            'lịch hoặc đến trực tiếp, lễ tân tiếp đón và kiểm tra thẻ bảo hiểm y tế (BHYT), bác sĩ khám và có thể chỉ '
            'định cận lâm sàng, bệnh nhân nộp tiền rồi đi làm các dịch vụ, bác sĩ đọc kết quả, kết luận, kê đơn và cuối '
            'cùng bệnh nhân thanh toán. Mỗi bước sinh ra dữ liệu (lịch hẹn, phiếu khám, phiếu chỉ định, kết quả, đơn '
            'thuốc, hóa đơn) cần được lưu trữ, liên kết và bảo mật.')
    bc.tieu_muc('Nhu cầu tin học hóa')
    bc.doan('Khi các bước trên thực hiện thủ công, phòng khám gặp ba vấn đề chính. Thứ nhất, việc phân bổ lịch khám không '
            'đều: giờ cao điểm quá tải, bệnh nhân chờ lâu, trong khi nhiều khung giờ khác bỏ trống. Thứ hai, thông tin '
            'bệnh nhân phân tán trên giấy nên bác sĩ khó xem lại tiền sử, dị ứng và kết quả cũ, dễ dẫn tới kê đơn trùng '
            'hoạt chất hoặc thuốc gây dị ứng. Thứ ba, ban quản lý không có số liệu tức thời về lượt khám, doanh thu, tỉ '
            'lệ hủy lịch hay mức độ hài lòng. Một hệ thống phần mềm quản lý đặt lịch và khám bệnh giải quyết các vấn đề '
            'này bằng cách đưa toàn bộ quy trình lên một cơ sở dữ liệu chung, cho phép mỗi vai trò thao tác trên cùng một '
            'nguồn dữ liệu theo đúng quyền hạn.')
    bc.tieu_muc('Một số hệ thống tương tự')
    bc.doan('Trên thị trường đã có nhiều giải pháp đặt lịch khám trực tuyến như các nền tảng kết nối bệnh nhân với bác sĩ '
            'hoặc các phần mềm quản lý phòng khám thương mại. Các nền tảng đặt lịch trung gian thuận tiện cho bệnh nhân '
            'nhưng không quản lý quy trình khám bên trong phòng khám; ngược lại, phần mềm quản lý phòng khám thương mại '
            'thường đầy đủ nghiệp vụ nhưng chi phí bản quyền cao và ít hỗ trợ bệnh nhân tự phục vụ. Đề tài hướng tới một '
            'hệ thống kết hợp cả hai phía: bệnh nhân tự đặt lịch, theo dõi lượt khám, xem hồ sơ sức khỏe, trong khi nhân '
            'viên phòng khám quản lý trọn vẹn quy trình nội bộ, có thêm trợ lý AI hỗ trợ tư vấn ban đầu.')

    bc.muc('Kiến trúc hướng dịch vụ và REST API')
    bc.tieu_muc('Kiến trúc hướng dịch vụ (SOA)')
    bc.doan('Kiến trúc hướng dịch vụ (Service-Oriented Architecture – SOA) tổ chức phần mềm thành các dịch vụ có ranh '
            'giới rõ ràng, mỗi dịch vụ đảm nhận một nhóm nghiệp vụ và giao tiếp với bên ngoài qua giao diện (interface) '
            'được chuẩn hóa. Các nguyên tắc quan trọng của SOA gồm: hợp đồng dịch vụ chuẩn hóa, liên kết lỏng giữa bên '
            'cung cấp và bên sử dụng dịch vụ, trừu tượng hóa chi tiết cài đặt, khả năng tái sử dụng và khả năng kết hợp '
            'nhiều dịch vụ để thực hiện một quy trình lớn [4]. Nhờ đó, cùng một dịch vụ “Đặt lịch” có thể được dùng bởi '
            'giao diện của bệnh nhân, giao diện của lễ tân hoặc trợ lý AI mà không phải viết lại logic.')
    bc.tieu_muc('Giao thức HTTP và kiểu kiến trúc REST')
    bc.doan('REST (Representational State Transfer) là kiểu kiến trúc cho hệ thống phân tán dựa trên HTTP. Mỗi tài nguyên '
            '(lịch hẹn, hồ sơ, hóa đơn…) được định danh bằng một URI; thao tác trên tài nguyên được biểu diễn bằng các '
            'phương thức HTTP như GET (đọc), POST (tạo hoặc thực hiện hành động), PUT (cập nhật), DELETE (xóa); dữ liệu '
            'trao đổi ở dạng JSON; mỗi yêu cầu là độc lập (stateless) và mang theo thông tin xác thực. Trong đồ án, toàn '
            'bộ chức năng của máy chủ được cung cấp dưới dạng REST API có tiền tố /api, kết quả lỗi được trả về thống '
            'nhất theo mã trạng thái HTTP (400 lỗi nghiệp vụ, 401 chưa đăng nhập, 403 không đủ quyền, 404 không tìm thấy).')
    bc.bang('Các phương thức HTTP sử dụng trong hệ thống', ['Phương thức', 'Ý nghĩa', 'Ví dụ trong hệ thống'], [
        ['GET', 'Đọc tài nguyên, không thay đổi dữ liệu', 'Lấy danh sách khung giờ trống của bác sĩ'],
        ['POST', 'Tạo mới hoặc thực hiện một hành động', 'Đặt lịch khám, gọi bệnh nhân vào khám'],
        ['PUT', 'Cập nhật toàn bộ hoặc một phần tài nguyên', 'Lưu hồ sơ bệnh án, cập nhật đơn thuốc'],
        ['DELETE', 'Xóa tài nguyên', 'Xóa một mục kiến thức của trợ lý AI'],
    ], [1, 2, 3], can_giua=(0,))

    bc.muc('Công nghệ phía máy chủ')
    bc.tieu_muc('Ngôn ngữ Java và nền tảng Spring Boot')
    bc.doan('Java là ngôn ngữ lập trình hướng đối tượng, chạy trên máy ảo Java (JVM), có hệ sinh thái thư viện phong phú '
            'và được dùng rộng rãi cho hệ thống doanh nghiệp. Đồ án sử dụng Java 21 (bản hỗ trợ dài hạn), tận dụng các '
            'tính năng như record, switch biểu thức và text block để viết mã ngắn gọn.')
    bc.doan('Spring Boot là bộ khung giúp xây dựng ứng dụng Spring chạy độc lập với cấu hình tối thiểu [5]. Spring Boot '
            'cung cấp máy chủ web nhúng, cơ chế tiêm phụ thuộc (dependency injection) và các “starter” đóng gói sẵn thư '
            'viện cho từng nhu cầu. Hệ thống dùng Spring Boot 4.1 với các thành phần: Spring Web MVC để định nghĩa REST '
            'controller, Spring Data JPA để truy cập dữ liệu, Bean Validation để kiểm tra dữ liệu đầu vào, Spring Mail '
            'để gửi email và cơ chế @Scheduled để chạy tác vụ định kỳ (nhắc lịch, tự đánh dấu vắng mặt).')
    bc.tieu_muc('JPA, Hibernate và Spring Data JPA')
    bc.doan('Java Persistence API (JPA) là đặc tả ánh xạ đối tượng – quan hệ (ORM), cho phép biểu diễn mỗi bảng thành một '
            'lớp thực thể (entity). Hibernate là bản cài đặt JPA phổ biến nhất. Spring Data JPA xây dựng trên JPA, tự sinh '
            'câu truy vấn từ tên phương thức của repository (ví dụ findByMaTK) và hỗ trợ khóa dòng bi quan (pessimistic '
            'lock) để tránh hai người cùng đặt một khung giờ. Với các màn hình cần ghép nhiều bảng hoặc thống kê, hệ thống '
            'dùng thêm JdbcTemplate để chạy câu SQL viết tay, kết hợp ưu điểm của cả hai cách.')
    bc.tieu_muc('Flyway – quản lý phiên bản cơ sở dữ liệu')
    bc.doan('Flyway là công cụ quản lý thay đổi cấu trúc cơ sở dữ liệu theo phiên bản. Mỗi thay đổi được viết thành một '
            'tệp SQL đánh số V1, V2, V3…; khi ứng dụng khởi động, Flyway so sánh với bảng lịch sử và chỉ chạy các tệp '
            'chưa áp dụng. Nhờ đó cơ sở dữ liệu trên mọi máy luôn cùng cấu trúc với mã nguồn. Trong đồ án, V1 tạo toàn bộ '
            'bảng và danh mục ban đầu, V2 nạp dữ liệu thử nghiệm, V3 tạo trigger kiểm tra nghiệp vụ, V4 gỡ bỏ tính năng '
            'đã loại khỏi phạm vi.')

    bc.muc('Hệ quản trị cơ sở dữ liệu MySQL')
    bc.doan('MySQL là hệ quản trị cơ sở dữ liệu quan hệ mã nguồn mở, hỗ trợ giao dịch ACID với bộ máy lưu trữ InnoDB, '
            'khóa ngoại, ràng buộc CHECK, cột sinh tự động (generated column), trigger và kiểu dữ liệu JSON [6]. Đồ án '
            'dùng MySQL 8.4 với bảng mã utf8mb4 để lưu đầy đủ tiếng Việt. Ngoài việc lưu trữ, hệ thống tận dụng MySQL để '
            'bảo vệ tính đúng đắn của dữ liệu ở tầng thấp nhất: ràng buộc UNIQUE trên cột sinh KGHieuLuc bảo đảm mỗi '
            'khung giờ chỉ có một lượt khám còn hiệu lực; trigger ngăn sửa hồ sơ bệnh án đã hoàn tất hoặc chuyển '
            'trạng thái lượt khám sai thứ tự, kể cả khi có lỗi ở mã ứng dụng.')

    bc.muc('Công nghệ phía giao diện')
    bc.tieu_muc('Thư viện React và ngôn ngữ TypeScript')
    bc.doan('React là thư viện JavaScript xây dựng giao diện theo mô hình thành phần (component): mỗi phần giao diện là '
            'một hàm nhận dữ liệu và trả về cấu trúc hiển thị; khi dữ liệu (state) thay đổi, React tự cập nhật phần tương '
            'ứng của trang [7]. Hệ thống dùng React 19 kết hợp TypeScript – phần mở rộng của JavaScript có kiểu tĩnh – để '
            'phát hiện lỗi sai kiểu dữ liệu ngay khi biên dịch. Mọi kiểu dữ liệu trả về từ API đều được khai báo bằng '
            'TypeScript nên giao diện và máy chủ luôn khớp nhau.')
    bc.tieu_muc('Ant Design, React Router và Vite')
    bc.doan('Ant Design là bộ thành phần giao diện dành cho ứng dụng quản lý, cung cấp sẵn bảng, biểu mẫu, lịch, thông '
            'báo… có hỗ trợ tiếng Việt. React Router quản lý định tuyến phía trình duyệt, cho phép mỗi trang chỉ được tải '
            'khi người dùng mở tới và chặn trang khi người dùng chưa đăng nhập hoặc thiếu quyền. Vite là công cụ phát '
            'triển và đóng gói, khởi động nhanh và tạo ra các tệp JavaScript/CSS có mã băm trong tên để trình duyệt lưu '
            'đệm lâu dài. Giao diện được thiết kế đáp ứng (responsive): trên màn hình nhỏ, bảng tự đổi thành danh sách '
            'thẻ để bệnh nhân dùng tốt trên điện thoại.')

    bc.muc('Máy chủ web Apache và nền tảng Docker')
    bc.tieu_muc('Apache HTTP Server')
    bc.doan('Apache HTTP Server là máy chủ web mã nguồn mở lâu đời, có kiến trúc mô-đun: mỗi tính năng như chuyển tiếp '
            '(mod_proxy), viết lại đường dẫn (mod_rewrite), thêm tiêu đề (mod_headers) là một mô-đun có thể bật tắt [8]. '
            'Trong hệ thống, Apache đóng vai trò cổng vào duy nhất: phục vụ các tệp tĩnh của giao diện React, chuyển tiếp '
            'mọi yêu cầu /api tới máy chủ Spring Boot (reverse proxy) và áp dụng các cấu hình bảo mật cơ bản như ẩn phiên '
            'bản, tắt phương thức TRACE, chặn liệt kê thư mục và thêm tiêu đề bảo mật HTTP.')
    bc.tieu_muc('Docker và Docker Compose')
    bc.doan('Docker đóng gói ứng dụng cùng môi trường chạy thành image và chạy dưới dạng container cô lập. Docker Compose '
            'mô tả nhiều container cùng mạng nội bộ, biến môi trường và ổ lưu trữ trong một tệp YAML. Hệ thống gồm bốn '
            'container: db (MySQL), backend (Spring Boot), web (Apache) và ollama (mô hình ngôn ngữ chạy trên máy); toàn '
            'bộ được khởi động bằng một lệnh docker compose up, giúp việc cài đặt trên máy mới đơn giản và đồng nhất.')

    bc.muc('Trí tuệ nhân tạo trong trợ lý sức khỏe')
    bc.tieu_muc('Mô hình ngôn ngữ lớn')
    bc.doan('Mô hình ngôn ngữ lớn (Large Language Model – LLM) là mạng nơ-ron kiến trúc Transformer được huấn luyện trên '
            'lượng văn bản rất lớn, có khả năng hiểu câu hỏi và sinh câu trả lời bằng ngôn ngữ tự nhiên. Đồ án sử dụng '
            'mô hình mở Qwen2.5 7B chạy ngay trên máy chủ của phòng khám thông qua Ollama – công cụ tải và phục vụ '
            'mô hình qua HTTP API. Việc chạy tại chỗ giúp dữ liệu sức khỏe của bệnh nhân không phải gửi ra bên ngoài. '
            'Khi phòng khám cấu hình khóa API, hệ thống có thể dùng mô hình Claude của Anthropic để có chất lượng trả lời '
            'cao hơn; nếu cả hai đều không sẵn sàng, trợ lý vẫn trả lời bằng bộ luật dựng sẵn.')
    bc.tieu_muc('Sinh câu trả lời có truy xuất tài liệu (RAG)')
    bc.doan('LLM có thể “bịa” thông tin khi không có căn cứ. Kỹ thuật Retrieval-Augmented Generation (RAG) khắc phục điều '
            'này bằng cách tìm các đoạn tài liệu liên quan trong kho tri thức rồi đưa kèm câu hỏi vào mô hình, yêu cầu mô '
            'hình chỉ trả lời dựa trên tài liệu đó [9]. Để tìm kiếm theo ngữ nghĩa, mỗi đoạn tài liệu và câu hỏi được '
            'biến thành véc-tơ nhúng (embedding) bằng mô hình bge-m3; độ tương đồng giữa hai véc-tơ a và b được '
            'tính theo cosin: cos(a, b) = (a · b) / (‖a‖ × ‖b‖). Các đoạn có độ tương đồng cao nhất được chọn làm ngữ '
            'cảnh. Trong đồ án, kho tri thức gồm 127 bài kiến thức y tế do quản trị viên quản lý, cộng với dữ liệu thật '
            'của phòng khám như chuyên khoa, bác sĩ, giờ làm việc và kết quả khám của chính bệnh nhân.')
    bc.tieu_muc('Bảo vệ dữ liệu khi dùng AI')
    bc.doan('Dữ liệu y tế là dữ liệu cá nhân nhạy cảm theo Nghị định 13/2023/NĐ-CP. Vì vậy trợ lý được thiết kế với '
            'các ràng buộc: che số điện thoại, email, số CCCD, số thẻ BHYT trong câu hỏi trước khi gửi tới mô hình; '
            'không đưa ra chẩn đoán mới hay thay đổi đơn thuốc; luôn kèm lưu ý thông tin chỉ mang tính tham khảo; '
            'dấu hiệu cấp cứu luôn được kiểm tra bằng luật để mức khẩn cấp không bao giờ bị mô hình hạ thấp.')

    bc.muc('Ngôn ngữ mô hình hóa UML và BPMN')
    bc.doan('UML (Unified Modeling Language) là ngôn ngữ mô hình hóa trực quan chuẩn của OMG [10], được dùng trong đồ án '
            'để vẽ sơ đồ use case, sơ đồ lớp, sơ đồ thành phần, sơ đồ triển khai và sơ đồ tuần tự. BPMN (Business '
            'Process Model and Notation) là ký pháp mô hình hóa quy trình nghiệp vụ với các phần tử: sự kiện bắt đầu '
            '/ kết thúc (hình tròn), công việc (hình chữ nhật bo góc), cổng rẽ nhánh (hình thoi) và làn (lane) thể hiện ai '
            'thực hiện công việc. BPMN được dùng ở chương 2 để mô tả quy trình nghiệp vụ của phòng khám.')
    bc.bang('Tổng hợp công nghệ sử dụng trong đồ án', ['Thành phần', 'Công nghệ, phiên bản', 'Vai trò'], [
        ['Máy chủ ứng dụng', 'Java 21, Spring Boot 4.1', 'Cung cấp REST API, xử lý nghiệp vụ'],
        ['Truy cập dữ liệu', 'Spring Data JPA, Hibernate, JdbcTemplate', 'Ánh xạ thực thể, truy vấn SQL'],
        ['Cơ sở dữ liệu', 'MySQL 8.4, Flyway', 'Lưu trữ, ràng buộc, trigger, quản lý phiên bản'],
        ['Giao diện', 'React 19, TypeScript, Ant Design 6, Vite', 'Ứng dụng web cho mọi vai trò'],
        ['Máy chủ web', 'Apache HTTP Server 2.4', 'Phục vụ giao diện, reverse proxy, bảo mật'],
        ['Trợ lý AI', 'Ollama, Qwen2.5 7B, bge-m3; Claude API (tùy chọn)', 'Hỏi đáp sức khỏe, RAG'],
        ['Thanh toán', 'MoMo, VNPay (môi trường sandbox)', 'Thanh toán trực tuyến hóa đơn'],
        ['Đóng gói, triển khai', 'Docker, Docker Compose', 'Chạy toàn bộ hệ thống bằng một lệnh'],
        ['Mô hình hóa', 'draw.io (UML, BPMN)', 'Vẽ sơ đồ phân tích, thiết kế'],
    ], [2, 3, 3])
