"""Chương 2. Khảo sát và phân tích hệ thống (PI 1.1, 1.2, 1.3)."""


def viet(bc):
    bc.chuong_moi('Khảo sát và phân tích hệ thống')
    bc.doan('Chương này trình bày kết quả khảo sát quy trình nghiệp vụ tại phòng khám đa khoa, mô hình hóa các quy trình '
            'bằng sơ đồ BPMN, xác định yêu cầu chức năng và phi chức năng, xây dựng sơ đồ use case và đặc tả các use case '
            'chính của hệ thống. Cách tiếp cận phân tích yêu cầu tuân theo quy trình kỹ nghệ yêu cầu gồm thu thập, phân '
            'tích, đặc tả và thẩm định [3].')
    khao_sat(bc)
    quy_trinh(bc)
    yeu_cau_chuc_nang(bc)
    yeu_cau_phi_chuc_nang(bc)
    use_case(bc)
    dac_ta(bc)
    ke_hoach(bc)


# ------------------------------------------------------------------ 2.1
def khao_sat(bc):
    bc.muc('Khảo sát hiện trạng')
    bc.tieu_muc('Mô tả hoạt động của phòng khám')
    bc.doan('Phòng khám được khảo sát hoạt động theo mô hình khám ngoại trú, làm việc hai buổi mỗi ngày (sáng 7h00 – '
            '11h30, chiều 13h30 – 17h00). Phòng khám có năm chuyên khoa lâm sàng (Nội tổng quát, Nhi, Tai Mũi Họng, Da '
            'liễu, Tiêu hóa), bốn loại phòng cận lâm sàng (xét nghiệm, X-quang, siêu âm, nội soi), quầy lễ tân kiêm thu '
            'ngân và bộ phận quản lý. Nhân sự gồm lễ tân, bác sĩ khám bệnh, bác sĩ/kỹ thuật viên cận lâm sàng và quản trị '
            'viên. Bệnh nhân gồm người khám dịch vụ và người có thẻ BHYT.')
    bc.doan('Qua tìm hiểu quy trình làm việc và các biểu mẫu đang dùng, hoạt động của phòng khám được chia thành các '
            'nhóm công việc: lập lịch làm việc cho bác sĩ; tiếp nhận lịch hẹn qua điện thoại hoặc tại quầy; tiếp đón, '
            'kiểm tra thẻ BHYT, cấp số thứ tự; khám bệnh và ghi hồ sơ; chỉ định và thực hiện cận lâm sàng; thu tiền; trả '
            'kết quả; tổng hợp báo cáo. Các biểu mẫu dữ liệu chính được tổng hợp trong Bảng 2.1.')
    bc.bang('Các biểu mẫu dữ liệu thu thập được khi khảo sát', ['Biểu mẫu', 'Bộ phận lập', 'Thông tin chính'], [
        ['Sổ hẹn khám', 'Lễ tân', 'Họ tên, số điện thoại, chuyên khoa, bác sĩ, ngày giờ hẹn, lý do khám'],
        ['Phiếu khám bệnh', 'Lễ tân', 'Số thứ tự, phòng khám, thông tin hành chính, mã thẻ BHYT, mức hưởng'],
        ['Hồ sơ bệnh án ngoại trú', 'Bác sĩ', 'Mạch, huyết áp, nhiệt độ, cân nặng, triệu chứng, chẩn đoán (mã ICD-10), '
                                             'lời dặn, ngày tái khám'],
        ['Phiếu chỉ định cận lâm sàng', 'Bác sĩ', 'Dịch vụ chỉ định, phòng thực hiện, chẩn đoán sơ bộ, yêu cầu'],
        ['Phiếu kết quả xét nghiệm / chẩn đoán hình ảnh', 'Phòng CLS', 'Chỉ số và khoảng tham chiếu, mô tả, kết luận, '
                                                                      'ảnh hoặc tệp kết quả'],
        ['Đơn thuốc', 'Bác sĩ', 'Tên thuốc, hoạt chất, số lượng, liều dùng, cách dùng, số ngày'],
        ['Biên lai, hóa đơn', 'Thu ngân', 'Các khoản phí, phần BHYT chi trả, phần bệnh nhân trả, hình thức thanh toán'],
        ['Lịch làm việc', 'Quản lý', 'Bác sĩ, ngày, buổi, phòng khám'],
    ], [3, 2, 6])
    bc.tieu_muc('Đánh giá hiện trạng')
    bc.doan('Quy trình thủ công bộc lộ một số hạn chế:')
    bc.gach([
        'Bệnh nhân chỉ đặt lịch được trong giờ hành chính qua điện thoại, không biết trước khung giờ nào còn trống; lễ '
        'tân dễ ghi trùng lịch khi nhiều người gọi cùng lúc.',
        'Bệnh nhân không biết mình còn bao lâu nữa đến lượt, phải ngồi chờ tại sảnh; khi có chỉ định cận lâm sàng không '
        'biết nên đi phòng nào trước.',
        'Bác sĩ khó tra cứu tiền sử, dị ứng, kết quả lần khám trước; nguy cơ kê thuốc trùng hoạt chất hoặc gây dị ứng.',
        'Tính tiền có BHYT phức tạp (giá dịch vụ, giá BHYT, mức hưởng), dễ sai sót khi tính tay.',
        'Ban quản lý không có số liệu tức thời về lượt khám, doanh thu, tỉ lệ hủy lịch và mức độ hài lòng của bệnh nhân.',
    ])
    bc.doan('Từ đó, hệ thống cần số hóa toàn bộ quy trình trên một cơ sở dữ liệu chung, cho bệnh nhân tự đặt lịch và theo '
            'dõi lượt khám, đồng thời tự động hóa các tính toán và nhắc việc cho nhân viên.')


# ------------------------------------------------------------------ 2.2
def quy_trinh(bc):
    bc.muc('Mô hình hóa quy trình nghiệp vụ')
    bc.tieu_muc('Tác nhân của hệ thống')
    bc.bang('Danh sách tác nhân', ['STT', 'Tác nhân', 'Loại', 'Mô tả'], [
        ['1', 'Khách', 'Chính', 'Người chưa đăng nhập: xem thông tin phòng khám, bác sĩ, lịch trống, đăng ký tài khoản'],
        ['2', 'Bệnh nhân', 'Chính', 'Đặt lịch cho bản thân và người thân, theo dõi lượt khám, xem hồ sơ sức khỏe, thanh '
                                    'toán trực tuyến, đánh giá, dùng trợ lý AI'],
        ['3', 'Lễ tân', 'Chính', 'Duyệt lịch hẹn, đặt lịch hộ, tiếp đón, kiểm tra thẻ BHYT, check-in, thu tiền, hoàn tiền'],
        ['4', 'Bác sĩ', 'Chính', 'Đăng ký ca, khám bệnh, ghi hồ sơ, chỉ định cận lâm sàng, kê đơn'],
        ['5', 'Bác sĩ cận lâm sàng', 'Chính', 'Tiếp nhận phiếu chỉ định của phòng phụ trách, thực hiện, nhập và trả kết quả'],
        ['6', 'Quản trị viên', 'Chính', 'Quản lý danh mục, tài khoản, phân quyền, lịch làm việc, thống kê, góp ý'],
        ['7', 'Bộ hẹn giờ hệ thống', 'Chính', 'Kích hoạt tác vụ định kỳ: hủy lịch quá giờ chưa duyệt, đánh dấu vắng mặt, '
                                              'nhắc lịch, mời đánh giá'],
        ['8', 'Dịch vụ thông báo', 'Phụ', 'Gửi email (SMTP) và tin nhắn SMS'],
        ['9', 'Dịch vụ LLM', 'Phụ', 'Mô hình ngôn ngữ (Ollama/Qwen2.5 hoặc Claude) cho trợ lý AI, phân tích đánh giá'],
        ['10', 'Cổng thanh toán', 'Phụ', 'Ví MoMo, cổng VNPay xử lý thanh toán trực tuyến'],
    ], [1, 3, 2, 8], can_giua=(0, 2))
    bc.tieu_muc('Danh sách quy trình nghiệp vụ')
    bc.doan('Hoạt động của phòng khám được mô hình hóa thành các quy trình nghiệp vụ trong Bảng 2.3. Năm quy trình chính '
            'được vẽ bằng ký pháp BPMN ở các hình 2.1 đến 2.5, đặt liên tiếp ở cuối mục này.')
    bc.bang('Danh sách quy trình nghiệp vụ', ['Mã', 'Quy trình', 'Mô tả tóm tắt'], [
        ['QT01', 'Thiết lập lịch làm việc', 'Quản trị viên tạo ca hoặc duyệt ca bác sĩ đăng ký; hệ thống sinh khung giờ'],
        ['QT02', 'Đặt lịch khám', 'Bệnh nhân đặt trên web, lễ tân duyệt; hoặc lễ tân đặt hộ và xác nhận ngay'],
        ['QT03', 'Tiếp đón và check-in', 'Lễ tân đối chiếu, kiểm tra thẻ BHYT, check-in, cấp số thứ tự'],
        ['QT04', 'Khám bệnh và cận lâm sàng', 'Bác sĩ khám, chỉ định cận lâm sàng; phòng CLS trả kết quả; bác sĩ kết '
                                             'luận, kê đơn, hoàn tất'],
        ['QT05', 'Thanh toán và hoàn tiền', 'Hóa đơn cuối lượt khám (phí khám, CLS, thuốc trừ BHYT); thu tiền mặt, '
                                           'chuyển khoản, MoMo, VNPay; hoàn tiền khi có sai lệch'],
        ['QT06', 'Chăm sóc sau khám', 'Bệnh nhân xem hồ sơ, kết quả, biểu đồ chỉ số, hỏi trợ lý AI'],
        ['QT07', 'Tác vụ định kỳ', 'Hủy lịch quá giờ chưa duyệt, đánh dấu vắng mặt, nhắc lịch, cập nhật thời gian chờ, '
                                  'mời đánh giá'],
        ['QT08', 'Thống kê báo cáo', 'Thống kê lượt khám, doanh thu, hủy lịch, hiệu suất bác sĩ, xuất báo cáo'],
        ['QT09', 'Đánh giá và xử lý góp ý', 'Bệnh nhân đánh giá, góp ý; quản trị viên phản hồi trong 48 giờ'],
    ], [1.3, 4, 7], can_giua=(0,))

    bc.tieu_muc('Quy trình thiết lập lịch làm việc (QT01)')
    bc.doan('Lịch làm việc được hình thành theo hai cách: quản trị viên chủ động tạo ca cho bác sĩ theo khoảng ngày, hoặc '
            'bác sĩ đăng ký ca muốn làm và quản trị viên duyệt. Khi tạo ca, hệ thống kiểm tra bác sĩ và phòng không bị '
            'trùng ca, sau đó tự sinh các khung giờ khám theo thời lượng quy định (mặc định 15 phút). Khi bác sĩ xin nghỉ '
            'hoặc đổi ca, quản trị viên duyệt; các lịch hẹn liên quan được chuyển sang bác sĩ cùng chuyên khoa còn trống '
            'đúng giờ, không có thì bị hủy kèm thông báo cho bệnh nhân (Hình 2.1).')
    bc.tieu_muc('Quy trình đặt lịch khám (QT02)')
    bc.doan('Bệnh nhân có tài khoản tự đặt lịch trên web: chọn người khám (bản thân hoặc người thân), chuyên khoa, bác sĩ, '
            'ngày và khung giờ trống. Bệnh nhân gọi điện hoặc đến trực tiếp thì lễ tân tìm hoặc tạo hồ sơ theo số điện '
            'thoại và đặt lịch hộ. Hệ thống khóa dòng khung giờ, kiểm tra khung giờ còn trống, không trùng giờ với lịch '
            'khác của bệnh nhân và bệnh nhân có tối đa 3 lịch chưa hoàn thành, rồi tạo lượt khám và giữ khung giờ. Lịch '
            'do lễ tân đặt hộ được xác nhận ngay. Lịch do bệnh nhân tự đặt ở trạng thái Chờ xác nhận; lễ tân duyệt thì '
            'chuyển Đã xác nhận, từ chối thì lịch bị hủy và khung giờ được trả lại; nếu tới giờ khám vẫn chưa được duyệt, '
            'hệ thống tự hủy lịch (Hình 2.2).')
    bc.tieu_muc('Quy trình tiếp đón và check-in (QT03)')
    bc.doan('Mọi bệnh nhân check-in tại quầy tiếp đón. Lễ tân tra cứu lịch hẹn theo mã lịch hẹn hoặc số điện thoại, đối '
            'chiếu giấy tờ; khách chưa có lịch được đặt lịch vãng lai vào khung giờ còn trống trong ngày. Nếu bệnh nhân có '
            'thẻ BHYT, hệ thống giám định thẻ: còn hạn tại ngày khám, trùng họ tên và ngày sinh với hồ sơ, mức hưởng theo '
            'mã thẻ. Sau khi check-in, hệ thống cấp số thứ tự, xếp bệnh nhân vào hàng chờ của bác sĩ, chuẩn bị bản tóm tắt '
            'tiền sử và tính thời gian chờ dự kiến để bệnh nhân theo dõi trên điện thoại (Hình 2.3).')
    bc.tieu_muc('Quy trình khám bệnh và cận lâm sàng (QT04)')
    bc.doan('Bác sĩ gọi bệnh nhân từ hàng chờ, ghi sinh hiệu, triệu chứng và chẩn đoán sơ bộ. Nếu cần cận lâm sàng, bác '
            'sĩ chỉ định các dịch vụ; mỗi dịch vụ là một phiếu, chi phí được chốt tại thời điểm chỉ định và phiếu **vào '
            'thẳng hàng chờ của phòng cận lâm sàng**, không thu tiền trước – toàn bộ chi phí được thu một lần trên hóa đơn '
            'cuối lượt khám. Hệ thống gợi ý thứ tự đi các phòng (dịch vụ cần nhịn ăn làm trước, dịch vụ phải làm trước dịch '
            'vụ khác, phòng gần và vắng làm trước) và chỉ đường trên sơ đồ mặt bằng. Bác sĩ cận lâm sàng gọi bệnh nhân, '
            'thực hiện, nhập và trả kết quả (chỉ số xét nghiệm, ảnh, PDF) cho bác sĩ chỉ định. Khi mọi phiếu đã có kết quả, '
            'bệnh nhân được đưa lên đầu hàng chờ; bác sĩ gọi lại, xác nhận đã xem kết quả, chọn mã bệnh ICD-10, kê đơn '
            '(hệ thống cảnh báo thuốc trùng dị ứng hoặc trùng hoạt chất) và hoàn tất. Hồ sơ bị khóa, hóa đơn được lập và '
            'bệnh nhân nhận thông báo (Hình 2.4).')
    bc.tieu_muc('Quy trình thanh toán và hoàn tiền (QT05)')
    bc.doan('Khi bác sĩ hoàn tất, hệ thống lập hóa đơn gồm phí khám, các dịch vụ cận lâm sàng và thuốc; với mỗi khoản, '
            'phần BHYT chi trả bằng giá BHYT nhân mức hưởng nếu thẻ hợp lệ, bệnh nhân trả phần còn lại. Bệnh nhân đến quầy '
            'thu ngân trả tiền mặt hoặc chuyển khoản (lễ tân xác nhận), hoặc thanh toán qua ví MoMo, cổng VNPay: thu ngân '
            'đưa mã QR hoặc bệnh nhân tự thanh toán trong mục Hóa đơn của tôi; cổng thanh toán gọi lại hệ thống để xác nhận. '
            'Hóa đơn đã thanh toán không sửa được; nếu sai sót, quản trị viên hủy và hệ thống lập hóa đơn thay thế, phần '
            'thu thừa thành đề nghị hoàn tiền. Thẻ BHYT được xác minh sau khi đã thu theo giá dịch vụ cũng sinh phiếu hoàn; '
            'phiếu hoàn trên 1.000.000 đồng cần quản trị viên duyệt. Hai giờ sau khi thanh toán, bệnh nhân nhận lời mời '
            'đánh giá (Hình 2.5).')
    bc.hinh_ngang(('sd-bpmn-qt01-lich-lam-viec.png', 'Sơ đồ BPMN quy trình thiết lập lịch làm việc'),
                  ('sd-bpmn-qt02-dat-lich.png', 'Sơ đồ BPMN quy trình đặt lịch khám'),
                  ('sd-bpmn-qt03-tiep-don.png', 'Sơ đồ BPMN quy trình tiếp đón và check-in'),
                  ('sd-bpmn-qt04-kham-cls.png', 'Sơ đồ BPMN quy trình khám bệnh và cận lâm sàng'),
                  ('sd-bpmn-qt05-thanh-toan.png', 'Sơ đồ BPMN quy trình thanh toán'))
    bc.tieu_muc('Vòng đời trạng thái của lượt khám')
    bc.doan('Mỗi lịch hẹn tương ứng với một lượt khám. Lượt khám đi qua các trạng thái theo thứ tự cố định, được bảo vệ '
            'bằng trigger trong cơ sở dữ liệu để không thể chuyển sai thứ tự (Bảng 2.4).')
    bc.bang('Các trạng thái của lượt khám', ['Trạng thái', 'Ý nghĩa', 'Chuyển tiếp'], [
        ['Chờ xác nhận', 'Bệnh nhân vừa đặt lịch trên web', 'Đã xác nhận (lễ tân duyệt), Đã hủy'],
        ['Đã xác nhận', 'Lịch hẹn đã được xác nhận', 'Đã check-in, Đã hủy, Vắng mặt'],
        ['Đã check-in', 'Bệnh nhân đã đến, có số thứ tự', 'Đang khám'],
        ['Đang khám', 'Bác sĩ đang khám', 'Chờ cận lâm sàng, Hoàn thành'],
        ['Chờ cận lâm sàng', 'Còn phiếu chỉ định chưa có kết quả', 'Đã có kết quả'],
        ['Đã có kết quả', 'Mọi phiếu còn hiệu lực đã có kết quả', 'Đang khám (bác sĩ gọi lại)'],
        ['Hoàn thành', 'Hồ sơ đã hoàn tất, không được sửa', '–'],
        ['Đã hủy / Vắng mặt', 'Bị hủy, bị từ chối, quá giờ chưa duyệt; quá giờ hẹn 30 phút chưa check-in', '–'],
    ], [3, 5, 4])


# ------------------------------------------------------------------ 2.3, 2.4
def yeu_cau_chuc_nang(bc):
    bc.muc('Yêu cầu chức năng')
    bc.doan('Từ các quy trình nghiệp vụ, yêu cầu chức năng của hệ thống được tổng hợp theo nhóm người dùng trong Bảng 2.5. '
            'Mỗi yêu cầu được gắn mã để đối chiếu với use case và kịch bản kiểm thử.')
    bc.bang('Bảng yêu cầu chức năng', ['Mã', 'Yêu cầu chức năng', 'Tác nhân'], [
        ['CN01', 'Đăng ký tài khoản, xác thực email bằng OTP, đăng nhập bằng email/SĐT hoặc Google, khôi phục và đổi '
                 'mật khẩu', 'Khách, người dùng'],
        ['CN02', 'Quản lý thông tin cá nhân, ảnh đại diện; xem thông báo', 'Người dùng'],
        ['CN03', 'Quản lý hồ sơ người thân (tối đa 5 hồ sơ), liên kết hồ sơ có sẵn bằng OTP', 'Bệnh nhân'],
        ['CN04', 'Xem thông tin phòng khám, chuyên khoa, bác sĩ, bảng giá, lịch trống', 'Khách'],
        ['CN05', 'Đặt lịch khám theo chuyên khoa, bác sĩ, khung giờ (chờ lễ tân xác nhận); hủy, đổi lịch; đăng ký danh '
                 'sách chờ', 'Bệnh nhân'],
        ['CN06', 'Theo dõi lượt khám hôm nay: số thứ tự, thời gian chờ dự kiến, chỉ đường đến phòng', 'Bệnh nhân'],
        ['CN07', 'Xem hồ sơ sức khỏe, kết quả cận lâm sàng, biểu đồ chỉ số qua các lần khám, hóa đơn', 'Bệnh nhân'],
        ['CN08', 'Thanh toán hóa đơn trực tuyến qua MoMo, VNPay', 'Bệnh nhân'],
        ['CN09', 'Đánh giá sau khám, gửi và theo dõi góp ý, khiếu nại', 'Bệnh nhân'],
        ['CN10', 'Hỏi đáp với trợ lý sức khỏe AI, giải thích kết quả khám', 'Khách, bệnh nhân'],
        ['CN11', 'Duyệt hoặc từ chối lịch hẹn đặt trên web; tra cứu, hủy lịch hẹn; đặt lịch hộ; tạo hồ sơ bệnh nhân',
         'Lễ tân'],
        ['CN12', 'Check-in, kiểm tra thẻ BHYT, đánh dấu vắng mặt, màn hình gọi số', 'Lễ tân'],
        ['CN13', 'Thanh toán hóa đơn cuối lượt khám (phí khám, cận lâm sàng, thuốc) bằng tiền mặt, chuyển khoản, '
                 'MoMo, VNPay; lập và chi phiếu hoàn tiền', 'Lễ tân'],
        ['CN14', 'Đăng ký ca, xem lịch làm việc, xin nghỉ hoặc đổi ca', 'Bác sĩ'],
        ['CN15', 'Xem hàng chờ, gọi khám, ghi hồ sơ bệnh án, chẩn đoán ICD-10, xem tóm tắt tiền sử', 'Bác sĩ'],
        ['CN16', 'Chỉ định cận lâm sàng, xem kết quả, kê đơn có cảnh báo dị ứng, hoàn tất lượt khám', 'Bác sĩ'],
        ['CN17', 'Tiếp nhận phiếu chỉ định, nhập kết quả xét nghiệm, chẩn đoán hình ảnh, nội soi; trả và đính chính '
                 'kết quả', 'Bác sĩ CLS'],
        ['CN18', 'Quản lý danh mục: chuyên khoa, bác sĩ, dịch vụ, thuốc, phòng, mẫu chỉ số, ICD-10, sơ đồ mặt bằng, '
                 'cấu hình', 'Quản trị viên'],
        ['CN19', 'Quản lý tài khoản nhân viên, vai trò, phân quyền chi tiết, xem nhật ký thao tác và truy cập hồ sơ',
         'Quản trị viên'],
        ['CN20', 'Tạo ca làm việc, duyệt đăng ký ca, duyệt xin nghỉ/đổi ca, khóa mở khung giờ', 'Quản trị viên'],
        ['CN21', 'Dashboard, thống kê lượt khám, doanh thu, hủy lịch, hiệu suất bác sĩ; xuất Excel (CSV), in PDF',
         'Quản trị viên'],
        ['CN22', 'Xem báo cáo phân tích đánh giá, xử lý góp ý; quản lý kho kiến thức của trợ lý AI', 'Quản trị viên'],
        ['CN23', 'Tự động hủy lịch quá giờ chưa duyệt, nhắc lịch, đánh dấu vắng mặt, cập nhật thời gian chờ, mời '
                 'đánh giá', 'Bộ hẹn giờ'],
    ], [1.2, 8, 2.5], can_giua=(0,))


def yeu_cau_phi_chuc_nang(bc):
    bc.muc('Yêu cầu phi chức năng')
    bc.bang('Bảng yêu cầu phi chức năng', ['Mã', 'Nhóm', 'Yêu cầu chi tiết'], [
        ['PCN01', 'Bảo mật', 'Mật khẩu băm bằng PBKDF2-SHA256, tối thiểu 8 ký tự gồm chữ và số; khóa tài khoản 15 phút '
                             'sau 5 lần đăng nhập sai'],
        ['PCN02', 'Bảo mật', 'Phiên đăng nhập dùng token ngẫu nhiên, chỉ lưu mã băm SHA-256 trong CSDL; thu hồi phiên khi '
                             'đổi mật khẩu hoặc khóa tài khoản'],
        ['PCN03', 'Phân quyền', 'Mọi API được kiểm tra quyền dạng NHOM.HANH_DONG; quản trị viên bớt được quyền của từng '
                                'tài khoản; bác sĩ cận lâm sàng chỉ thấy phiếu của phòng được phân công'],
        ['PCN04', 'Riêng tư', 'Mọi lượt xem, sửa hồ sơ bệnh án được ghi nhật ký; dữ liệu gửi tới dịch vụ AI được che '
                              'thông tin định danh'],
        ['PCN05', 'Toàn vẹn dữ liệu', 'Ràng buộc khóa ngoại, CHECK, UNIQUE và 18 trigger chặn thao tác sai nghiệp vụ; '
                                      'hồ sơ đã hoàn tất không được sửa'],
        ['PCN06', 'Đồng thời', 'Hai người không thể đặt cùng một khung giờ: khóa dòng khi đặt và ràng buộc UNIQUE '
                               ''],
        ['PCN07', 'Hiệu năng', 'Các thao tác thông thường phản hồi dưới 2 giây; danh sách lớn có phân trang và chỉ mục'],
        ['PCN08', 'Khả dụng', 'Giao diện tiếng Việt, đáp ứng trên máy tính và điện thoại; thông báo lỗi rõ ràng, trích '
                              'đúng quy tắc vi phạm'],
        ['PCN09', 'Triển khai', 'Chạy bằng Docker Compose; máy chủ web Apache có cấu hình bảo mật cơ bản; cấu hình nhạy '
                                'cảm đặt trong tệp .env, không đưa vào mã nguồn'],
        ['PCN10', 'Bảo trì', 'Cấu trúc CSDL quản lý bằng Flyway; mã nguồn chia lớp controller – service – repository; có '
                             'kịch bản kiểm thử hồi quy tự động'],
        ['PCN11', 'Trí tuệ nhân tạo', 'Trợ lý chạy được không cần Internet (Ollama trên máy chủ); có phương án dự phòng '
                                      'khi mô hình không phản hồi; luôn kèm lưu ý tham khảo'],
    ], [1.4, 2.4, 8], can_giua=(0,))


# ------------------------------------------------------------------ 2.5
def use_case(bc):
    bc.muc('Sơ đồ use case')
    bc.tieu_muc('Sơ đồ use case tổng quát')
    bc.doan('Hệ thống có 15 gói chức năng. Hình 2.6 là sơ đồ use case tổng quát, mỗi hình elip là một gói chức năng gắn '
            'với các tác nhân sử dụng; Hình 2.7 thể hiện quan hệ kế thừa giữa các tác nhân: Bệnh nhân, Lễ tân, Bác sĩ, '
            'Bác sĩ cận lâm sàng, Quản trị viên kế thừa tác nhân trừu tượng Người dùng; Bệnh nhân kế thừa Khách.')
    bc.hinh_ngang('sd-uc-tong-quat.png', 'Sơ đồ use case tổng quát của hệ thống')
    bc.hinh('sd-uc-phan-cap-tac-nhan.png', 'Sơ đồ phân cấp tác nhân', rong=10)
    bc.tieu_muc('Các use case chính')
    bc.doan('Năm use case chính của hệ thống và các use case hỗ trợ được tổng hợp trong Bảng 2.7.')
    bc.bang('Danh sách use case chính', ['STT', 'Use case chính', 'Use case thành phần', 'Tác nhân'], [
        ['1', 'Quản lý danh mục', 'UC3.1 – UC3.9: chuyên khoa, bác sĩ, dịch vụ, thuốc, phòng, mẫu chỉ số, ICD-10, mặt '
                                  'bằng, cấu hình', 'Quản trị viên'],
        ['2', 'Quản lý lịch làm việc', 'UC4.1 – UC4.5: tạo ca, đăng ký ca, duyệt ca, khóa/mở khung giờ, xem lịch',
         'Quản trị viên, Bác sĩ'],
        ['3', 'Quản lý đặt lịch khám', 'UC5.3, UC6.1 – UC6.5, UC6.8, UC7.1 – UC7.7: xem lịch trống, đặt, hủy, đổi lịch, danh '
                                       'sách chờ, duyệt lịch, đặt hộ, check-in, BHYT', 'Bệnh nhân, Lễ tân'],
        ['4', 'Quản lý khám bệnh và hồ sơ bệnh án', 'UC8.1, UC8.2, UC8.4 – UC8.9, UC9.1 – UC9.6, UC11.1 – UC11.3: gọi khám, hồ sơ, '
                                                     'chỉ định, kết quả CLS, kê đơn, hồ sơ sức khỏe',
         'Bác sĩ, Bác sĩ CLS, Bệnh nhân'],
        ['5', 'Thống kê báo cáo', 'UC13.1 – UC13.3: dashboard, thống kê và xuất báo cáo, phân tích đánh giá',
         'Quản trị viên'],
        ['6', 'Trợ lý AI (hỗ trợ)', 'UC14.1 – UC14.3: hỏi đáp chatbot, tư vấn sau khám, quản lý tri thức',
         'Khách, Bệnh nhân, Quản trị viên'],
    ], [0.8, 3, 6, 3], can_giua=(0,))
    bc.tieu_muc('Phân rã use case Quản lý danh mục')
    bc.doan('Quản trị viên quản lý chín loại danh mục và cấu hình. Use case Quản lý bác sĩ bao hàm việc tạo tài khoản nhân '
            'viên vì mỗi bác sĩ cần một tài khoản đăng nhập (Hình 2.8).')
    bc.hinh('sd-uc-danh-muc.png', 'Sơ đồ phân rã use case Quản lý danh mục', rong=11)
    bc.tieu_muc('Phân rã use case Quản lý lịch làm việc')
    bc.doan('Bác sĩ đăng ký ca và xin nghỉ/đổi ca; quản trị viên tạo ca và duyệt. Các thao tác làm thay đổi lịch đều bao '
            'hàm việc gửi thông báo tới người liên quan (Hình 2.9).')
    bc.hinh('sd-uc-lich-lam-viec.png', 'Sơ đồ phân rã use case Quản lý lịch làm việc')
    bc.tieu_muc('Phân rã use case Quản lý đặt lịch khám')
    bc.hinh('sd-uc-dat-lich.png', 'Sơ đồ phân rã use case Quản lý đặt lịch khám')
    bc.tieu_muc('Phân rã use case Quản lý khám bệnh và hồ sơ bệnh án')
    bc.hinh('sd-uc-kham-benh.png', 'Sơ đồ phân rã use case Quản lý khám bệnh và hồ sơ bệnh án')
    bc.tieu_muc('Phân rã use case Thống kê báo cáo và Trợ lý AI')
    bc.hinh('sd-uc-thong-ke.png', 'Sơ đồ phân rã use case Thống kê báo cáo', rong=12)
    bc.hinh('sd-uc-tro-ly-ai.png', 'Sơ đồ phân rã use case Trợ lý AI', rong=12)


# ------------------------------------------------------------------ 2.6
DAC_TA = [
    ('UC3.1 Quản lý chuyên khoa (đại diện cho các use case danh mục)', [
        ['Tác nhân', 'Quản trị viên'],
        ['Mô tả', 'Thêm, sửa, ngừng hoạt động chuyên khoa và phí khám cơ bản'],
        ['Tiền điều kiện', 'Quản trị viên đã đăng nhập, có quyền DANH_MUC.QUAN_LY'],
        ['Hậu điều kiện', 'Danh mục chuyên khoa được cập nhật; thao tác được ghi nhật ký'],
        ['Luồng chính', '1. Quản trị viên mở Danh mục, chọn thẻ Chuyên khoa.\n2. Hệ thống hiển thị danh sách chuyên khoa '
                        'kèm trạng thái.\n3. Quản trị viên chọn Thêm, nhập tên, mô tả, ảnh, phí khám cơ bản.\n4. Hệ thống '
                        'kiểm tra tên không trùng, phí không âm và lưu.'],
        ['Luồng thay thế', '3a. Sửa: chọn một chuyên khoa, chỉnh thông tin và lưu.\n3b. Ngừng hoạt động: chuyên khoa đã có '
                           'bác sĩ hoặc lượt khám thì chỉ chuyển sang Ngừng hoạt động, không xóa.'],
        ['Ngoại lệ', '4a. Tên đã tồn tại hoặc dữ liệu không hợp lệ: hệ thống báo lỗi tại trường tương ứng.'],
    ]),
    ('UC4.1 Tạo ca làm việc', [
        ['Tác nhân', 'Quản trị viên'],
        ['Mô tả', 'Xếp ca làm việc cho bác sĩ theo khoảng ngày, buổi và phòng'],
        ['Tiền điều kiện', 'Bác sĩ và phòng đang hoạt động'],
        ['Hậu điều kiện', 'Ca làm việc được tạo, các khung giờ khám được sinh tự động'],
        ['Luồng chính', '1. Quản trị viên chọn Tạo ca làm việc.\n2. Chọn bác sĩ, phòng, khoảng ngày, các buổi trong tuần, '
                        'thời lượng khung giờ.\n3. Hệ thống kiểm tra bác sĩ và phòng không trùng ca.\n4. Hệ thống tạo ca, '
                        'sinh khung giờ (sáng 7h00 – 11h30, chiều 13h30 – 17h00) và thông báo cho bác sĩ.'],
        ['Ngoại lệ', '3a. Trùng ca của bác sĩ hoặc phòng: hệ thống liệt kê các ngày bị trùng, chỉ tạo các ngày hợp lệ.'],
    ]),
    ('UC4.2, UC4.3 Đăng ký và duyệt ca làm việc', [
        ['Tác nhân', 'Bác sĩ, Quản trị viên'],
        ['Mô tả', 'Bác sĩ đăng ký buổi làm; quản trị viên duyệt hoặc từ chối'],
        ['Tiền điều kiện', 'Bác sĩ đã đăng nhập'],
        ['Hậu điều kiện', 'Đăng ký ở trạng thái Đã duyệt (kèm ca được tạo) hoặc Từ chối'],
        ['Luồng chính', '1. Bác sĩ chọn ngày, buổi và gửi đăng ký.\n2. Hệ thống lưu đăng ký Chờ duyệt, báo cho quản trị '
                        'viên.\n3. Quản trị viên mở danh sách chờ duyệt, chọn phòng và Duyệt.\n4. Hệ thống tạo ca, sinh '
                        'khung giờ và thông báo cho bác sĩ.'],
        ['Luồng thay thế', '3a. Quản trị viên từ chối và nhập lý do; hệ thống thông báo cho bác sĩ.\n1a. Bác sĩ hủy đăng '
                           'ký khi chưa được duyệt.'],
    ]),
    ('UC6.1 Đặt lịch khám', [
        ['Tác nhân', 'Bệnh nhân'],
        ['Mô tả', 'Bệnh nhân đặt lịch cho bản thân hoặc người thân theo chuyên khoa, bác sĩ và khung giờ'],
        ['Tiền điều kiện', 'Bệnh nhân đã đăng nhập; có khung giờ trống'],
        ['Hậu điều kiện', 'Lượt khám ở trạng thái Chờ xác nhận; khung giờ được giữ; lễ tân nhận yêu cầu duyệt'],
        ['Luồng chính', '1. Bệnh nhân chọn Đặt lịch khám và chọn người khám.\n2. Chọn chuyên khoa, rồi bác sĩ (hoặc bác sĩ '
                        'bất kỳ).\n3. Chọn ngày; hệ thống hiển thị khung giờ trống trong 30 ngày tới (UC5.3).\n4. Chọn khung '
                        'giờ, nhập lý do khám, triệu chứng sơ bộ.\n5. Hệ thống hiển thị thông tin xác nhận; bệnh nhân chọn '
                        'Xác nhận.\n6. Hệ thống khóa khung giờ, kiểm tra quy tắc, tạo lượt khám Chờ xác nhận với mã lịch '
                        'hẹn và ghi nhận kênh đặt Web.\n7. Hệ thống thông báo đặt lịch thành công, chờ lễ tân xác nhận.'],
        ['Luồng thay thế', '3a. Ngày mong muốn đã kín lịch: bệnh nhân đăng ký danh sách chờ (UC6.5); khi có khung giờ trống, '
                           'hệ thống giữ chỗ 15 phút cho người đầu danh sách.'],
        ['Ngoại lệ', '6a. Khung giờ vừa có người đặt: báo "Khung giờ không còn trống", quay lại bước 3.\n6b. Trùng giờ với '
                     'lịch khác hoặc đã có 3 lịch chưa hoàn thành: báo lý do, không tạo lịch.'],
    ]),
    ('UC7.2 Duyệt lịch hẹn', [
        ['Tác nhân', 'Lễ tân, Bộ hẹn giờ hệ thống'],
        ['Mô tả', 'Lễ tân xác nhận hoặc từ chối lịch hẹn do bệnh nhân đặt trên web'],
        ['Tiền điều kiện', 'Lịch hẹn ở trạng thái Chờ xác nhận'],
        ['Hậu điều kiện', 'Lịch hẹn Đã xác nhận, hoặc Đã hủy và khung giờ được trả lại'],
        ['Luồng chính', '1. Lễ tân mở Quản lý lịch hẹn, lọc các lịch chờ duyệt.\n2. Xem thông tin bệnh nhân, bác sĩ, giờ '
                        'khám, lý do khám.\n3. Chọn Duyệt; lịch chuyển Đã xác nhận, bệnh nhân nhận thông báo và email.'],
        ['Luồng thay thế', '3a. Chọn Từ chối và nhập lý do; lịch bị hủy, khung giờ trả lại, bệnh nhân được thông báo.\n3b. '
                           'Tới giờ khám mà lịch vẫn chưa được duyệt: tác vụ định kỳ tự hủy lịch và trả khung giờ.'],
        ['Ngoại lệ', '3c. Lịch vừa được người khác xử lý: báo "Trạng thái lịch hẹn đã thay đổi".'],
    ]),
    ('UC6.3, UC6.4 Hủy và đổi lịch hẹn', [
        ['Tác nhân', 'Bệnh nhân'],
        ['Mô tả', 'Bệnh nhân hủy hoặc chuyển lịch hẹn sang khung giờ khác'],
        ['Tiền điều kiện', 'Lịch hẹn Chờ xác nhận hoặc Đã xác nhận; còn ít nhất 4 giờ trước giờ khám, hoặc trong 15 phút '
                           'đầu sau khi đặt'],
        ['Hậu điều kiện', 'Lịch hẹn bị hủy hoặc chuyển khung giờ; khung giờ cũ được giải phóng'],
        ['Luồng chính', '1. Bệnh nhân mở Lịch hẹn của tôi, chọn một lịch hẹn.\n2. Chọn Hủy và nhập lý do, hoặc chọn Đổi '
                        'lịch và chọn khung giờ mới.\n3. Hệ thống kiểm tra thời hạn và số lần đổi (tối đa 2 lần); lịch đã '
                        'xác nhận giữ nguyên trạng thái, lịch chờ duyệt tiếp tục chờ lễ tân.\n4. Hệ thống giải phóng khung '
                        'giờ cũ, mời người trong danh sách chờ (nếu có) và báo cho bác sĩ.'],
        ['Ngoại lệ', '3a. Quá thời hạn hoặc đã đổi 2 lần: báo không thể thực hiện, đề nghị liên hệ lễ tân.'],
    ]),
    ('UC7.3 Đặt lịch hộ bệnh nhân', [
        ['Tác nhân', 'Lễ tân'],
        ['Mô tả', 'Lễ tân đặt lịch cho bệnh nhân gọi điện, đến trực tiếp hoặc khách vãng lai trong ngày'],
        ['Tiền điều kiện', 'Lễ tân đã đăng nhập, có quyền đặt lịch hộ'],
        ['Hậu điều kiện', 'Lượt khám Đã xác nhận ngay, ghi nhận kênh Điện thoại hoặc Tại quầy'],
        ['Luồng chính', '1. Lễ tân tìm bệnh nhân theo số điện thoại hoặc CCCD.\n2. Chưa có hồ sơ thì tạo hồ sơ mới (mỗi số '
                        'điện thoại một hồ sơ).\n3. Chọn chuyên khoa, bác sĩ, khung giờ (UC5.3); khách vãng lai chỉ chọn '
                        'các khung giờ chưa bắt đầu trong hôm nay.\n4. Hệ thống kiểm tra khung giờ, trùng giờ, số lịch và '
                        'tạo lượt khám Đã xác nhận.\n5. Hệ thống gửi thông báo, email xác nhận nếu bệnh nhân có tài khoản.'],
    ]),
    ('UC7.5, UC7.6 Check-in tại quầy và kiểm tra thẻ BHYT', [
        ['Tác nhân', 'Lễ tân'],
        ['Mô tả', 'Tiếp đón bệnh nhân, kiểm tra thẻ BHYT, cấp số thứ tự'],
        ['Tiền điều kiện', 'Lượt khám Đã xác nhận, đúng ngày khám'],
        ['Hậu điều kiện', 'Lượt khám Đã check-in, có số thứ tự, được xếp hàng chờ; thông tin thẻ gắn vào lượt khám'],
        ['Luồng chính', '1. Lễ tân tìm lịch hẹn theo mã lịch hẹn hoặc SĐT.\n2. Đối chiếu giấy tờ.\n3. Nếu bệnh nhân có '
                        'thẻ BHYT: nhập mã thẻ 15 ký tự; hệ thống giám định định dạng, hạn thẻ, họ tên, ngày sinh và mức '
                        'hưởng theo mã thẻ.\n4. Lễ tân đánh dấu đối tượng ưu tiên nếu có.\n5. Lễ tân chọn Check-in; hệ thống '
                        'cấp số thứ tự, xếp hàng chờ, chuẩn bị tóm tắt tiền sử và tính thời gian chờ dự kiến.'],
        ['Luồng thay thế', '3a. Chưa xác minh được thẻ: lượt khám đánh dấu Chờ xác minh, tính theo giá dịch vụ, hoàn phần '
                           'BHYT sau khi thẻ được xác minh.\n3b. Thẻ hết hạn hoặc sai thông tin: ghi nhận khám dịch vụ.'],
        ['Ngoại lệ', '5a. Lịch chưa được xác nhận, đã check-in hoặc khác ngày: hệ thống từ chối check-in.'],
    ]),
    ('UC8.1 Xem hàng chờ và gọi khám', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ xem danh sách bệnh nhân đã check-in và gọi người tiếp theo'],
        ['Tiền điều kiện', 'Bác sĩ có ca làm việc trong ngày'],
        ['Hậu điều kiện', 'Lượt khám chuyển Đang khám; màn hình gọi số hiển thị số thứ tự'],
        ['Luồng chính', '1. Bác sĩ mở Lịch khám hôm nay.\n2. Hệ thống hiển thị hàng chờ: bệnh nhân quay lại sau cận lâm '
                        'sàng xếp đầu, sau đó đối tượng ưu tiên, còn lại theo giờ hẹn.\n3. Bác sĩ chọn Gọi khám (mỗi bác sĩ '
                        'chỉ khám một người một lúc).\n4. Hệ thống ghi lượt gọi số (chỉ số thứ tự và tên viết tắt), tạo hồ '
                        'sơ bệnh án nháp và mở màn hình khám.'],
        ['Luồng thay thế', '3a. Bệnh nhân không có mặt: bác sĩ chọn Bỏ qua, bệnh nhân chuyển xuống cuối hàng chờ.'],
    ]),
    ('UC8.2 Khám và ghi hồ sơ bệnh án', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ ghi thông tin khám, kết luận và hoàn tất lượt khám; bao gồm UC8.4, được mở rộng bởi '
                  'UC8.5, UC8.7, UC8.8'],
        ['Tiền điều kiện', 'Lượt khám ở trạng thái Đang khám'],
        ['Hậu điều kiện', 'Hồ sơ bệnh án Hoàn tất, không sửa được; hóa đơn được lập; bệnh nhân xem được hồ sơ'],
        ['Luồng chính', '1. Hệ thống hiển thị thông tin bệnh nhân, dị ứng, tóm tắt tiền sử, các lần khám trước (UC8.4).'
                        '\n2. Bác sĩ nhập sinh hiệu (mạch, huyết áp, nhiệt độ, cân nặng, chiều cao), triệu chứng, khám '
                        'lâm sàng và chẩn đoán sơ bộ, lưu tạm.\n3. Bác sĩ chọn mã ICD-10 làm chẩn đoán xác định, nhập lời '
                        'dặn, ngày tái khám.\n4. Bác sĩ kê đơn (UC8.8).\n5. Bác sĩ chọn Hoàn tất; hệ thống khóa hồ sơ, kết '
                        'thúc lượt khám, lập hóa đơn và thông báo cho bệnh nhân.'],
        ['Luồng thay thế', '2a. Cần cận lâm sàng: thực hiện UC8.5, lượt khám chuyển Chờ cận lâm sàng. Khi đủ kết quả, bệnh '
                           'nhân lên đầu hàng chờ; bác sĩ gọi lại, xem và xác nhận kết quả (UC8.7) rồi tiếp tục bước 3.'],
        ['Ngoại lệ', '3a. Chưa xác nhận kết quả cận lâm sàng: không cho chọn mã ICD, kê đơn, hoàn tất.\n5a. Thiếu mã ICD: '
                     'không cho hoàn tất.'],
    ]),
    ('UC8.5 Chỉ định cận lâm sàng', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ chỉ định xét nghiệm, chẩn đoán hình ảnh, nội soi'],
        ['Tiền điều kiện', 'Lượt khám Đang khám, đã ghi chẩn đoán sơ bộ, chưa kê đơn thuốc'],
        ['Hậu điều kiện', 'Mỗi dịch vụ một phiếu ở trạng thái Chờ thực hiện trong hàng chờ phòng CLS; lượt khám Chờ CLS'],
        ['Luồng chính', '1. Bác sĩ chọn các dịch vụ và nhập yêu cầu.\n2. Hệ thống chốt giá dịch vụ, phần BHYT chi trả '
                        'theo mức hưởng của lượt khám.\n3. Hệ thống đưa phiếu vào thẳng hàng chờ của phòng thực hiện (chi phí '
                        'thu trên hóa đơn cuối lượt khám), chuyển lượt khám sang Chờ CLS.\n4. Hệ thống sắp thứ tự gợi ý và '
                        'tuyến đi giữa các phòng, thông báo cho bệnh nhân.'],
        ['Luồng thay thế', '1a. Bác sĩ hủy phiếu chưa thực hiện; nếu không còn phiếu chờ, bệnh nhân về đầu hàng chờ khám.'],
        ['Ngoại lệ', '1b. Dịch vụ đã được chỉ định trong lượt khám hoặc đã kê đơn: hệ thống từ chối.'],
    ]),
    ('UC8.8 Kê đơn thuốc', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ kê đơn thuốc cho lượt khám, có cảnh báo an toàn'],
        ['Tiền điều kiện', 'Lượt khám Đang khám; nếu có cận lâm sàng thì bác sĩ đã xác nhận đủ kết quả'],
        ['Hậu điều kiện', 'Đơn thuốc được lưu cùng hồ sơ bệnh án'],
        ['Luồng chính', '1. Bác sĩ tìm thuốc theo tên hoặc hoạt chất.\n2. Nhập số lượng, liều dùng, cách dùng, số ngày.\n'
                        '3. Hệ thống kiểm tra dị ứng đã ghi nhận và trùng hoạt chất trong đơn.\n4. Hệ thống lưu đơn kèm đơn '
                        'giá và giá BHYT tại thời điểm kê.'],
        ['Luồng thay thế', '3a. Cảnh báo mức cao (thuốc trùng dị ứng): bác sĩ phải nhập lý do để tiếp tục; lý do được lưu '
                           'cùng đơn.\n3b. Cảnh báo mức thường (trùng hoạt chất): bác sĩ xác nhận hoặc bỏ thuốc.'],
    ]),
    ('UC9.2 – UC9.5 Thực hiện và trả kết quả cận lâm sàng', [
        ['Tác nhân', 'Bác sĩ cận lâm sàng'],
        ['Mô tả', 'Thực hiện dịch vụ, nhập kết quả xét nghiệm, chẩn đoán hình ảnh, nội soi và trả cho bác sĩ chỉ định'],
        ['Tiền điều kiện', 'Phiếu thuộc phòng bác sĩ phụ trách; bác sĩ đang trong ca trực của phòng'],
        ['Hậu điều kiện', 'Phiếu Có kết quả; bác sĩ chỉ định nhận thông báo'],
        ['Luồng chính', '1. Bác sĩ CLS mở hàng chờ của phòng, gọi bệnh nhân; phiếu chuyển Đang thực hiện.\n2. Nhập kết '
                        'quả: giá trị từng chỉ số (hệ thống tự đánh dấu cao/thấp theo khoảng tham chiếu) hoặc mô tả, kết '
                        'luận; tải ảnh, PDF.\n3. Chọn Trả kết quả; hệ thống gửi cho bác sĩ chỉ định, có thể kèm lời nhắn và '
                        'đánh dấu khẩn.\n4. Còn phiếu khác thì nhắc bệnh nhân phòng tiếp theo; hết phiếu thì lượt khám chuyển '
                        'Đã có kết quả và lên đầu hàng chờ bác sĩ.'],
        ['Luồng thay thế', '1a. Bệnh nhân chưa sẵn sàng (vắng, chưa nhịn ăn, chưa ký cam kết): hoãn phiếu, về cuối hàng '
                           'chờ.\n3a. Điều chỉnh kết quả khi lượt khám chưa hoàn tất: phiên bản cũ được lưu lại.'],
        ['Ngoại lệ', '3b. X-quang, siêu âm, nội soi chưa có ảnh hoặc thiếu kết luận: không cho trả kết quả.'],
    ]),
    ('UC10.2 Thanh toán hóa đơn', [
        ['Tác nhân', 'Lễ tân, Bệnh nhân, Cổng thanh toán'],
        ['Mô tả', 'Thu toàn bộ chi phí khi kết thúc lượt khám'],
        ['Tiền điều kiện', 'Hóa đơn ở trạng thái Chưa thanh toán'],
        ['Hậu điều kiện', 'Hóa đơn Đã thanh toán, không sửa được; doanh thu được ghi nhận'],
        ['Luồng chính', '1. Lễ tân tìm hóa đơn theo mã lịch hẹn hoặc tên bệnh nhân.\n2. Hệ thống hiển thị các dòng phí '
                        'khám, cận lâm sàng, thuốc; phần BHYT chi trả; số còn phải thu.\n3. Lễ tân chọn Tiền mặt (nhập tiền '
                        'khách đưa, hệ thống tính tiền thừa) hoặc Chuyển khoản (xác nhận đã nhận tiền).\n4. Hệ thống ghi '
                        'nhận thanh toán, in hóa đơn.'],
        ['Luồng thay thế', '3a. MoMo/VNPay: hệ thống tạo giao dịch, hiển thị mã QR của cổng; bệnh nhân quét và trả; cổng gọi '
                           'lại xác nhận, hóa đơn tự chuyển Đã thanh toán.\n1a. Bệnh nhân tự thanh toán trong mục Hóa đơn '
                           'của tôi.\n4a. Sai sót: quản trị viên hủy hóa đơn kèm lý do, hệ thống lập hóa đơn thay thế, phần '
                           'thu thừa thành đề nghị hoàn tiền.'],
    ]),
    ('UC13.2 Thống kê và xuất báo cáo', [
        ['Tác nhân', 'Quản trị viên'],
        ['Mô tả', 'Xem thống kê theo khoảng thời gian và tiêu chí, xuất báo cáo'],
        ['Tiền điều kiện', 'Có quyền THONG_KE.XEM'],
        ['Hậu điều kiện', 'Báo cáo được hiển thị, tải về hoặc in'],
        ['Luồng chính', '1. Quản trị viên mở Thống kê.\n2. Chọn khoảng thời gian, kỳ (ngày, tuần, tháng), chuyên khoa, bác '
                        'sĩ.\n3. Hệ thống hiển thị lượt khám, doanh thu thuần, hoàn tiền, tỉ lệ hủy và vắng mặt, giờ đông '
                        'khách, hiệu suất bác sĩ bằng bảng và biểu đồ.\n4. Chọn Xuất Excel (tệp CSV) hoặc In / PDF.'],
    ]),
    ('UC14.1 Hỏi đáp với trợ lý sức khỏe', [
        ['Tác nhân', 'Bệnh nhân, Dịch vụ LLM'],
        ['Mô tả', 'Bệnh nhân hỏi về triệu chứng, chăm sóc, kết quả xét nghiệm; trợ lý gợi ý chuyên khoa nên khám'],
        ['Tiền điều kiện', 'Bệnh nhân đã đăng nhập'],
        ['Hậu điều kiện', 'Hội thoại được lưu; câu trả lời có lưu ý tham khảo'],
        ['Luồng chính', '1. Bệnh nhân mở Trợ lý sức khỏe, chọn hỏi cho bản thân hoặc người thân.\n2. Nhập câu hỏi.\n3. Hệ '
                        'thống che thông tin định danh, dùng luật nhận diện dấu hiệu cấp cứu và chuyên khoa.\n4. Hệ thống '
                        'tìm đoạn kiến thức liên quan bằng véc-tơ nhúng bge-m3 (RAG).\n5. Hệ thống gửi hướng dẫn, tài liệu, '
                        'câu hỏi tới mô hình (Claude nếu cấu hình, nếu không thì Qwen2.5 qua Ollama).\n6. Hiển thị câu trả '
                        'lời, nguồn tham khảo và nút đặt lịch chuyên khoa gợi ý.'],
        ['Luồng thay thế', '3a. Dấu hiệu cấp cứu: trả lời ngay hướng dẫn gọi 115.\n5a. Không có căn cứ trong kho kiến thức '
                           'hoặc mô hình không phản hồi: trả lời bằng bộ luật dựng sẵn.'],
    ]),
]


def dac_ta(bc):
    bc.muc('Đặc tả use case')
    bc.doan('Mục này đặc tả các use case thành phần của năm use case chính và use case trợ lý AI. Mỗi đặc tả gồm tác '
            'nhân, mô tả, tiền điều kiện, hậu điều kiện, luồng sự kiện chính, luồng thay thế và ngoại lệ.')
    nhom = {
        'Đặc tả use case Quản lý danh mục': [0],
        'Đặc tả use case Quản lý lịch làm việc': [1, 2],
        'Đặc tả use case Quản lý đặt lịch khám': [3, 4, 5, 6, 7],
        'Đặc tả use case Quản lý khám bệnh và hồ sơ bệnh án': [8, 9, 10, 11, 12],
        'Đặc tả use case Thanh toán, Thống kê báo cáo và Trợ lý AI': [13, 14, 15],
    }
    for ten, ds in nhom.items():
        bc.tieu_muc(ten)
        for i in ds:
            tieu_de, dong = DAC_TA[i]
            bc.dac_ta('Đặc tả ' + tieu_de, dong)


# ------------------------------------------------------------------ 2.7, 2.8
def ke_hoach(bc):
    bc.muc('Kế hoạch thực hiện')
    bc.doan('Đồ án được thực hiện trong 10 tuần, từ ngày 28/9/2026 đến ngày 7/12/2026, theo kế hoạch trong đề cương '
            '(bảng dưới đây).')
    bc.bang('Kế hoạch thực hiện đồ án', ['Tuần', 'Công việc', 'Kết quả'], [
        ['1', 'Khảo sát thực tế', 'Các biểu mẫu dữ liệu, sơ đồ BPMN'],
        ['2', 'Phân tích yêu cầu', 'Bảng yêu cầu chức năng, phi chức năng; sơ đồ use case'],
        ['3', 'Phân tích yêu cầu', 'Đặc tả use case'],
        ['4', 'Thiết kế CSDL và kiến trúc', 'Sơ đồ ERD, kiến trúc máy chủ – máy khách, sơ đồ lớp thực thể'],
        ['5', 'Thiết kế giao diện', 'Thiết kế giao diện các màn hình chính'],
        ['6', 'Xây dựng CSDL, lập trình backend', 'CSDL MySQL; API cơ bản quản lý chuyên khoa, bác sĩ, tài khoản, dịch vụ'],
        ['7', 'Backend đặt lịch, khám bệnh', 'API đặt lịch, chống trùng khung giờ, luồng hồ sơ bệnh án'],
        ['8', 'Backend thông báo, thống kê', 'Thông báo email/SMS nhắc lịch, báo cáo thống kê doanh thu, lượt khám'],
        ['9', 'Giao diện, kết nối API, kiểm thử', 'Giao diện hoàn thiện; kiểm thử luồng từ đặt lịch đến hoàn tất khám'],
        ['10', 'Triển khai, dữ liệu mẫu, báo cáo', 'Hệ thống chạy ổn định; hoàn thiện mã nguồn và báo cáo'],
    ], [1, 4, 7], can_giua=(0,))
