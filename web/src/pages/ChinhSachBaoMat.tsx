import { ArrowLeftOutlined } from '@ant-design/icons'
import { Typography } from 'antd'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, type ThongTinLienHe } from '@/lib/api'
import { TEN_PHONG_KHAM } from '@/lib/hangSo'

const { Title, Paragraph } = Typography

const NGAY_HIEU_LUC = '08/12/2026'

/**
 * Chính sách quyền riêng tư: công khai, không cần đăng nhập. Google yêu cầu đường dẫn này trên màn hình xin quyền
 * (OAuth consent screen) của nút "Đăng nhập bằng Google". Nội dung mô tả đúng dữ liệu hệ thống thật sự thu và gửi đi.
 */
export default function ChinhSachBaoMat() {
  const [tt, setTt] = useState<ThongTinLienHe | null>(null)
  useEffect(() => {
    api.thongTinLienHe().then(setTt).catch(() => {})
  }, [])
  const tenPk = tt?.TenPhongKham ?? TEN_PHONG_KHAM

  return (
    <main style={{ maxWidth: 820, margin: '40px auto', padding: '0 20px 48px', lineHeight: 1.7 }}>
      <Link to="/gioi-thieu"><ArrowLeftOutlined /> Trang giới thiệu</Link>
      <Title level={1} style={{ marginTop: 16 }}>Chính sách quyền riêng tư</Title>
      <Paragraph type="secondary">Áp dụng cho hệ thống {tenPk}, có hiệu lực từ {NGAY_HIEU_LUC}.</Paragraph>

      <Title level={3}>1. Thông tin chúng tôi thu thập</Title>
      <ul>
        <li><b>Thông tin tài khoản:</b> họ tên, số điện thoại, email, ngày sinh, giới tính, địa chỉ và mật khẩu (chỉ lưu dạng băm, không lưu bản gốc).</li>
        <li><b>Khi đăng nhập bằng Google:</b> chỉ nhận mã định danh tài khoản Google, email đã được Google xác minh và họ tên. Hệ thống không đọc thư, danh bạ hay dữ liệu khác trong tài khoản Google.</li>
        <li><b>Thông tin khám chữa bệnh:</b> lịch hẹn, thẻ BHYT, kết quả khám, chỉ định và kết quả cận lâm sàng, đơn thuốc, hóa đơn, đánh giá và góp ý.</li>
        <li><b>Nhật ký hệ thống:</b> thời điểm và thao tác đăng nhập, thay đổi dữ liệu, phục vụ kiểm tra an toàn.</li>
      </ul>

      <Title level={3}>2. Mục đích sử dụng</Title>
      <ul>
        <li>Đặt lịch, tiếp đón, khám, trả kết quả và thanh toán.</li>
        <li>Gửi email xác thực, mã OTP, nhắc lịch hẹn và thông báo kết quả.</li>
        <li>Trợ lý AI trả lời câu hỏi về sức khỏe và hồ sơ của chính người dùng; mô hình AI chạy trên máy chủ của phòng khám.</li>
        <li>Thống kê nội bộ để cải thiện chất lượng dịch vụ.</li>
      </ul>
      <Paragraph>Chúng tôi không bán hoặc cho thuê thông tin cá nhân, không dùng thông tin để quảng cáo.</Paragraph>

      <Title level={3}>3. Chia sẻ với bên thứ ba</Title>
      <ul>
        <li><b>Cổng thanh toán MoMo, VNPay:</b> chỉ nhận số tiền, mã giao dịch và nội dung "Thanh toán hóa đơn" kèm mã hóa đơn.</li>
        <li><b>Google:</b> xác minh phiên đăng nhập Google và chuyển email từ hệ thống tới người dùng.</li>
        <li><b>Cơ quan có thẩm quyền:</b> khi pháp luật yêu cầu.</li>
      </ul>

      <Title level={3}>4. Ai được xem hồ sơ</Title>
      <Paragraph>
        Mỗi nhân viên chỉ xem được phần việc theo vai trò (lễ tân, bác sĩ, kỹ thuật viên, thu ngân, quản lý). Bệnh nhân chỉ xem
        được hồ sơ của mình và người thân mình quản lý. Kết nối tới hệ thống được mã hóa bằng HTTPS.
      </Paragraph>

      <Title level={3}>5. Lưu trữ và quyền của người dùng</Title>
      <Paragraph>
        Hồ sơ khám chữa bệnh được lưu theo thời hạn pháp luật về hồ sơ bệnh án quy định. Người dùng có thể xem, sửa thông tin cá
        nhân trong mục Thông tin cá nhân, đổi mật khẩu, và liên hệ phòng khám để yêu cầu trích xuất hoặc khóa tài khoản.
        Người dùng có thể gỡ quyền truy cập của {tenPk} trong phần Bảo mật của tài khoản Google bất cứ lúc nào.
      </Paragraph>

      <Title level={3}>6. Liên hệ</Title>
      <Paragraph>
        {tenPk}
        {tt?.DiaChi && <>, {tt.DiaChi}</>}
        {tt?.Email && <>. Email: <a href={`mailto:${tt.Email}`}>{tt.Email}</a></>}
        {tt?.Hotline && <>. Hotline: <a href={`tel:${tt.Hotline}`}>{tt.Hotline}</a></>}.
      </Paragraph>
    </main>
  )
}
