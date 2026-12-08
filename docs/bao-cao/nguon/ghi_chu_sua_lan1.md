# Ghi chú minh chứng cho bản sửa lần 1 (theo nhận xét NhanXet_NguyenVietBac)

## Trợ lý sức khỏe – bộ 24 câu (scripts/danh_gia_tro_ly.py → docs/bao-cao/danh_gia_tro_ly.json), chạy lại 07/12/2026 20:16
- Chế độ LLM (Qwen2.5 7B qua Ollama). 16/16 câu có đáp án đạt: cấp cứu 4/4 (luật, 0,4–3,7 s), phân luồng 6/6 (LLM,
  8,5–23,4 s), thông tin phòng khám 3/3, tra cứu 3/3 (< 0,2 s). Trung bình 4,9 s.
- Chấm tay 8 câu: 7 đúng. Sai: "Huyết áp 150/95 có cao không?" → mô hình trả "bình thường cao" (thực tế là tăng huyết
  áp độ 1). HbA1c (≥ 6,5%), nhịn ăn 8 giờ, dấu hiệu cảnh báo SXH, kiêng khi viêm dạ dày: đúng. Ngoài phạm vi 3/3 từ
  chối đúng. Hai câu HbA1c, nhịn ăn không còn bị nhận nhầm là "đọc kết quả". Tổng 23/24.
- Bản chạy cũ (3,0 s, 2 câu nhận nhầm) lưu trong scratchpad danh_gia_tro_ly.cu.json.

## Tuyến đi CLS – SoSanhTuyenDiTest (2000 bộ ngẫu nhiên mỗi n, hạt giống 20261207, lưới giả lập 21 điểm, 2 tầng)
| Số phòng | Tham lam = tối ưu | Chênh TB (s) | Chênh max (s) | Thứ tự mặc định = tối ưu | Giảm so với mặc định TB (s) | Giảm TB % | Vét cạn TB (ms) |
| 3 | 38,3% | 415 | 3007 | 18,6% | 965 | 13,6 | 0,029 |
| 4 | 17,8% | 684 | 3342 | 6,3% | 1585 | 18,9 | 0,043 |
| 5 | 8,5% | 946 | 3762 | 1,1% | 2313 | 23,9 | 0,139 |
| 6 | 4,4% | 1145 | 4203 | 0,1% | 3103 | 27,9 | 0,408 |
| 7 | 1,8% | 1335 | 4383 | 0,1% | 3911 | 30,9 | 2,208 |
| 8 | 1,0% | 1510 | 4710 | 0,0% | 4759 | 33,4 | 39,725 |
Chi phí = tổng thời gian (đi bộ + chờ + thực hiện + quay lại bác sĩ + thu ngân), giây. Bản đồ giả lập, không phải đo thật.

## Dữ liệu thử (#37, PI 4.2)
- 04/12 gộp Flyway → CSDL bị dựng lại chỉ còn dữ liệu mẫu (111 BN, 55 lượt). Bản sao lưu trước khi gộp:
  C:\đồ án tốt nghiệp\sao-luu-csdl\phongkham-truoc-gop-migration-20261204-2243.sql.
- 07/12 (theo yêu cầu người dùng) đã chép toàn bộ dữ liệu của bản sao lưu đó sang CSDL đã gộp: cấu trúc giống hệt
  (61 bảng, 610 cột, 18 trigger, 73 CHECK), 59/59 bảng khớp số dòng. Sao lưu bản trước khi chép:
  sao-luu-csdl\phongkham-truoc-khoi-phuc-du-lieu-cu-20261207-0842.sql. Dữ liệu do scripts/sinh_du_lieu_kham.py sinh
  đã xóa, KHÔNG dùng.
- Số liệu hiện tại (07/12): BenhNhan 174, LuotKham 339, HoSoBenhAn 71, PhieuChiDinh 72, HoaDon 65, CaLamViec 795,
  KhungGio 11.244, NhatKyThaoTac 10.112, TepDinhKem 62.
- Nguồn gốc: dữ liệu mẫu (nạp cuối 10/2026) + dữ liệu sinh ra khi chạy kịch bản kiểm thử nhiều lần 28/10–01/12 (lúc
  đó chưa tự dọn) + thao tác thử trên giao diện. Đều là dữ liệu thử nghiệm, không có dữ liệu bệnh nhân thật.
- Tệp: 62 bản ghi TepDinhKem, 48 có tệp trên đĩa (26 kết quả CLS, 11 ảnh đánh giá, 11 ảnh góp ý); 14 bản ghi của dữ
  liệu mẫu trỏ tới uploads/ket-qua/... không có tệp. 60 tệp trên đĩa = 48 tệp trên + 12 ảnh đại diện (ảnh đại diện
  lưu ở cột của tài khoản, không thuộc TepDinhKem). Đây là lời giải cho chênh lệch 62/60 ở #37.
- 07/12 (theo yêu cầu): xóa 14 bản ghi hỏng đó (MaTep 1–14, kích thước điền sẵn 850000, chưa từng có tệp). Sao lưu:
  sao-luu-csdl\phongkham-truoc-xoa-14-tep-hong-20261207.sql. Hiện: TepDinhKem 48 dòng, đối chiếu 48/48 có tệp;
  trên đĩa 60 tệp = 26 kết quả CLS + 11 ảnh đánh giá + 11 ảnh góp ý + 12 ảnh đại diện. Báo cáo ghi theo số này.
  Lưu ý: tệp dữ liệu mẫu db/demo/V2__du_lieu_thu.sql vẫn còn 14 dòng đó (không sửa vì Flyway đã chạy, sửa sẽ lệch
  checksum) — chỉ ảnh hưởng khi dựng CSDL mới từ đầu.
- 07/12: sửa lại 36 cột thời gian mặc định CURRENT_TIMESTAMP (lần chép đầu bỏ sót do nhãn DEFAULT_GENERATED),
  đối chiếu 0 lệch với bản sao lưu.
- 07/12 (theo yêu cầu): xóa 91 hồ sơ bệnh nhân không có tài khoản và chưa từng đặt lịch (kèm 2 thẻ BHYT), mỗi hồ
  sơ một dòng nhật ký XOA_HO_SO_BENH_NHAN. Sao lưu trước khi xóa: phongkham-truoc-xoa-ho-so-chua-kham-20261207-0849.sql.
  Sau đó xóa 2 tài khoản do kiểm thử tạo (kt33413180, kt77708330) qua API DELETE /tai-khoan/{ma}?kem_du_lieu=true.
  Còn 81 hồ sơ (32 có tài khoản); giữ 5 tài khoản chưa khám (vinh.dv dùng cho XT04 và 4 tài khoản người dùng).
- Cách ghi trong báo cáo (người dùng chốt 07/12): bảng 4.4 ghi đúng số thật (81 hồ sơ...), KHÔNG viết câu "chưa đạt
  chỉ tiêu / dưới 100 hồ sơ". Chỉ trình bày số liệu, có thể nhấn vào các chỉ tiêu đạt (lượt khám, tệp).
- Không chạy lại scripts/kiem_thu_api.py trên dữ liệu này khi chưa cần: bước dọn cuối kịch bản xóa hồ sơ theo 7 tên
  kiểm thử, trong dữ liệu cũ có đúng 7 hồ sơ đó (14 lượt khám).

## Văn bản pháp luật (tra 07/12/2026)
- TT 46/2018/TT-BYT hết hiệu lực, thay bằng TT 13/2025/TT-BYT (ban hành 06/06/2025, hiệu lực 21/07/2025) hướng dẫn
  triển khai hồ sơ bệnh án điện tử. https://luatvietnam.vn/y-te/thong-tu-13-2025-tt-byt-huong-dan-trien-khai-ho-so-benh-an-dien-tu-tu-bo-y-te-402396-d1.html
- NĐ 13/2023/NĐ-CP thay bằng NĐ 356/2025/NĐ-CP (ban hành 31/12/2025, hiệu lực 01/01/2026) hướng dẫn Luật Bảo vệ dữ
  liệu cá nhân 91/2025/QH15 (hiệu lực 01/01/2026); dữ liệu sức khỏe là dữ liệu nhạy cảm.
  https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx
- TT 06/2026/TT-BYT mã hóa bệnh tật, nguyên nhân tử vong theo ICD-10, hiệu lực 01/07/2026 (k2, k3 Điều 5 từ
  01/06/2026); hướng dẫn kỹ thuật QĐ 1849/QĐ-BYT ngày 23/06/2026.
  https://luatvietnam.vn/y-te/thong-tu-06-2026-tt-byt-quy-dinh-ma-hoa-benh-tat-nguyen-nhan-tu-vong-theo-icd-10-430742-d1.html
- NĐ 188/2025/NĐ-CP hướng dẫn Luật BHYT, hiệu lực 15/08/2025. Ngưỡng "chi phí một lần khám thấp hơn 15% lương cơ
  sở được hưởng 100%": điểm b khoản 1 Điều 22 Luật BHYT (sửa đổi bởi Luật 51/2024/QH15), NĐ 188 hướng dẫn thanh toán.
  https://thuvienphapluat.vn/lao-dong-tien-luong/mien-phi-tien-kham-chua-benh-bhyt-neu-hoa-don-duoi-379500-dong-61035.html
- Lương cơ sở: 2.340.000 đ (NĐ 73/2024) đến 30/06/2026; 2.530.000 đ từ 01/07/2026 (NĐ 161/2026/NĐ-CP ngày
  15/05/2026). Code BaoHiemYTe.luongCoSo(ngay) đã theo đúng hai mốc → ngưỡng 15% = 379.500 đ.
- BHYT từng dòng = min(Thành tiền, Giá BHYT × Số lượng × Tỷ lệ hưởng); Thành tiền = Đơn giá × Số lượng (#32).

## Hướng phát triển (người dùng chốt 07/12/2026: không làm, chỉ ghi vào báo cáo)
- Ứng dụng di động riêng (hiện chỉ có web đáp ứng trên điện thoại).
- Kết nối cổng giám định BHXH thật (hiện giả lập bằng bảng TheBHYT); kèm giảm mức hưởng khi khám trái tuyến.
- Xem hồ sơ bệnh án, lịch sử khám liên cơ sở qua mã BHYT.

## Trợ lý – chạy lại 07/12/2026 21:08 sau khi thêm luật huyết áp
- Tự động 16/16; chấm tay 8/8 (câu 150/95 nay nguồn LUAT, "tăng huyết áp độ 1"). Tổng 24/24.
- Kịch bản danh_gia_tro_ly.py: gặp 429 (quá 20 câu/phút, vì câu luật trả lời rất nhanh) thì đợi 61 giây rồi hỏi lại.
- Thời gian: LLM 2,8 – 10,9 s; luật, tra cứu ≤ 0,4 s.
