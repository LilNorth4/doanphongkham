import { PlusOutlined, ReloadOutlined, SearchOutlined, SyncOutlined } from '@ant-design/icons'
import {
  Alert, App, Button, Card, Drawer, Flex, Form, Input, List, Select, Space, Tag, Typography, type TableColumnsType,
} from 'antd'
import dayjs from 'dayjs'
import { useCallback, useEffect, useState } from 'react'
import BangThichUng from '@/components/BangThichUng'
import { useManHinhNho } from '@/hooks/manHinh'
import { api, LoiApi, type ChuDeKienThuc, type MucKienThuc, type MucKienThucNhap } from '@/lib/api'
import { dangGhepChu } from '@/lib/boGo'

const CHU_DE: Record<ChuDeKienThuc, { ten: string; mau: string }> = {
  SO_CUU: { ten: 'Sơ cứu', mau: 'red' },
  TRIEU_CHUNG: { ten: 'Triệu chứng', mau: 'orange' },
  BENH: { ten: 'Bệnh thường gặp', mau: 'blue' },
  XET_NGHIEM: { ten: 'Xét nghiệm, chỉ số', mau: 'purple' },
  CHAM_SOC: { ten: 'Chăm sóc', mau: 'green' },
  PHONG_KHAM: { ten: 'Phòng khám', mau: 'default' },
}

/**
 * UC12.6: quản trị viên quản lý kho kiến thức mà trợ lý sức khỏe dùng để trả lời (RAG): thêm, sửa, ngừng mục;
 * thử một câu hỏi để xem trợ lý sẽ lấy những đoạn nào.
 */
export default function KhoKienThuc() {
  const { message } = App.useApp()
  const nho = useManHinhNho()
  const [chuDe, setChuDe] = useState<ChuDeKienThuc>()
  const [tuKhoa, setTuKhoa] = useState('')
  const [ds, setDs] = useState<MucKienThuc[]>([])
  const [theoNghia, setTheoNghia] = useState(false)
  const [dangTai, setDangTai] = useState(false)
  const [sua, setSua] = useState<MucKienThuc | 'moi' | null>(null)
  const [cauThu, setCauThu] = useState('')
  const [ketQuaThu, setKetQuaThu] = useState<{ MaKT: number; ChuDe: ChuDeKienThuc; TieuDe: string; Diem: number }[] | null>(null)

  const tai = useCallback(async () => {
    setDangTai(true)
    try {
      const r = await api.dsKienThuc({ chu_de: chuDe, tu_khoa: tuKhoa.trim() || undefined })
      setDs(r.ds)
      setTheoNghia(r.tim_theo_nghia)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được kho kiến thức')
    } finally {
      setDangTai(false)
    }
  }, [chuDe, tuKhoa, message])
  useEffect(() => { tai() }, [tai])

  const doiTrangThai = async (m: MucKienThuc) => {
    try {
      await api.doiTrangThaiKienThuc(m.MaKT, m.TrangThai !== 'HOAT_DONG')
      tai()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không đổi được trạng thái')
    }
  }

  const dongBo = async () => {
    try {
      const r = await api.dongBoKienThuc()
      message.success(r.so_luong ? `Đã tính vector cho ${r.so_luong} mục` : 'Không có mục cần tính hoặc mô hình chưa sẵn sàng')
      tai()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không đồng bộ được')
    }
  }

  const thuTim = async () => {
    if (!cauThu.trim()) return
    try {
      setKetQuaThu(await api.thuTimKienThuc(cauThu.trim()))
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tìm được')
    }
  }

  const cot: TableColumnsType<MucKienThuc> = [
    {
      title: 'Tiêu đề', key: 'td', render: (_, m) => (
        <Flex vertical>
          <Typography.Text strong style={{ opacity: m.TrangThai === 'HOAT_DONG' ? 1 : 0.5 }}>{m.TieuDe}</Typography.Text>
          <Typography.Text type="secondary" style={{ fontSize: 12 }} ellipsis>{m.NoiDung.slice(0, 120)}…</Typography.Text>
        </Flex>
      ),
    },
    { title: 'Chủ đề', dataIndex: 'ChuDe', render: (v: ChuDeKienThuc) => <Tag color={CHU_DE[v].mau}>{CHU_DE[v].ten}</Tag> },
    {
      title: 'Trạng thái', key: 'tt', render: (_, m) => (
        <Space size={4} wrap>
          <Tag color={m.TrangThai === 'HOAT_DONG' ? 'green' : 'default'}>{m.TrangThai === 'HOAT_DONG' ? 'Đang dùng' : 'Ngừng'}</Tag>
          {m.TrangThai === 'HOAT_DONG' && !Number(m.CoVector) && <Tag color="orange">Chưa có vector</Tag>}
        </Space>
      ),
    },
    { title: 'Cập nhật', dataIndex: 'NgayCapNhat', responsive: ['lg'], render: (v: string) => dayjs(v).format('DD/MM/YYYY') },
    {
      key: 'thao_tac', render: (_, m) => (
        <Space>
          <Button size="small" onClick={() => setSua(m)}>Sửa</Button>
          <Button size="small" onClick={() => doiTrangThai(m)}>{m.TrangThai === 'HOAT_DONG' ? 'Ngừng' : 'Dùng lại'}</Button>
        </Space>
      ),
    },
  ]

  return (
    <Flex vertical gap={16}>
      <Card>
        <Flex justify="space-between" align="center" gap={8} wrap style={{ marginBottom: 12 }}>
          <div>
            <Typography.Title level={4} style={{ margin: 0 }}>Kho kiến thức trợ lý</Typography.Title>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              Trợ lý sức khỏe tìm các đoạn ở đây để trả lời bệnh nhân. Nội dung cần bác sĩ duyệt trước khi dùng.
            </Typography.Text>
          </div>
          <Space wrap>
            <Button icon={<SyncOutlined />} onClick={dongBo}>Tính vector</Button>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setSua('moi')}>Thêm mục</Button>
          </Space>
        </Flex>
        <Alert showIcon type={theoNghia ? 'success' : 'info'} style={{ marginBottom: 12 }}
          title={theoNghia ? 'Đang tìm theo nghĩa (vector nhúng bge-m3 trên máy chủ)'
            : 'Đang tìm theo từ khóa – mô hình tìm kiếm chưa sẵn sàng hoặc còn mục chưa có vector'} />
        <Flex gap={8} wrap style={{ marginBottom: 12 }}>
          <Select allowClear placeholder="Chủ đề" value={chuDe} onChange={setChuDe} style={{ width: 180 }}
            options={(Object.keys(CHU_DE) as ChuDeKienThuc[]).map((k) => ({ value: k, label: CHU_DE[k].ten }))} />
          <Input.Search allowClear placeholder="Tìm tiêu đề, nội dung" onSearch={setTuKhoa} style={{ width: nho ? '100%' : 280 }} />
          <Button icon={<ReloadOutlined />} onClick={tai} aria-label="Làm mới" />
        </Flex>
        <BangThichUng<MucKienThuc> rowKey="MaKT" columns={cot} dataSource={ds} loading={dangTai} pagination={{ pageSize: 15 }}
          locale={{ emptyText: 'Chưa có mục nào' }} />
      </Card>

      <Card title="Thử tìm như trợ lý">
        <Flex gap={8}>
          <Input value={cauThu} onChange={(e) => setCauThu(e.target.value)} onPressEnter={(e) => { if (!dangGhepChu(e)) thuTim() }}
            placeholder="VD: con tôi bị sốt và nổi bóng nước ở tay" />
          <Button icon={<SearchOutlined />} onClick={thuTim}>Tìm</Button>
        </Flex>
        {ketQuaThu && (
          <List style={{ marginTop: 12 }} size="small" dataSource={ketQuaThu} locale={{ emptyText: 'Không có mục đủ liên quan' }}
            renderItem={(k) => (
              <List.Item extra={<Typography.Text type="secondary">điểm {k.Diem}</Typography.Text>}>
                <Space><Tag color={CHU_DE[k.ChuDe].mau}>{CHU_DE[k.ChuDe].ten}</Tag>{k.TieuDe}</Space>
              </List.Item>
            )} />
        )}
      </Card>

      <Drawer open={!!sua} onClose={() => setSua(null)} size={nho ? '100%' : 620} destroyOnHidden
        title={sua === 'moi' ? 'Thêm mục kiến thức' : 'Sửa mục kiến thức'}>
        {sua && <BieuMau muc={sua === 'moi' ? null : sua} onXong={() => { setSua(null); tai() }} />}
      </Drawer>
    </Flex>
  )
}

function BieuMau({ muc, onXong }: { muc: MucKienThuc | null; onXong: () => void }) {
  const { message } = App.useApp()
  const [form] = Form.useForm<MucKienThucNhap>()
  const [dangLuu, setDangLuu] = useState(false)

  const luu = async (v: MucKienThucNhap) => {
    setDangLuu(true)
    try {
      if (muc) await api.suaKienThuc(muc.MaKT, v)
      else await api.themKienThuc(v)
      message.success('Đã lưu. Vector tìm kiếm sẽ được tính lại tự động trong vài phút.')
      onXong()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không lưu được')
    } finally {
      setDangLuu(false)
    }
  }

  return (
    <Form form={form} layout="vertical" onFinish={luu} initialValues={muc ? {
      chu_de: muc.ChuDe, tieu_de: muc.TieuDe, noi_dung: muc.NoiDung, tu_khoa: muc.TuKhoa, nguon: muc.Nguon,
    } : { chu_de: 'BENH', nguon: 'Biên soạn nội bộ – cần bác sĩ phòng khám duyệt' }}>
      <Form.Item name="chu_de" label="Chủ đề" rules={[{ required: true }]}>
        <Select options={(Object.keys(CHU_DE) as ChuDeKienThuc[]).map((k) => ({ value: k, label: CHU_DE[k].ten }))} />
      </Form.Item>
      <Form.Item name="tieu_de" label="Tiêu đề" rules={[{ required: true, whitespace: true, message: 'Nhập tiêu đề' }, { max: 200 }]}>
        <Input />
      </Form.Item>
      <Form.Item name="noi_dung" label="Nội dung" extra="Viết ngắn gọn, đúng chuyên môn; trợ lý sẽ trích đoạn này khi trả lời."
        rules={[{ required: true, whitespace: true, message: 'Nhập nội dung' }, { min: 30, message: 'Tối thiểu 30 ký tự' }, { max: 5000 }]}>
        <Input.TextArea autoSize={{ minRows: 6, maxRows: 14 }} showCount maxLength={5000} />
      </Form.Item>
      <Form.Item name="tu_khoa" label="Từ khóa, cách gọi khác" extra="Cách bệnh nhân hay nói, ngăn cách bằng dấu phẩy (VD: tiểu đường, đường máu cao)">
        <Input maxLength={500} />
      </Form.Item>
      <Form.Item name="nguon" label="Nguồn">
        <Input maxLength={255} />
      </Form.Item>
      <Button type="primary" htmlType="submit" loading={dangLuu} block>Lưu</Button>
    </Form>
  )
}
