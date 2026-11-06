import { App, Checkbox, Flex, Input, Modal, Skeleton, Tag, Typography } from 'antd'
import { useEffect, useState } from 'react'
import { api, LoiApi, type DichVuCls, type LuotKhamChiTiet } from '@/lib/api'
import { TEN_LOAI_DV, tien } from '@/lib/hangSo'
import { phanBenhNhanTra } from './chung'

/** Hộp chọn dịch vụ cận lâm sàng, hiện giá và phần bệnh nhân trả dự kiến. */
export default function ChiDinhCls({ lk, onDong, onXong }: { lk: LuotKhamChiTiet; onDong: () => void; onXong: () => void }) {
  const { message } = App.useApp()
  const [ds, setDs] = useState<DichVuCls[] | null>(null)
  const [chon, setChon] = useState<number[]>([])
  const [yeuCau, setYeuCau] = useState('')
  const [dangGui, setDangGui] = useState(false)
  const daChiDinh = new Set(lk.ChiDinh.filter((p) => p.TrangThai !== 'DA_HUY').map((p) => p.MaDV))

  useEffect(() => { api.dsDichVuCls().then(setDs).catch(() => setDs([])) }, [])

  const tong = (ds ?? []).filter((d) => chon.includes(d.MaDV)).reduce((s, d) => s + phanBenhNhanTra(d, lk), 0)

  const gui = async () => {
    setDangGui(true)
    try {
      await api.chiDinhCls(lk.MaLK, chon, yeuCau.trim() || undefined)
      message.success('Đã chỉ định cận lâm sàng, bệnh nhân chuyển sang chờ CLS')
      onXong()
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không chỉ định được')
    } finally {
      setDangGui(false)
    }
  }

  const nhom = (['XET_NGHIEM', 'CDHA', 'NOI_SOI'] as const).map((loai) => ({ loai, ds: (ds ?? []).filter((d) => d.LoaiDV === loai) }))

  return (
    <Modal open title="Chỉ định cận lâm sàng" onCancel={onDong} width={680} okText={`Chỉ định (${chon.length})`}
      okButtonProps={{ disabled: chon.length === 0, loading: dangGui }} onOk={gui} cancelText="Đóng">
      {!ds ? <Skeleton active /> : (
        <Checkbox.Group value={chon} onChange={(v) => setChon(v as number[])} style={{ width: '100%' }}>
          <Flex vertical gap={12} style={{ width: '100%' }}>
            {nhom.filter((n) => n.ds.length).map((n) => (
              <div key={n.loai}>
                <Typography.Text strong>{TEN_LOAI_DV[n.loai]}</Typography.Text>
                {n.ds.map((d) => (
                  <Flex key={d.MaDV} justify="space-between" gap={8} style={{ padding: '4px 0' }}>
                    <Checkbox value={d.MaDV} disabled={daChiDinh.has(d.MaDV)}>
                      {d.TenDV}
                      {!!Number(d.YeuCauNhinAn) && <Tag color="orange" style={{ marginInlineStart: 6 }}>Nhịn ăn</Tag>}
                      {daChiDinh.has(d.MaDV) && <Tag style={{ marginInlineStart: 6 }}>Đã chỉ định</Tag>}
                      <div><Typography.Text type="secondary" style={{ fontSize: 12 }}>
                        Phòng {d.MaSoPhong} · {d.BacSiPhong ?? 'Chưa phân công bác sĩ'}{d.ThoiGianTraKetQua ? ` · trả kết quả sau khoảng ${d.ThoiGianTraKetQua} phút` : ''}
                      </Typography.Text></div>
                    </Checkbox>
                    <div style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                      <div>{tien(d.GiaDichVu)}</div>
                      {lk.TrangThaiBHYT === 'HOP_LE' && (
                        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                          {d.GiaBHYT == null ? 'Ngoài BHYT' : `BN trả ${tien(phanBenhNhanTra(d, lk))}`}
                        </Typography.Text>
                      )}
                    </div>
                  </Flex>
                ))}
              </div>
            ))}
          </Flex>
        </Checkbox.Group>
      )}
      <Input.TextArea rows={2} style={{ marginTop: 12 }} value={yeuCau} onChange={(e) => setYeuCau(e.target.value)}
        placeholder="Yêu cầu cho phòng cận lâm sàng (không bắt buộc)" />
      {chon.length > 0 && (
        <Typography.Paragraph style={{ marginTop: 8, marginBottom: 0 }}>
          Bệnh nhân trả dự kiến: <Typography.Text strong>{tien(tong)}</Typography.Text>
        </Typography.Paragraph>
      )}
    </Modal>
  )
}
