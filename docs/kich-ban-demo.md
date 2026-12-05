# Kịch bản demo MediFlow – chiều 03/12/2026

Địa chỉ: **http://localhost** (Docker phải đang chạy). Mật khẩu chung các tài khoản dưới: **Phongkham123**.
Hôm nay chỉ có ca sáng nên **bước 1 bắt buộc** là tạo ca chiều cho bác sĩ demo.

## Tài khoản dùng (đã thử đăng nhập được ngày 03/12)

| Vai trò | Tài khoản | Ghi chú |
| --- | --- | --- |
| Quản trị viên | admin@mediflow.vn | toàn quyền |
| Lễ tân | lan.nt@mediflow.vn | Nguyễn Thị Lan |
| Bác sĩ khám | minh.tv@mediflow.vn | BS. Trần Văn Minh – Nội tổng quát, phòng P101 |
| Bác sĩ xét nghiệm | ha.lt@mediflow.vn | BS. Lê Thu Hà – P103 (tầng 1) |
| Bác sĩ siêu âm | long.bd@mediflow.vn | BS. Bùi Đức Long – P203 (tầng 2) |
| Bệnh nhân 1 | bich.nt@gmail.com | Nguyễn Thị Bích – **dị ứng Penicillin**, BHYT 80% |
| Bệnh nhân 2 | an.hv@gmail.com | Hoàng Văn An – BHYT 80% |
| Bệnh nhân không tài khoản | SĐT 0912000004 | Lê Thị Dung – BHYT 95% (lễ tân tìm theo SĐT) |
| Bệnh nhân thẻ hết hạn | SĐT 0912000016 | Trần Thị Thảo – BHYT hết hạn, dị ứng Aspirin |

Mẹo: mở mỗi vai trò ở **một cửa sổ ẩn danh / trình duyệt khác** để chuyển qua lại không phải đăng nhập lại.

---

## Phần 1 – Quản trị viên chuẩn bị (admin)

1. **Lịch làm việc → Tạo ca**: BS. Trần Văn Minh, phòng P101, ngày **03/12 → 05/12**, buổi **Chiều**
   (thêm buổi Sáng cho 04–05/12). Chỉ ra: hệ thống tự sinh khung giờ 15 phút, báo ngày bị bỏ qua (nếu có).
2. **Danh mục**: lướt các tab chuyên khoa, bác sĩ, dịch vụ (giá, giá BHYT, phòng), thuốc, phòng, ICD-10, mẫu chỉ số.
   Sửa thử giá 1 dịch vụ rồi trả lại.
3. **Quản lý tài khoản**: tạo 1 tài khoản lễ tân mới (mật khẩu tạm → đăng nhập lần đầu buộc đổi); khóa rồi mở lại.
4. **Phân quyền**: xem quyền từng vai trò; bớt 1 quyền của tài khoản vừa tạo.
5. **Sơ đồ mặt bằng**: xem 2 tầng, điểm nút, đoạn đường (dùng cho chỉ đường).
6. **Kho kiến thức trợ lý**: xem/thêm 1 bài kiến thức.

## Phần 2 – Bệnh nhân đặt lịch (bich.nt)

7. Trang chủ → xem bác sĩ, lịch trống (không cần đăng nhập).
8. Đăng nhập **bich.nt** → **Đặt lịch khám**: Nội tổng quát → BS. Trần Văn Minh → **hôm nay**, chọn khung giờ chiều
   gần nhất → nhập lý do, triệu chứng → xác nhận. Lịch ở trạng thái **Chờ xác nhận**.
9. **Người thân**: xem/thêm hồ sơ người thân; đặt lịch hộ người thân (tùy chọn).
10. Đăng nhập **an.hv** → đặt lịch BS. Minh **ngày mai 04/12** → vào **Lịch hẹn của tôi** → **Đổi lịch** sang giờ khác,
    rồi **Hủy lịch** (được vì còn > 4 giờ). Chỉ ra quy tắc: tối đa 3 lịch chưa khám, đổi tối đa 2 lần.

## Phần 3 – Lễ tân (lan.nt)

11. **Quản lý lịch hẹn**: thấy lịch của Bích **Chờ xác nhận** → **Duyệt**. (Chuông thông báo của bệnh nhân báo đã duyệt.)
12. **Đặt lịch hộ bệnh nhân**: tìm SĐT **0912000004** (Lê Thị Dung) → đặt BS. Minh chiều nay → lịch xác nhận ngay.
13. **Check-in** Bích: kiểm tra thẻ BHYT → mức hưởng 80% → cấp **số thứ tự**, hiện thời gian chờ dự kiến.
    Check-in Dung: mức hưởng **95%**.
14. (Tùy chọn) Tìm SĐT **0912000016** (Trần Thị Thảo) → kiểm tra thẻ → hệ thống báo **thẻ hết hạn** (khám dịch vụ).
15. Mở tab **Màn hình gọi số** để chiếu song song.

## Phần 4 – Bác sĩ khám (minh.tv)

16. **Lịch làm việc**: xem ca vừa được tạo. **Đăng ký ca** thêm ngày 06/12 (chờ admin duyệt).
    **Xin nghỉ / đổi ca** ngày 05/12 (chờ admin duyệt). Khóa thử 1 khung giờ trống.
17. **Lịch khám** → hàng chờ có Bích, Dung → **Gọi khám** Bích (màn hình gọi số hiện số của Bích).
    Có thể bấm **Bỏ qua** với Dung để thấy Dung xuống cuối hàng.
18. Xem **tóm tắt tiền sử**, lần khám trước. Nhập **sinh hiệu**, **chẩn đoán sơ bộ**.
19. **Chỉ định cận lâm sàng**: *Tổng phân tích tế bào máu* (P103 – tầng 1) + *Siêu âm ổ bụng* (P203 – tầng 2).
    Lượt khám chuyển **Chờ cận lâm sàng**.

## Phần 5 – Bệnh nhân đi cận lâm sàng (bich.nt) + bác sĩ CLS

20. Bích: **Lịch hẹn / lượt khám hôm nay** → xem **thứ tự đi phòng gợi ý** và **chỉ đường** trên sơ đồ 2 tầng
    (đổi phòng đi tiếp để so với tuyến tốt nhất). **Sơ đồ phòng khám**.
21. **ha.lt** → **Hàng chờ cận lâm sàng** → gọi Bích → nhập chỉ số xét nghiệm (hệ thống tự đánh dấu cao/thấp) → **Trả kết quả**.
22. **long.bd** → gọi Bích → nhập kết luận, **tải ảnh** siêu âm → **Trả kết quả**.
    Phiếu cuối có kết quả → lượt khám **Đã có kết quả**, Bích lên **đầu hàng chờ** của BS. Minh.

## Phần 6 – Bác sĩ kết luận, kê đơn (minh.tv)

23. Gọi lại Bích → xem kết quả CLS → xác nhận đã xem → chọn **mã ICD-10**.
24. **Kê đơn**: thêm **Amoxicillin 500** → hệ thống **cảnh báo mức CAO** (trùng dị ứng Penicillin) → phải nhập lý do
    hoặc đổi thuốc khác. Thêm 2 thuốc cùng hoạt chất để thấy cảnh báo **trùng hoạt chất**.
25. **Hoàn tất** → hồ sơ bị khóa (thử sửa sẽ bị chặn), **hóa đơn tự lập** (đã trừ phần BHYT 80%).
26. **Lịch sử khám**: xem lại lượt vừa khám.
27. Khám nhanh Dung (không CLS) → hoàn tất để có hóa đơn thứ hai.

## Phần 7 – Thanh toán, hoàn tiền

28. Bích: **Hóa đơn** → **VNPay** → chọn ngân hàng NCB → trang sandbox VNPay → thanh toán thẻ test sandbox
    → quay về **Đã thanh toán**. (Cần Internet. Nếu mạng chậm, thanh toán tại quầy ở bước 29.)
29. Lễ tân **lan.nt** → **Thanh toán hóa đơn** → thu **tiền mặt** hóa đơn của Dung.
30. Admin → **Hóa đơn**: **hủy** hóa đơn của Dung và **lập hóa đơn thay thế** (giả sử thu sai) → phần thu thừa thành
    **phiếu hoàn tiền**. Lễ tân / admin → **Hoàn tiền** → chi hoặc từ chối phiếu.

## Phần 8 – Sau khám (bich.nt)

31. **Hồ sơ sức khỏe**: xem chẩn đoán, đơn thuốc, kết quả xét nghiệm, ảnh siêu âm, biểu đồ chỉ số.
32. **Trợ lý sức khỏe** (bong bóng chat góc màn hình):
    - "Kết quả xét nghiệm của tôi có gì bất thường?" (đọc kết quả thật)
    - "Mai bác sĩ Minh còn giờ trống không?" (tra dữ liệu thật)
    - "Tôi bị đau ngực dữ dội, khó thở" → **cảnh báo cấp cứu 115**
    - "Đau họng sổ mũi nên khám khoa nào?" → gợi ý chuyên khoa
33. **Đánh giá** lượt khám vừa thanh toán (chấm bác sĩ, nhân viên). **Góp ý – Khiếu nại**: gửi 1 góp ý.

## Phần 9 – Quản trị viên tổng kết (admin)

34. **Duyệt lịch làm việc**: duyệt đăng ký ca 06/12 và yêu cầu nghỉ 05/12 của BS. Minh
    (lịch hẹn ngày 05/12 nếu có sẽ được chuyển bác sĩ cùng khoa hoặc hủy kèm thông báo).
35. **Giám sát**: **Lịch hẹn**, **Lịch khám bác sĩ** trong ngày.
36. **Góp ý**: trả lời góp ý của Bích (hạn 48 giờ).
37. **Báo cáo đánh giá**: điểm, cảm xúc, chủ đề đánh giá.
38. **Thống kê**: tổng quan, lượt khám, doanh thu, hủy/vắng, hiệu suất bác sĩ, giờ đông khách → **Xuất CSV / In PDF**.
39. **Nhật ký hệ thống**: thấy các thao tác vừa làm và **nhật ký truy cập hồ sơ** của Bích.

## Chức năng tự động (chỉ cần nói, không phải thao tác)

- Lịch web chưa được duyệt tới giờ khám thì tự hủy; quá giờ hẹn 30 phút chưa check-in → **Vắng mặt**.
- Nhắc lịch trước 24 giờ; mời đánh giá sau khám; đối soát giao dịch thanh toán mỗi 5 phút.

## Lưu ý trước giờ demo

- Bật Docker Desktop, chờ http://localhost mở được; chạy thử trợ lý AI 1 câu trước để mô hình nạp sẵn (câu đầu chậm).
- Làm **bước 1 (tạo ca chiều)** trước khi khách xem để không phải chờ; các khung giờ đã qua giờ sẽ không đặt được.
- Không nhập sai mật khẩu quá 5 lần (khóa 15 phút) — có thể dùng chính điều này để demo bảo mật bằng tài khoản phụ.
