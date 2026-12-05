"""Chương 2. Khảo sát và phân tích hệ thống (PI 1.1, 1.2, 1.3).

Tham chiếu hình/bảng viết dạng {H:tên-file-không-tiền-tố} / {B:mã}; bộ dựng tự thay bằng số thật.
"""
from nd_c2_dac_ta import dac_ta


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
    bc.doan('Để hiểu cách một phòng khám đa khoa đang vận hành, em tìm hiểu trình tự công việc thực tế của từng bộ phận '
            'gồm lễ tân, bác sĩ, phòng cận lâm sàng, thu ngân và người quản lý, cùng các biểu mẫu giấy họ đang dùng. Bên '
            'cạnh đó, em tham khảo các văn bản quy định của ngành y tế và một số hệ thống đặt lịch, quản lý phòng khám '
            'đang có trên thị trường.')
    bc.doan('Các biểu mẫu thu thập được gồm sổ hẹn khám, phiếu khám bệnh, hồ sơ bệnh án ngoại trú, phiếu chỉ định và '
            'phiếu kết quả cận lâm sàng, đơn thuốc, biên lai và lịch làm việc. Điểm chung của chúng là đều gắn với một lượt '
            'khám cụ thể, và nhiều chứng từ có thông tin tiền cần được chốt ngay tại thời điểm lập.')
    bc.doan('Về mặt pháp lý, Luật Khám bệnh, chữa bệnh năm 2023 cho phép lập hồ sơ bệnh án dưới dạng điện tử, còn Thông '
            'tư 46/2018/TT-BYT yêu cầu ghi lại mọi lượt truy cập và không cho sửa hồ sơ đã ký. Chẩn đoán được mã hóa theo '
            'bảng ICD-10 của Bộ Y tế. Từ ngày 01/01/2025, theo Luật Bảo hiểm y tế sửa đổi, mức hưởng của người bệnh được '
            'xác định theo mã thẻ. Ngoài ra, dữ liệu sức khỏe thuộc nhóm dữ liệu cá nhân nhạy cảm theo Nghị định '
            '13/2023/NĐ-CP nên cần được bảo vệ chặt chẽ.')
    bc.doan('Đối với các hệ thống sẵn có, nền tảng đặt lịch trung gian giúp bệnh nhân hẹn giờ thuận tiện nhưng không quản '
            'lý được những gì diễn ra bên trong phòng khám. Ngược lại, phần mềm quản lý phòng khám thương mại có đủ nghiệp '
            'vụ nội bộ nhưng chi phí cao và ít hỗ trợ bệnh nhân tự phục vụ. Hệ thống của đồ án hướng tới kết hợp ưu điểm '
            'của cả hai.')
    bc.tieu_muc('Hiện trạng quy trình và đánh giá')
    bc.doan('Hiện nay, hầu hết các khâu trong một lượt khám vẫn được làm thủ công. Lịch bác sĩ được xếp trên bảng tính, '
            'mỗi lần đổi ca lễ tân phải gọi điện dời lịch cho từng bệnh nhân. Bệnh nhân đặt lịch bằng cách gọi điện hoặc '
            'đến quầy, lễ tân ghi vào sổ nên đôi khi một khung giờ bị ghi cho hai người. Khi đến khám, thẻ bảo hiểm được '
            'kiểm tra bằng mắt, số thứ tự phát bằng phiếu giấy và bệnh nhân không biết mình còn phải chờ bao lâu. Bác sĩ '
            'ghi hồ sơ trên giấy, bệnh nhân tự hỏi đường tới phòng xét nghiệm rồi mang kết quả in về. Thu ngân tính tay '
            'phần bảo hiểm chi trả, còn số liệu chỉ được tổng hợp vào cuối tháng.')
    bc.doan('Những hạn chế trên cùng hướng giải quyết trong hệ thống được tóm tắt trong {B:van-de}.')
    bc.bang('Các vấn đề của quy trình hiện tại và hướng giải quyết', ['Vấn đề', 'Hướng giải quyết'], [
        ['Trùng lịch do ghi sổ tay', 'Đặt lịch trực tuyến theo khung giờ, hệ thống chặn đặt trùng'],
        ['Bệnh nhân không biết phải chờ bao lâu, đi phòng nào trước', 'Hiển thị hàng chờ, gợi ý thứ tự và chỉ đường giữa các phòng'],
        ['Bác sĩ khó xem tiền sử, dễ kê thuốc gây dị ứng', 'Hồ sơ bệnh án điện tử, cảnh báo dị ứng và trùng thuốc khi kê đơn'],
        ['Tính tiền bảo hiểm y tế bằng tay dễ sai', 'Hệ thống tự tính tiền, hủy hóa đơn và hoàn tiền có kiểm soát'],
        ['Hồ sơ có thể bị sửa sau khi khám xong', 'Khóa hồ sơ đã hoàn tất, ghi lại mọi lượt xem, sửa'],
        ['Quản lý thiếu số liệu kịp thời', 'Thống kê trực tiếp trên hệ thống, xuất báo cáo'],
        ['Bệnh nhân cần được tư vấn ngoài giờ', 'Trợ lý sức khỏe AI trả lời 24/7'],
    ], [6, 8.5], ma='van-de')
    bc.doan('Từ kết quả khảo sát, em rút ra các quy tắc nghiệp vụ mà hệ thống phải tuân theo. Các quy tắc này được '
            'kiểm tra cả ở máy chủ lẫn trong cơ sở dữ liệu và được liệt kê trong {B:quy-tac}.')
    bc.bang('Các quy tắc nghiệp vụ chính', ['Mã', 'Quy tắc'], [
        ['QT-01', 'Mỗi khung giờ chỉ một người đặt; mỗi bệnh nhân tối đa 3 lịch chưa khám.'],
        ['QT-02', 'Lịch đặt trên web phải được lễ tân duyệt; tới giờ chưa duyệt thì tự hủy.'],
        ['QT-03', 'Chỉ hủy, đổi lịch trước giờ khám ít nhất 4 giờ; mỗi lịch đổi tối đa 2 lần.'],
        ['QT-04', 'Khi có chỗ trống, người đầu danh sách chờ được giữ chỗ 15 phút.'],
        ['QT-05', 'Quá giờ hẹn 30 phút chưa đến thì tính là vắng mặt; nhắc lịch trước 24 giờ.'],
        ['QT-06', 'Khám theo thứ tự đến; người quay lại sau xét nghiệm được ưu tiên.'],
        ['QT-07', 'Phải có chẩn đoán sơ bộ mới được chỉ định xét nghiệm.'],
        ['QT-08', 'Hồ sơ đã hoàn tất không được sửa; mọi lượt xem, sửa được ghi lại.'],
        ['QT-09', 'Giá dịch vụ, thuốc được chốt tại lúc chỉ định, kê đơn.'],
        ['QT-10', 'Chi phí xét nghiệm thu một lần cùng hóa đơn cuối lượt khám.'],
        ['QT-11', 'Kê thuốc bệnh nhân bị dị ứng thì bác sĩ phải ghi lý do.'],
        ['QT-12', 'Hóa đơn đã thu không được sửa, chỉ hủy và lập hóa đơn mới; tiền thu thừa được hoàn.'],
        ['QT-13', 'Thanh toán trực tuyến chỉ được ghi nhận khi cổng thanh toán xác nhận.'],
        ['QT-14', 'Chỉ đánh giá lượt khám đã thanh toán, trong 7 ngày; góp ý phải trả lời trong 48 giờ.'],
        ['QT-15', 'Đăng nhập sai 5 lần thì khóa 15 phút; mã OTP hết hạn sau 5 phút.'],
        ['QT-16', 'Trợ lý AI không chẩn đoán thay bác sĩ; gặp dấu hiệu cấp cứu thì hướng dẫn gọi 115.'],
    ], [2, 12.5], can_giua=(0,), ma='quy-tac')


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
     'Toàn bộ chi phí của lượt khám được thu một lần sau khi bác sĩ hoàn tất. Hóa đơn gồm phí khám, chi phí cận lâm '
     'sàng và tiền thuốc, trong đó phần bảo hiểm chi trả được trừ sẵn. Bệnh nhân có thể trả tại quầy bằng tiền mặt, '
     'chuyển khoản hoặc thanh toán trực tuyến qua MoMo, VNPay; với thanh toán trực tuyến, hóa đơn chỉ được ghi nhận khi '
     'cổng thanh toán xác nhận trực tiếp với máy chủ. Nếu hóa đơn lập sai, quản trị viên hủy và lập hóa đơn thay thế, '
     'phần tiền thu thừa được hoàn lại cho bệnh nhân. {H:bpmn-qt05-thanh-toan} trình bày quy trình này.'),
]


def quy_trinh(bc):
    bc.muc('Mô hình hóa quy trình nghiệp vụ')
    bc.tieu_muc('Tác nhân của hệ thống')
    bc.doan('Hệ thống phục vụ năm nhóm người dùng, ngoài ra còn có bộ hẹn giờ tự chạy các tác vụ định kỳ và một số '
            'hệ thống bên ngoài. Vai trò của từng tác nhân được trình bày trong {B:tac-nhan}.')
    bc.bang('Danh sách tác nhân', ['Tác nhân', 'Vai trò'], [
        ['Khách', 'Xem thông tin phòng khám, lịch trống, đăng ký tài khoản'],
        ['Bệnh nhân', 'Đặt lịch, theo dõi lượt khám, xem hồ sơ, thanh toán, đánh giá, hỏi trợ lý AI'],
        ['Lễ tân', 'Duyệt lịch, đặt lịch hộ, tiếp đón, thu tiền, hoàn tiền'],
        ['Bác sĩ', 'Đăng ký ca, khám bệnh, chỉ định xét nghiệm, kê đơn'],
        ['Bác sĩ cận lâm sàng', 'Thực hiện xét nghiệm, chẩn đoán hình ảnh và trả kết quả'],
        ['Quản trị viên', 'Quản lý danh mục, tài khoản, lịch làm việc, thống kê'],
        ['Bộ hẹn giờ', 'Tự hủy lịch quá hạn, nhắc lịch, đối soát thanh toán'],
        ['Hệ thống ngoài', 'Dịch vụ email/SMS, mô hình AI, cổng thanh toán MoMo, VNPay'],
    ], [4, 10.5], ma='tac-nhan')
    bc.doan('Về mặt phân quyền, hệ thống chỉ có bốn vai trò là bệnh nhân, lễ tân, bác sĩ và quản trị viên. Bác sĩ cận '
            'lâm sàng thực chất là bác sĩ thuộc khoa Xét nghiệm, Chẩn đoán hình ảnh hoặc Nội soi và được giao một phòng '
            'phụ trách. Dựa vào khoa của bác sĩ, hệ thống hiển thị đúng màn hình làm việc và chỉ cho bác sĩ cận lâm sàng '
            'thấy các phiếu chỉ định thuộc phòng mình.')
    bc.tieu_muc('Quy trình nghiệp vụ tổng quát')
    bc.doan('Hoạt động của phòng khám gồm năm quy trình chính là thiết lập lịch làm việc, đặt lịch khám, tiếp đón, khám '
            'bệnh và cận lâm sàng, thanh toán; bên cạnh đó là các quy trình hỗ trợ như chăm sóc sau khám, thống kê báo cáo, '
            'đánh giá và xử lý góp ý, cùng các tác vụ hệ thống tự chạy định kỳ.')
    bc.doan('Một lượt khám bắt đầu khi quản trị viên lập lịch làm việc và hệ thống công bố các khung giờ còn trống. Bệnh '
            'nhân đặt lịch, đến đúng hẹn thì qua quầy tiếp đón; nếu quá giờ mà không đến, hệ thống tự đánh dấu vắng mặt và '
            'trả lại khung giờ. Bác sĩ khám, chỉ định cận lâm sàng khi cần, sau đó kết luận, kê đơn và hoàn tất. Hệ thống '
            'lập hóa đơn đã trừ phần bảo hiểm và bệnh nhân thanh toán. Sau đó bệnh nhân có thể xem lại hồ sơ, hỏi trợ lý '
            'sức khỏe và đánh giá, còn quản trị viên theo dõi thống kê và xử lý góp ý. Toàn bộ luồng này được thể hiện '
            'trong {H:bpmn-tong-quat}, mỗi quy trình chính được vẽ chi tiết ở mục tiếp theo.')
    bc.hinh_ngang(('sd-bpmn-tong-quat.png', 'Sơ đồ BPMN tổng quát quy trình khám bệnh tại phòng khám'))
    bc.tieu_muc('Năm quy trình chính')
    for ten, f, dien_giai in QUY_TRINH:
        bc.doan(dien_giai)
        bc.hinh_ngang((f'sd-{f}.png', 'Sơ đồ BPMN ' + ten[0].lower() + ten[1:]))


# ------------------------------------------------------------------ 2.3, 2.4


def yeu_cau_chuc_nang(bc):
    bc.muc('Yêu cầu chức năng')
    bc.doan('Dựa trên các quy trình đã mô tả, hệ thống cần cung cấp các nhóm chức năng sau:')
    bc.gach([
        '**Tài khoản:** đăng ký, đăng nhập (cả bằng Google), quên và đổi mật khẩu; quản trị viên tạo, khóa tài khoản '
        'nhân viên và phân quyền.',
        '**Danh mục:** quản lý chuyên khoa, bác sĩ, dịch vụ, thuốc, phòng, mã bệnh và sơ đồ mặt bằng phòng khám.',
        '**Lịch làm việc:** tạo ca làm việc cho bác sĩ, bác sĩ đăng ký ca, xin nghỉ, đổi ca.',
        '**Đặt lịch:** bệnh nhân xem giờ trống, đặt, hủy, đổi lịch cho mình hoặc người thân; lễ tân duyệt lịch và đặt '
        'lịch hộ; hệ thống nhắc lịch.',
        '**Tiếp đón:** check-in, cấp số thứ tự, hiển thị hàng chờ và gợi ý thứ tự đi các phòng xét nghiệm.',
        '**Khám bệnh:** bác sĩ gọi khám, ghi chẩn đoán, chỉ định xét nghiệm, kê đơn có cảnh báo dị ứng và trùng thuốc; '
        'bác sĩ cận lâm sàng trả kết quả; bệnh nhân xem hồ sơ sức khỏe.',
        '**Thanh toán:** thu tiền mặt, chuyển khoản, thanh toán qua MoMo, VNPay; hủy hóa đơn và hoàn tiền.',
        '**Thống kê, phản hồi:** thống kê lượt khám, doanh thu, xuất báo cáo; bệnh nhân đánh giá và góp ý.',
        '**Trợ lý sức khỏe:** trả lời câu hỏi sức khỏe, gợi ý chuyên khoa, cảnh báo dấu hiệu cấp cứu, tra cứu lịch hẹn '
        'và hóa đơn.',
    ])


def yeu_cau_phi_chuc_nang(bc):
    bc.muc('Yêu cầu phi chức năng')
    bc.doan('Bên cạnh các chức năng, hệ thống còn phải đáp ứng những yêu cầu về bảo mật, hiệu năng và khả năng sử dụng '
            'được nêu trong {B:yc-pcn}. Mỗi yêu cầu được đánh mã để tiện đối chiếu với kết quả kiểm tra ở chương 4.')
    bc.bang('Yêu cầu phi chức năng của hệ thống', ['Mã', 'Yêu cầu'], [
        ['PCN-01', 'Mật khẩu được mã hóa một chiều, không lưu dạng rõ; tối thiểu 8 ký tự gồm chữ và số.'],
        ['PCN-02', 'Đăng nhập sai 5 lần liên tiếp thì tài khoản bị khóa 15 phút.'],
        ['PCN-03', 'Phiên đăng nhập hết hạn sau 30 ngày; đăng xuất hoặc đổi mật khẩu thì phiên cũ mất hiệu lực.'],
        ['PCN-04', 'Mỗi người chỉ dùng được chức năng và xem được dữ liệu đúng vai trò của mình.'],
        ['PCN-05', 'Mọi lượt xem, sửa hồ sơ bệnh án được ghi lại; thông tin cá nhân không gửi ra dịch vụ AI.'],
        ['PCN-06', 'Hồ sơ, kết quả xét nghiệm, hóa đơn đã hoàn tất thì không sửa được.'],
        ['PCN-07', 'Hai người không đặt được cùng một khung giờ; không cấp trùng số thứ tự.'],
        ['PCN-08', 'Các màn hình thường dùng phản hồi trong vòng 1 giây.'],
        ['PCN-09', 'Mỗi người hỏi trợ lý tối đa 20 câu mỗi phút.'],
        ['PCN-10', 'Tệp tải lên được kiểm tra đúng định dạng và giới hạn dung lượng.'],
        ['PCN-11', 'Chỉ máy chủ web mở ra ngoài; cơ sở dữ liệu và mô hình AI chỉ truy cập nội bộ.'],
        ['PCN-12', 'Giao diện tiếng Việt, dùng được trên cả điện thoại và máy tính.'],
        ['PCN-13', 'Trợ lý AI chạy được khi không có Internet và luôn có câu trả lời dự phòng.'],
        ['PCN-14', 'Cấu trúc cơ sở dữ liệu có quản lý phiên bản; có bộ kiểm thử tự động.'],
        ['PCN-15', 'Có ít nhất 100 bệnh nhân, 200 lượt khám và 50 bản ghi danh mục để thử nghiệm.'],
    ], [2, 12.5], can_giua=(0,), ma='yc-pcn')


# ------------------------------------------------------------------ 2.5
def use_case(bc):
    bc.muc('Sơ đồ use case tổng quát')
    bc.doan('Sơ đồ use case tổng quát ở {H:uc-tong-quat} cho thấy các chức năng chính của hệ thống và tác nhân sử dụng '
            'chúng. Bệnh nhân đặt lịch, theo dõi lượt khám, xem hồ sơ sức khỏe, thanh toán, đánh giá và hỏi trợ lý AI. Lễ '
            'tân duyệt lịch, đặt lịch hộ, tiếp đón và thu tiền. Bác sĩ đăng ký ca, khám bệnh, chỉ định và kê đơn, còn bác '
            'sĩ cận lâm sàng thực hiện và trả kết quả. Quản trị viên quản lý danh mục, tài khoản, lịch làm việc, hóa đơn, '
            'thống kê và kho kiến thức của trợ lý.')
    bc.doan('Các chức năng được gom thành năm use case chính theo đề cương là đặt lịch khám, quản lý lịch làm việc bác '
            'sĩ, khám bệnh và kê đơn, thanh toán hóa đơn, quản lý danh mục và thống kê báo cáo; ngoài ra còn nhóm tài khoản '
            'và nhóm trợ lý AI. Mỗi nhóm được phân rã và đặc tả ở mục tiếp theo.')
    bc.hinh_ngang('sd-uc-tong-quat.png', 'Sơ đồ use case tổng quát của hệ thống')
