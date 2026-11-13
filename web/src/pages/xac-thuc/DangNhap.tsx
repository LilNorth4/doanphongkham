import { LockOutlined, UserOutlined } from '@ant-design/icons'
import { Alert, Button, Checkbox, Divider, Flex, Form, Input, Typography } from 'antd'
import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { LoiApi } from '@/lib/api'
import { usePhien } from '@/lib/auth'
import AuthLayout from '@/layouts/AuthLayout'
import { KHONG_TU_SUA, TU_DONG_FOCUS } from '@/hooks/manHinh'
import { quyTac } from '@/lib/hangSo'
import NutGoogle, { emailTuCredential } from '@/components/NutGoogle'

interface GiaTri {
  dinh_danh: string
  mat_khau: string
  ghi_nho: boolean
}

export default function DangNhap() {
  const { dangNhap, dangNhapGoogle } = usePhien()
  const navigate = useNavigate()
  const state = useLocation().state as { tu?: string; dinhDanh?: string; thongBao?: string } | null
  const [form] = Form.useForm<GiaTri>()
  const [dangGui, setDangGui] = useState(false)
  const [loi, setLoi] = useState<string | null>(null)
  const [coGoogle, setCoGoogle] = useState(false)
  // Email cần nhập OTP khi tài khoản chưa xác thực (từ ô nhập hoặc từ tài khoản Google vừa chọn)
  const [emailXacThuc, setEmailXacThuc] = useState('')

  const gui = async ({ dinh_danh, mat_khau, ghi_nho }: GiaTri) => {
    setDangGui(true)
    setLoi(null)
    setEmailXacThuc(dinh_danh.trim())
    try {
      const nd = await dangNhap(dinh_danh.trim(), mat_khau, ghi_nho)
      navigate(nd.PhaiDoiMatKhau ? '/doi-mat-khau' : state?.tu || '/', { replace: true })
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Đăng nhập thất bại')
      form.setFieldValue('mat_khau', '')
    } finally {
      setDangGui(false)
    }
  }

  // Đã xác thực thì vào luôn; tài khoản Google mới (tạo tự động) hoặc chưa xác thực thì sang nhập OTP
  const guiGoogle = async (credential: string) => {
    setDangGui(true)
    setLoi(null)
    setEmailXacThuc(emailTuCredential(credential))
    try {
      const kq = await dangNhapGoogle(credential)
      if ('can_xac_thuc' in kq) {
        navigate(`/xac-thuc-email?dinh_danh=${encodeURIComponent(kq.email)}`, { state: { vuaGui: true, tu: state?.tu } })
        return
      }
      navigate(kq.PhaiDoiMatKhau ? '/doi-mat-khau' : state?.tu || '/', { replace: true })
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Đăng nhập bằng Google thất bại')
    } finally {
      setDangGui(false)
    }
  }

  // Tài khoản bệnh nhân đăng ký nhưng chưa nhập OTP: cho đi thẳng tới bước xác thực
  const chuaXacThuc = loi?.includes('chưa xác thực email')

  return (
    <AuthLayout dangNhap tieuDe="Đăng nhập" moTa="Chào mừng bạn trở lại! Vui lòng đăng nhập để tiếp tục sử dụng hệ thống.">
      {state?.thongBao && !loi && (
        <Alert type="success" showIcon title={state.thongBao} style={{ marginBottom: 16 }} />
      )}
      {loi && (
        <Alert
          type="error"
          showIcon
          title={loi}
          style={{ marginBottom: 16 }}
          action={chuaXacThuc && (
            <Button size="small" type="primary"
              onClick={() => navigate(`/xac-thuc-email?dinh_danh=${encodeURIComponent(emailXacThuc)}`)}>
              Xác thực ngay
            </Button>
          )}
        />
      )}

      <Form form={form} layout="vertical" size="large" requiredMark={false} onFinish={gui}
        initialValues={{ dinh_danh: state?.dinhDanh ?? '', ghi_nho: true }}>
        <Form.Item name="dinh_danh" label="Email hoặc số điện thoại"
          rules={[quyTac.batBuoc('email hoặc số điện thoại'), quyTac.dinhDanh]}>
          <Input prefix={<UserOutlined />} placeholder="vd: an.hv@gmail.com hoặc 0912345678"
            autoComplete="username" autoFocus={TU_DONG_FOCUS} {...KHONG_TU_SUA} />
        </Form.Item>
        <Form.Item name="mat_khau" label="Mật khẩu" style={{ marginBottom: 8 }}
          rules={[{ required: true, message: 'Vui lòng nhập mật khẩu' }]}>
          <Input.Password prefix={<LockOutlined />} placeholder="Nhập mật khẩu" autoComplete="current-password" />
        </Form.Item>
        <Flex justify="space-between" align="center" style={{ marginBottom: 20 }}>
          <Form.Item name="ghi_nho" valuePropName="checked" noStyle>
            <Checkbox>Ghi nhớ đăng nhập</Checkbox>
          </Form.Item>
          <Link to="/quen-mat-khau" style={{ fontWeight: 600 }}>Quên mật khẩu?</Link>
        </Flex>
        <Button type="primary" htmlType="submit" block loading={dangGui}>
          Đăng nhập
        </Button>
      </Form>

      {coGoogle && (
        <Divider plain style={{ margin: '16px 0' }}>
          <Typography.Text type="secondary">Hoặc</Typography.Text>
        </Divider>
      )}
      <NutGoogle kieu="signin_with" hinhDang="rectangular" onCredential={guiGoogle} onSanSang={() => setCoGoogle(true)} />

      <Typography.Paragraph style={{ marginTop: 20, marginBottom: 0, textAlign: 'center' }}>
        Chưa có tài khoản? <Link to="/dang-ky" style={{ fontWeight: 700, marginLeft: 4 }}>Đăng ký ngay</Link>
      </Typography.Paragraph>
    </AuthLayout>
  )
}
