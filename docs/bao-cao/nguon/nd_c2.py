"""Chương 2. Khảo sát và phân tích hệ thống (PI 1.1, 1.2, 1.3).

Tham chiếu hình/bảng viết dạng {H:tên-file-không-tiền-tố} / {B:mã}; bộ dựng tự thay bằng số thật.
"""
from nd_c2_dac_ta import dac_ta


# (mã, yêu cầu, use case, màn hình chính, nhóm kiểm thử tự động – tên nhóm trong kịch bản kiểm thử)
YEU_CAU = [
    ('YC-01', 'Đăng ký tài khoản bệnh nhân, xác thực email bằng OTP; đăng nhập bằng email, SĐT hoặc Google; quên, đổi '
              'mật khẩu.', 'UC6.1 – UC6.3', 'Đăng nhập, Đăng ký, Tài khoản', 'Nhóm 1'),
    ('YC-02', 'Bệnh nhân quản lý hồ sơ cá nhân và tối đa 5 hồ sơ người thân; xem thông báo.', 'UC6.4, UC8.1',
              'Tài khoản, Người thân', 'Nhóm 10, 13'),
    ('YC-03', 'Quản trị viên tạo, khóa tài khoản nhân viên, phân quyền; xem nhật ký thao tác và nhật ký truy cập hồ sơ.',
              'UC5.10, UC5.15', 'Tài khoản nhân viên, Phân quyền, Nhật ký', 'Nhóm 1, 8, 19'),
    ('YC-04', 'Quản lý danh mục chuyên khoa, bác sĩ, dịch vụ, thuốc, phòng, mẫu chỉ số, ICD-10, sơ đồ mặt bằng, cấu hình.',
              'UC5.1 – UC5.9', 'Danh mục, Mặt bằng', 'Nhóm 9'),
    ('YC-05', 'Tạo ca làm việc, sinh khung giờ; bác sĩ đăng ký ca, xin nghỉ, đổi ca; quản trị viên duyệt; khóa, mở '
              'khung giờ.', 'UC2.1 – UC2.7', 'Lịch làm việc', 'Nhóm 7'),
    ('YC-06', 'Bệnh nhân xem lịch trống, đặt, hủy, đổi lịch cho mình hoặc người thân; đăng ký danh sách chờ.',
              'UC1.1 – UC1.6', 'Đặt lịch, Lịch hẹn của tôi', 'Nhóm 2, 13'),
    ('YC-07', 'Lễ tân tra cứu, duyệt lịch hẹn, đặt lịch hộ; hệ thống tự hủy lịch chưa duyệt và nhắc lịch.',
              'UC1.9 – UC1.11', 'Lễ tân – Lịch hẹn, Đặt lịch hộ', 'Nhóm 3, 21'),
    ('YC-08', 'Check-in tại quầy, kiểm tra thẻ BHYT, cấp số thứ tự; đánh dấu vắng mặt; hàng chờ, màn hình gọi số, thời '
              'gian chờ dự kiến.', 'UC1.7, UC1.12 – UC1.14', 'Lễ tân – Tiếp đón, Màn hình gọi số', 'Nhóm 3, 12, 20'),
    ('YC-09', 'Gợi ý thứ tự đi các phòng cận lâm sàng và chỉ đường trên sơ đồ mặt bằng.', 'UC1.8',
              'Lượt khám hôm nay, Sơ đồ phòng khám', 'Nhóm 5'),
    ('YC-10', 'Bác sĩ gọi khám, ghi hồ sơ bệnh án, mã ICD-10, xem tóm tắt tiền sử; hoàn tất thì khóa hồ sơ.',
              'UC3.1 – UC3.3', 'Khám bệnh', 'Nhóm 4, 20'),
    ('YC-11', 'Chỉ định cận lâm sàng; bác sĩ cận lâm sàng tiếp nhận, nhập, trả kết quả có ảnh, PDF; bác sĩ xác nhận kết '
              'quả.', 'UC3.4, UC3.5, UC3.7 – UC3.9', 'Khám bệnh, Cận lâm sàng', 'Nhóm 4, 6'),
    ('YC-12', 'Kê đơn có cảnh báo dị ứng và trùng hoạt chất.', 'UC3.6', 'Khám bệnh', 'Nhóm 4'),
    ('YC-13', 'Bệnh nhân xem hồ sơ bệnh án, kết quả cận lâm sàng và biểu đồ chỉ số của mình, người thân.',
              'UC3.10, UC3.11', 'Hồ sơ sức khỏe', 'Nhóm 13'),
    ('YC-14', 'Lập hóa đơn khi hoàn tất khám, gộp phí khám, cận lâm sàng, thuốc và tính BHYT; thu tiền mặt, chuyển '
              'khoản.', 'UC4.1, UC4.2', 'Thanh toán, Hóa đơn', 'Nhóm 4, 12'),
    ('YC-15', 'Thanh toán trực tuyến qua MoMo, VNPay.', 'UC4.3', 'Hóa đơn của tôi', 'Nhóm 11 (VN01 – VN03)'),
    ('YC-16', 'Hủy hóa đơn, lập hóa đơn thay thế; xác minh BHYT sau thu; lập và chi phiếu hoàn tiền.', 'UC4.4 – UC4.6',
              'Hóa đơn, Hoàn tiền', 'Nhóm 15'),
    ('YC-17', 'Dashboard, thống kê lượt khám, doanh thu, hủy, vắng mặt, hiệu suất bác sĩ; xuất CSV, in PDF.',
              'UC5.11, UC5.12', 'Dashboard, Thống kê', 'Nhóm 8'),
    ('YC-18', 'Bệnh nhân đánh giá sau khám, gửi góp ý; quản trị viên xử lý góp ý, xem báo cáo phân tích đánh giá.',
              'UC5.13, UC5.14, UC5.16', 'Đánh giá, Góp ý, Báo cáo đánh giá', 'Nhóm 11, 14'),
    ('YC-19', 'Trợ lý sức khỏe: hỏi đáp có RAG, nhận diện cấp cứu, gợi ý chuyên khoa, tra cứu lịch, giá, hóa đơn; giải '
              'thích kết quả sau khám.', 'UC7.1 – UC7.3', 'Trợ lý sức khỏe', 'Nhóm 17, 20'),
    ('YC-20', 'Quản trị viên quản lý kho kiến thức của trợ lý.', 'UC7.4', 'Kho kiến thức', 'Nhóm 18'),
]

# Danh sách use case con: khớp nhãn trên các sơ đồ phân rã (so_do.py) và nhóm tài khoản, thông báo
DS_UC = [
    ['UC1.1', 'Xem lịch trống', 'Bệnh nhân, Lễ tân'], ['UC1.2', 'Đặt lịch khám', 'Bệnh nhân'],
    ['UC1.3', 'Đăng ký danh sách chờ', 'Bệnh nhân'], ['UC1.4', 'Xem, quản lý lịch hẹn', 'Bệnh nhân'],
    ['UC1.5', 'Hủy lịch hẹn', 'Bệnh nhân'], ['UC1.6', 'Đổi lịch hẹn', 'Bệnh nhân'],
    ['UC1.7', 'Theo dõi lượt khám hôm nay', 'Bệnh nhân'], ['UC1.8', 'Xem tuyến đi, chỉ đường', 'Bệnh nhân'],
    ['UC1.9', 'Tra cứu lịch hẹn', 'Lễ tân'], ['UC1.10', 'Duyệt lịch hẹn', 'Lễ tân, Bộ hẹn giờ'],
    ['UC1.11', 'Đặt lịch hộ bệnh nhân', 'Lễ tân'], ['UC1.12', 'Check-in tại quầy', 'Lễ tân'],
    ['UC1.13', 'Kiểm tra thẻ BHYT', 'Lễ tân'], ['UC1.14', 'Đánh dấu vắng mặt', 'Lễ tân, Bộ hẹn giờ'],
    ['UC2.1', 'Tạo ca làm việc', 'Quản trị viên'], ['UC2.2', 'Đăng ký ca làm việc', 'Bác sĩ'],
    ['UC2.3', 'Duyệt đăng ký ca', 'Quản trị viên'], ['UC2.4', 'Khóa, mở khung giờ', 'Quản trị viên, Bác sĩ'],
    ['UC2.5', 'Xem lịch làm việc', 'Quản trị viên, Bác sĩ, Lễ tân'], ['UC2.6', 'Xin nghỉ, đổi ca', 'Bác sĩ'],
    ['UC2.7', 'Duyệt xin nghỉ, đổi ca', 'Quản trị viên'],
    ['UC3.1', 'Xem hàng chờ, gọi khám', 'Bác sĩ'], ['UC3.2', 'Khám, ghi hồ sơ bệnh án', 'Bác sĩ'],
    ['UC3.3', 'Xem lịch sử, tóm tắt tiền sử', 'Bác sĩ'], ['UC3.4', 'Chỉ định cận lâm sàng', 'Bác sĩ'],
    ['UC3.5', 'Xem, xác nhận kết quả CLS', 'Bác sĩ'], ['UC3.6', 'Kê đơn thuốc', 'Bác sĩ'],
    ['UC3.7', 'Tiếp nhận phiếu chỉ định', 'Bác sĩ cận lâm sàng'], ['UC3.8', 'Nhập kết quả CLS', 'Bác sĩ cận lâm sàng'],
    ['UC3.9', 'Trả kết quả CLS', 'Bác sĩ cận lâm sàng'], ['UC3.10', 'Xem hồ sơ bệnh án của tôi', 'Bệnh nhân'],
    ['UC3.11', 'Xem kết quả CLS của tôi', 'Bệnh nhân'],
    ['UC4.1', 'Xem hóa đơn của tôi', 'Bệnh nhân'], ['UC4.2', 'Thu tiền hóa đơn tại quầy', 'Lễ tân'],
    ['UC4.3', 'Thanh toán MoMo, VNPay', 'Bệnh nhân, Lễ tân, Cổng thanh toán'],
    ['UC4.4', 'Hủy, lập hóa đơn thay thế', 'Quản trị viên'], ['UC4.5', 'Xác minh BHYT sau thu', 'Lễ tân'],
    ['UC4.6', 'Lập, chi phiếu hoàn tiền', 'Lễ tân'],
    ['UC5.1 – UC5.9', 'Quản lý chuyên khoa, bác sĩ, dịch vụ, thuốc, phòng, mẫu chỉ số, ICD-10, sơ đồ mặt bằng; cấu '
                      'hình hệ thống', 'Quản trị viên'],
    ['UC5.10', 'Quản lý tài khoản nhân viên', 'Quản trị viên'], ['UC5.11', 'Xem dashboard tổng quan', 'Quản trị viên'],
    ['UC5.12', 'Thống kê, xuất báo cáo', 'Quản trị viên'], ['UC5.13', 'Xem báo cáo phân tích đánh giá', 'Quản trị viên'],
    ['UC5.14', 'Phân tích đánh giá của bệnh nhân', 'Claude API (tùy chọn)'],
    ['UC5.15', 'Xem nhật ký truy cập hồ sơ', 'Quản trị viên'], ['UC5.16', 'Xử lý góp ý, khiếu nại', 'Quản trị viên'],
    ['UC6.1', 'Đăng ký, xác thực email', 'Khách'], ['UC6.2', 'Đăng nhập (email, SĐT, Google)', 'Người dùng'],
    ['UC6.3', 'Quên, đổi mật khẩu', 'Người dùng'], ['UC6.4', 'Quản lý hồ sơ cá nhân, người thân', 'Người dùng'],
    ['UC7.1', 'Hỏi đáp với trợ lý', 'Bệnh nhân'], ['UC7.2', 'Tra cứu lịch, giá, hóa đơn', 'Bệnh nhân'],
    ['UC7.3', 'Giải thích kết quả sau khám', 'Bệnh nhân'], ['UC7.4', 'Quản lý kho kiến thức', 'Quản trị viên'],
    ['UC8.1', 'Gửi thông báo', 'Dịch vụ thông báo, Bộ hẹn giờ'],
]


def viet(bc):
    bc.chuong_moi('Khảo sát và phân tích hệ thống')
    khao_sat(bc)
    quy_trinh(bc)
    yeu_cau_chuc_nang(bc)
    yeu_cau_phi_chuc_nang(bc)
    use_case(bc)
    dac_ta(bc)


# ------------------------------------------------------------------ 2.1
def khao_sat(bc):
    bc.muc('Khảo sát hiện trạng')
    bc.tieu_muc('Phương pháp và kết quả khảo sát')
    bc.doan('Việc khảo sát được thực hiện trong tuần đầu của đồ án bằng hai cách. Cách thứ nhất là khảo sát qua tài '
            'liệu: đọc các văn bản quy định về khám bệnh, hồ sơ bệnh án, bảo hiểm y tế và bảo vệ dữ liệu cá nhân, các mẫu '
            'phiếu, sổ sách được công bố, cùng trang giới thiệu của một số hệ thống đặt lịch, quản lý phòng khám đang có '
            '(mục 1.1). Cách thứ hai là quan sát trực tiếp khi đi khám tại một phòng khám đa khoa tư nhân (không nêu tên): '
            'ghi lại trình tự từ quầy tiếp đón, phòng khám, các phòng cận lâm sàng đến quầy thu ngân, những giấy tờ người '
            'bệnh nhận được ở từng bước và thời gian chờ ở mỗi nơi. Khảo sát không có phỏng vấn chính thức nhân viên phòng '
            'khám, nên các nhận định về công việc nội bộ dưới đây dựa trên quan sát và tài liệu.')
    bc.doan('Các biểu mẫu quan sát được hoặc có mẫu công khai gồm sổ hẹn khám, phiếu khám bệnh, hồ sơ bệnh án ngoại trú, '
            'phiếu chỉ định và phiếu kết quả cận lâm sàng, đơn thuốc, biên lai và lịch làm việc. Điểm chung của chúng là '
            'đều gắn với một lượt khám cụ thể, và nhiều chứng từ có thông tin tiền cần được chốt ngay tại thời điểm lập.')
    bc.doan('Về mặt pháp lý, Luật Khám bệnh, chữa bệnh năm 2023 [1] cho phép lập hồ sơ bệnh án dưới dạng điện tử; '
            'Thông tư 13/2025/TT-BYT [2] (hiệu lực từ 21/07/2025, thay Thông tư 46/2018/TT-BYT) hướng dẫn triển khai hồ sơ '
            'bệnh án điện tử, trong đó hồ sơ phải được bảo đảm toàn vẹn và lưu vết truy cập. Từ 01/07/2026, việc mã hóa '
            'bệnh tật theo ICD-10 thực hiện theo Thông tư 06/2026/TT-BYT [25]. Về bảo hiểm y tế, Luật số 51/2024/QH15 [26] '
            'sửa đổi Luật Bảo hiểm y tế và Nghị định 188/2025/NĐ-CP [27] hướng dẫn thi hành quy định mức hưởng theo mã thẻ '
            'và trường hợp người bệnh được hưởng 100% khi chi phí một lần khám thấp hơn 15% mức lương cơ sở. Cuối cùng, '
            'Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 [20] và Nghị định 356/2025/NĐ-CP [21] (cùng có hiệu lực từ '
            '01/01/2026, thay Nghị định 13/2023/NĐ-CP) xếp dữ liệu sức khỏe vào nhóm dữ liệu cá nhân nhạy cảm.')
    bc.doan('Đối chiếu với các văn bản mới này, hệ thống đã có: khóa hồ sơ sau khi hoàn tất và lưu phiên bản khi điều '
            'chỉnh kết quả, nhật ký mọi lượt xem và sửa hồ sơ, phân quyền theo vai trò và phạm vi dữ liệu, danh mục mã '
            'bệnh ICD-10 do quản trị viên cập nhật, và trợ lý sức khỏe không chuyển dữ liệu sức khỏe ra ngoài máy chủ. Phần '
            'chưa có là bước người bệnh xác nhận đồng ý cho xử lý dữ liệu cá nhân khi đăng ký tài khoản và chữ ký số trên '
            'hồ sơ; hai nội dung này được ghi ở phần hạn chế.')
    bc.doan('Đối với các hệ thống sẵn có ({B:he-thong-lien-quan}), nền tảng đặt lịch trung gian như BookingCare, YouMed '
            'giúp bệnh nhân hẹn giờ thuận tiện nhưng phần nghiệp vụ bên trong phòng khám do phần mềm riêng của từng cơ sở '
            'đảm nhận; phần mềm quản lý như OpenEMR có đủ nghiệp vụ nội bộ nhưng không theo quy định bảo hiểm y tế Việt '
            'Nam. Hệ thống của đồ án hướng tới kết hợp hai phần này cho một phòng khám.')
    bc.tieu_muc('Hiện trạng quy trình và đánh giá')
    bc.doan('Tại phòng khám em quan sát, nhiều khâu trong một lượt khám vẫn làm thủ công. Lịch bác sĩ được xếp trên bảng tính, '
            'mỗi lần đổi ca lễ tân phải gọi điện dời lịch cho từng bệnh nhân. Bệnh nhân đặt lịch bằng cách gọi điện hoặc '
            'đến quầy, lễ tân ghi vào sổ nên đôi khi một khung giờ bị ghi cho hai người. Khi đến khám, thẻ bảo hiểm được '
            'kiểm tra bằng mắt, số thứ tự phát bằng phiếu giấy và bệnh nhân không biết mình còn phải chờ bao lâu. Bác sĩ '
            'ghi hồ sơ trên giấy, bệnh nhân tự hỏi đường tới phòng xét nghiệm rồi mang kết quả in về. Thu ngân tính tay '
            'phần bảo hiểm chi trả, còn số liệu chỉ được tổng hợp vào cuối tháng.')
    bc.doan('Hướng giải quyết trong hệ thống: đặt lịch trực tuyến theo khung giờ và chặn đặt trùng; hiển thị hàng chờ, '
            'gợi ý thứ tự và chỉ đường giữa các phòng; hồ sơ bệnh án điện tử có cảnh báo dị ứng, trùng thuốc và bị khóa sau '
            'khi hoàn tất; tự tính tiền bảo hiểm, hủy hóa đơn và hoàn tiền có kiểm soát; thống kê trực tiếp; trợ lý sức khỏe '
            'AI trả lời ngoài giờ.')
    bc.doan('Từ kết quả khảo sát, em rút ra các quy tắc nghiệp vụ mà hệ thống phải tuân theo. Các quy tắc này được '
            'kiểm tra cả ở máy chủ lẫn trong cơ sở dữ liệu và được liệt kê trong {B:quy-tac}.')
    bc.bang('Các quy tắc nghiệp vụ chính', ['Mã', 'Quy tắc'], [
        ['QT-01', 'Mỗi khung giờ chỉ một người đặt; mỗi bệnh nhân tối đa 3 lịch chưa khám.'],
        ['QT-02', 'Lịch đặt trên web phải được lễ tân duyệt; tới giờ chưa duyệt thì tự hủy.'],
        ['QT-03', 'Chỉ hủy, đổi lịch trước giờ khám ít nhất 4 giờ; mỗi lịch đổi tối đa 2 lần.'],
        ['QT-04', 'Khi có chỗ trống, người đầu danh sách chờ được giữ chỗ 15 phút.'],
        ['QT-05', 'Quá giờ hẹn 30 phút chưa đến thì tính là vắng mặt; nhắc lịch trước 24 giờ.'],
        ['QT-06', 'Khám theo thứ tự check-in, không theo giờ đã đặt; người quay lại khi đã có đủ kết quả cận lâm sàng được '
                  'xếp trước người chờ khám lần đầu; người không có mặt khi được gọi bị chuyển xuống cuối hàng.'],
        ['QT-07', 'Phải có chẩn đoán sơ bộ mới được chỉ định xét nghiệm.'],
        ['QT-08', 'Hồ sơ đã hoàn tất không được sửa; mọi lượt xem, sửa được ghi lại.'],
        ['QT-09', 'Giá dịch vụ, thuốc được chốt tại lúc chỉ định, kê đơn.'],
        ['QT-10', 'Chỉ định cận lâm sàng xong thì phiếu vào thẳng hàng chờ phòng thực hiện; chi phí cận lâm sàng thu một '
                  'lần cùng hóa đơn cuối lượt khám.'],
        ['QT-11', 'Kê thuốc bệnh nhân bị dị ứng thì bác sĩ phải ghi lý do.'],
        ['QT-12', 'Hóa đơn đã thu không được sửa, chỉ hủy và lập hóa đơn mới; tiền thu thừa được hoàn.'],
        ['QT-13', 'Thanh toán trực tuyến chỉ được ghi nhận khi cổng thanh toán xác nhận.'],
        ['QT-14', 'Chỉ đánh giá lượt khám đã thanh toán, trong 7 ngày; góp ý phải trả lời trong 48 giờ.'],
        ['QT-15', 'Đăng nhập sai 5 lần thì khóa 15 phút; mã OTP hết hạn sau 5 phút.'],
        ['QT-16', 'Trợ lý AI không chẩn đoán thay bác sĩ; gặp dấu hiệu cấp cứu thì hướng dẫn gọi 115.'],
        ['QT-17', 'Mỗi bệnh nhân có tối đa 2 đăng ký danh sách chờ còn hiệu lực.'],
        ['QT-18', 'Mỗi tài khoản bệnh nhân quản lý tối đa 5 hồ sơ người thân.'],
    ], [2, 12.5], can_giua=(0,), ma='quy-tac')
    bc.doan('Quy tắc QT-06 cần một ví dụ vì khung giờ đặt trước và số thứ tự là hai việc khác nhau. Khung giờ chỉ dùng '
            'để giới hạn số người đến trong mỗi khoảng thời gian và để nhắc lịch; số thứ tự được cấp lúc check-in theo '
            'thứ tự đến quầy. Chẳng hạn, bệnh nhân A đặt khung 8h00 nhưng 8h20 mới đến, bệnh nhân B đặt khung 8h15 và '
            'đến lúc 8h05: B được cấp số 1, A được cấp số 2. Nếu sau đó bệnh nhân C (số 3) đi làm xét nghiệm rồi quay lại '
            'khi đã có kết quả, C được xếp ngay sau những người quay lại trước đó và đứng trước những người đang chờ khám '
            'lần đầu, vì bác sĩ chỉ cần đọc kết quả và kết luận. Các giới hạn QT-01, QT-17 và QT-18 được kiểm tra trong '
            'dịch vụ, riêng QT-17 còn có trigger bảo vệ trong cơ sở dữ liệu.')


# ------------------------------------------------------------------ 2.2
QUY_TRINH = [
    ('Quy trình thiết lập lịch làm việc', 'bpmn-qt01-lich-lam-viec',
     'Lịch làm việc là đầu vào của mọi quy trình khác. Đầu mỗi kỳ, quản trị viên lập lịch cho từng bác sĩ theo phòng, '
     'khoảng ngày và buổi làm, hoặc duyệt các ca mà bác sĩ tự đăng ký làm thêm. Hệ thống kiểm tra để một bác sĩ hay một '
     'phòng không bị xếp trùng ca, sau đó tự chia ca thành các khung giờ khám 15 phút và báo cho bác sĩ. Khi bác sĩ xin '
     'nghỉ hoặc đổi ca và được duyệt, các lịch hẹn của ca đó được chuyển sang bác sĩ cùng chuyên khoa còn trống; nếu '
     'không còn ai, lịch hẹn bị hủy và bệnh nhân nhận được thông báo. {H:bpmn-qt01-lich-lam-viec} mô tả quy trình này.'),
    ('Quy trình đặt lịch khám', 'bpmn-qt02-dat-lich',
     'Bệnh nhân có thể tự đặt lịch trên web cho mình hoặc cho người thân, hoặc gọi điện để lễ tân tìm hồ sơ theo số '
     'điện thoại và đặt hộ. Dù đặt theo cách nào, hệ thống cũng giữ khung giờ lại trong lúc kiểm tra để hai người không '
     'đặt trùng nhau, đồng thời bảo đảm mỗi bệnh nhân không có quá ba lịch chưa khám. Lịch do lễ tân đặt hộ được xác '
     'nhận ngay, còn lịch bệnh nhân tự đặt phải chờ lễ tân duyệt; nếu bị từ chối, khung giờ được trả lại cho người khác. '
     'Quy trình được thể hiện trong {H:bpmn-qt02-dat-lich}.'),
    ('Quy trình tiếp đón và check-in', 'bpmn-qt03-tiep-don',
     'Mọi bệnh nhân đến khám đều qua quầy tiếp đón. Lễ tân tìm lịch hẹn theo mã hoặc số điện thoại; người chưa có lịch '
     'được xếp vào khung giờ còn trống. Hệ thống kiểm tra thẻ bảo hiểm y tế, xác định mức hưởng, sau đó cấp số thứ tự '
     'và đưa bệnh nhân vào cuối hàng chờ của bác sĩ. Cùng lúc đó, hệ thống tóm tắt tiền sử khám để bác sĩ đọc nhanh và '
     'ước tính thời gian chờ cho bệnh nhân, như trong {H:bpmn-qt03-tiep-don}.'),
    ('Quy trình khám bệnh và cận lâm sàng', 'bpmn-qt04-kham-cls',
     'Đây là quy trình phức tạp nhất, có sự tham gia của bác sĩ, bác sĩ cận lâm sàng, bệnh nhân và hệ thống. Bác sĩ gọi '
     'bệnh nhân vào, ghi sinh hiệu, khám và đưa ra chẩn đoán sơ bộ. Nếu cần xét nghiệm hay chẩn đoán hình ảnh, bác sĩ chỉ '
     'định và hệ thống gợi ý cho bệnh nhân thứ tự đi các phòng sao cho xong sớm nhất. Khi đã có đủ kết quả, bệnh nhân '
     'được ưu tiên vào lại trước những người chờ khám lần đầu. Bác sĩ xem kết quả, chọn mã bệnh, kê đơn và hoàn tất; '
     'từ lúc này hồ sơ bị khóa, không ai sửa được nữa. Toàn bộ quy trình được mô tả trong {H:bpmn-qt04-kham-cls}.'),
    ('Quy trình thanh toán và hoàn tiền', 'bpmn-qt05-thanh-toan',
     'Toàn bộ chi phí của lượt khám được thu một lần sau khi bác sĩ hoàn tất; phiếu cận lâm sàng không phải trả '
     'trước mà vào thẳng hàng chờ phòng thực hiện. Hóa đơn gồm phí khám, chi phí cận lâm sàng và tiền thuốc, trong đó '
     'phần bảo hiểm chi trả được trừ sẵn. Hóa đơn còn có cột “đã tạm thu” để trừ các biên lai tạm thu lập theo cách '
     'làm cũ (thu trước tiền cận lâm sàng); nếu số đã tạm thu lớn hơn số phải trả, hệ thống tự lập phiếu hoàn phần '
     'thừa. Bệnh nhân có thể trả tại quầy bằng tiền mặt, '
     'chuyển khoản hoặc thanh toán trực tuyến qua MoMo, VNPay; với thanh toán trực tuyến, hóa đơn chỉ được ghi nhận khi '
     'cổng thanh toán xác nhận trực tiếp với máy chủ. Nếu hóa đơn lập sai, quản trị viên hủy và lập hóa đơn thay thế, '
     'phần tiền thu thừa được hoàn lại cho bệnh nhân. {H:bpmn-qt05-thanh-toan} trình bày quy trình này.'),
]


def quy_trinh(bc):
    bc.muc('Mô hình hóa quy trình nghiệp vụ')
    bc.tieu_muc('Tác nhân của hệ thống')
    bc.doan('Hệ thống phục vụ năm nhóm người dùng, ngoài ra còn có bộ hẹn giờ tự chạy các tác vụ định kỳ và ba hệ '
            'thống bên ngoài. Vai trò của từng tác nhân được trình bày trong {B:tac-nhan}; tên tác nhân trong bảng trùng '
            'với tên trên các sơ đồ use case.')
    bc.bang('Danh sách tác nhân', ['Tác nhân', 'Vai trò'], [
        ['Khách', 'Xem thông tin phòng khám, lịch trống, đăng ký tài khoản'],
        ['Người dùng', 'Tác nhân chung của mọi người đã có tài khoản: đăng nhập, quản lý tài khoản cá nhân, xem thông '
                       'báo. Năm tác nhân dưới đây đều là Người dùng'],
        ['Bệnh nhân', 'Đặt lịch, theo dõi lượt khám, xem hồ sơ, thanh toán, đánh giá, hỏi trợ lý AI'],
        ['Lễ tân', 'Duyệt lịch, đặt lịch hộ, tiếp đón, thu tiền, hoàn tiền'],
        ['Bác sĩ', 'Đăng ký ca, khám bệnh, chỉ định cận lâm sàng, kê đơn'],
        ['Bác sĩ cận lâm sàng', 'Thực hiện xét nghiệm, chẩn đoán hình ảnh, nội soi và trả kết quả'],
        ['Quản trị viên', 'Quản lý danh mục, tài khoản, lịch làm việc, hóa đơn, thống kê, kho kiến thức'],
        ['Bộ hẹn giờ', 'Tự hủy lịch quá hạn, đánh dấu vắng mặt, nhắc lịch, đối soát thanh toán'],
        ['Cổng thanh toán', 'MoMo, VNPay: nhận thanh toán và báo kết quả về máy chủ (IPN)'],
        ['Dịch vụ thông báo', 'Gửi email (SMTP) và tin nhắn SMS'],
        ['Claude API (phân tích góp ý)', 'Tùy chọn, chỉ dùng khi phòng khám cấu hình khóa API: phân loại cảm xúc, chủ đề '
                                         'của đánh giá, góp ý đã che số điện thoại, email'],
    ], [4, 10.5], ma='tac-nhan')
    bc.doan('Mô hình ngôn ngữ của trợ lý sức khỏe chạy trong máy chủ của phòng khám nên không phải tác nhân bên ngoài. '
            'Quan hệ tổng quát hóa giữa các tác nhân được thể hiện trong {H:uc-phan-cap-tac-nhan}: năm vai trò kế thừa '
            'Người dùng, còn Bệnh nhân kế thừa Khách vì vẫn xem được mọi thông tin công khai.')
    bc.hinh('sd-uc-phan-cap-tac-nhan.png', 'Phân cấp tác nhân của hệ thống', rong=12)
    bc.tieu_muc('Quy trình nghiệp vụ tổng quát')
    bc.doan('Phòng khám có năm quy trình chính (lịch làm việc, đặt lịch, tiếp đón, khám và cận lâm sàng, thanh toán) '
            'cùng các quy trình hỗ trợ (chăm sóc sau khám, thống kê, đánh giá – góp ý, tác vụ định kỳ). Một lượt khám bắt đầu khi quản trị viên lập lịch làm việc và hệ thống công bố các khung giờ còn trống. Bệnh '
            'nhân đặt lịch, đến đúng hẹn thì qua quầy tiếp đón; nếu quá giờ mà không đến, hệ thống tự đánh dấu vắng mặt và '
            'trả lại khung giờ. Bác sĩ khám, chỉ định cận lâm sàng khi cần, sau đó kết luận, kê đơn và hoàn tất. Hệ thống '
            'lập hóa đơn đã trừ phần bảo hiểm và bệnh nhân thanh toán. Sau đó bệnh nhân có thể xem lại hồ sơ, hỏi trợ lý '
            'sức khỏe và đánh giá, còn quản trị viên theo dõi thống kê và xử lý góp ý. Mỗi quy trình chính được vẽ '
            'chi tiết bằng BPMN ở mục tiếp theo.')
    bc.tieu_muc('Năm quy trình chính')
    for ten, f, dien_giai in QUY_TRINH:
        bc.doan(dien_giai)
        bc.hinh(f'sd-{f}.png', 'Sơ đồ BPMN ' + ten[0].lower() + ten[1:], tu_xoay=False)


# ------------------------------------------------------------------ 2.3, 2.4


def yeu_cau_chuc_nang(bc):
    bc.muc('Yêu cầu chức năng')
    bc.doan('Dựa trên các quy trình đã mô tả, hệ thống cần cung cấp các chức năng trong {B:yc-cn}. Mỗi yêu cầu được '
            'đánh mã YC và ghi kèm use case thực hiện nó (mục 2.5) cùng nhóm ca kiểm thử tự động ở chương 4 ({B:kt-nhom}); '
            'ô Kiểm thử để trống nghĩa là yêu cầu chỉ được kiểm tra thủ công trên giao diện.')
    bc.bang('Yêu cầu chức năng và truy vết sang use case, kiểm thử', ['Mã', 'Yêu cầu', 'Use case', 'Kiểm thử'],
            [[m, t, uc, kt] for m, t, uc, _, kt in YEU_CAU], [1.6, 8.4, 2.6, 2], can_giua=(0,), ma='yc-cn')


def yeu_cau_phi_chuc_nang(bc):
    bc.muc('Yêu cầu phi chức năng')
    bc.doan('Bên cạnh các chức năng, hệ thống còn phải đáp ứng những yêu cầu về bảo mật, hiệu năng và khả năng sử dụng '
            'được nêu trong {B:yc-pcn}. Mỗi yêu cầu được đánh mã để tiện đối chiếu với kết quả kiểm tra ở chương 4.')
    bc.bang('Yêu cầu phi chức năng của hệ thống', ['Mã', 'Yêu cầu'], [
        ['PCN-01', 'Mật khẩu được mã hóa một chiều, không lưu dạng rõ; tối thiểu 8 ký tự gồm chữ và số.'],
        ['PCN-02', 'Đăng nhập sai 5 lần liên tiếp thì tài khoản bị khóa 15 phút.'],
        ['PCN-03', 'Phiên đăng nhập hết hạn sau 30 ngày; đăng xuất hoặc đổi mật khẩu thì phiên cũ mất hiệu lực.'],
        ['PCN-04', 'Mỗi người chỉ dùng được chức năng và xem được dữ liệu đúng vai trò của mình.'],
        ['PCN-05', 'Mọi lượt xem, sửa hồ sơ bệnh án được ghi lại; câu hỏi và hồ sơ sức khỏe không gửi ra dịch vụ AI bên '
                   'ngoài.'],
        ['PCN-06', 'Hồ sơ, kết quả xét nghiệm, hóa đơn đã hoàn tất thì không sửa được.'],
        ['PCN-07', 'Hai người không đặt được cùng một khung giờ; không cấp trùng số thứ tự.'],
        ['PCN-08', 'Các API đọc dữ liệu của màn hình thường dùng trả kết quả trong vòng 1 giây (P95).'],
        ['PCN-09', 'Mỗi người hỏi trợ lý tối đa 20 câu mỗi phút.'],
        ['PCN-10', 'Tệp tải lên được kiểm tra đúng định dạng và giới hạn dung lượng.'],
        ['PCN-11', 'Chỉ máy chủ web mở ra ngoài; cơ sở dữ liệu và mô hình AI chỉ truy cập nội bộ.'],
        ['PCN-12', 'Giao diện tiếng Việt, dùng được trên cả điện thoại và máy tính.'],
        ['PCN-13', 'Trợ lý AI chạy được khi không có Internet và luôn có câu trả lời dự phòng.'],
        ['PCN-14', 'Cấu trúc cơ sở dữ liệu có quản lý phiên bản; có bộ kiểm thử tự động.'],
        ['PCN-15', 'Có dữ liệu thử nghiệm cho mọi luồng: hồ sơ bệnh nhân, ít nhất 200 lịch hẹn – lượt khám, 50 bản ghi '
                   'danh mục và 50 tệp tải lên.'],
    ], [2, 12.5], can_giua=(0,), ma='yc-pcn')


# ------------------------------------------------------------------ 2.5
def use_case(bc):
    bc.muc('Sơ đồ use case tổng quát')
    bc.doan('Sơ đồ use case tổng quát ở {H:uc-tong-quat} cho thấy các chức năng chính của hệ thống và tác nhân sử dụng '
            'chúng. Bệnh nhân đặt lịch, theo dõi lượt khám, xem hồ sơ sức khỏe, thanh toán, đánh giá và hỏi trợ lý AI. Lễ '
            'tân duyệt lịch, đặt lịch hộ, tiếp đón và thu tiền. Bác sĩ đăng ký ca, khám bệnh, chỉ định và kê đơn, còn bác '
            'sĩ cận lâm sàng thực hiện và trả kết quả. Quản trị viên quản lý danh mục, tài khoản, lịch làm việc, hóa đơn, '
            'thống kê và kho kiến thức của trợ lý.')
    bc.doan('Các chức năng được gom thành năm use case chính theo đề cương, đánh số UC1 đến UC5: đặt lịch khám, quản lý '
            'lịch làm việc bác sĩ, khám bệnh và kê đơn, thanh toán hóa đơn, quản lý danh mục và thống kê báo cáo; ngoài '
            'ra có nhóm tài khoản (UC6), trợ lý AI (UC7) và thông báo (UC8). Mỗi use case chính được phân rã ở mục 2.6; '
            'use case con có mã UCx.y, trong đó x là số của use case chính. {B:ds-uc} liệt kê toàn bộ use case con.')
    bc.hinh_ngang('sd-uc-tong-quat.png', 'Sơ đồ use case tổng quát của hệ thống')
    bc.bang('Danh sách use case', ['Mã', 'Tên use case', 'Tác nhân'], DS_UC, [1.8, 7.4, 5.3], can_giua=(0,),
            ma='ds-uc')
