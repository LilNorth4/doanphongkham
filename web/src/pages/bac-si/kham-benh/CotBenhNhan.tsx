import { DislikeOutlined, LikeOutlined, WarningOutlined } from '@ant-design/icons'
import { Alert, Button, Card, Descriptions, Flex, List, Space, Tag, Tooltip, Typography } from 'antd'
import dayjs from 'dayjs'
import type { LuotKhamChiTiet } from '@/lib/api'

/** Cột trái màn hình khám: thông tin bệnh nhân, tóm tắt tiền sử (UC13.7), các lần khám trước. */
export default function CotBenhNhan({ lk, laBacSiDieuTri, onPhanHoi, onMoLanTruoc }: {
  lk: LuotKhamChiTiet; laBacSiDieuTri: boolean
  onPhanHoi: (p: 'HUU_ICH' | 'CHUA_CHINH_XAC') => void; onMoLanTruoc: (maLk: number) => void
}) {
  const bn = lk.BenhNhan
  const tomTat = lk.TomTat?.TrangThai === 'DA_TAO' ? lk.TomTat.NoiDung : null
  return (
    <Flex vertical gap={16}>
      <Card size="small" title="Bệnh nhân">
        {bn.DiUng && <Alert type="error" showIcon icon={<WarningOutlined />} style={{ marginBottom: 12 }}
          title={<><Typography.Text strong>Dị ứng: </Typography.Text>{bn.DiUng}</>} />}
        <Descriptions column={1} size="small">
          <Descriptions.Item label="Ngày sinh">{bn.NgaySinh ? dayjs(bn.NgaySinh).format('DD/MM/YYYY') : '—'}</Descriptions.Item>
          <Descriptions.Item label="SĐT">{bn.SDT ?? '—'}</Descriptions.Item>
          {bn.DiaChi && <Descriptions.Item label="Địa chỉ">{bn.DiaChi}</Descriptions.Item>}
          {bn.NguoiLienHe && <Descriptions.Item label="Người liên hệ">{bn.NguoiLienHe} {bn.SDTNguoiLienHe}</Descriptions.Item>}
          <Descriptions.Item label="Lý do khám">{lk.LyDoKham ?? '—'}</Descriptions.Item>
          {lk.TrieuChungSoBo && <Descriptions.Item label="Triệu chứng khai">{lk.TrieuChungSoBo}</Descriptions.Item>}
        </Descriptions>
      </Card>

      <Card size="small" title="Tóm tắt tiền sử"
        extra={tomTat && laBacSiDieuTri && (lk.TomTat?.PhanHoiBS ? (
          <Tag>{lk.TomTat.PhanHoiBS === 'HUU_ICH' ? 'Đã đánh giá: hữu ích' : 'Đã đánh giá: chưa chính xác'}</Tag>
        ) : (
          <Space size={0}>
            <Tooltip title="Hữu ích"><Button type="text" size="small" icon={<LikeOutlined />} onClick={() => onPhanHoi('HUU_ICH')} /></Tooltip>
            <Tooltip title="Chưa chính xác"><Button type="text" size="small" icon={<DislikeOutlined />} onClick={() => onPhanHoi('CHUA_CHINH_XAC')} /></Tooltip>
          </Space>
        ))}>
        {/* Tóm tắt lập lúc check-in; lượt khám khác hoàn tất sau đó chỉ có ở mục "Lần khám trước" */}
        {lk.TomTat?.TrangThai === 'KHAM_LAN_DAU' ? <Typography.Text type="secondary">
            Lúc check-in{lk.TomTat.ThoiDiemTao ? ` (${dayjs(lk.TomTat.ThoiDiemTao).format('HH:mm DD/MM/YYYY')})` : ''} chưa
            có lượt khám hoàn tất nào trước đó</Typography.Text>
          : !tomTat ? <Typography.Text type="secondary">Chưa có tóm tắt</Typography.Text> : (
            <Flex vertical gap={8} style={{ fontSize: 13 }}>
              <Typography.Text type="warning" style={{ fontSize: 12 }}>{tomTat.nhan}</Typography.Text>
              {tomTat.benh_da_chan_doan.length > 0 && (
                <div>
                  <Typography.Text strong>Bệnh đã chẩn đoán</Typography.Text>
                  {tomTat.benh_da_chan_doan.map((b, i) => (
                    <div key={i}>{b.ngay}: {b.icd && <Tag style={{ marginInlineEnd: 4 }}>{b.icd}</Tag>}{b.chan_doan}</div>
                  ))}
                </div>
              )}
              {tomTat.thuoc_don_gan_nhat.thuoc.length > 0 && (
                <div>
                  <Typography.Text strong>Thuốc đơn gần nhất ({tomTat.thuoc_don_gan_nhat.ngay})</Typography.Text>
                  {tomTat.thuoc_don_gan_nhat.thuoc.map((t, i) => <div key={i}>• {t}</div>)}
                </div>
              )}
              {tomTat.chi_so_bat_thuong.length > 0 && (
                <div>
                  <Typography.Text strong>Chỉ số bất thường</Typography.Text>
                  {tomTat.chi_so_bat_thuong.map((c, i) => (
                    <div key={i}>{c.ngay}: {c.chi_so} {c.gia_tri} {c.don_vi ?? ''}{' '}
                      <Tag color={c.danh_gia === 'CAO' ? 'red' : 'orange'}>{c.danh_gia === 'CAO' ? 'Cao' : 'Thấp'}</Tag>
                    </div>
                  ))}
                </div>
              )}
              {tomTat.loi_dan_lan_truoc.loi_dan && (
                <div><Typography.Text strong>Lời dặn lần trước: </Typography.Text>{tomTat.loi_dan_lan_truoc.loi_dan}</div>
              )}
            </Flex>
          )}
      </Card>

      <Card size="small" title={`Lần khám trước (${lk.LichSu.length})`}>
        {lk.LichSu.length === 0 ? <Typography.Text type="secondary">Chưa có lần khám nào</Typography.Text> : (
          <List size="small" dataSource={lk.LichSu} renderItem={(l) => (
            <List.Item style={{ cursor: laBacSiDieuTri ? 'pointer' : undefined }}
              onClick={laBacSiDieuTri ? () => onMoLanTruoc(l.MaLK) : undefined}>
              <div>
                <Typography.Text strong>{dayjs(l.NgayKham).format('DD/MM/YYYY')}</Typography.Text>{' '}
                {l.MaICD && <Tag>{l.MaICD}</Tag>}
                <div>{l.ChanDoan}</div>
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>{l.BacSi}{l.TenCK && ` · ${l.TenCK}`}</Typography.Text>
              </div>
            </List.Item>
          )} />
        )}
      </Card>
    </Flex>
  )
}
