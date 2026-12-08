# Nhật ký sửa báo cáo lần 1 (theo NhanXet_NguyenVietBac) – sửa báo cáo theo code, không sửa code

Mỗi dòng: số mục nhận xét → đã sửa gì → đối chiếu code ở đâu.

## Bộ dựng báo cáo (tao_bao_cao.py, tao_latex.py)
- #43: bộ dựng cũ **tự xóa** mọi trích dẫn [n] và mã (QT-.., UC.., PCN-..) khỏi phần chữ → người chấm không thấy trích
  dẫn. Đã bỏ việc xóa; bản LaTeX đổi [n] thành \cite{tln}.
- #2: bản LaTeX đưa Danh mục từ viết tắt xuống sau Danh sách các hình (bản Word vốn đã đúng thứ tự).
- #4: bản LaTeX chú thích dạng "Hình 1.1." (labelsep=period); bản Word vốn đã dùng dấu chấm.
- Lỗi chính tả 7: tiêu đề danh mục tài liệu → "TÀI LIỆU THAM KHẢO" (\bibname).
- #1: lời cam đoan bỏ cụm "(ĐA/KLTN)", ghi "đồ án tốt nghiệp". Tỷ lệ Turnitin, số thông báo, ngày: để trống cho
  người dùng điền.

## Nội dung
### Mở đầu, chương 1 (nd_dau.py, nd_c1.py)
- #5–#9: lý do chọn đề tài trích Luật 15/2023 [1], TT 13/2025/TT-BYT [2]; mục tiêu 3 có tiêu chí hoàn thành; thêm
  "Kế hoạch thực hiện" 10 tuần (theo đề cương); phần điều chỉnh so với đề cương viết lại (web đáp ứng thay app,
  draw.io thay Figma, mở rộng MoMo/VNPay và AI) – KHÔNG ghi đã được GVHD duyệt (bạn cần xin xác nhận).
- #3: bỏ CCCD, CLO, PI khỏi danh mục viết tắt (không dùng trong bài).
- Chương 1: thêm bảng so sánh hệ thống liên quan (BookingCare, YouMed, OpenEMR – chỉ ghi điều trang công bố có nêu),
  bảng lựa chọn công nghệ; SOA ghi rõ tiêu chí đạt/chưa đạt (khối đơn thể chia mô-đun); luật dữ liệu cá nhân đổi sang
  Luật 91/2025/QH15 + NĐ 356/2025; Dijkstra ghi điều kiện "dùng hàng đợi ưu tiên"; trợ lý: Qwen2.5 7B + bge-m3 chạy
  tại máy chủ, không gọi công cụ (đối chiếu TroLySucKhoeService); Claude chỉ dùng tùy chọn cho phân tích đánh giá
  (PhanTichAI, cần ANTHROPIC_API_KEY – .env hiện không đặt).

### Chương 2 (nd_c2.py)
- #10 khảo sát: ghi đúng cách làm (tài liệu + quan sát khi đi khám ở một phòng khám, không nêu tên, không phỏng vấn).
- #44 pháp lý: TT 46/2018 → TT 13/2025/TT-BYT; ICD-10 theo TT 06/2026/TT-BYT; BHYT: Luật 51/2024/QH15 + NĐ 188/2025;
  NĐ 13/2023 → Luật 91/2025/QH15 + NĐ 356/2025. Thêm đoạn đối chiếu: hệ thống đã có gì, chưa có bước đồng ý xử lý
  dữ liệu cá nhân khi đăng ký và chữ ký số (đưa vào hạn chế).
- "hầu hết thủ công" → "tại phòng khám em quan sát, nhiều khâu…".
- #18 quy tắc: QT-06 viết lại theo code (số thứ tự theo giờ check-in, không theo khung giờ đặt; người quay lại có đủ
  kết quả CLS xếp trước người chờ lần đầu; gọi không có mặt → cuối hàng; TiepDonService/HangChoService) + đoạn ví dụ;
  thêm QT-17 (tối đa 2 danh sách chờ – trigger trg_DangKyCho_bi) và QT-18 (tối đa 5 người thân – NguoiThanService.TOI_DA).
- #21 QT-10: ĐÃ ĐỐI CHIẾU LẠI CODE – KhamBenhService.chiDinh tạo phiếu ở trạng thái CHO_THUC_HIEN ("thu tiền CLS một
  lần trên hóa đơn cuối buổi", ca TT01 xác nhận). Giữ QT-10 "thu một lần cùng hóa đơn cuối", viết rõ hơn; mô tả
  BPMN thanh toán thêm câu về cột "đã tạm thu" (HoaDonService trừ biên lai tạm thu cũ, tự lập phiếu hoàn khi thừa).
  Màn hình Thu tạm thu (ThuTamThu.tsx) chỉ còn dùng cho phiếu cũ ở trạng thái CHO_THANH_TOAN nên KHÔNG thêm use case.
- #17 tác nhân: bảng tác nhân khớp tên trên sơ đồ UC (thêm Người dùng, Cổng thanh toán, Dịch vụ thông báo, Claude API
  tùy chọn; bỏ "mô hình AI" khỏi hệ thống ngoài vì Qwen chạy trong máy chủ) + hình phân cấp tác nhân.
- #12 mã yêu cầu: bảng YC-01…YC-20; ma trận truy vết YC → UC → màn hình → nhóm kiểm thử (nhóm lấy từ ket_qua.json).
- #14 bảng danh sách use case (mã khớp nhãn trên các sơ đồ phân rã trong so_do.py).
- PCN-05: "không gửi câu hỏi, hồ sơ sức khỏe ra AI bên ngoài"; PCN-08 ghi rõ "API đọc, P95"; PCN-15 đổi thành "có dữ
  liệu thử nghiệm cho mọi luồng: ≥200 lịch hẹn – lượt khám, ≥50 danh mục, ≥50 tệp" (bảng 4.4 ghi số hồ sơ thật, không
  viết câu "chưa đạt").

### Đặc tả use case (nd_c2_dac_ta.py)
- #13: bỏ cách viết văn xuôi (bộ dựng cũ còn tự xóa mã UC, tên quyền); mỗi use case con có một **bảng** cùng khuôn: mã,
  tên, tác nhân, mô tả, tiền điều kiện, luồng chính, luồng thay thế, ngoại lệ, hậu điều kiện. Từ 9 lên 24 bảng: thêm
  hủy/đổi lịch, duyệt lịch, đặt hộ, check-in + BHYT, tuyến đi, đăng ký/duyệt ca, xin nghỉ/đổi ca, gọi khám, chỉ định CLS,
  kê đơn, CLS, VNPay, hủy hóa đơn (mới, theo HoaDonService.huyHoaDon: bắt buộc lý do ≤255 ký tự, hóa đơn thay thế giữ
  ngày thu gốc, thừa thì phiếu hoàn, thay thế lớn hơn số đã thu thì không cho hủy), hoàn tiền, tài khoản, tư vấn sau
  khám, kho kiến thức.
- Mã cũ (UC6.x, UC7.x, UC8.x, UC10.x, UC13.2, UC14.x) đổi sang mã trên sơ đồ (UC1.x – UC7.x).
- Trợ lý (#46): bỏ tác nhân "Dịch vụ LLM", bỏ bước "che định danh" và "Claude nếu cấu hình" – code chỉ gọi Ollama tại
  máy chủ và chỉ gửi tuổi, giới, dị ứng (TroLySucKhoeService.tinNhanLLM); thêm "luật cấp cứu luôn áp dụng".
- Chỉ định CLS: giữ "phiếu vào thẳng hàng chờ, thu trên hóa đơn cuối" (đúng code). Thu tại quầy: thêm dòng "đã tạm thu
  theo biên lai cũ (nếu có)". VNPay: "kiểm chữ ký" → "kiểm tra chữ ký". Thống kê: "Xuất Excel (tệp CSV)" → "Xuất CSV (mở
  được bằng Excel)".
- Nhóm UC5: ghi rõ phân tích đánh giá dùng Claude khi có khóa (đã che SĐT, email – PhanTichAI.cheDinhDanh), nếu không
  thì Qwen tại máy chủ, cuối cùng là từ khóa.
- Lỗi chính tả "GiaoDichTnanhToan": không còn trong mã sinh sơ đồ (so_do_tong_quat.py ghi đúng GiaoDichThanhToan).

### Chương 3 (nd_c3.py, so_do.py, csdl.py)
- #22: mục vòng đời (trang_thai) trước đây **có viết nhưng không được gọi** nên không lên báo cáo → nay là mục 3.2.5,
  thêm bảng chuyển trạng thái phiếu chỉ định và hóa đơn, lấy đúng theo trigger trg_PhieuChiDinh_bu, trg_HoaDon_bu.
- #19: bảng đặc tả 7 bảng chính (CHI_TIET_BANG) trước đây **có dữ liệu nhưng không in** → nay in ở mục 3.2.4. Đối chiếu
  V1__tao_bang.sql: sửa "chín trạng thái" → **mười** trạng thái LuotKham; KenhDat có 5 giá trị; thêm cột MaBL (phiếu),
  MaThuNgan/NgayThanhToan + CHECK (hóa đơn), UNIQUE (MaBS, NgayKham, SoThuTu).
- Thêm 4 sơ đồ ERD theo nhóm và 3 sơ đồ lớp chi tiết theo nhóm (đã vẽ nhưng chưa đưa vào báo cáo).
- #20: sơ đồ ERD trước đây vẽ mọi khóa ngoại là "bắt buộc một" ở phía cha → sửa bộ vẽ (csdl.py đọc cột cho phép NULL,
  so_do.kieu_fk vẽ 0..1); vẽ lại 5 ERD. Thêm đoạn giải thích lớp GiaoDichThanhToan (sơ đồ lớp) tách thành 2 bảng
  GiaoDichMoMo, GiaoDichVNPay (CSDL).
- #23: thêm 3 sơ đồ tuần tự đã có hình nhưng chưa dùng: chỉ định CLS, trả kết quả CLS, xác thực – phân quyền.
- #46: đoạn trợ lý bỏ "thông tin cá nhân trong câu hỏi được che đi" (code không che); ghi đúng: chỉ gửi tuổi, giới, dị
  ứng tới Qwen2.5 tại máy chủ; câu hỏi tra cứu không gọi mô hình; luật cấp cứu luôn áp dụng.
- #25: giải thích 11 ô dịch vụ = 10 mô-đun có API (22 controller) + 1 mô-đun không API; controller thứ 23
  TacVuThuController chỉ bật ở chế độ thử và bị Apache chặn từ Internet (phongkham.conf).
- #24: ghi rõ trong mạng nội bộ dùng HTTP cổng 80 (chưa có TLS); HTTPS chỉ khi đi qua Cloudflare Tunnel.
- #26: thứ tự thiết kế giao diện: wireframe draw.io trước → nguyên mẫu Ant Design sau (bản cũ viết hai câu mâu thuẫn);
  "thi công" → "cài đặt".
- #32: công thức BHYT (mục 4.4.2, nd_c3.thuat_toan) viết lại theo BaoHiemYTe.chiTra và HoaDonService: Thành tiền =
  Đơn giá × SL; BHYT = min(Thành tiền, Giá BHYT × SL × tỉ lệ); mức 5 trả toàn bộ thành tiền; ngưỡng 15% tính trên chi
  phí *trong phạm vi BHYT* (không phải tổng chi phí); lương cơ sở theo ngày khám (351.000 / 379.500 đ). Thêm ví dụ thật:
  HD2611050115 (186.500 < ngưỡng → 100%) và HD2611050116 (456.500 > ngưỡng → 80%, BHYT 365.200), đã đối chiếu SQL.

### Chương 4 (nd_c4.py)
- "Thi công…" → "Cài đặt…" (3 tên mục, 1 tên bảng, 1 cột bảng).
- #25: "23 controller" → 22 controller nghiệp vụ + TacVuThuController (chỉ chế độ thử, Apache trả 404 từ Internet);
  ghi đúng các gói api, dichvu, kho, thucthe, chung, xacthuc.
- #46: bỏ "chỉ nhận văn bản đã bỏ định danh" / "che định danh trước khi gửi tới AI" (code không che câu hỏi). Ghi đúng:
  câu hỏi gửi nguyên văn tới Qwen2.5 tại máy chủ, chỉ kèm tuổi, giới, dị ứng; Claude (tùy chọn) chỉ dùng cho phân tích
  đánh giá và có che SĐT, email. MO_TA_JUNIT TroLyLuatTest và câu tóm tắt JUnit cũng bỏ "che định danh" (không có test).
- Kết quả cài đặt (#29, #30, #31): từ 2 ảnh lên 10 ảnh, mỗi nhóm UC một tiểu mục: đặt lịch (bước chuyên khoa + **ảnh mới bước
  chọn giờ**), điện thoại, lịch làm việc, khám bệnh, thanh toán, **VNPay (ảnh mới)**, thống kê, trợ lý, hồ sơ sức khỏe.
  Chụp lại toàn bộ ngày 07/12 (ảnh cũ 30/11, dữ liệu đã đổi).
- Câu cũ "khung giờ đã kín hiện mờ" sai so với code (ChonKhungGio.tsx chỉ liệt kê khung trống; khung *trùng lịch của
  chính bệnh nhân* mới hiện mờ) → viết lại.
- #31: ảnh khám bệnh đổi sang lượt 259 (lần khám đầu, khớp dữ liệu); giải thích tóm tắt tiền sử chốt lúc check-in còn
  "Lần khám trước" tính lại mỗi lần mở (CotBenhNhan.tsx:37).
- Bảo mật: "kiểm chữ ký" → "kiểm tra chữ ký"; thêm hạn chế: PBKDF2 100.000 vòng < 600.000 OWASP khuyến nghị [30],
  HTTP trong LAN, chưa có HSTS/CSP.
- #37 Dữ liệu thử: số liệu đếm lại ngày 07/12 (81 BN, 73 tài khoản, 48 TepDinhKem / 60 tệp, nhật ký 10.211 / 374…);
  thêm NguoiThan, BienLaiTamThu, PhieuHoanTien; bỏ câu "Đối chiếu PI 4.2 … 174 hồ sơ (yêu cầu 100)"; không viết câu chưa
  đạt chỉ tiêu; giải thích 60 tệp = 48 + 12 ảnh đại diện; phân rã 339 lượt theo trạng thái.
- Kiểm thử (#33–#36, #42): thêm giải thích nhóm 16 không có, tên nhóm 5, VNPay ở nhóm 11; bảng 16 ca tiêu biểu (lấy từ
  ket_qua.json); nêu rõ chưa có ca tự động cho MoMo, hủy hóa đơn, hoàn tiền thủ công; mục mới **kiểm thử đặt lịch đồng
  thời** (do_dong_thoi.json, 5 vòng × 10 người: mỗi khung đúng 1 người); mục **đánh giá trợ lý** (24 câu, 23 đạt, 1 sai:
  huyết áp 150/95 bị trả lời "bình thường cao"); mục **đánh giá tuyến đi** (SoSanhTuyenDiTest, bản đồ giả lập).
- Bảng PCN: PCN-05 ghi đúng (không còn "bỏ định danh"); PCN-07 thêm bằng chứng đồng thời, ghi check-in chưa thử;
  PCN-08 ghi rõ đo một người dùng; PCN-13 dẫn mục đánh giá; PCN-15 dùng số thật (81 hồ sơ, 339 lượt, 108 danh mục,
  60 tệp), không ghi "≥ 100". Đoạn kết: thêm "chưa kiểm thử tải".
- #39 Hướng dẫn sử dụng: từ 1 đoạn thành 4 tiểu mục theo vai trò (bệnh nhân, lễ tân, bác sĩ, quản trị viên).
- Kết luận: bỏ "đặc tả đầy đủ", "chạy ổn định"; thêm số liệu thật (23/24 câu trợ lý, 13,6 – 33,4% tuyến đi, đồng
  thời); hạn chế thành 6 gạch đầu dòng, hướng phát triển 5 gạch (gồm app di động, BHXH thật + trái tuyến, liên cơ sở).

### Tài liệu tham khảo
- Thay văn bản hết hiệu lực: TT 46/2018 → TT 13/2025/TT-BYT; QĐ 4469 → TT 06/2026/TT-BYT; NĐ 13/2023 → NĐ 356/2025;
  "Anthropic Tool use" → Claude API Messages.
- Bổ sung mục còn thiếu (đã trích [24]–[28] nhưng chưa có trong danh sách): BookingCare, YouMed, OpenEMR, Luật
  91/2025/QH15, NĐ 188/2025; thêm NĐ 161/2026 (lương cơ sở), OWASP Password Storage Cheat Sheet.
- Đánh số lại toàn bộ theo thứ tự xuất hiện lần đầu (IEEE) bằng script (chỉ thay trong chuỗi văn bản): 30 mục, 42 chỗ
  trích, kiểm tra trên bản Word thứ tự 1 → 30, không mục nào thừa.

### LaTeX (tao_latex.py)
- Lời cam đoan: "(ĐA/KLTN)" → "đồ án tốt nghiệp" / "Bản đồ án".
- Lần dựng đầu dùng nhầm thư mục "Báo cáo LaTeX" (đã sửa) làm mẫu → chép lại mau_main.tex gốc từ thư mục đó.

### Minh chứng chạy trong Docker ngày 07/12
- Đặt lịch đồng thời: tạo rồi xóa 5 lượt khám thử (MaLK 1441–1445) và 30 thông báo kèm theo; sao lưu trước khi xóa:
  sao-luu-csdl\phongkham-kiem-thu-dong-thoi-20261207.sql. Giữ 5 dòng nhật ký thao tác.
- Đánh giá trợ lý: chạy lại 24 câu (tạo thêm hội thoại của tài khoản an.hv).
- VNPay sandbox: tạo lệnh cho HD2612010425 (giao dịch MaGD 36, chờ thanh toán, hết hạn 20:48), chụp ảnh mã QR. Bước
  chấp nhận điều khoản trên trang VNPay bị chặn nên **chưa thanh toán xong**; hóa đơn vẫn chưa thanh toán.
- Chưa chụp được: cảnh báo dị ứng khi kê đơn, hàng chờ CLS có bệnh nhân (ngoài giờ, không có lượt trong ngày).

## Sửa code theo góp ý (07/12, tối)
Người dùng cho phép sửa code ở 5 mục (1, 2, 3, 5, 7 trong danh sách đề xuất).
1. Giới hạn tải tệp: `web/apache/phongkham.conf` LimitRequestBody 11 MB → 22 MB (23068672 byte), khớp
   `spring.servlet.multipart.max-request-size=21MB` và tệp CLS tối đa 20 MB.
2. PBKDF2 100.000 → 600.000 vòng (`chung/MatKhau.java`, `VONG_LAP`). Mã băm cũ vẫn kiểm tra được (số vòng đọc trong
   chuỗi băm); `XacThucService.dangNhap` băm lại 600.000 vòng khi người dùng đăng nhập đúng (`MatKhau.canBamLai`).
   Thêm `MatKhauTest` (3 ca).
3. Trợ lý: luật đọc huyết áp (`TroLyLuat.docHuyetAp`) — câu có từ "huyết áp/HA/mmHg" và cặp số tâm thu/tâm trương
   hợp lệ thì xếp mức theo khuyến cáo Hội Tim mạch học Việt Nam (lấy mức cao hơn của hai số), trả lời bằng luật (nguồn
   LUAT) trước khi gọi mô hình; câu có dấu hiệu cấp cứu vẫn đi luật cấp cứu. Thêm 2 ca vào `TroLyLuatTest`.
5. Kịch bản `scripts/kiem_thu_api.py`:
   - Dọn dữ liệu: trước đây xóa mọi hồ sơ trùng 7 họ tên kiểm thử (có thể xóa nhầm hồ sơ cũ trùng tên). Nay kịch bản
     ghi lại mã hồ sơ, email do chính lần chạy tạo; API `/dev/tac-vu/don-du-lieu-thu` chỉ xóa hồ sơ vừa nằm trong danh
     sách đó vừa mang tên kiểm thử (`TacVuThuController`).
   - Thêm nhóm 16 (lấp chỗ trống số nhóm): MoMo sandbox, hủy hóa đơn + hóa đơn thay thế, quyền hủy, hoàn tiền thủ
     công, check-in đồng thời (HT01 – HT09); thêm XT16 (mật khẩu dưới 8 ký tự).
   - Ca check-in đồng thời tìm ra **lỗi thật**: 4 lượt × 2 lễ tân bấm cùng lúc → 1 lượt nhận 500 (deadlock MySQL),
     vì mỗi giao dịch khóa dòng lượt khám trước rồi mới khóa hàng đợi của bác sĩ. Sửa `TiepDonService.checkIn`: khóa
     hàng đợi bác sĩ trong ngày trước, rồi mới khóa và đọc lại lượt khám.
7. Sơ đồ tuần tự: tác nhân bị kéo dẹt → `so_do.py` đặt hình người 30 × 60 (tỉ lệ 1:2), chạy lại `so_do.py tt`.
Đo phi chức năng (`do_phi_chuc_nang.py`): PCN-01 đếm tài khoản theo số vòng băm; thêm PCN-10 gửi ảnh 20 MB và 23 MB
qua Apache.
- Bổ sung mục 1: đo thực tế thấy LimitRequestBody **không áp cho yêu cầu /api** (mod_proxy chuyển thẳng thân yêu cầu;
  tệp tĩnh thì có 413). Tức giới hạn 11 MB cũ cũng chưa từng chặn tải tệp; chặn thật là Spring 21 MB (Apache trả 502
  khi backend cắt kết nối). Thêm `RewriteCond expr "%{HTTP:Content-Length} -gt 23068672"` → `R=413` cho `/api/`.
  Đo lại: ảnh 20 MB qua Apache, ứng dụng trả 400 (ảnh đại diện tối đa 2 MB); 23 MB → 413.
- Kết quả cuối: JUnit 51/51; kiem_thu_api.py 231/231 (dọn 12 hồ sơ do lần chạy tạo, không bỏ qua hồ sơ nào);
  trợ lý 24/24; PCN-01: 16/73 tài khoản đã băm 600.000 vòng, 57 còn mã cũ (băm lại khi đăng nhập).

## Rút gọn báo cáo về ~90 trang (08/12) – bản "(sửa lần 2)"
Bản sửa lần 1 dài 178 trang; người dùng yêu cầu ~80–90 trang như bản cũ và ít ảnh giao diện (giao diện demo trực tiếp).
Bản Word/PDF "(sửa lần 2)": 91 trang; bản LaTeX "(sửa lần 2)": 77 trang. Bản "(sửa lần 1)" giữ nguyên.
- Bố cục hình: do_chu.CHU_XOAY = 4,5 pt (chỉ xoay ngang hình chữ quá nhỏ); chiều cao hình tối đa 17 cm (Word, LaTeX);
  BPMN đặt dọc; sơ đồ tuần tự rộng 15 cm; sơ đồ UC chính 1–4 rộng 15 cm (chữ ~5,8 pt).
- Ảnh giao diện: chỉ còn 2 (đặt lịch – khung giờ, trợ lý); bảng tổng hợp cài đặt theo UC thay bằng một đoạn.
- Chương 2: đặc tả còn 5 bảng (mỗi UC chính một bảng: đặt lịch, tạo ca, khám, thu tiền, thống kê); bỏ bảng vấn đề –
  hướng giải quyết (thành đoạn); ma trận truy vết gộp vào bảng yêu cầu chức năng (cột Use case, Kiểm thử).
- Chương 3: ERD còn 2 nhóm trung tâm (lịch – đặt lịch, khám – CLS); đặc tả bảng còn LuotKham; bỏ 2 bảng chuyển trạng thái
  (phiếu chỉ định, hóa đơn) thay bằng một đoạn; wireframe còn màn đặt lịch; bỏ tiểu mục tạo ca, thống kê, xác thực
  (đã có ở đặc tả và mục 4.4); ví dụ BHYT rút gọn (giữ số liệu).
- Mở đầu: bỏ bảng kế hoạch 10 tuần (thành một đoạn); gộp phạm vi. Chương 1: bảng phương án công nghệ thành một đoạn.
- Chương 4: bước cài đặt 3 ý; ca kiểm thử tiêu biểu còn 8; bảng so sánh tuyến đi thay bằng số liệu trong đoạn văn.
- Kiểm tra: không còn tham chiếu lỗi; 30 tài liệu đều được trích, đúng thứ tự xuất hiện; 29 hình, 22 bảng.
