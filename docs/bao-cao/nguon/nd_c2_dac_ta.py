"""Mục 2.6 – đặc tả use case. Mỗi đặc tả viết theo luồng trong dichvu/*Service.java tương ứng."""
import re


DAC_TA = {
    # ---------------------------------------------------------------- tài khoản
    'dang-ky': ('UC1.1 – UC1.3 Đăng ký, xác thực email và đăng nhập', [
        ['Tác nhân', 'Khách (đăng ký), mọi người dùng (đăng nhập)'],
        ['Mô tả', 'Khách tạo tài khoản bệnh nhân, xác thực email bằng OTP; mọi vai trò đăng nhập chung một luồng'],
        ['Tiền điều kiện', 'Email hoặc số điện thoại chưa gắn với tài khoản khác'],
        ['Hậu điều kiện', 'Tài khoản Hoạt động; phiên đăng nhập được tạo, giao diện nhận token và danh sách quyền'],
        ['Luồng chính', '1. Khách chọn Đăng ký, nhập họ tên, ngày sinh, email, số điện thoại, mật khẩu.\n2. Hệ thống kiểm '
                        'tra định dạng, độ mạnh mật khẩu, tạo tài khoản Chưa kích hoạt và gửi OTP 6 số (hạn 5 phút) tới '
                        'email.\n3. Khách nhập OTP; hệ thống kích hoạt tài khoản và đăng nhập luôn.\n4. Những lần sau, người '
                        'dùng nhập email hoặc SĐT và mật khẩu; hệ thống so mật khẩu băm, tạo phiên, trả token.'],
        ['Luồng thay thế', '2a. Lễ tân đã tạo hồ sơ cho người này (trùng SĐT, họ tên, ngày sinh hoặc trùng CCCD): tài '
                           'khoản được gắn vào hồ sơ có sẵn để giữ lịch sử khám.\n4a. Đăng nhập bằng Google: tài khoản trùng '
                           'email đã xác minh thì đăng nhập ngay; chưa có thì tạo tài khoản và gửi OTP.\n4b. Tài khoản nhân '
                           'viên có mật khẩu tạm: buộc đổi mật khẩu trước khi vào hệ thống.'],
        ['Ngoại lệ', '3a. OTP sai 5 lần hoặc hết hạn: mã bị vô hiệu, người dùng yêu cầu gửi lại (sau ít nhất 60 giây).\n'
                     '4c. Sai mật khẩu 5 lần liên tiếp: tài khoản bị khóa 15 phút; thông báo lỗi không nói rõ sai email '
                     'hay sai mật khẩu.'],
    ]),
    # ---------------------------------------------------------------- danh mục, lịch làm việc
    'chuyen-khoa': ('UC3.1 Quản lý chuyên khoa (đại diện cho các use case danh mục)', [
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
    'tao-ca': ('UC4.1 Tạo ca làm việc', [
        ['Tác nhân', 'Quản trị viên'],
        ['Mô tả', 'Xếp ca làm việc cho bác sĩ theo khoảng ngày, buổi và phòng'],
        ['Tiền điều kiện', 'Bác sĩ và phòng đang hoạt động; có quyền LICH_LV.QUAN_LY'],
        ['Hậu điều kiện', 'Ca làm việc được tạo, các khung giờ khám được sinh tự động'],
        ['Luồng chính', '1. Quản trị viên chọn Tạo ca làm việc.\n2. Chọn bác sĩ, phòng, khoảng ngày, các buổi trong tuần, '
                        'thời lượng khung giờ.\n3. Hệ thống kiểm tra bác sĩ và phòng không trùng ca.\n4. Hệ thống tạo ca, '
                        'sinh khung giờ (sáng 7h00 – 11h30, chiều 13h30 – 17h00) và thông báo cho bác sĩ.'],
        ['Ngoại lệ', '3a. Trùng ca của bác sĩ hoặc phòng: hệ thống liệt kê các ngày bị trùng, chỉ tạo các ngày hợp lệ.'],
    ]),
    'dang-ky-ca': ('UC4.2, UC4.3 Đăng ký và duyệt ca làm việc', [
        ['Tác nhân', 'Bác sĩ, Quản trị viên'],
        ['Mô tả', 'Bác sĩ đăng ký buổi làm; quản trị viên duyệt hoặc từ chối'],
        ['Tiền điều kiện', 'Bác sĩ đã đăng nhập, có quyền LICH_LV.DANG_KY'],
        ['Hậu điều kiện', 'Đăng ký ở trạng thái Đã duyệt (kèm ca được tạo) hoặc Từ chối'],
        ['Luồng chính', '1. Bác sĩ chọn ngày, buổi và gửi đăng ký.\n2. Hệ thống lưu đăng ký Chờ duyệt, báo cho quản trị '
                        'viên.\n3. Quản trị viên mở danh sách chờ duyệt, chọn phòng và Duyệt.\n4. Hệ thống tạo ca, sinh '
                        'khung giờ và thông báo cho bác sĩ.'],
        ['Luồng thay thế', '3a. Quản trị viên từ chối và nhập lý do; hệ thống thông báo cho bác sĩ.\n1a. Bác sĩ hủy đăng '
                           'ký khi chưa được duyệt.'],
    ]),
    'doi-ca': ('Xin nghỉ, đổi ca làm việc', [
        ['Tác nhân', 'Bác sĩ, Quản trị viên'],
        ['Mô tả', 'Bác sĩ xin nghỉ hoặc đổi một ca đã xếp; quản trị viên duyệt, hệ thống xử lý các lịch hẹn của ca'],
        ['Tiền điều kiện', 'Ca thuộc bác sĩ và chưa bắt đầu'],
        ['Hậu điều kiện', 'Ca cũ bị hủy (kèm ca mới nếu đổi); lịch hẹn được chuyển hoặc hủy, mọi người liên quan được '
                          'thông báo'],
        ['Luồng chính', '1. Bác sĩ chọn ca trên lịch, chọn Xin nghỉ hoặc Xin đổi và nhập lý do; nếu đổi thì chọn ngày, '
                        'buổi mới.\n2. Hệ thống kiểm tra ca mới: chưa bắt đầu, trong 62 ngày tới, không phải Chủ nhật, '
                        'khác ca cũ, bác sĩ chưa có ca đó; lưu yêu cầu Chờ duyệt.\n3. Quản trị viên duyệt.\n4. Với yêu '
                        'cầu đổi, hệ thống tạo ca mới trước (ưu tiên phòng cũ, không thì phòng cùng loại còn trống).\n5. '
                        'Mỗi lịch hẹn chưa đến của ca cũ được chuyển sang bác sĩ cùng chuyên khoa có khung giờ trống đúng '
                        'giờ đó (chọn ca ít lịch nhất), giữ nguyên trạng thái lịch.\n6. Hệ thống hủy ca cũ, báo cho bệnh '
                        'nhân, bác sĩ nhận và bác sĩ xin nghỉ.'],
        ['Luồng thay thế', '3a. Quản trị viên từ chối kèm lý do; ca giữ nguyên.\n5a. Không có bác sĩ nào trống đúng giờ: '
                           'lịch hẹn bị hủy và bệnh nhân được mời đặt lại.'],
    ]),
    # ---------------------------------------------------------------- đặt lịch
    'dat-lich': ('UC6.1 Đặt lịch khám', [
        ['Tác nhân', 'Bệnh nhân'],
        ['Mô tả', 'Bệnh nhân đặt lịch cho bản thân hoặc người thân theo chuyên khoa, bác sĩ và khung giờ'],
        ['Tiền điều kiện', 'Bệnh nhân đã đăng nhập; có khung giờ trống'],
        ['Hậu điều kiện', 'Lượt khám ở trạng thái Chờ xác nhận; khung giờ được giữ; lễ tân nhận yêu cầu duyệt'],
        ['Luồng chính', '1. Bệnh nhân chọn Đặt lịch khám và chọn người khám.\n2. Chọn chuyên khoa, rồi bác sĩ (hoặc bác sĩ '
                        'bất kỳ).\n3. Chọn ngày; hệ thống hiển thị khung giờ trống trong 30 ngày tới (UC5.3).\n4. Chọn khung '
                        'giờ, nhập lý do khám, triệu chứng sơ bộ.\n5. Hệ thống hiển thị thông tin xác nhận; bệnh nhân chọn '
                        'Xác nhận.\n6. Hệ thống khóa khung giờ, kiểm tra quy tắc QT-01, tạo lượt khám Chờ xác nhận với mã '
                        'lịch hẹn và ghi nhận kênh đặt Web.\n7. Hệ thống thông báo đặt lịch thành công, chờ lễ tân xác nhận.'],
        ['Luồng thay thế', '3a. Ngày mong muốn đã kín lịch: bệnh nhân đăng ký danh sách chờ (UC6.5); khi có khung giờ trống, '
                           'hệ thống giữ chỗ 15 phút cho người đầu danh sách.'],
        ['Ngoại lệ', '6a. Khung giờ vừa có người đặt: báo "Khung giờ không còn trống", quay lại bước 3.\n6b. Trùng giờ với '
                     'lịch khác hoặc đã có 3 lịch chưa hoàn thành: báo lý do, không tạo lịch.'],
    ]),
    'duyet-lich': ('UC7.2 Duyệt lịch hẹn', [
        ['Tác nhân', 'Lễ tân, Bộ hẹn giờ hệ thống'],
        ['Mô tả', 'Lễ tân xác nhận hoặc từ chối lịch hẹn do bệnh nhân đặt trên web'],
        ['Tiền điều kiện', 'Lịch hẹn ở trạng thái Chờ xác nhận; có quyền LICH_HEN.DUYET'],
        ['Hậu điều kiện', 'Lịch hẹn Đã xác nhận, hoặc Đã hủy và khung giờ được trả lại'],
        ['Luồng chính', '1. Lễ tân mở Quản lý lịch hẹn, lọc các lịch chờ duyệt.\n2. Xem thông tin bệnh nhân, bác sĩ, giờ '
                        'khám, lý do khám.\n3. Chọn Duyệt; lịch chuyển Đã xác nhận, bệnh nhân nhận thông báo và email.'],
        ['Luồng thay thế', '3a. Chọn Từ chối và nhập lý do; lịch bị hủy, khung giờ trả lại, bệnh nhân được thông báo.\n3b. '
                           'Tới giờ khám mà lịch vẫn chưa được duyệt: tác vụ định kỳ tự hủy lịch và trả khung giờ.'],
        ['Ngoại lệ', '3c. Lịch vừa được người khác xử lý: báo "Trạng thái lịch hẹn đã thay đổi".'],
    ]),
    'huy-doi': ('UC6.3, UC6.4 Hủy và đổi lịch hẹn', [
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
    'dat-ho': ('UC7.3 Đặt lịch hộ bệnh nhân', [
        ['Tác nhân', 'Lễ tân'],
        ['Mô tả', 'Lễ tân đặt lịch cho bệnh nhân gọi điện, đến trực tiếp hoặc khách vãng lai trong ngày'],
        ['Tiền điều kiện', 'Lễ tân đã đăng nhập, có quyền LICH_HEN.DAT_HO'],
        ['Hậu điều kiện', 'Lượt khám Đã xác nhận ngay, ghi nhận kênh Điện thoại hoặc Tại quầy'],
        ['Luồng chính', '1. Lễ tân tìm bệnh nhân theo số điện thoại hoặc CCCD.\n2. Chưa có hồ sơ thì tạo hồ sơ mới (mỗi số '
                        'điện thoại một hồ sơ).\n3. Chọn chuyên khoa, bác sĩ, khung giờ (UC5.3); khách vãng lai chỉ chọn '
                        'các khung giờ chưa bắt đầu trong hôm nay.\n4. Hệ thống kiểm tra khung giờ, trùng giờ, số lịch và '
                        'tạo lượt khám Đã xác nhận.\n5. Hệ thống gửi thông báo, email xác nhận nếu bệnh nhân có tài khoản.'],
    ]),
    'check-in': ('UC7.5, UC7.6 Check-in tại quầy và kiểm tra thẻ BHYT', [
        ['Tác nhân', 'Lễ tân'],
        ['Mô tả', 'Tiếp đón bệnh nhân, kiểm tra thẻ BHYT, cấp số thứ tự'],
        ['Tiền điều kiện', 'Lượt khám Đã xác nhận, đúng ngày khám; có quyền TIEP_DON.CHECK_IN'],
        ['Hậu điều kiện', 'Lượt khám Đã check-in, có số thứ tự, đứng cuối hàng chờ của bác sĩ; thông tin thẻ gắn vào '
                          'lượt khám; bản tóm tắt tiền sử được tạo'],
        ['Luồng chính', '1. Lễ tân tìm lịch hẹn theo mã lịch hẹn hoặc SĐT.\n2. Đối chiếu giấy tờ.\n3. Nếu bệnh nhân có '
                        'thẻ BHYT: nhập mã thẻ 15 ký tự; hệ thống kiểm tra từng ô của mã thẻ, hạn thẻ, họ tên, ngày sinh '
                        'và xác định mức hưởng.\n4. Lễ tân chọn Check-in; hệ thống khóa hàng chờ của bác sĩ trong ngày '
                        'để hai lễ tân không cấp trùng số, cấp số thứ tự, gom tóm tắt tiền sử và tính thời gian chờ dự kiến.'],
        ['Luồng thay thế', '3a. Chưa xác minh được thẻ: lượt khám đánh dấu Chờ xác minh, tính theo giá dịch vụ, hoàn phần '
                           'BHYT sau khi thẻ được xác minh (UC10.5).\n3b. Thẻ hết hạn hoặc sai thông tin: ghi nhận khám '
                           'dịch vụ.'],
        ['Ngoại lệ', '3c. Mã thẻ sai định dạng: báo rõ ô nào sai (mã đối tượng, mức hưởng, mã tỉnh, mã BHXH).\n4a. Lịch '
                     'chưa được xác nhận, đã check-in hoặc khác ngày: hệ thống từ chối check-in.'],
    ]),
    'tuyen-di': ('UC6.8, UC6.9 Theo dõi lượt khám hôm nay và xem tuyến đi', [
        ['Tác nhân', 'Bệnh nhân'],
        ['Mô tả', 'Bệnh nhân theo dõi số thứ tự, thời gian chờ; khi có chỉ định cận lâm sàng, xem thứ tự phòng nên đi và '
                  'đường đi trên sơ đồ mặt bằng'],
        ['Tiền điều kiện', 'Lượt khám hôm nay của bệnh nhân hoặc người thân đã liên kết, đã check-in'],
        ['Hậu điều kiện', 'Không thay đổi dữ liệu (chỉ xem); thứ tự gợi ý đã lưu không bị thay đổi'],
        ['Luồng chính', '1. Bệnh nhân mở Lịch hẹn của tôi, chọn lượt khám hôm nay.\n2. Hệ thống hiển thị số thứ tự, số '
                        'người phía trước, thời gian chờ dự kiến.\n3. Nếu còn phiếu cận lâm sàng chưa làm, hệ thống tính '
                        'tuyến đi tốt nhất từ vị trí gần nhất đã biết: các phòng CLS, về phòng khám nhận kết quả, ra quầy '
                        'thu ngân; mỗi chặng kèm thời gian đi, thời gian chờ và đường đi ngắn nhất.\n4. Bệnh nhân xem sơ '
                        'đồ, đi theo chặng đầu tiên.'],
        ['Luồng thay thế', '3a. Bệnh nhân chọn một phòng khác để đi tiếp: hệ thống xếp phần còn lại cho xong sớm nhất và '
                           'báo tuyến này chậm hơn gợi ý bao nhiêu phút.\n3b. Bệnh nhân bật Tránh cầu thang: đường đi chỉ '
                           'dùng thang máy.\n3c. Bệnh nhân chọn vị trí đang đứng trên sơ đồ thay cho vị trí hệ thống đoán.'],
        ['Ngoại lệ', '3d. Phòng được chọn có dịch vụ phải làm sau một dịch vụ khác: hệ thống báo không thể đi phòng này '
                     'trước và nêu lý do.'],
    ]),
    # ---------------------------------------------------------------- khám bệnh, CLS
    'goi-kham': ('UC8.1 Xem hàng chờ và gọi khám', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ xem danh sách bệnh nhân đã check-in và gọi người tiếp theo'],
        ['Tiền điều kiện', 'Bác sĩ có ca làm việc trong ngày; có quyền KHAM.THUC_HIEN'],
        ['Hậu điều kiện', 'Lượt khám chuyển Đang khám; màn hình gọi số hiển thị số thứ tự'],
        ['Luồng chính', '1. Bác sĩ mở Lịch khám hôm nay.\n2. Hệ thống hiển thị hàng chờ: bệnh nhân quay lại sau cận lâm '
                        'sàng đứng trước, còn lại theo thứ tự check-in.\n3. Bác sĩ chọn Gọi khám (mỗi bác sĩ chỉ khám một '
                        'người một lúc).\n4. Hệ thống ghi lượt gọi số (chỉ số thứ tự và tên viết tắt), tạo hồ sơ bệnh án '
                        'nháp và mở màn hình khám.'],
        ['Luồng thay thế', '3a. Bệnh nhân không có mặt: bác sĩ chọn Bỏ qua, bệnh nhân chuyển xuống cuối hàng chờ.'],
        ['Ngoại lệ', '3b. Bác sĩ đang khám một bệnh nhân khác: hệ thống từ chối gọi thêm.'],
    ]),
    'kham': ('UC8.2 Khám và ghi hồ sơ bệnh án', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ ghi thông tin khám, kết luận và hoàn tất lượt khám; bao gồm UC8.4, được mở rộng bởi '
                  'UC8.5, UC8.7, UC8.8'],
        ['Tiền điều kiện', 'Lượt khám ở trạng thái Đang khám'],
        ['Hậu điều kiện', 'Hồ sơ bệnh án Hoàn tất, không sửa được; hóa đơn được lập; bệnh nhân xem được hồ sơ'],
        ['Luồng chính', '1. Hệ thống hiển thị thông tin bệnh nhân, dị ứng, tóm tắt tiền sử, các lần khám trước (UC8.4); '
                        'lượt xem được ghi nhật ký truy cập.\n2. Bác sĩ nhập sinh hiệu (mạch, huyết áp, nhiệt độ, cân nặng, '
                        'chiều cao), triệu chứng, khám lâm sàng và chẩn đoán sơ bộ, lưu tạm.\n3. Bác sĩ chọn mã ICD-10 làm '
                        'chẩn đoán xác định, nhập lời dặn, ngày tái khám.\n4. Bác sĩ kê đơn (UC8.8).\n5. Bác sĩ chọn Hoàn '
                        'tất; hệ thống khóa hồ sơ, kết thúc lượt khám, lập hóa đơn và thông báo cho bệnh nhân.'],
        ['Luồng thay thế', '2a. Cần cận lâm sàng: bác sĩ chỉ định cận lâm sàng, lượt khám chuyển Chờ cận lâm sàng. Khi đủ kết quả, bệnh '
                           'nhân lên đầu hàng chờ; bác sĩ gọi lại, xem và xác nhận kết quả (UC8.7) rồi tiếp tục bước 3.'],
        ['Ngoại lệ', '3a. Chưa xác nhận kết quả cận lâm sàng: không cho chọn mã ICD, kê đơn, hoàn tất.\n5a. Thiếu mã ICD: '
                     'không cho hoàn tất.'],
    ]),
    'chi-dinh': ('UC8.5 Chỉ định cận lâm sàng', [
        ['Tác nhân', 'Bác sĩ'],
        ['Mô tả', 'Bác sĩ chỉ định xét nghiệm, chẩn đoán hình ảnh, nội soi'],
        ['Tiền điều kiện', 'Lượt khám Đang khám, đã ghi chẩn đoán sơ bộ, chưa kê đơn thuốc; có quyền KHAM.CHI_DINH'],
        ['Hậu điều kiện', 'Mỗi dịch vụ một phiếu ở trạng thái Chờ thực hiện trong hàng chờ phòng CLS; lượt khám Chờ CLS'],
        ['Luồng chính', '1. Bác sĩ chọn các dịch vụ và nhập yêu cầu.\n2. Hệ thống chốt giá dịch vụ, phần BHYT chi trả '
                        'theo mức hưởng của lượt khám.\n3. Hệ thống đưa phiếu vào thẳng hàng chờ của phòng thực hiện (chi phí '
                        'thu trên hóa đơn cuối lượt khám), chuyển lượt khám sang Chờ CLS, xóa xác nhận kết quả cũ và mã '
                        'ICD đã chọn.\n4. Hệ thống tính thứ tự gợi ý và tuyến đi giữa các phòng, thông báo cho bệnh nhân.'],
        ['Luồng thay thế', '1a. Bác sĩ hủy phiếu chưa thực hiện; nếu không còn phiếu chờ, bệnh nhân về đầu hàng chờ khám.'],
        ['Ngoại lệ', '1b. Dịch vụ đã được chỉ định trong lượt khám hoặc đã kê đơn: hệ thống từ chối.\n1c. Chưa có chẩn '
                     'đoán sơ bộ: yêu cầu ghi và lưu trước.'],
    ]),
    'ke-don': ('UC8.8 Kê đơn thuốc', [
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
    'tra-kq': ('UC9.2 – UC9.5 Thực hiện và trả kết quả cận lâm sàng', [
        ['Tác nhân', 'Bác sĩ cận lâm sàng'],
        ['Mô tả', 'Thực hiện dịch vụ, nhập kết quả xét nghiệm, chẩn đoán hình ảnh, nội soi và trả cho bác sĩ chỉ định'],
        ['Tiền điều kiện', 'Phiếu thuộc phòng bác sĩ phụ trách; có quyền CLS.THUC_HIEN'],
        ['Hậu điều kiện', 'Phiếu Có kết quả; bác sĩ chỉ định nhận thông báo'],
        ['Luồng chính', '1. Bác sĩ CLS mở hàng chờ của phòng, gọi bệnh nhân; phiếu chuyển Đang thực hiện.\n2. Nhập kết '
                        'quả: giá trị từng chỉ số (hệ thống tự đánh dấu cao/thấp theo khoảng tham chiếu) hoặc mô tả, kết '
                        'luận; tải ảnh, PDF.\n3. Chọn Trả kết quả; hệ thống gửi cho bác sĩ chỉ định, có thể kèm lời nhắn và '
                        'đánh dấu khẩn.\n4. Còn phiếu khác thì nhắc bệnh nhân phòng tiếp theo; hết phiếu thì lượt khám chuyển '
                        'Đã có kết quả và lên đầu hàng chờ bác sĩ.'],
        ['Luồng thay thế', '1a. Bệnh nhân chưa sẵn sàng (vắng, chưa nhịn ăn, chưa ký cam kết): hoãn phiếu, về cuối hàng '
                           'chờ.\n3a. Điều chỉnh kết quả khi lượt khám chưa hoàn tất: phiên bản cũ được lưu lại kèm lý do.'],
        ['Ngoại lệ', '3b. X-quang, siêu âm, nội soi chưa có ảnh hoặc thiếu kết luận: không cho trả kết quả.'],
    ]),
    # ---------------------------------------------------------------- thanh toán
    'thanh-toan': ('UC10.2 Thanh toán hóa đơn tại quầy', [
        ['Tác nhân', 'Lễ tân'],
        ['Mô tả', 'Thu toàn bộ chi phí khi kết thúc lượt khám'],
        ['Tiền điều kiện', 'Hóa đơn ở trạng thái Chưa thanh toán; có quyền THANH_TOAN.THU'],
        ['Hậu điều kiện', 'Hóa đơn Đã thanh toán, không sửa được; doanh thu được ghi nhận'],
        ['Luồng chính', '1. Lễ tân tìm hóa đơn theo mã lịch hẹn hoặc tên bệnh nhân.\n2. Hệ thống hiển thị các dòng phí '
                        'khám, cận lâm sàng, thuốc; phần BHYT chi trả; số còn phải thu.\n3. Lễ tân chọn Tiền mặt (nhập tiền '
                        'khách đưa, hệ thống tính tiền thừa) hoặc Chuyển khoản (xác nhận đã nhận tiền vào tài khoản phòng '
                        'khám).\n4. Hệ thống ghi nhận thanh toán, in hóa đơn.'],
        ['Luồng thay thế', '3a. Bệnh nhân muốn trả bằng ví hoặc thẻ: lễ tân tạo giao dịch MoMo/VNPay và đưa mã QR '
                           '(UC10.3).\n4a. Sai sót sau khi thu: quản trị viên hủy hóa đơn kèm lý do, hệ thống lập hóa đơn '
                           'thay thế, phần thu thừa thành phiếu hoàn tiền (UC10.6).'],
        ['Ngoại lệ', '3b. Tiền khách đưa nhỏ hơn số phải thu: không cho ghi nhận.'],
    ]),
    'vnpay': ('UC10.3 Thanh toán trực tuyến qua VNPay', [
        ['Tác nhân', 'Bệnh nhân, Cổng thanh toán VNPay'],
        ['Mô tả', 'Bệnh nhân tự thanh toán hóa đơn của mình hoặc của người thân bằng thẻ ngân hàng, thẻ quốc tế, QR'],
        ['Tiền điều kiện', 'Hóa đơn Chưa thanh toán, còn phải thu từ 5.000 đồng; phòng khám đã cấu hình VNPay'],
        ['Hậu điều kiện', 'Giao dịch Thành công, hóa đơn Đã thanh toán; hoặc giao dịch Thất bại (kể cả quá hạn), hóa đơn '
                          'giữ nguyên'],
        ['Luồng chính', '1. Bệnh nhân mở Hóa đơn của tôi, chọn Thanh toán VNPay.\n2. Hệ thống hiển thị danh sách ngân hàng '
                        'và thẻ VNPay đang nhận; bệnh nhân chọn một mục (hoặc để chọn trên trang VNPay).\n3. Hệ thống lấy số '
                        'tiền còn phải thu từ cơ sở dữ liệu (không nhận từ giao diện), tạo giao dịch hạn 15 phút, ký đường '
                        'dẫn bằng HMAC-SHA512 và chuyển bệnh nhân sang VNPay.\n4. Bệnh nhân nhập thông tin thẻ, xác nhận '
                        'OTP của ngân hàng.\n5. VNPay gọi IPN về máy chủ; hệ thống kiểm chữ ký, số tiền, khóa giao dịch và '
                        'ghi nhận hóa đơn Đã thanh toán.\n6. Trình duyệt quay về trang kết quả, hiển thị Đã thanh toán.'],
        ['Luồng thay thế', '3a. Còn giao dịch chưa hết hạn cho cùng số tiền: dùng lại, không tạo giao dịch mới.\n5a. IPN '
                           'chưa tới: khi trình duyệt quay về, hệ thống hỏi lại VNPay (querydr); tác vụ định kỳ 5 phút '
                           'cũng đối soát các giao dịch còn treo.'],
        ['Ngoại lệ', '5b. Sai chữ ký hoặc sai số tiền: không ghi nhận, trả mã lỗi cho VNPay.\n5c. IPN đến nhiều lần: giao '
                     'dịch đã ở trạng thái cuối thì bỏ qua.'],
    ]),
    'hoan-tien': ('UC10.6 Lập và chi phiếu hoàn tiền', [
        ['Tác nhân', 'Lễ tân, hệ thống'],
        ['Mô tả', 'Trả lại cho bệnh nhân phần tiền đã thu thừa'],
        ['Tiền điều kiện', 'Chứng từ gốc (hóa đơn hoặc biên lai) đã thu tiền; có quyền HOAN_TIEN.LAP'],
        ['Hậu điều kiện', 'Phiếu Đã hoàn (kèm hình thức chi, người chi) hoặc Từ chối (kèm lý do)'],
        ['Luồng chính', '1. Phiếu hoàn được tạo ở trạng thái Chờ hoàn: tự động khi hóa đơn thay thế nhỏ hơn hóa đơn đã '
                        'thu, khi thẻ BHYT được xác minh sau khi đã thu theo giá dịch vụ, hoặc do lễ tân lập.\n2. Hệ '
                        'thống kiểm tra số tiền dương và không vượt phần còn hoàn được của chứng từ (đã thu trừ các phiếu '
                        'chưa bị từ chối).\n3. Lễ tân mở danh sách phiếu Chờ hoàn, xem chứng từ gốc, số đã thu, số đã '
                        'hoàn trước đó.\n4. Lễ tân chi tiền mặt hoặc chuyển khoản (nhập ngân hàng, số tài khoản, tên chủ '
                        'tài khoản); phiếu chuyển Đã hoàn.'],
        ['Luồng thay thế', '4a. Lễ tân từ chối phiếu kèm lý do; số tiền của phiếu được trả lại vào phần còn hoàn được.'],
        ['Ngoại lệ', '2a. Tổng hoàn vượt số đã thu: hệ thống từ chối lập phiếu.'],
    ]),
    # ---------------------------------------------------------------- thống kê, AI
    'thong-ke': ('UC13.2 Thống kê và xuất báo cáo', [
        ['Tác nhân', 'Quản trị viên'],
        ['Mô tả', 'Xem thống kê theo khoảng thời gian và tiêu chí, xuất báo cáo'],
        ['Tiền điều kiện', 'Có quyền THONG_KE.XEM'],
        ['Hậu điều kiện', 'Báo cáo được hiển thị, tải về hoặc in'],
        ['Luồng chính', '1. Quản trị viên mở Thống kê.\n2. Chọn khoảng thời gian, kỳ (ngày, tuần, tháng), chuyên khoa, bác '
                        'sĩ.\n3. Hệ thống hiển thị lượt khám, doanh thu thuần (tạm thu + thu hóa đơn − tiền đã hoàn, theo '
                        'ngày thu), tỉ lệ hủy và vắng mặt, giờ đông khách theo thứ × giờ, hiệu suất bác sĩ bằng bảng và '
                        'biểu đồ.\n4. Chọn Xuất Excel (tệp CSV) hoặc In / PDF.'],
    ]),
    'tro-ly': ('UC14.1, UC14.4 Hỏi đáp với trợ lý sức khỏe', [
        ['Tác nhân', 'Bệnh nhân, Dịch vụ LLM'],
        ['Mô tả', 'Bệnh nhân hỏi về triệu chứng, chăm sóc, kết quả xét nghiệm, lịch hẹn; trợ lý gợi ý chuyên khoa nên khám'],
        ['Tiền điều kiện', 'Bệnh nhân đã đăng nhập; chưa vượt 20 câu hỏi trong 1 phút'],
        ['Hậu điều kiện', 'Hội thoại được lưu; câu trả lời có lưu ý tham khảo'],
        ['Luồng chính', '1. Bệnh nhân mở Trợ lý sức khỏe, chọn hỏi cho bản thân hoặc người thân.\n2. Nhập câu hỏi.\n3. Hệ '
                        'thống che thông tin định danh, dùng luật nhận diện dấu hiệu cấp cứu và chuyên khoa.\n4. Hệ thống '
                        'tìm đoạn kiến thức liên quan bằng véc-tơ nhúng bge-m3 (RAG).\n5. Hệ thống gửi hướng dẫn, tài liệu, '
                        'câu hỏi tới mô hình (Claude nếu cấu hình, nếu không thì Qwen2.5 qua Ollama).\n6. Hiển thị câu trả '
                        'lời, nguồn tham khảo và nút đặt lịch chuyên khoa gợi ý.'],
        ['Luồng thay thế', '2a. Câu hỏi về địa chỉ, hotline, giờ làm việc; lịch hẹn của mình, lịch còn trống, bác sĩ, giá '
                           'dịch vụ, hóa đơn chưa trả (UC14.4): trả lời bằng dữ liệu thật trong cơ sở dữ liệu, kèm nút đặt '
                           'lịch hoặc nút thanh toán, không gọi mô hình.\n3a. Dấu hiệu cấp cứu: trả lời ngay hướng dẫn gọi '
                           '115.\n5a. Không có căn cứ trong kho kiến thức hoặc mô hình không phản hồi: trả lời bằng bộ luật '
                           'dựng sẵn kèm đoạn kiến thức tìm được.'],
        ['Ngoại lệ', '1a. Gửi quá 20 câu trong 1 phút: hệ thống trả mã 429, yêu cầu chờ.'],
    ]),
    'tu-van': ('UC14.2 Tư vấn sức khỏe sau khám', [
        ['Tác nhân', 'Bệnh nhân, Dịch vụ LLM'],
        ['Mô tả', 'Bệnh nhân nhờ trợ lý giải thích dễ hiểu kết quả của một lần khám đã hoàn tất'],
        ['Tiền điều kiện', 'Lượt khám Hoàn thành, thuộc bệnh nhân hoặc người thân đã liên kết'],
        ['Hậu điều kiện', 'Phần giải thích được ghi vào hội thoại trợ lý của hồ sơ đó'],
        ['Luồng chính', '1. Bệnh nhân mở Hồ sơ sức khỏe, chọn một lần khám, chọn Hỏi AI về kết quả này.\n2. Hệ thống gom '
                        'dữ liệu lượt khám đã bỏ định danh: tuổi, giới, chẩn đoán, sinh hiệu, chỉ số, kết luận chẩn đoán '
                        'hình ảnh, đơn thuốc, lời dặn.\n3. Số liệu được tóm tắt bằng mã nguồn để không bị chép sai; mô hình '
                        'viết thêm phần lời khuyên chăm sóc.\n4. Hệ thống hiển thị phần giải thích; bệnh nhân hỏi tiếp trong '
                        'cùng hội thoại (UC14.1).'],
        ['Luồng thay thế', '3a. Có chỉ số bất thường: khuyên khám lại sớm; có hẹn tái khám: gợi ý đặt lịch đúng chuyên '
                           'khoa.\n3b. Mô hình lỗi hoặc không chạy: chỉ giữ bản tóm tắt bằng luật.'],
    ]),
    'tri-thuc': ('UC14.3 Quản lý dữ liệu tri thức', [
        ['Tác nhân', 'Quản trị viên'],
        ['Mô tả', 'Thêm, sửa, ngừng các bài kiến thức y tế mà trợ lý dùng để trả lời'],
        ['Tiền điều kiện', 'Có quyền CHATBOT.TRI_THUC'],
        ['Hậu điều kiện', 'Kho kiến thức được cập nhật; véc-tơ nhúng của bài được tính lại'],
        ['Luồng chính', '1. Quản trị viên mở Kho kiến thức, lọc theo chủ đề.\n2. Chọn Thêm, nhập chủ đề, tiêu đề, nội '
                        'dung, từ khóa, nguồn.\n3. Hệ thống lưu bài, sau khi giao dịch ghi xong thì tính véc-tơ nhúng ở '
                        'nền (không bắt quản trị viên chờ) và nạp lại bộ nhớ tìm kiếm.'],
        ['Luồng thay thế', '2a. Sửa hoặc ngừng một bài: bài ngừng không còn được tìm thấy.\n3a. Dịch vụ nhúng chưa sẵn '
                           'sàng: tác vụ 5 phút một lần tính véc-tơ cho các bài còn thiếu; trong lúc đó tìm kiếm lùi về so '
                           'từ khóa.'],
    ]),
}

# (tiêu đề nhóm, đoạn dẫn, [(ảnh sơ đồ phân rã, chú thích, chiều rộng)], [mã đặc tả])
# Năm UC chính lấy đúng theo đề cương (PI 1.3): Đặt lịch khám, Quản lý lịch làm việc bác sĩ, Khám bệnh và kê đơn,
# Thanh toán hóa đơn, Quản lý danh mục và thống kê báo cáo.
NHOM = [
    ('Nhóm tài khoản',
     'Mọi tác nhân đăng nhập chung một luồng bằng email hoặc số điện thoại; bệnh nhân tự đăng ký, nhân viên do quản trị '
     'viên cấp tài khoản. Khách đăng ký, nhận OTP 6 số qua email (hạn 5 phút, sai 5 lần thì vô hiệu) để kích hoạt; sai '
     'mật khẩu 5 lần liên tiếp thì tài khoản bị khóa 15 phút; nhân viên có mật khẩu tạm phải đổi ở lần đăng nhập đầu.',
     [], []),
    ('UC chính 1 – Đặt lịch khám',
     'Đặt lịch khám và đặt lịch hộ đều bao hàm xem lịch trống ({H:uc-dat-lich}). Đăng ký danh sách chờ mở rộng đặt lịch '
     'khi ngày mong muốn đã kín; hủy và đổi lịch mở rộng việc quản lý lịch hẹn; kiểm tra thẻ BHYT mở rộng check-in; xem '
     'tuyến đi và chỉ đường mở rộng việc theo dõi lượt khám hôm nay khi bệnh nhân có chỉ định cận lâm sàng. Chống trùng '
     'khung giờ được bảo đảm khi tạo lượt khám: khung giờ bị khóa trong giao dịch, người thứ hai đặt cùng khung giờ nhận '
     'thông báo khung giờ không còn trống. Lượt khám đi qua chín trạng thái; mọi chuyển '
     'trạng thái sai vòng đời đều bị trigger trong CSDL từ chối.',
     [('sd-uc-dat-lich.png', 'Sơ đồ use case Đặt lịch khám (UC chính 1)', 12)],
     ['dat-lich']),
    ('UC chính 2 – Quản lý lịch làm việc bác sĩ',
     'Bác sĩ đăng ký ca và xin nghỉ/đổi ca; quản trị viên tạo ca và duyệt ({H:uc-lich-lam-viec}). Các thao tác làm thay '
     'đổi lịch đều bao hàm việc gửi thông báo tới người liên quan. Lễ tân chỉ xem lịch để biết bác sĩ nào đang trực khi tư '
     'vấn cho bệnh nhân gọi điện. Khi bác sĩ xin nghỉ hoặc đổi ca được duyệt, lịch hẹn chưa đến được chuyển sang bác sĩ '
     'cùng chuyên khoa còn trống đúng giờ, không có ai thì bị hủy kèm thông báo.',
     [('sd-uc-lich-lam-viec.png', 'Sơ đồ use case Quản lý lịch làm việc bác sĩ (UC chính 2)', 12)],
     ['tao-ca']),
    ('UC chính 3 – Khám bệnh và kê đơn (hồ sơ bệnh án điện tử)',
     'Khám và ghi hồ sơ bao hàm việc xem lịch sử, tóm tắt tiền sử; được mở rộng bởi chỉ định cận lâm sàng, xem kết quả và '
     'kê đơn ({H:uc-kham-benh}). Bác sĩ cận lâm sàng tiếp nhận phiếu của phòng mình, nhập và trả kết quả. Bản tóm tắt '
     'tiền sử được hệ thống gom sẵn khi bệnh nhân check-in (chẩn đoán, đơn thuốc gần nhất, các chỉ số bất thường của tối '
     'đa 10 lần khám trước) để bác sĩ đọc nhanh. Hồ sơ bệnh án hoàn tất thì bị khóa, bệnh nhân xem lại trong Hồ sơ sức '
     'khỏe (UC11.1, UC11.2).',
     [('sd-uc-kham-benh.png', 'Sơ đồ use case Khám bệnh và kê đơn (UC chính 3)', 12)],
     ['kham']),
    ('UC chính 4 – Thanh toán hóa đơn',
     'Hóa đơn được lập tự động khi bác sĩ hoàn tất lượt khám, gồm phí khám, cận lâm sàng và thuốc trừ phần BHYT chi trả '
     '({H:uc-thanh-toan}). Bệnh nhân xem hóa đơn của mình; lễ tân thu tại quầy bằng tiền mặt hoặc chuyển khoản; thanh toán '
     'trực tuyến qua MoMo, VNPay mở rộng cả hai use case trên. Lễ tân xác minh thẻ BHYT sau thu; phiếu hoàn tiền phát sinh '
     'khi xác minh BHYT sau thu hoặc khi quản trị viên hủy hóa đơn và lập hóa đơn thay thế; tổng đã hoàn không vượt số đã '
     'thu. Với VNPay, số tiền lấy từ CSDL, đường dẫn ký HMAC-SHA512 và hóa đơn chỉ được ghi nhận khi IPN có chữ ký đúng '
     '(sơ đồ tuần tự ở chương 3).',
     [('sd-uc-thanh-toan.png', 'Sơ đồ use case Thanh toán hóa đơn (UC chính 4)', 12)],
     ['thanh-toan']),
    ('UC chính 5 – Quản lý danh mục và thống kê báo cáo',
     'Use case chính thứ năm gồm hai phần cùng do quản trị viên thực hiện. Phần danh mục ({H:uc-danh-muc}) quản lý chín '
     'loại danh mục và cấu hình; Quản lý bác sĩ bao hàm (include) việc tạo tài khoản nhân viên vì mỗi bác sĩ cần một tài '
     'khoản đăng nhập, mật khẩu tạm gửi qua email và phải đổi ở lần đăng nhập đầu. Các use case danh mục có cùng khuôn '
     'mẫu nên chỉ quản lý chuyên khoa được diễn giải làm đại diện. Phần thống kê ({H:uc-thong-ke}) gồm dashboard, thống kê lượt '
     'khám, doanh thu và xuất báo cáo, báo cáo phân tích đánh giá (bao hàm việc dịch vụ LLM phân loại cảm xúc, chủ đề của '
     'từng đánh giá), nhật ký truy cập hồ sơ và xử lý góp ý.',
     [('sd-uc-danh-muc.png', 'Sơ đồ use case Quản lý danh mục (UC chính 5 – phần danh mục)', 10),
      ('sd-uc-thong-ke.png', 'Sơ đồ use case Thống kê báo cáo (UC chính 5 – phần thống kê)', 9)],
     ['chuyen-khoa', 'thong-ke']),
    ('Nhóm hỗ trợ: trợ lý AI',
     'Bệnh nhân hỏi đáp với chatbot ({H:uc-tro-ly-ai}); khi câu hỏi là tra cứu lịch hẹn, lịch trống, giá, hóa đơn, trợ lý '
     'trả lời bằng dữ liệu thật (UC14.4); từ một lần khám đã hoàn tất, bệnh nhân có thể nhờ trợ lý giải thích kết quả '
     '(UC14.2); quản trị viên quản lý kho kiến thức (UC14.3), bài mới được tính véc-tơ nhúng ở nền. Luồng '
     'hỏi đáp (che định danh, nhận diện cấp cứu, tìm kiến thức RAG, gọi mô hình, trả lời dự phòng bằng luật) được trình '
     'bày ở sơ đồ tuần tự chương 3.',
     [('sd-uc-tro-ly-ai.png', 'Sơ đồ use case Trợ lý AI', 8.5)], ['tro-ly']),
]


def _thuong(chu):
    """Hạ chữ hoa đầu câu khi đó không phải tên riêng viết tắt (BHYT, VNPay...)."""
    chu = chu.strip()
    if len(chu) > 1 and chu[1].islower():
        return chu[0].lower() + chu[1:]
    return chu


def _sach(chu):
    """Bỏ mã use case, mã quy tắc và tên quyền khỏi một câu đặc tả."""
    chu = re.sub(r'\s*\((?:UC|QT)[^()]*\)', '', chu)
    chu = re.sub(r'[,;]?\s*có quyền [A-Z_.]+', '', chu, flags=re.I)
    chu = re.sub(r'\s*quy tắc QT-\d+', ' các quy tắc đặt lịch', chu)
    chu = re.sub(r';?\s*bao gồm UC.*$', '', chu)
    return chu.strip(' ;,')


def _ten(tieu_de):
    ten = re.sub(r'^UC[\d.]+(?:\s*[–,]\s*UC[\d.]+)*\s*', '', tieu_de)
    return re.sub(r'\s*\(.*\)$', '', ten)


def _buoc(khoi):
    return [_sach(re.sub(r'^\d+[a-z]?\.\s*', '', d)) for d in khoi.split(chr(10)) if d.strip()]


def _dien_giai(bc, tieu_de, dong):
    """Đặc tả một use case bằng văn xuôi thay cho bảng."""
    m = dict(dong)
    tac_nhan = ' và '.join(_thuong(x) for x in m['Tác nhân'].split(', '))
    mo_ta = _sach(m['Mô tả'])
    if not any(mo_ta.lower().startswith(x.lower()) for x in m['Tác nhân'].split(', ')):
        mo_ta = 'Use case này dùng để ' + _thuong(mo_ta)
    cau = [f'Use case {_thuong(_ten(tieu_de))} do {tac_nhan} thực hiện. {mo_ta}.']
    truoc = _sach(m.get('Tiền điều kiện', ''))
    if truoc:
        cau.append(f'Điều kiện để bắt đầu là {_thuong(truoc).replace("; ", ", ")}.')
    sau = _sach(m.get('Hậu điều kiện', ''))
    if sau:
        cau.append(f'Khi kết thúc, {_thuong(sau).replace("; ", ", ")}.')
    bc.doan(' '.join(cau) + ' Trình tự thực hiện như sau:')
    bc.so_thu_tu(_buoc(m['Luồng chính']))
    khac = _buoc(m.get('Luồng thay thế', '')) + _buoc(m.get('Ngoại lệ', ''))
    if khac:
        bc.doan('Bên cạnh luồng chính, hệ thống xử lý các tình huống sau:')
        bc.gach(khac)


def dac_ta(bc):
    bc.muc('Đặc tả use case')
    bc.doan('Mỗi use case chính được trình bày bằng sơ đồ phân rã, sau đó là phần diễn giải các use case con tiêu biểu '
            'có luồng xử lý phức tạp hoặc nhiều quy tắc nghiệp vụ. Phần diễn giải nêu ai thực hiện, điều kiện bắt đầu, '
            'kết quả đạt được, trình tự các bước và những tình huống phát sinh. Các use case còn lại có luồng đơn giản '
            'nên chỉ được mô tả ngắn trong phần giới thiệu của nhóm.')
    for ten, dan, hinh, ds in NHOM:
        bc.tieu_muc(ten)
        bc.doan(dan)
        for f, cap, rong in hinh:
            bc.hinh(f, cap, rong=rong)
        for ma in ds:
            tieu_de, dong = DAC_TA[ma]
            _dien_giai(bc, tieu_de, dong)
