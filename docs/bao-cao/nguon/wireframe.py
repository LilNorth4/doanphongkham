"""Bản thiết kế khung (wireframe) của năm màn hình chính, vẽ bằng draw.io (PI 2.3).

Dùng:  python -I docs/bao-cao/nguon/wireframe.py
Kết quả: docs/bao-cao/so-do/wf-*.drawio và docs/bao-cao/anh/sd-wf-*.png.
Wireframe chỉ dùng thang xám; số trong vòng tròn đen là chú thích vùng chức năng, giải thích trong mục 3.4 của báo cáo.
Bố cục bám theo các trang React thật (web/src/pages): DatLich, QuanLyLichHen, KhamBenh, ThanhToan, Dashboard/ThongKe.
"""
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # chạy bằng python -I vẫn import được so_do
from so_do import SoDo  # noqa: E402

RONG = 1200
PHONG_CHU = 1.25   # phóng cỡ chữ để khi in hình rộng 24 cm chữ vẫn đọc được
FONT_WF = 'fontFamily=Helvetica;'
K_VIEN = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#444444;'
K_NAV = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#d9d9d9;strokeColor=#444444;'
K_THE = 'rounded=1;arcSize=2;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#888888;'
K_NEN = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#f2f2f2;strokeColor=none;'
K_CHU = 'text;html=1;whiteSpace=wrap;verticalAlign=middle;strokeColor=none;fillColor=none;'
K_NUT = 'rounded=1;arcSize=30;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#555555;'
K_NUT_CHINH = 'rounded=1;arcSize=30;whiteSpace=wrap;html=1;fillColor=#555555;strokeColor=#333333;fontColor=#ffffff;'
K_NHAP = 'rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#999999;align=left;spacingLeft=8;fontColor=#888888;'
K_NHAN = 'rounded=1;arcSize=45;whiteSpace=wrap;html=1;fillColor=#eeeeee;strokeColor=#999999;'
K_ANH = 'shape=mxgraph.mockup.graphics.simpleIcon;html=1;strokeColor=#999999;fillColor=#eeeeee;'
K_SO = 'ellipse;whiteSpace=wrap;html=1;fillColor=#222222;strokeColor=none;fontColor=#ffffff;fontStyle=1;'
K_DUONG = 'endArrow=none;html=1;strokeColor=#cccccc;'
K_COT = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#9e9e9e;strokeColor=none;'


class Wireframe(SoDo):
    """SoDo với font sans-serif và cỡ chữ tùy chỉnh (SoDo.hop cố định Times New Roman 13)."""

    def ve(self, x, y, w, h, nhan, kieu, co=12, dam=False, can='center'):
        i = self._id()
        nhan = escape(nhan).replace('\n', '&lt;br&gt;')
        kieu = f'{kieu}{FONT_WF}fontSize={round(co * PHONG_CHU, 1)};align={can};' + ('fontStyle=1;' if dam else '')
        self.o.append(f'<mxCell id="{i}" value="{nhan}" style="{kieu}" vertex="1" parent="1">'
                       f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    # ---- thành phần
    def chu(self, x, y, w, nhan, co=12, dam=False, h=22, can='left'):
        return self.ve(x, y, w, h, nhan, K_CHU, co, dam, can)

    def nut(self, x, y, w, nhan, chinh=False, h=30):
        return self.ve(x, y, w, h, nhan, K_NUT_CHINH if chinh else K_NUT, 12, chinh)

    def nhap(self, x, y, w, nhan, h=30):
        return self.ve(x, y, w, h, nhan, K_NHAP, 12, can='left')

    def nhan(self, x, y, w, nhan):
        return self.ve(x, y, w, 20, nhan, K_NHAN, 10)

    def the(self, x, y, w, h, tieu_de=''):
        self.ve(x, y, w, h, '', K_THE)
        if tieu_de:
            self.chu(x + 12, y + 6, w - 24, tieu_de, 13, True)
            self.duong(x, y + 34, x + w, y + 34)

    def duong(self, x1, y1, x2, y2):
        i = self._id()
        self.o.append(f'<mxCell id="{i}" style="{K_DUONG}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                       f'<mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/>'
                       f'</mxGeometry></mxCell>')

    def so(self, x, y, n):
        return self.ve(x, y, 24, 24, str(n), K_SO, 12)

    def bang(self, x, y, cot, dau, hang, cao=40):
        """cot: độ rộng từng cột; dau: tiêu đề cột; hang: danh sách dòng (chuỗi, hoặc ('nhan', chữ), ('nut', chữ))."""
        cx = [x + sum(cot[:k]) for k in range(len(cot))]
        for k, t in enumerate(dau):
            self.chu(cx[k] + 6, y, cot[k] - 8, t, 11, True)
        self.duong(x, y + 26, x + sum(cot), y + 26)
        for r, dong in enumerate(hang):
            yy = y + 30 + r * cao
            for k, t in enumerate(dong):
                if isinstance(t, tuple) and t[0] == 'nhan':
                    self.nhan(cx[k] + 6, yy + (cao - 20) / 2, min(cot[k] - 12, 110), t[1])
                elif isinstance(t, tuple) and t[0] == 'nut':
                    self.nut(cx[k] + 6, yy + (cao - 26) / 2, cot[k] - 16, t[1], chinh=True, h=26)
                else:
                    self.chu(cx[k] + 6, yy, cot[k] - 8, t, 11, h=cao)
            self.duong(x, yy + cao, x + sum(cot), yy + cao)
        return y + 30 + len(hang) * cao

    def khung(self, cao, ma, menu, chon, nguoi):
        """Khung trình duyệt: thanh điều hướng theo vai trò, nền xám, tên màn hình ở góc."""
        self.ve(0, 0, RONG, cao, '', K_VIEN)
        self.ve(0, 0, RONG, 46, '', K_NAV)
        self.ve(14, 9, 120, 28, '[logo] MediFlow', K_NUT, 12, True)
        x = 150
        for m in menu:
            w = 16 + 7.2 * PHONG_CHU * len(m)
            self.chu(x, 12, w, m, 11, m == chon, can='center')
            if m == chon:
                self.duong(x + 4, 38, x + w - 4, 38)
            x += w + 6
        self.ve(RONG - 238, 11, 24, 24, '🔔', K_NHAN, 10)
        self.ve(RONG - 206, 8, 196, 30, nguoi, K_NUT, 11)
        self.ve(0, 46, RONG, cao - 46, '', K_NEN)
        self.chu(RONG - 160, cao - 24, 150, ma, 10, can='right')


def _nut_tro_ly(sd, y):
    sd.nut(RONG - 210, y, 190, '[icon] Hỏi trợ lý sức khỏe', chinh=True, h=36)


# ---------------------------------------------------------------- MH-03 Đặt lịch khám
def dat_lich():
    sd = Wireframe('wf-dat-lich')
    sd.khung(760, 'MH-03 · Bệnh nhân', ['TRANG CHỦ', 'ĐẶT LỊCH', 'LỊCH HẸN', 'HỒ SƠ', 'ĐÁNH GIÁ & GÓP Ý'], 'ĐẶT LỊCH',
             '(VA) Họ tên · Bệnh nhân')
    sd.the(20, 62, RONG - 40, 680)
    sd.chu(40, 74, 300, 'Đặt lịch khám', 18, True, h=30)
    sd.chu(40, 112, 100, 'Người khám', 12, True, h=30)
    sd.nhap(146, 112, 240, 'Bản thân ▾')
    sd.so(392, 115, 1)
    # thanh bước
    buoc = ['Chuyên khoa', 'Bác sĩ', 'Ngày giờ', 'Xác nhận']
    for k, t in enumerate(buoc):
        x = 40 + k * 280
        sd.ve(x, 160, 22, 22, str(k + 1), K_SO if k <= 2 else K_NHAN, 11)
        sd.chu(x + 28, 160, 110, t, 12, k == 2, h=22)
        if k < 3:
            sd.duong(x + 140, 171, x + 270, 171)
    sd.so(1140, 158, 2)
    # bước 3: chọn ngày giờ
    sd.chu(40, 200, 400, 'Nội tổng quát · BS. Họ tên bác sĩ   [Đổi]', 12, h=24)
    for k in range(7):
        x = 40 + k * 112
        sd.ve(x, 234, 102, 54, f'T{k + 2}  {k + 1:02d}/12\n{[6, 4, 0, 9, 3, 5, 8][k]} chỗ trống', K_NUT_CHINH if k == 1
             else (K_NHAN if k == 2 else K_NUT), 11)
    sd.so(830, 248, 3)
    sd.chu(40, 304, 200, 'Buổi sáng', 12, True)
    sd.chu(40, 420, 200, 'Buổi chiều', 12, True)
    gio_s = ['07:00', '07:15', '07:30', '07:45', '08:00', '08:15', '08:30', '08:45', '09:00', '09:15', '09:30', '09:45']
    gio_c = ['13:30', '13:45', '14:00', '14:15', '14:30', '14:45', '15:00', '15:15', '15:30', '15:45', '16:00', '16:15']
    kin = {1, 4, 5, 9}
    for nhom, y0 in ((gio_s, 330), (gio_c, 446)):
        for k, g in enumerate(nhom):
            x = 40 + (k % 6) * 128
            y = y0 + (k // 6) * 40
            if k in kin:
                sd.ve(x, y, 116, 32, g + ' · Đã kín', K_NHAN, 11)
            else:
                sd.nut(x, y, 116, g, chinh=(nhom is gio_s and k == 6), h=32)
    sd.so(820, 336, 4)
    sd.chu(40, 532, 760, 'Khung giờ đã có người đặt hiển thị mờ, không chọn được; ngày kín lịch hiện nút '
                         '[Đăng ký danh sách chờ].', 11, h=22)
    # tóm tắt bên phải
    sd.the(870, 200, 290, 330, 'Lịch hẹn đang chọn')
    for k, (a, b) in enumerate([('Chuyên khoa', 'Nội tổng quát'), ('Bác sĩ', 'BS. Họ tên'), ('Thời gian', '08:30 – 08:45'),
                                ('Ngày', 'T3, 02/12'), ('Phòng', 'P101 – Phòng khám 1'), ('Phí khám', '120.000 đ')]):
        sd.chu(884, 244 + k * 40, 100, a, 11)
        sd.chu(984, 244 + k * 40, 170, b, 11, True)
        sd.duong(884, 278 + k * 40, 1146, 278 + k * 40)
    sd.so(1150, 190, 5)
    sd.nut(40, 690, 110, 'Quay lại')
    sd.nut(1050, 690, 110, 'Tiếp tục', chinh=True)
    sd.so(1166, 693, 6)
    _nut_tro_ly(sd, 600)
    sd.luu()


# ---------------------------------------------------------------- MH-09 Lễ tân quản lý lịch hẹn
def le_tan_lich_hen():
    sd = Wireframe('wf-le-tan-lich-hen')
    sd.khung(800, 'MH-09 · Lễ tân', ['TRANG CHỦ', 'ĐẶT LỊCH HỘ BỆNH NHÂN', 'TIẾP ĐÓN', 'THU NGÂN', 'LỊCH LÀM VIỆC'],
             'TIẾP ĐÓN', '(TL) Họ tên · Lễ tân')
    sd.the(20, 62, RONG - 40, 720)
    sd.chu(40, 76, 300, 'Quản lý lịch hẹn', 18, True, h=30)
    sd.nut(930, 76, 100, '↻ Làm mới')
    sd.nut(1040, 76, 120, '+ Đặt lịch hộ', chinh=True)
    sd.so(1166, 79, 1)
    sd.nhap(40, 120, 500, 'Tìm tên, SĐT, mã lịch hẹn   🔍')
    sd.nhap(556, 120, 400, 'Tất cả bác sĩ ▾')
    sd.so(964, 123, 2)
    sd.chu(40, 160, 130, 'Chờ xác nhận (3)', 12)
    sd.chu(180, 160, 130, 'Lịch theo ngày', 12, True)
    sd.duong(180, 184, 300, 184)
    sd.duong(40, 188, 1160, 188)
    sd.nut(40, 200, 30, '<')
    sd.nhap(74, 200, 170, 'T5, 04/12/2026  📅')
    sd.nut(248, 200, 30, '>')
    for k, t in enumerate(['Tất cả (17)', 'Chờ xác nhận (2)', 'Chờ đến (6)', 'Đã đến (5)', 'Hủy / vắng (4)']):
        sd.ve(296 + k * 118, 200, 112, 30, t, K_NUT_CHINH if k == 0 else K_NUT, 11)
    sd.so(890, 203, 3)
    y = sd.bang(40, 246, [70, 220, 220, 200, 130, 280],
                ['Giờ', 'Bệnh nhân', 'Bác sĩ', 'Lý do khám', 'Trạng thái', 'Thao tác'], [
        ['07:15', 'Họ tên BN\nNam · 38 tuổi · SĐT', 'BS. Họ tên\nNội tổng quát · P109', 'Đau đầu, chóng mặt',
         ('nhan', 'Chờ xác nhận'), 'Duyệt   Từ chối'],
        ['07:30', 'Họ tên BN\nNữ · 52 tuổi · SĐT', 'BS. Họ tên\nNội tổng quát · P101', 'Tái khám huyết áp',
         ('nhan', 'Đã xác nhận'), ('nut', 'Check-in')],
        ['07:45', 'Họ tên BN\nNam · 6 tuổi · SĐT', 'BS. Họ tên\nNhi · P105', 'Sốt, ho 2 ngày', ('nhan', 'Đã check-in'),
         'STT 04 · Chờ khám'],
        ['08:00', 'Họ tên BN\nNữ · 30 tuổi · SĐT', 'BS. Họ tên\nDa liễu · P203', 'Nổi mẩn đỏ', ('nhan', 'Vắng mặt'), ''],
        ['08:15', 'Họ tên BN\nNam · 67 tuổi · SĐT', 'BS. Họ tên\nTai Mũi Họng · P201', 'Ù tai', ('nhan', 'Đã hủy'), ''],
    ], cao=52)
    sd.so(1150, 330, 4)
    # hộp check-in
    sd.the(640, y + 14, 520, 196, 'Check-in · Họ tên BN · LH2612040007')
    sd.chu(656, y + 56, 200, 'Mã thẻ BHYT (15 ký tự)', 11)
    sd.nhap(656, y + 80, 300, 'DN4480000015678')
    sd.nut(966, y + 80, 180, 'Kiểm tra thẻ')
    sd.chu(656, y + 118, 490, 'Còn hạn · Mức hưởng 80% · Họ tên, ngày sinh khớp hồ sơ', 11)
    sd.nut(946, y + 156, 200, 'Check-in, cấp số thứ tự', chinh=True)
    sd.so(1150, y + 4, 5)
    sd.chu(40, y + 20, 580, 'Bấm [Check-in] trên một lịch Đã xác nhận mở hộp check-in: nhập thẻ BHYT (nếu có), hệ '
                            'thống kiểm tra từng ô mã thẻ, hạn thẻ, họ tên, ngày sinh rồi cấp số thứ tự.', 11, h=60)
    sd.luu()


# ---------------------------------------------------------------- MH-13 Khám bệnh, kê đơn
def kham_benh():
    sd = Wireframe('wf-kham-benh')
    sd.khung(900, 'MH-13 · Bác sĩ', ['TRANG CHỦ', 'KHÁM BỆNH', 'LỊCH LÀM VIỆC'], 'KHÁM BỆNH', '(VM) BS. Họ tên · Bác sĩ')
    sd.the(20, 62, RONG - 40, 70)
    sd.nut(36, 82, 32, '←')
    sd.chu(80, 70, 400, 'Họ tên bệnh nhân', 17, True, h=28)
    sd.chu(80, 98, 400, 'Nam · 44 tuổi · Mã LH2612040003 · STT 3', 11)
    sd.nhan(420, 84, 90, 'Đang khám')
    sd.nut(1040, 82, 40, '↻')
    sd.nut(1088, 82, 76, 'In ▾')
    sd.so(1166, 66, 1)
    # cột trái
    sd.the(20, 146, 400, 190, 'Bệnh nhân')
    for k, t in enumerate(['Ngày sinh: 02/02/1982', 'SĐT: 09xx xxx xxx', 'BHYT: còn hạn · 80%', 'Lý do khám: ...',
                           'Dị ứng: Penicillin']):
        sd.chu(34, 188 + k * 28, 370, t, 11, k == 4)
    sd.the(20, 350, 400, 120, 'Tóm tắt tiền sử')
    sd.chu(34, 390, 370, 'Chẩn đoán gần nhất, đơn thuốc gần nhất,\nchỉ số bất thường của tối đa 10 lần khám trước', 11, h=44)
    sd.the(20, 484, 400, 200, 'Lần khám trước (2)')
    for k in range(2):
        sd.chu(34, 526 + k * 74, 360, '05/11/2026   [E11.9]\nĐái tháo đường týp 2\nBS. Họ tên · Nội tổng quát', 11,
               h=66)
    sd.so(390, 152, 2)
    # cột phải: hồ sơ bệnh án
    sd.the(440, 146, 740, 300, 'Hồ sơ bệnh án')
    sd.chu(452, 188, 146, 'Sinh hiệu', 11, True)
    for k, t in enumerate(['Mạch', 'HA', 'Nhiệt độ', 'Cân nặng', 'Chiều cao']):
        sd.nhap(602 + k * 114, 186, 106, t)
    sd.chu(452, 228, 146, 'Triệu chứng', 11, True)
    sd.nhap(602, 226, 564, 'Nhập triệu chứng, khám lâm sàng')
    sd.chu(452, 268, 146, 'Chẩn đoán sơ bộ', 11, True)
    sd.nhap(602, 266, 564, 'Chẩn đoán sơ bộ')
    sd.chu(452, 308, 146, 'Chẩn đoán ICD-10', 11, True)
    sd.nhap(602, 306, 564, 'Tìm mã, tên bệnh ICD-10 ▾ (khóa khi chưa xác nhận CLS)')
    sd.chu(452, 348, 146, 'Lời dặn, tái khám', 11, True)
    sd.nhap(602, 346, 398, 'Lời dặn')
    sd.nhap(1008, 346, 158, 'Ngày tái khám 📅')
    sd.nut(944, 400, 100, 'Lưu tạm')
    sd.so(1150, 150, 3)
    # chỉ định CLS
    sd.the(440, 460, 740, 150, 'Chỉ định cận lâm sàng')
    sd.nut(1040, 466, 126, '+ Chỉ định', h=24)
    sd.bang(454, 500, [230, 120, 150, 210], ['Dịch vụ', 'Phòng', 'Trạng thái', 'Kết quả'], [
        ['Đường huyết lúc đói', 'P103', ('nhan', 'Có kết quả'), 'Glucose 7.1 ↑ Cao'],
        ['X-quang ngực thẳng', 'P107', ('nhan', 'Chờ thực hiện'), '—'],
    ], cao=32)
    sd.so(1150, 464, 4)
    # đơn thuốc
    sd.the(440, 624, 740, 196, 'Đơn thuốc')
    sd.nhap(454, 664, 470, 'Tìm thuốc theo tên hoặc hoạt chất')
    sd.nhap(932, 664, 100, 'Số lượng')
    sd.nut(1040, 664, 126, '+ Thêm thuốc')
    sd.bang(454, 704, [260, 90, 360], ['Thuốc', 'Số lượng', 'Cách dùng'], [
        ['Glucophage 850mg (Metformin)', '60 viên', '1 viên × 2 lần/ngày · sau ăn · 30 ngày'],
    ], cao=32)
    sd.ve(454, 774, 712, 30, '⚠ Cảnh báo: thuốc trùng dị ứng đã ghi nhận – bắt buộc nhập lý do để tiếp tục', K_NHAN, 11)
    sd.so(1150, 628, 5)
    sd.nut(990, 836, 176, 'Hoàn tất lượt khám', chinh=True, h=36)
    sd.so(1166, 842, 6)
    sd.luu()


# ---------------------------------------------------------------- MH-11 Thu ngân – hóa đơn
def hoa_don():
    sd = Wireframe('wf-hoa-don')
    sd.khung(760, 'MH-11 · Lễ tân (thu ngân)', ['TRANG CHỦ', 'ĐẶT LỊCH HỘ BỆNH NHÂN', 'TIẾP ĐÓN', 'THU NGÂN',
                                                'LỊCH LÀM VIỆC'], 'THU NGÂN', '(TL) Họ tên · Lễ tân')
    sd.the(20, 62, RONG - 40, 300)
    sd.chu(40, 76, 300, 'Thanh toán hóa đơn', 18, True, h=30)
    sd.nut(1050, 76, 110, '↻ Làm mới')
    sd.nhap(40, 120, 540, 'Tìm tên, SĐT, mã lịch hẹn, mã hóa đơn   🔍')
    sd.so(588, 123, 1)
    for k, t in enumerate(['Chờ thanh toán (2)', 'Đã thanh toán', 'BHYT chờ xác minh', 'Đã hủy']):
        sd.chu(40 + k * 150, 160, 140, t, 12, k == 0)
    sd.duong(40, 184, 170, 184)
    sd.duong(40, 188, 1160, 188)
    sd.so(640, 160, 2)
    sd.bang(40, 196, [230, 190, 220, 250, 130, 100],
            ['Bệnh nhân', 'Hóa đơn', 'Bác sĩ', 'Tổng / BHYT / tạm thu', 'Còn phải thu', ''], [
        ['Họ tên BN\nNam · 31 tuổi · SĐT', 'HD2612040415\nLH2612040397 · 04/12', 'BS. Họ tên\nNội tổng quát',
         '330.000 / 186.500 / 0 đ', '143.500 đ', ('nut', 'Thanh toán')],
        ['Họ tên BN\nNữ · 45 tuổi · SĐT', 'HD2612040416\nLH2612040398 · 04/12', 'BS. Họ tên\nNội tổng quát',
         '735.000 / 365.200 / 0 đ', '369.800 đ', ('nut', 'Thanh toán')],
    ], cao=52)
    sd.so(1150, 270, 3)
    # hộp thanh toán
    sd.ve(160, 380, 880, 360, '', K_THE)
    sd.chu(180, 388, 600, 'Thanh toán hóa đơn HD2612040415 · Họ tên BN', 14, True, h=30)
    sd.chu(1000, 388, 30, '✕', 14, can='center', h=30)
    sd.duong(160, 422, 1040, 422)
    sd.bang(180, 430, [330, 110, 110, 110],
            ['Khoản mục', 'Đơn giá', 'BHYT trả', 'BN trả'], [
        ['Phí khám Nội tổng quát', '120.000', '96.000', '24.000'],
        ['Đường huyết lúc đói', '60.000', '48.000', '12.000'],
        ['Glucophage 850mg × 60 viên', '150.000', '42.500', '107.500'],
    ], cao=28)
    sd.chu(180, 562, 400, 'Còn phải thu: 143.500 đ', 15, True, h=28)
    sd.so(586, 564, 4)
    sd.chu(800, 432, 220, 'Hình thức thanh toán', 12, True)
    for k, t in enumerate(['Tiền mặt', 'Chuyển khoản (QR)', 'Ví MoMo', 'VNPay']):
        sd.ve(800, 462 + k * 36, 220, 30, ('● ' if k == 0 else '○ ') + t, K_NUT, 11, can='left')
    sd.so(1024, 462, 5)
    sd.chu(800, 610, 120, 'Tiền khách đưa', 11)
    sd.nhap(920, 608, 100, '200.000')
    sd.chu(800, 644, 220, 'Tiền thừa: 56.500 đ', 11, True)
    sd.nut(800, 688, 100, 'Hủy')
    sd.nut(908, 688, 112, 'Ghi nhận, in', chinh=True)
    sd.so(1024, 690, 6)
    sd.chu(180, 600, 580, 'Ví MoMo, VNPay: tạo giao dịch hạn 15 phút, hiện mã QR; hóa đơn chỉ chuyển Đã thanh toán khi '
                          'cổng thanh toán báo kết quả có chữ ký đúng.', 11, h=50)
    sd.luu()


# ---------------------------------------------------------------- MH-17 Quản trị – thống kê
def thong_ke():
    sd = Wireframe('wf-thong-ke')
    sd.khung(860, 'MH-17 · Quản trị viên', ['TRANG CHỦ', 'DANH MỤC', 'TÀI KHOẢN', 'LỊCH LÀM VIỆC', 'THỐNG KÊ', 'THÊM'],
             'THỐNG KÊ', '(HT) Quản trị viên')
    sd.the(20, 62, RONG - 40, 400)
    sd.chu(40, 72, 400, 'Tổng quan · 04/12/2026', 15, True, h=28)
    sd.nut(1124, 72, 36, '↻')
    for k, (a, b, c) in enumerate([('Lượt khám hôm nay', '24', '18 đã hoàn thành'),
                                   ('Doanh thu thuần hôm nay', '6.540.000 đ', 'Đã hoàn 120.000 đ'),
                                   ('Doanh thu thuần tháng', '19.675.000 đ', '152 lượt khám trong tháng'),
                                   ('Hủy / vắng mặt tháng', '8,2% / 4,1%', '270 lịch hẹn')]):
        x = 40 + k * 282
        sd.the(x, 110, 268, 86)
        sd.chu(x + 12, 116, 240, a, 11)
        sd.chu(x + 12, 138, 240, b, 18, True, h=30)
        sd.chu(x + 12, 168, 240, c, 10)
    sd.so(1150, 104, 1)
    sd.the(40, 210, 700, 236, 'Bệnh nhân đã đến khám · 7 ngày gần nhất')
    for k, v in enumerate([12, 18, 9, 22, 15, 20, 24]):
        h = v * 7
        sd.ve(80 + k * 92, 430 - h, 46, h, '', K_COT)
        sd.chu(70 + k * 92, 430, 70, f'{28 + k}/11' if k < 3 else f'0{k - 2}/12', 10, can='center')
    sd.so(710, 216, 2)
    sd.the(760, 210, 400, 236, 'Cần xử lý')
    for k, t in enumerate(['Hóa đơn chưa thanh toán', 'Phiếu hoàn tiền chờ chi', 'Giao dịch chưa đối soát',
                           'Góp ý quá hạn phản hồi', 'Lịch hẹn chờ duyệt']):
        sd.chu(774, 252 + k * 36, 300, t, 11)
        sd.nhan(1110, 254 + k * 36, 34, str([2, 5, 0, 0, 3][k]))
        sd.duong(774, 282 + k * 36, 1146, 282 + k * 36)
    sd.so(1164, 214, 3)
    # thống kê chi tiết
    sd.the(20, 476, RONG - 40, 366)
    sd.chu(40, 486, 300, 'Thống kê và báo cáo', 15, True, h=28)
    x_tab = 40
    for k, t in enumerate(['Lượt khám', 'Doanh thu & hoàn tiền', 'Hủy & vắng mặt', 'Hiệu suất bác sĩ', 'Thời gian chờ',
                           'Giờ đông khách']):
        w = 22 + 7.2 * PHONG_CHU * len(t)
        sd.chu(x_tab, 520, w, t, 12, k == 0)
        x_tab += w + 12
    sd.duong(40, 544, 130, 544)
    sd.duong(40, 548, 1160, 548)
    sd.so(944, 520, 4)
    for k, t in enumerate(['Khoảng ngày', 'Một ngày', 'Một tháng', 'Một năm']):
        sd.ve(40 + k * 90, 560, 86, 30, t, K_NUT_CHINH if k == 0 else K_NUT, 10)
    sd.nhap(410, 560, 230, '01/11/2026 → 04/12/2026 📅')
    sd.nhap(650, 560, 160, 'Chuyên khoa ▾')
    sd.nhap(818, 560, 160, 'Bác sĩ ▾')
    sd.nut(986, 560, 84, 'Xuất CSV')
    sd.nut(1076, 560, 84, 'In / PDF')
    sd.so(1150, 596, 5)
    sd.bang(40, 606, [260, 160, 160, 160, 160, 160],
            ['Chuyên khoa', 'Lượt khám', 'Hoàn thành', 'Hủy', 'Vắng mặt', 'Doanh thu thuần'], [
        ['Nội tổng quát', '96', '81', '9', '6', '9.840.000 đ'],
        ['Nhi', '54', '47', '4', '3', '4.320.000 đ'],
        ['Tai Mũi Họng', '38', '33', '3', '2', '3.150.000 đ'],
        ['Tổng', '188', '161', '16', '11', '17.310.000 đ'],
    ], cao=34)
    sd.luu()


def tat_ca():
    dat_lich()
    le_tan_lich_hen()
    kham_benh()
    hoa_don()
    thong_ke()


if __name__ == '__main__':
    tat_ca()
