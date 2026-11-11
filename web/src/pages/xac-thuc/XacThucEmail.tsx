import { MailOutlined } from '@ant-design/icons'
import { Alert, App, Button, Flex, Form, Input, Steps, Typography } from 'antd'
import { useState } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { api, LoiApi } from '@/lib/api'
import AuthLayout from '@/layouts/AuthLayout'
import { KHONG_TU_SUA, TU_DONG_FOCUS, useKieuBuoc } from '@/hooks/manHinh'
import OtpSo from '@/components/OtpSo'
import { useDemNguoc } from '@/hooks/useDemNguoc'
import { quyTac } from '@/lib/hangSo'
import { usePhien } from '@/lib/auth'
import { BUOC_DANG_KY } from '@/pages/xac-thuc/DangKy'

/** UC1.2: nhập mã OTP 6 số gửi tới email để kích hoạt tài khoản bệnh nhân; đúng mã là đăng nhập luôn. */
export default function XacThucEmail() {
  const { message } = App.useApp()
  const navigate = useNavigate()
  const { xacThucEmail } = usePhien()
  const trangThai = useLocation().state as { vuaGui?: boolean; tu?: string } | null
  const vuaGui = trangThai?.vuaGui
  const [params] = useSearchParams()
  const [dinhDanh, setDinhDanh] = useState(params.get('dinh_danh') ?? '')
  const [otp, setOtp] = useState('')
  const [dangGui, setDangGui] = useState(false)
  const [loi, setLoi] = useState<string | null>(null)
  const kieuBuoc = useKieuBuoc()
  const { con, batDau } = useDemNguoc(vuaGui ? 60 : 0)

  const xacNhan = async (ma = otp) => {
    if (ma.length !== 6) {
      setLoi('Vui lòng nhập đủ 6 chữ số')
      return
    }
    setDangGui(true)
    setLoi(null)
    try {
      // Đúng mã: tài khoản kích hoạt và đăng nhập luôn, vào thẳng trang chủ (thông tin còn thiếu tự cập nhật ở Hồ sơ)
      const nd = await xacThucEmail(dinhDanh, ma)
      message.success('Xác thực thành công, chào mừng bạn!')
      navigate(nd.PhaiDoiMatKhau ? '/doi-mat-khau' : trangThai?.tu || '/', { replace: true })
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Xác thực thất bại')
      setOtp('')
    } finally {
      setDangGui(false)
    }
  }

  const guiLai = async () => {
    setLoi(null)
    try {
      await api.guiLaiMa(dinhDanh)
      message.success('Đã gửi mã mới, vui lòng kiểm tra email')
      batDau(60)
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Không gửi được mã')
    }
  }

  // Mở trang trực tiếp (không qua bước đăng ký): hỏi email trước
  if (!params.get('dinh_danh') && !dinhDanh.includes('@')) {
    return (
      <AuthLayout tieuDe="Xác thực email" moTa="Nhập email bạn đã dùng khi đăng ký">
        <Form layout="vertical" size="large" requiredMark={false}
          onFinish={(v: { email: string }) => setDinhDanh(v.email.trim().toLowerCase())}>
          <Form.Item name="email" label="Email" rules={[quyTac.batBuoc('email'), quyTac.email]}>
            <Input prefix={<MailOutlined />} placeholder="ban@gmail.com" autoFocus={TU_DONG_FOCUS} inputMode="email"
              {...KHONG_TU_SUA} />
          </Form.Item>
          <Button type="primary" htmlType="submit" block>Tiếp tục</Button>
        </Form>
        <Flex justify="center" style={{ marginTop: 16 }}>
          <Link to="/dang-nhap">Quay lại đăng nhập</Link>
        </Flex>
      </AuthLayout>
    )
  }

  return (
    <AuthLayout rong tieuDe="Xác thực email"
      moTa={<>Chúng tôi đã gửi mã gồm 6 chữ số tới <Typography.Text strong>{dinhDanh}</Typography.Text>. Mã có hiệu lực trong 5 phút.</>}>
      <Steps current={1} size="small" items={BUOC_DANG_KY} style={{ marginBottom: 24 }} {...kieuBuoc} />
      {loi && <Alert type="error" showIcon title={loi} style={{ marginBottom: 16 }} />}

      <Flex vertical align="center" gap={20}>
        <OtpSo size="large" value={otp} onChange={setOtp} onXong={(v) => xacNhan(v)} disabled={dangGui}
          autoFocus={TU_DONG_FOCUS} />
        <Button type="primary" size="large" block loading={dangGui} onClick={() => xacNhan()}>
          Xác nhận
        </Button>
        <Typography.Text type="secondary">
          Chưa nhận được mã?{' '}
          <Button type="link" style={{ padding: 0 }} disabled={con > 0} onClick={guiLai}>
            {con > 0 ? `Gửi lại sau ${con} giây` : 'Gửi lại mã'}
          </Button>
        </Typography.Text>
        <Link to="/dang-nhap">Quay lại đăng nhập</Link>
      </Flex>
    </AuthLayout>
  )
}
