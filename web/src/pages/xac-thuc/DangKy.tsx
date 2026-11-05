import { IdcardOutlined, LockOutlined, MailOutlined, PhoneOutlined, UserOutlined } from '@ant-design/icons'
import { Alert, Button, Checkbox, Col, Divider, Form, Input, Radio, Row, Steps, Tooltip, Typography } from 'antd'
import ONhapNgay from '@/components/ONhapNgay'
import dayjs, { type Dayjs } from 'dayjs'
import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api, LoiApi } from '@/lib/api'
import { ganLoiVaoForm } from '@/lib/loiForm'
import AuthLayout from '@/layouts/AuthLayout'
import { KHONG_TU_SUA, useKieuBuoc } from '@/hooks/manHinh'
import { chuanHoaSdt, quyTac } from '@/lib/hangSo'
import { usePhien } from '@/lib/auth'
import NutGoogle from '@/components/NutGoogle'

interface GiaTri {
  ho_ten: string
  ngay_sinh: Dayjs
  gioi_tinh: 'NAM' | 'NU'
  sdt: string
  email: string
  cccd?: string
  dia_chi?: string
  mat_khau: string
  nhap_lai: string
  dong_y: boolean
}

/** Tài khoản Google đã chọn (từ trang đăng nhập chuyển sang, hoặc bấm nút Google ở trang này) */
interface ThongTinGoogle {
  credential: string
  email: string
  ho_ten: string
}

export const BUOC_DANG_KY = [{ title: 'Thông tin' }, { title: 'Xác thực email' }, { title: 'Hoàn tất' }]

export default function DangKy() {
  const navigate = useNavigate()
  const { dangNhapGoogle } = usePhien()
  const tuDangNhap = (useLocation().state as { google?: ThongTinGoogle } | null)?.google ?? null
  const [form] = Form.useForm<GiaTri>()
  const [dangGui, setDangGui] = useState(false)
  const [loi, setLoi] = useState<string | null>(null)
  const [google, setGoogle] = useState<ThongTinGoogle | null>(tuDangNhap)
  const [coGoogle, setCoGoogle] = useState(false)
  const kieuBuoc = useKieuBuoc()

  // Tài khoản Google đã đăng ký thì đăng nhập luôn; chưa có thì điền sẵn họ tên, email để đăng ký tiếp
  const chonGoogle = async (credential: string) => {
    setDangGui(true)
    setLoi(null)
    try {
      const kq = await dangNhapGoogle(credential)
      if (!('can_dang_ky' in kq)) {
        navigate(kq.PhaiDoiMatKhau ? '/doi-mat-khau' : '/', { replace: true })
        return
      }
      setGoogle({ credential, email: kq.email, ho_ten: kq.ho_ten })
      form.setFieldsValue({ email: kq.email, ...(form.getFieldValue('ho_ten') ? {} : { ho_ten: kq.ho_ten }) })
    } catch (e) {
      setLoi(e instanceof LoiApi ? e.message : 'Đăng ký bằng Google thất bại')
    } finally {
      setDangGui(false)
    }
  }

  const boGoogle = () => {
    setGoogle(null)
    form.setFieldValue('email', '')
  }

  const guiGoogle = async (g: ThongTinGoogle, v: GiaTri) => {
    await api.dangKyGoogle({
      credential: g.credential,
      ho_ten: v.ho_ten.trim(),
      ngay_sinh: v.ngay_sinh.format('YYYY-MM-DD'),
      gioi_tinh: v.gioi_tinh,
      sdt: chuanHoaSdt(v.sdt),
      cccd: v.cccd?.trim() || undefined,
      dia_chi: v.dia_chi?.trim() || undefined,
    })
    navigate(`/xac-thuc-email?dinh_danh=${encodeURIComponent(g.email)}`, { state: { vuaGui: true } })
  }

  const gui = async (v: GiaTri) => {
    setDangGui(true)
    setLoi(null)
    try {
      if (google) {
        await guiGoogle(google, v)
        return
      }
      const email = v.email.trim().toLowerCase()
      await api.dangKy({
        ho_ten: v.ho_ten.trim(),
        ngay_sinh: v.ngay_sinh.format('YYYY-MM-DD'),
        gioi_tinh: v.gioi_tinh,
        sdt: chuanHoaSdt(v.sdt),
        email,
        mat_khau: v.mat_khau,
        cccd: v.cccd?.trim() || undefined,
        dia_chi: v.dia_chi?.trim() || undefined,
      })
      navigate(`/xac-thuc-email?dinh_danh=${encodeURIComponent(email)}`, { state: { vuaGui: true } })
    } catch (e) {
      ganLoiVaoForm(form, e)
      setLoi(e instanceof LoiApi ? e.message : 'Đăng ký thất bại')
    } finally {
      setDangGui(false)
    }
  }

  return (
    <AuthLayout rong tieuDe="Đăng ký tài khoản bệnh nhân"
      moTa={<>Đã có tài khoản? <Link to="/dang-nhap">Đăng nhập</Link></>}>
      <Steps current={0} size="small" items={BUOC_DANG_KY} style={{ marginBottom: 24 }} {...kieuBuoc} />
      {loi && (
        <Alert type="error" showIcon title={loi} style={{ marginBottom: 16 }}
          action={loi.includes('chưa xác thực') && (
            <Button size="small" onClick={() => navigate(
              `/xac-thuc-email?dinh_danh=${encodeURIComponent(form.getFieldValue('email') ?? '')}`)}>
              Xác thực
            </Button>
          )} />
      )}

      {google ? (
        <Alert type="info" showIcon style={{ marginBottom: 16 }}
          title={<>Đăng ký bằng Google: <Typography.Text strong>{google.email}</Typography.Text></>}
          description={<>
            Bổ sung thông tin bên dưới. Mã OTP sẽ được gửi tới email này để xác thực; sau đó chỉ cần bấm nút
            Google để đăng nhập. <Typography.Link onClick={boGoogle}>Dùng email khác</Typography.Link>
          </>} />
      ) : (
        <>
          <NutGoogle kieu="signup_with" onCredential={chonGoogle} onSanSang={() => setCoGoogle(true)} />
          {coGoogle && (
            <Divider plain style={{ margin: '16px 0' }}>
              <Typography.Text type="secondary">hoặc điền thông tin</Typography.Text>
            </Divider>
          )}
        </>
      )}

      <Form<GiaTri> form={form} layout="vertical" requiredMark="optional" onFinish={gui} scrollToFirstError
        initialValues={{ gioi_tinh: 'NAM', email: tuDangNhap?.email, ho_ten: tuDangNhap?.ho_ten }}>
        <Form.Item name="ho_ten" label="Họ và tên" rules={[quyTac.batBuoc('họ và tên'), { max: 100 }]}>
          <Input prefix={<UserOutlined />} placeholder="Nguyễn Văn A" autoComplete="name" autoCapitalize="words" />
        </Form.Item>
        <Row gutter={16}>
          <Col xs={24} sm={12}>
            <Form.Item name="ngay_sinh" label="Ngày sinh" rules={[{ required: true, message: 'Vui lòng chọn ngày sinh' }]}>
              <ONhapNgay placeholder="dd/mm/yyyy" style={{ width: '100%' }}
                disabledDate={(d) => d.isAfter(dayjs(), 'day')} />
            </Form.Item>
          </Col>
          <Col xs={24} sm={12}>
            <Form.Item name="gioi_tinh" label="Giới tính" rules={[{ required: true }]}>
              <Radio.Group optionType="button" buttonStyle="solid"
                options={[{ label: 'Nam', value: 'NAM' }, { label: 'Nữ', value: 'NU' }]} />
            </Form.Item>
          </Col>
          <Col xs={24} sm={12}>
            <Form.Item name="sdt" label="Số điện thoại" rules={[quyTac.batBuoc('số điện thoại'), quyTac.sdt]}>
              <Input prefix={<PhoneOutlined />} placeholder="0912345678" autoComplete="tel" inputMode="tel" />
            </Form.Item>
          </Col>
          <Col xs={24} sm={12}>
            <Form.Item name="email" label="Email" extra="Mã xác thực sẽ được gửi tới email này"
              rules={[quyTac.batBuoc('email'), quyTac.email]}>
              <Input prefix={<MailOutlined />} placeholder="ban@gmail.com" autoComplete="email" inputMode="email"
                disabled={!!google} {...KHONG_TU_SUA} />
            </Form.Item>
          </Col>
          <Col xs={24} sm={12}>
            <Form.Item name="cccd" rules={[quyTac.cccd]}
              label={
                <Tooltip title="Nếu bạn đã từng khám tại phòng khám, nhập đúng CCCD để liên kết với hồ sơ cũ">
                  <span>Số CCCD <Typography.Text type="secondary">(?)</Typography.Text></span>
                </Tooltip>
              }>
              <Input prefix={<IdcardOutlined />} placeholder="12 chữ số" maxLength={12} inputMode="numeric" />
            </Form.Item>
          </Col>
          <Col xs={24} sm={12}>
            <Form.Item name="dia_chi" label="Địa chỉ" rules={[{ max: 255 }]}>
              <Input placeholder="Số nhà, đường, quận" autoComplete="street-address" />
            </Form.Item>
          </Col>
          {/* Đăng ký bằng Google không đặt mật khẩu; muốn đăng nhập bằng mật khẩu thì dùng "Quên mật khẩu" */}
          {!google && (
            <>
              <Col xs={24} sm={12}>
                <Form.Item name="mat_khau" label="Mật khẩu" hasFeedback
                  rules={[{ required: true, message: 'Vui lòng nhập mật khẩu' }, quyTac.matKhau]}>
                  <Input.Password prefix={<LockOutlined />} placeholder="Ít nhất 8 ký tự, có chữ và số"
                    autoComplete="new-password" />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12}>
                <Form.Item name="nhap_lai" label="Nhập lại mật khẩu" dependencies={['mat_khau']} hasFeedback
                  rules={[{ required: true, message: 'Vui lòng nhập lại mật khẩu' }, quyTac.nhapLai('mat_khau')]}>
                  <Input.Password prefix={<LockOutlined />} placeholder="Nhập lại mật khẩu" autoComplete="new-password" />
                </Form.Item>
              </Col>
            </>
          )}
        </Row>
        <Form.Item name="dong_y" valuePropName="checked"
          rules={[{ validator: (_, v) => v ? Promise.resolve() : Promise.reject(new Error('Bạn cần đồng ý để tiếp tục')) }]}>
          <Checkbox>Tôi đồng ý để phòng khám lưu trữ và sử dụng thông tin cá nhân phục vụ khám chữa bệnh</Checkbox>
        </Form.Item>
        <Button type="primary" htmlType="submit" block size="large" loading={dangGui}>
          {google ? 'Đăng ký và gửi mã OTP' : 'Đăng ký'}
        </Button>
      </Form>
    </AuthLayout>
  )
}
