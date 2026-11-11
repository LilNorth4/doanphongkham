import { Alert, App, Descriptions, Input, Typography } from 'antd'
import { useState } from 'react'
import { api, LoiApi, type DuLieuBenhNhan } from '@/lib/api'
import { tien } from '@/lib/hangSo'

/** Ô gõ lại họ tên để xác nhận; chỉ khi khớp mới bật nút xóa. */
function GoLaiTen({ ten, onKhop }: { ten: string; onKhop: (khop: boolean) => void }) {
  const [giaTri, setGiaTri] = useState('')
  return (
    <Input autoFocus value={giaTri} placeholder={ten} status={giaTri && giaTri.trim() !== ten ? 'error' : undefined}
      onChange={(e) => {
        setGiaTri(e.target.value)
        onKhop(e.target.value.trim() === ten)
      }} />
  )
}

/**
 * Xóa vĩnh viễn tài khoản bệnh nhân kèm toàn bộ dữ liệu (lượt khám, hồ sơ, hóa đơn, đánh giá...). Hiện trước số dữ liệu
 * sẽ mất, nói rõ thống kê sẽ thay đổi, bắt gõ lại họ tên bệnh nhân rồi mới cho xóa.
 */
export function useXoaBenhNhan() {
  const { message, modal } = App.useApp()

  return async (maTk: number, onXong: () => void) => {
    let dl: DuLieuBenhNhan
    try {
      dl = await api.duLieuBenhNhan(maTk)
    } catch (e) {
      message.error(e instanceof LoiApi ? e.message : 'Không tải được dữ liệu bệnh nhân')
      return
    }
    const ten = dl.HoTen.trim()
    const hop = modal.confirm({
      title: `Xóa vĩnh viễn ${ten} cùng toàn bộ dữ liệu?`,
      width: 520,
      okText: 'Xóa vĩnh viễn',
      okType: 'danger',
      okButtonProps: { disabled: true },
      cancelText: 'Hủy',
      content: (
        <>
          {Number(dl.SoDangKham) > 0 && (
            <Alert type="error" showIcon style={{ marginBottom: 12 }}
              title="Bệnh nhân đang có lượt khám diễn ra tại phòng khám, chờ khám xong rồi mới xóa được." />
          )}
          <Descriptions size="small" column={2} style={{ marginBottom: 8 }} items={[
            { key: 'lk', label: 'Lượt khám', children: `${dl.SoLuotKham} (${dl.SoLuotHoanThanh} hoàn thành)` },
            { key: 'hd', label: 'Hóa đơn', children: dl.SoHoaDon },
            { key: 'tien', label: 'Doanh thu đã thu', children: tien(dl.TienDaThu) },
            { key: 'dg', label: 'Đánh giá / góp ý', children: `${dl.SoDanhGia} / ${dl.SoGopY}` },
          ]} />
          <Typography.Paragraph>
            Hồ sơ bệnh án, đơn thuốc, kết quả cận lâm sàng, hóa đơn, đánh giá, thẻ BHYT và tài khoản đăng nhập sẽ bị xóa,
            <b> không thể khôi phục</b>. Các báo cáo thống kê (lượt khám, doanh thu, đánh giá) sẽ tính lại và giảm theo.
          </Typography.Paragraph>
          <Typography.Text>Gõ lại họ tên <b>{ten}</b> để xác nhận:</Typography.Text>
          <GoLaiTen ten={ten} onKhop={(khop) => hop.update({ okButtonProps: { disabled: !khop } })} />
        </>
      ),
      onOk: async () => {
        try {
          await api.xoaBenhNhanKemDuLieu(maTk)
          message.success(`Đã xóa ${ten} và toàn bộ dữ liệu khám`)
          onXong()
        } catch (e) {
          message.error(e instanceof LoiApi ? e.message : 'Xóa thất bại')
          throw e
        }
      },
    })
  }
}
