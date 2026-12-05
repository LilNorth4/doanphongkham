"""Sinh các sơ đồ của báo cáo đồ án dưới dạng file draw.io rồi xuất PNG bằng draw.io desktop.

Dùng:  python -I docs/bao-cao/nguon/so_do.py [bpmn] [uc] [lop] [kt] [tt]
Kết quả: docs/bao-cao/so-do/*.drawio (mở sửa tiếp bằng draw.io) và docs/bao-cao/anh/sd-*.png
"""
import os
import subprocess
import sys
from html import escape

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # docs/bao-cao
THU_MUC_DRAWIO = os.path.join(GOC, 'so-do')
THU_MUC_ANH = os.path.join(GOC, 'anh')
DRAWIO = r'C:\Program Files\draw.io\draw.io.exe'
FONT = 'fontFamily=Times New Roman;fontSize=13;'


class SoDo:
    def __init__(self, ten):
        self.ten = ten
        self.o = []
        self.n = 2

    def _id(self):
        self.n += 1
        return f'c{self.n}'

    def hop(self, x, y, w, h, nhan, kieu):
        i = self._id()
        nhan = escape(nhan).replace('\n', '&lt;br&gt;')
        self.o.append(f'<mxCell id="{i}" value="{nhan}" style="{kieu}{FONT}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def noi(self, a, b, nhan='', kieu='endArrow=block;endFill=1;'):
        i = self._id()
        self.o.append(f'<mxCell id="{i}" value="{escape(nhan)}" style="html=1;rounded=0;{kieu}{FONT}" edge="1" '
                      f'parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')
        return i

    def mui_ten(self, x1, y1, x2, y2, nhan='', kieu='endArrow=block;endFill=1;'):
        i = self._id()
        self.o.append(f'<mxCell id="{i}" value="{escape(nhan)}" style="html=1;verticalAlign=bottom;{kieu}{FONT}" '
                      f'edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                      f'<mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/>'
                      f'</mxGeometry></mxCell>')

    def luu(self):
        os.makedirs(THU_MUC_DRAWIO, exist_ok=True)
        os.makedirs(THU_MUC_ANH, exist_ok=True)
        xml = ('<mxfile><diagram name="' + self.ten + '"><mxGraphModel><root><mxCell id="0"/>'
               '<mxCell id="1" parent="0"/>' + ''.join(self.o) + '</root></mxGraphModel></diagram></mxfile>')
        duong = os.path.join(THU_MUC_DRAWIO, self.ten + '.drawio')
        with open(duong, 'w', encoding='utf-8') as f:
            f.write(xml)
        anh = os.path.join(THU_MUC_ANH, 'sd-' + self.ten + '.png')
        subprocess.run([DRAWIO, '-x', '-f', 'png', '-s', '2', '-b', '10', '-o', anh, duong],
                       check=True, capture_output=True)
        print('->', os.path.basename(anh))


# ---------------------------------------------------------------- BPMN
K_TASK = 'rounded=1;whiteSpace=wrap;html=1;arcSize=14;fillColor=#dae8fc;strokeColor=#6c8ebf;'
K_SUB = K_TASK + 'strokeWidth=2;'
K_GW = ('rhombus;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;labelPosition=center;'
        'verticalLabelPosition=bottom;align=center;verticalAlign=top;')
K_START = ('ellipse;html=1;fillColor=#d5e8d4;strokeColor=#82b366;labelPosition=center;'
           'verticalLabelPosition=bottom;verticalAlign=top;')
K_END = ('ellipse;html=1;fillColor=#f8cecc;strokeColor=#b85450;strokeWidth=3;labelPosition=center;'
         'verticalLabelPosition=bottom;verticalAlign=top;')
K_LANE = 'swimlane;horizontal=0;startSize=34;html=1;fillColor=#f5f5f5;strokeColor=#666666;fontStyle=1;'
K_DONG = 'edgeStyle=orthogonalEdgeStyle;endArrow=block;endFill=1;'


def bpmn(ten, lan, nut, canh, cot=10, cao_lan=150, rong_cot=175):
    sd = SoDo(ten)
    rong = 60 + cot * rong_cot
    for i, t in enumerate(lan):
        sd.hop(0, i * cao_lan, rong, cao_lan, t, K_LANE)
    ma = {}
    for k, loai, l, c, t in nut:
        cx = 60 + c * rong_cot + rong_cot / 2
        cy = l * cao_lan + cao_lan / 2
        if loai in ('bd', 'kt'):
            w = h = 40
        elif loai in ('re', 're_t'):
            w = h = 54
        else:
            w, h = 150, 64
        kieu = {'bd': K_START, 'kt': K_END, 're': K_GW, 'vc': K_TASK, 'con': K_SUB,
                're_t': K_GW.replace('verticalLabelPosition=bottom;', 'verticalLabelPosition=top;')
                .replace('verticalAlign=top;', 'verticalAlign=bottom;')}[loai]
        if loai == 'con':
            t = t + ' [+]'
        ma[k] = sd.hop(cx - w / 2, cy - h / 2, w, h, t, kieu)
    for a, b, *nh in canh:
        sd.noi(ma[a], ma[b], nh[0] if nh else '', K_DONG + (nh[1] if len(nh) > 1 else ''))
    sd.luu()


def cac_bpmn():
    bpmn('bpmn-qt01-lich-lam-viec', ['Bác sĩ', 'Quản trị viên', 'Hệ thống'], [
        ('s', 'bd', 0, 0, 'Có nhu cầu\nlàm thêm ca'),
        ('dk', 'vc', 0, 1, 'Đăng ký ca làm việc\n(ngày, buổi)'),
        ('s2', 'bd', 1, 0, 'Lập lịch tháng'),
        ('duyet', 're', 1, 1, 'Duyệt?'),
        ('tao', 'vc', 1, 2, 'Tạo ca làm việc\n(bác sĩ, phòng, buổi)'),
        ('tc', 'vc', 2, 1, 'Thông báo từ chối\nkèm lý do'),
        ('kt', 'vc', 2, 2, 'Kiểm tra trùng ca\nbác sĩ / phòng'),
        ('sinh', 'vc', 2, 3, 'Sinh khung giờ khám\ntheo thời lượng'),
        ('tb', 'vc', 2, 4, 'Thông báo lịch\ncho bác sĩ'),
        ('xem', 'vc', 0, 5, 'Xem lịch làm việc,\nxin nghỉ / đổi ca'),
        ('khoa', 'vc', 1, 5, 'Duyệt nghỉ / đổi ca: chuyển\nlịch hẹn, hủy ca cũ'),
        ('e1', 'kt', 2, 0, ''),
        ('e2', 'kt', 1, 6, ''),
    ], [('s', 'dk'), ('dk', 'duyet'), ('duyet', 'tc', 'Từ chối'), ('tc', 'e1'), ('duyet', 'tao', 'Đồng ý'),
        ('s2', 'tao'), ('tao', 'kt'), ('kt', 'sinh'), ('sinh', 'tb'), ('tb', 'xem'), ('xem', 'khoa'), ('khoa', 'e2')],
        cot=7)

    bpmn('bpmn-qt02-dat-lich', ['Bệnh nhân', 'Lễ tân', 'Hệ thống'], [
        ('s', 'bd', 0, 0, 'Cần khám'),
        ('kenh', 're_t', 0, 1, 'Tự đặt\ntrên web?'),
        ('chon', 'vc', 0, 2, 'Chọn người khám, chuyên\nkhoa, bác sĩ, khung giờ'),
        ('goi', 'vc', 1, 1, 'Tiếp nhận cuộc gọi /\nkhách tại quầy'),
        ('ho', 'vc', 1, 2, 'Tìm / tạo hồ sơ\nbệnh nhân, đặt lịch hộ'),
        ('ktra', 'vc', 2, 3, 'Kiểm tra khung giờ trống,\nkhông trùng giờ, ≤ 3 lịch'),
        ('hl', 're', 2, 4, 'Hợp lệ?'),
        ('loi', 'vc', 0, 4, 'Nhận thông báo lỗi,\nchọn khung giờ khác'),
        ('tao', 'vc', 2, 5, 'Tạo lượt khám,\ngiữ khung giờ'),
        ('kenh2', 're', 2, 6, 'Lễ tân\nđặt hộ?'),
        ('duyet', 're', 1, 7, 'Lễ tân\nduyệt?'),
        ('tc', 'vc', 0, 7, 'Nhận thông báo\nlịch bị từ chối'),
        ('e1', 'kt', 0, 8, ''),
        ('xn', 'vc', 2, 8, 'Lịch Đã xác nhận,\ngửi thông báo, email'),
        ('nhan', 'vc', 0, 9, 'Nhận mã lịch hẹn;\nhủy / đổi khi cần'),
        ('e', 'kt', 0, 10, ''),
    ], [('s', 'kenh'), ('kenh', 'chon', 'Có'), ('kenh', 'goi', 'Không'), ('goi', 'ho'),
        ('chon', 'ktra', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'),
        ('ho', 'ktra', '', 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;'), ('ktra', 'hl'),
        ('hl', 'loi', 'Không', 'exitX=0.5;exitY=0;entryX=0.5;entryY=1;'), ('loi', 'chon'), ('hl', 'tao', 'Có'),
        ('tao', 'kenh2'), ('kenh2', 'xn', 'Có'),
        ('kenh2', 'duyet', 'Không (chờ xác nhận)', 'exitX=0.5;exitY=0;entryX=0;entryY=0.5;'),
        ('duyet', 'xn', 'Đồng ý', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'),
        ('duyet', 'tc', 'Từ chối'), ('tc', 'e1'),
        ('xn', 'nhan', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'), ('nhan', 'e')], cot=11)

    bpmn('bpmn-qt03-tiep-don', ['Bệnh nhân', 'Lễ tân', 'Hệ thống'], [
        ('s', 'bd', 0, 0, 'Đến quầy\ntiếp đón'),
        ('tra', 'vc', 1, 1, 'Tra cứu lịch hẹn theo mã,\nSĐT; đối chiếu giấy tờ'),
        ('xn', 're', 1, 2, 'Có lịch đã\nxác nhận hôm nay?'),
        ('vl', 'vc', 1, 3, 'Đặt lịch vãng lai vào\nkhung giờ trống hôm nay'),
        ('the', 're', 1, 4, 'Có thẻ\nBHYT?'),
        ('bhyt', 'vc', 2, 4, 'Giám định thẻ: hạn thẻ,\nhọ tên, ngày sinh, mức hưởng'),
        ('ci', 'vc', 1, 5, 'Check-in, ghi nhận\nkết quả thẻ BHYT'),
        ('so', 'vc', 2, 6, 'Cấp số thứ tự, xếp hàng\nchờ, tạo tóm tắt tiền sử'),
        ('cho', 'vc', 0, 7, 'Theo dõi số thứ tự,\nthời gian chờ dự kiến'),
        ('e', 'kt', 0, 8, ''),
    ], [('s', 'tra'), ('tra', 'xn'), ('xn', 'vl', 'Không'),
        ('xn', 'the', 'Có', 'exitX=0.5;exitY=0;entryX=0.5;entryY=0;'), ('vl', 'the'),
        ('the', 'bhyt', 'Có', 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;'), ('bhyt', 'ci', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'), ('the', 'ci', 'Không'),
        ('ci', 'so', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'),
        ('so', 'cho', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'), ('cho', 'e')], cot=9)

    bpmn('bpmn-qt04-kham-cls', ['Bệnh nhân', 'Bác sĩ', 'Hệ thống', 'Bác sĩ cận lâm sàng'], [
        ('s', 'bd', 2, 0, 'Bệnh nhân trong\nhàng chờ'),
        ('goi', 'vc', 1, 1, 'Gọi khám\ntừ hàng chờ'),
        ('kham', 'vc', 1, 2, 'Ghi sinh hiệu, triệu\nchứng, chẩn đoán sơ bộ'),
        ('can', 're', 1, 3, 'Cần cận\nlâm sàng?'),
        ('cd', 'vc', 1, 4, 'Chỉ định dịch vụ\ncận lâm sàng'),
        ('hc', 'vc', 2, 5, 'Phiếu vào hàng chờ phòng\nCLS, gợi ý thứ tự, tuyến đi'),
        ('di', 'vc', 0, 6, 'Đến phòng CLS\ntheo tuyến đi'),
        ('th', 'vc', 3, 6, 'Gọi bệnh nhân,\nthực hiện dịch vụ'),
        ('kq', 'vc', 3, 7, 'Nhập, trả kết quả\n(chỉ số, ảnh, PDF)'),
        ('du', 're', 2, 8, 'Đủ kết\nquả?'),
        ('dau', 'vc', 2, 9, 'Đưa bệnh nhân lên\nđầu hàng chờ bác sĩ'),
        ('xem', 'vc', 1, 9, 'Gọi lại, xác nhận kết\nquả, chọn mã ICD-10'),
        ('don', 'vc', 1, 10, 'Kê đơn thuốc\n(cảnh báo dị ứng)'),
        ('ht', 'vc', 1, 11, 'Hoàn tất\nhồ sơ bệnh án'),
        ('hd', 'vc', 2, 11, 'Khóa hồ sơ, lập hóa\nđơn, báo kết quả'),
        ('e', 'kt', 2, 12, ''),
    ], [('s', 'goi', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'), ('goi', 'kham'), ('kham', 'can'),
        ('can', 'cd', 'Có'), ('can', 'don', 'Không', 'exitX=0.5;exitY=0;entryX=0.5;entryY=0;'),
        ('cd', 'hc', '', 'exitX=0.5;exitY=1;entryX=0;entryY=0.5;'),
        ('hc', 'di', '', 'exitX=0.5;exitY=0;entryX=0;entryY=0.5;'),
        ('di', 'th', '', 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;'), ('th', 'kq'),
        ('kq', 'du', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'),
        ('du', 'di', 'Chưa', 'exitX=0.5;exitY=0;entryX=1;entryY=0.5;'), ('du', 'dau', 'Đủ'),
        ('dau', 'xem'), ('xem', 'don'), ('don', 'ht'), ('ht', 'hd'), ('hd', 'e')], cot=13, cao_lan=160)

    bpmn('bpmn-qt05-thanh-toan', ['Bệnh nhân', 'Lễ tân / Thu ngân', 'Hệ thống', 'Cổng thanh toán'], [
        ('s', 'bd', 2, 0, 'Bác sĩ hoàn tất\nlượt khám'),
        ('lap', 'vc', 2, 1, 'Lập hóa đơn: phí khám,\nCLS, thuốc trừ phần BHYT'),
        ('den', 'vc', 0, 2, 'Đến quầy thu ngân hoặc\nmở Hóa đơn của tôi'),
        ('tu', 're_t', 0, 3, 'Tự thanh\ntoán online?'),
        ('tra', 'vc', 1, 3, 'Tra hóa đơn,\nchọn hình thức'),
        ('ht', 're_t', 1, 4, 'Hình thức?'),
        ('tm', 'vc', 1, 5, 'Thu tiền mặt / xác nhận\nchuyển khoản'),
        ('tao', 'vc', 2, 6, 'Tạo giao dịch MoMo /\nVNPay, hiển thị mã QR'),
        ('cong', 'vc', 3, 7, 'Xử lý thanh toán,\nbáo kết quả (IPN)'),
        ('ghi', 'vc', 2, 8, 'Ghi nhận Đã thanh toán,\nin hóa đơn'),
        ('moi', 'vc', 2, 9, 'Sau 2 giờ gửi\nlời mời đánh giá'),
        ('e', 'kt', 2, 10, ''),
    ], [('s', 'lap'), ('lap', 'den', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'), ('den', 'tu'),
        ('tu', 'tra', 'Không'), ('tu', 'tao', 'Có', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'), ('tra', 'ht'),
        ('ht', 'tm', 'Tiền mặt, CK'), ('ht', 'tao', 'Ví điện tử', 'exitX=0.5;exitY=1;entryX=0;entryY=0.5;'),
        ('tao', 'cong', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'),
        ('cong', 'ghi', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'),
        ('tm', 'ghi', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'), ('ghi', 'moi'), ('moi', 'e')], cot=11)


# ---------------------------------------------------------------- Use case
K_ACTOR = 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;'
K_UC = 'ellipse;whiteSpace=wrap;html=1;fillColor=#ffffff;'
K_BIEN = 'rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fillColor=none;'
K_LIENKET = 'endArrow=none;'
K_INC = 'endArrow=open;dashed=1;endSize=10;'


def usecase(ten, tieu_de, trai, phai, uc, lien, quan_he, duoi=()):
    """uc: (khóa, tên, cột, hàng) – tự đặt vị trí để đường nối không cắt qua use case khác."""
    sd = SoDo(ten)
    cot_uc = max(c for _, _, c, _ in uc) + 1
    hang = max(r for _, _, _, r in uc) + 1
    w_uc, h_uc, kc_x, kc_y = 210, 64, 260, 96
    x0, y0 = 230, 60
    rong = cot_uc * kc_x + 10
    cao = hang * kc_y + 60
    sd.hop(x0 - 25, 10, rong, cao, tieu_de, K_BIEN)
    ma = {}
    for k, t, c, r in uc:
        ma[k] = sd.hop(x0 + c * kc_x, y0 + r * kc_y, w_uc, h_uc, t, K_UC)

    def dat(ds, x):
        if not ds:
            return
        buoc = cao / (len(ds) + 1)
        for i, (k, t) in enumerate(ds):
            ma[k] = sd.hop(x, 10 + buoc * (i + 1) - 35, 34, 64, t, K_ACTOR)
    dat(trai, 80)
    dat(phai, x0 + rong + 50)
    for i, (k, t) in enumerate(duoi):
        ma[k] = sd.hop(x0 + rong * (i + 0.5) / len(duoi), cao + 60, 34, 64, t, K_ACTOR)
    for a, b in lien:
        sd.noi(ma[a], ma[b], '', K_LIENKET)
    for a, b, loai in quan_he:
        sd.noi(ma[a], ma[b], f'«{loai}»', K_INC)
    sd.luu()


def cac_usecase():
    usecase('uc-danh-muc', 'Quản lý danh mục và cấu hình', [('qt', 'Quản trị viên')], [], [
        ('ck', 'UC3.1 Quản lý chuyên khoa', 0, 0), ('bs', 'UC3.2 Quản lý bác sĩ', 0, 1),
        ('dv', 'UC3.3 Quản lý dịch vụ khám, CLS', 0, 2), ('th', 'UC3.4 Quản lý thuốc', 0, 3),
        ('ph', 'UC3.5 Quản lý phòng', 0, 4), ('cs', 'UC3.6 Quản lý mẫu chỉ số XN', 0, 5),
        ('icd', 'UC3.7 Quản lý danh mục ICD-10', 0, 6), ('mb', 'UC3.8 Quản lý sơ đồ mặt bằng', 0, 7),
        ('ch', 'UC3.9 Cấu hình hệ thống', 0, 8), ('tk', 'UC2.1 Quản lý tài khoản nhân viên', 1, 1),
    ], [('qt', k) for k in ('ck', 'bs', 'dv', 'th', 'ph', 'cs', 'icd', 'mb', 'ch')], [('bs', 'tk', 'include')])

    usecase('uc-lich-lam-viec', 'Quản lý lịch làm việc', [('qt', 'Quản trị viên')],
            [('bs', 'Bác sĩ'), ('lt', 'Lễ tân')], [
        ('tao', 'UC4.1 Tạo ca làm việc', 0, 0), ('dk', 'UC4.2 Đăng ký ca làm việc', 2, 0),
        ('duyet', 'UC4.3 Duyệt đăng ký ca', 0, 1), ('khoa', 'UC4.4 Khóa, mở khung giờ', 1, 2),
        ('xem', 'UC4.5 Xem lịch làm việc', 1, 3), ('doi', 'Xin nghỉ / đổi ca', 2, 4),
        ('tb', 'UC15.1 Gửi thông báo', 1, 1),
    ], [('qt', 'tao'), ('qt', 'duyet'), ('qt', 'khoa'), ('qt', 'xem'), ('bs', 'dk'), ('bs', 'khoa'), ('bs', 'xem'),
        ('bs', 'doi'), ('lt', 'xem')],
        [('dk', 'tb', 'include'), ('duyet', 'tb', 'include'), ('khoa', 'tb', 'include')])

    usecase('uc-dat-lich', 'Quản lý đặt lịch khám', [('bn', 'Bệnh nhân')], [('lt', 'Lễ tân')], [
        ('trong', 'UC5.3 Xem lịch trống', 1, 2), ('dat', 'UC6.1 Đặt lịch khám', 0, 1),
        ('cho', 'UC6.5 Đăng ký danh sách chờ', 0, 0), ('ql', 'UC6.2 Xem, quản lý lịch hẹn', 0, 3),
        ('huy', 'UC6.3 Hủy lịch hẹn', 1, 3), ('doi', 'UC6.4 Đổi lịch hẹn', 1, 4),
        ('theo', 'UC6.8 Theo dõi lượt khám hôm nay', 0, 5), ('tra', 'UC7.1 Tra cứu lịch hẹn', 2, 0),
        ('ho', 'UC7.3 Đặt lịch hộ bệnh nhân', 2, 2), ('duyet', 'UC7.2 Duyệt lịch hẹn', 2, 1), ('ci', 'UC7.5 Check-in tại quầy', 2, 3),
        ('bhyt', 'UC7.6 Kiểm tra thẻ BHYT', 2, 4), ('vang', 'UC7.7 Đánh dấu vắng mặt', 2, 5),
        ('tuyen', 'UC6.9 Xem tuyến đi, chỉ đường', 1, 5),
    ], [('bn', 'dat'), ('bn', 'ql'), ('bn', 'theo'), ('lt', 'tra'), ('lt', 'duyet'), ('lt', 'ho'), ('lt', 'ci'),
        ('lt', 'vang')],
        [('dat', 'trong', 'include'), ('cho', 'dat', 'extend'), ('huy', 'ql', 'extend'), ('doi', 'ql', 'extend'),
         ('ho', 'trong', 'include'), ('bhyt', 'ci', 'extend'), ('tuyen', 'theo', 'extend')])

    usecase('uc-thanh-toan', 'Thanh toán và hoàn tiền', [('bn', 'Bệnh nhân'), ('lt', 'Lễ tân')],
            [('qt', 'Quản trị viên'), ('tt', 'Cổng thanh toán')], [
        ('xem', 'UC10.1 Xem hóa đơn của tôi', 0, 0), ('thu', 'UC10.2 Thanh toán hóa đơn', 1, 1),
        ('tructuyen', 'UC10.3 Thanh toán MoMo, VNPay', 1, 0), ('huy', 'UC10.4 Hủy, lập hóa đơn thay thế', 2, 2),
        ('bhyt', 'UC10.5 Xác minh BHYT sau thu', 1, 2), ('hoan', 'UC10.6 Lập, chi phiếu hoàn tiền', 1, 3),
    ], [('bn', 'xem'), ('lt', 'thu'), ('lt', 'bhyt'), ('lt', 'hoan'), ('qt', 'huy'),
        ('tt', 'tructuyen')],
        [('tructuyen', 'xem', 'extend'), ('tructuyen', 'thu', 'extend'), ('hoan', 'bhyt', 'extend'), ('hoan', 'huy', 'extend')])

    usecase('uc-kham-benh', 'Quản lý khám bệnh và hồ sơ bệnh án', [('bs', 'Bác sĩ'), ('bn', 'Bệnh nhân')],
            [('cls', 'Bác sĩ cận lâm sàng')], [
        ('goi', 'UC8.1 Xem hàng chờ, gọi khám', 0, 0), ('kham', 'UC8.2 Khám, ghi hồ sơ bệnh án', 1, 1),
        ('ts', 'UC8.4 Xem lịch sử, tóm tắt tiền sử', 2, 2),
        ('cd', 'UC8.5 Chỉ định cận lâm sàng', 1, 0), ('don', 'UC8.8 Kê đơn thuốc', 2, 1),
        ('xkq', 'UC8.7 Xem kết quả CLS', 1, 2), ('tn', 'UC9.1 Tiếp nhận phiếu chỉ định', 2, 3),
        ('nhap', 'UC9.2-9.4 Nhập kết quả CLS', 2, 4), ('tra', 'UC9.5 Trả kết quả', 2, 5),
        ('hs', 'UC11.1 Xem hồ sơ bệnh án', 0, 4), ('kqbn', 'UC11.2 Xem kết quả CLS', 0, 5),
    ], [('bs', 'goi'), ('bs', 'kham'), ('bn', 'hs'), ('cls', 'tn'), ('cls', 'nhap'), ('cls', 'tra')],
        [('kham', 'ts', 'include'), ('cd', 'kham', 'extend'), ('don', 'kham', 'extend'),
         ('xkq', 'kham', 'extend'), ('kqbn', 'hs', 'extend')])

    usecase('uc-thong-ke', 'Thống kê báo cáo', [('qt', 'Quản trị viên')], [('llm', 'Dịch vụ LLM')], [
        ('dash', 'UC13.1 Xem dashboard tổng quan', 0, 0), ('tk', 'UC13.2 Thống kê, xuất báo cáo', 0, 1),
        ('dg', 'UC13.3 Xem báo cáo phân tích đánh giá', 0, 2), ('pt', 'UC15.8 Phân tích đánh giá của BN', 1, 2),
        ('nk', 'UC2.3 Xem nhật ký truy cập hồ sơ', 0, 3), ('gy', 'UC12.3 Xử lý góp ý, khiếu nại', 0, 4),
    ], [('qt', 'dash'), ('qt', 'tk'), ('qt', 'dg'), ('qt', 'nk'), ('qt', 'gy'), ('llm', 'pt')],
        [('dg', 'pt', 'include')])

    usecase('uc-tro-ly-ai', 'Trợ lý AI', [('bn', 'Bệnh nhân')],
            [('qt', 'Quản trị viên'), ('llm', 'Dịch vụ LLM')], [
        ('hoi', 'UC14.1 Hỏi đáp với chatbot', 0, 0), ('tv', 'UC14.2 Tư vấn sức khỏe sau khám', 1, 2),
        ('kt', 'UC14.3 Quản lý dữ liệu tri thức', 1, 1), ('hs', 'UC11.1 Xem hồ sơ bệnh án', 0, 2),
        ('tc', 'UC14.4 Tra cứu lịch, giá, hóa đơn', 1, 0),
    ], [('bn', 'hoi'), ('bn', 'hs'), ('qt', 'kt'), ('llm', 'hoi'), ('llm', 'tv')],
        [('tv', 'hs', 'extend'), ('tc', 'hoi', 'extend')])


# ---------------------------------------------------------------- Kiến trúc
K_NHOM = ('rounded=1;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fillColor=#f5f5f5;strokeColor=#666666;'
          'dashed=1;arcSize=4;')
K_TP = 'shape=component;align=left;spacingLeft=36;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;'
K_DV = 'shape=component;align=left;spacingLeft=36;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;'
K_NGOAI = 'shape=component;align=left;spacingLeft=36;whiteSpace=wrap;html=1;fillColor=#ffe6cc;strokeColor=#d79b00;'
K_CSDL = 'shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;fillColor=#fff2cc;strokeColor=#d6b656;'
K_NODE = ('shape=cube;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;darkOpacity=0.05;darkOpacity2=0.1;'
          'size=12;verticalAlign=top;align=left;spacingLeft=8;fillColor=#ffffff;')
K_DUNG = 'edgeStyle=orthogonalEdgeStyle;endArrow=open;dashed=1;endSize=10;'


def kien_truc_soa():
    sd = SoDo('kien-truc-soa')
    sd.hop(10, 10, 1240, 120, 'Tầng trình bày (Client)', K_NHOM)
    web = sd.hop(150, 50, 300, 60, '«component»\nỨng dụng Web React (máy tính, điện thoại)', K_TP)
    man = sd.hop(800, 50, 300, 60, '«component»\nMàn hình gọi số tại khu chờ', K_TP)
    sd.hop(10, 160, 1240, 90, 'Cổng dịch vụ', K_NHOM)
    ap = sd.hop(330, 190, 600, 50, '«component» Apache HTTP Server: reverse proxy /api, phục vụ giao diện, header bảo mật',
                K_TP)
    g_dv = sd.hop(10, 280, 1240, 330, 'Tầng dịch vụ – Spring Boot REST API (mỗi nhóm controller + service là một dịch vụ)', K_NHOM)
    dvs = ['Xác thực, phân quyền', 'Danh mục, mặt bằng', 'Lịch làm việc', 'Đặt lịch', 'Tiếp đón, hàng chờ',
           'Khám bệnh, hồ sơ', 'Cận lâm sàng', 'Thanh toán, hoàn tiền', 'Thống kê, đánh giá', 'Trợ lý AI',
           'Thông báo (email, SMS)', 'Tác vụ định kỳ']
    ma_dv = []
    for i, t in enumerate(dvs):
        c, r = i % 4, i // 4
        ma_dv.append(sd.hop(40 + c * 300, 320 + r * 95, 270, 64, '«service»\n' + t, K_DV))
    g_dl = sd.hop(10, 640, 600, 140, 'Tầng dữ liệu', K_NHOM)
    db = sd.hop(60, 680, 220, 85, 'MySQL 8.4\n(59 bảng, 18 trigger)', K_CSDL)
    tep = sd.hop(340, 680, 220, 85, 'Kho tệp tải lên\n(ảnh, PDF kết quả)', K_CSDL)
    g_ng = sd.hop(650, 640, 600, 140, 'Dịch vụ bên ngoài', K_NHOM)
    ol = sd.hop(670, 680, 270, 40, 'Ollama: Qwen2.5 7B, bge-m3', K_NGOAI)
    cl = sd.hop(960, 680, 270, 40, 'Claude API (Anthropic)', K_NGOAI)
    pay = sd.hop(670, 730, 270, 40, 'MoMo, VNPay (sandbox)', K_NGOAI)
    mail = sd.hop(960, 730, 270, 40, 'SMTP, SMS, Google Identity', K_NGOAI)
    for c in (web, man):
        sd.noi(c, ap, 'HTTP(S) / JSON', K_DUNG)
    sd.noi(ap, g_dv, 'REST /api/*', K_DUNG)
    sd.noi(g_dv, g_dl, 'JPA / JDBC, đọc ghi tệp', K_DUNG)
    sd.noi(g_dv, g_ng, 'HTTPS API', K_DUNG)
    sd.luu()


def kien_truc_phan_lop():
    sd = SoDo('kien-truc-phan-lop')
    k = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;'
    a = sd.hop(150, 10, 440, 60, 'Client (React) – gửi yêu cầu HTTP kèm Bearer token', k)
    b = sd.hop(150, 110, 440, 60, 'xacthuc: XacThucInterceptor, @CanQuyen – kiểm tra phiên và quyền',
               k.replace('dae8fc', 'f8cecc'))
    c = sd.hop(150, 210, 440, 60, 'api: Controller – nhận yêu cầu, kiểm tra dữ liệu đầu vào', k)
    d = sd.hop(150, 310, 440, 60, 'dichvu: Service – quy tắc nghiệp vụ, giao dịch',
               k.replace('dae8fc', 'd5e8d4'))
    e = sd.hop(60, 410, 290, 60, 'kho: Repository (Spring Data JPA)', k.replace('dae8fc', 'fff2cc'))
    f = sd.hop(390, 410, 290, 60, 'chung/TruyVan: SQL viết tay (JdbcTemplate)', k.replace('dae8fc', 'fff2cc'))
    g = sd.hop(150, 510, 440, 60, 'thucthe: Entity ↔ MySQL (Flyway quản lý cấu trúc)', k.replace('dae8fc', 'e1d5e7'))
    h = sd.hop(650, 310, 240, 60, 'chung: tiện ích (MatKhau, LuuAnh, Ollama, MoMo, VNPay...)',
               k.replace('dae8fc', 'f5f5f5'))
    for x, y in ((a, b), (b, c), (c, d), (d, e), (d, f), (e, g), (f, g)):
        sd.noi(x, y, '', 'endArrow=block;endFill=1;')
    sd.noi(d, h, '', K_DUNG)
    sd.luu()


def trien_khai():
    sd = SoDo('trien-khai')
    sd.hop(10, 10, 220, 110, '«device»\nĐiện thoại / máy tính\nbệnh nhân (trình duyệt)', K_NODE)
    sd.hop(10, 170, 220, 110, '«device»\nMáy tính nhân viên\n(trình duyệt, mạng LAN)', K_NODE)
    cf = sd.hop(290, 20, 180, 100, '«cloud»\nCloudflare Tunnel\n(HTTPS, tên miền)', K_NODE)
    sd.hop(520, 10, 760, 400, '«node» Máy chủ Windows + Docker Desktop (docker compose)', K_NODE)
    web = sd.hop(550, 70, 260, 110, '«container» web\nApache httpd 2.4, cổng 80\nGiao diện React đã build', K_NODE)
    be = sd.hop(990, 70, 260, 110, '«container» backend\nEclipse Temurin JRE 21\nSpring Boot (app.jar) cổng 8080', K_NODE)
    db = sd.hop(990, 260, 260, 110, '«container» db\nMySQL 8.4, volume db_data\n127.0.0.1:3307', K_NODE)
    ol = sd.hop(550, 260, 260, 110, '«container» ollama\nQwen2.5 7B, bge-m3\n(GPU NVIDIA)', K_NODE)
    for x, y, t in ((cf, web, 'HTTP'), (web, be, 'proxy /api'), (be, db, 'JDBC 3306')):
        sd.noi(x, y, t, 'edgeStyle=orthogonalEdgeStyle;endArrow=open;endSize=10;')
    sd.noi(be, ol, 'HTTP 11434', 'endArrow=open;endSize=10;')
    sd.mui_ten(230, 65, 290, 70, 'HTTPS', 'endArrow=open;endSize=10;')
    sd.mui_ten(230, 225, 550, 150, 'HTTP (LAN)', 'endArrow=open;endSize=10;')
    sd.luu()


# ---------------------------------------------------------------- Tuần tự
K_LL = 'shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=0;collapsible=0;size=46;'
K_LL_ACTOR = ('shape=umlLifeline;participant=umlActor;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;size=46;'
              'verticalAlign=bottom;labelPosition=center;verticalLabelPosition=top;')
K_GOI = 'endArrow=block;endFill=1;'
K_TRA = 'endArrow=open;dashed=1;'
K_FRAME = 'shape=umlFrame;whiteSpace=wrap;html=1;width=110;height=26;fillColor=none;'


def tuan_tu(ten, doi_tuong, buoc, khung=()):
    """buoc: (tu, den, nhan, 'goi'|'tra'); tu == den: tự gọi. khung: (bước đầu, bước cuối, nhãn) đánh số từ 1."""
    sd = SoDo(ten)
    kc = 195
    cao = 90 + 44 * len(buoc) + 40
    x = {}
    for i, (k, t, la_actor) in enumerate(doi_tuong):
        x[k] = 40 + i * kc + 70
        sd.hop(40 + i * kc, 30, 140, cao, t, K_LL_ACTOR if la_actor else K_LL)
    for (tu_buoc, den_buoc, nhan) in khung:
        y1 = 100 + 44 * tu_buoc - 30
        y2 = 100 + 44 * den_buoc + 14
        sd.hop(20, y1, len(doi_tuong) * kc, y2 - y1, nhan, K_FRAME)
    for j, (a, b, nhan, loai) in enumerate(buoc):
        y = 100 + 44 * (j + 1)
        if a == b:
            i = sd._id()
            sd.o.append(f'<mxCell id="{i}" value="{escape(nhan)}" style="html=1;align=left;spacingLeft=2;'
                        f'endArrow=block;endFill=1;rounded=0;{FONT}" edge="1" parent="1"><mxGeometry relative="1" '
                        f'as="geometry"><mxPoint x="{x[a]}" y="{y - 12}" as="sourcePoint"/>'
                        f'<mxPoint x="{x[a]}" y="{y + 10}" as="targetPoint"/><Array as="points">'
                        f'<mxPoint x="{x[a] + 30}" y="{y - 12}"/><mxPoint x="{x[a] + 30}" y="{y + 10}"/></Array>'
                        f'</mxGeometry></mxCell>')
        else:
            sd.mui_ten(x[a], y, x[b], y, nhan, K_GOI if loai == 'goi' else K_TRA)
    sd.luu()


def cac_tuan_tu():
    tuan_tu('tt-dat-lich', [('bn', 'Bệnh nhân', True), ('ui', 'Giao diện\nDatLich', False),
                            ('ct', 'DatLich\nController', False), ('sv', 'DatLich\nService', False),
                            ('db', 'CSDL MySQL', False), ('tb', 'ThongBao\nService', False)], [
        ('bn', 'ui', 'Chọn chuyên khoa, bác sĩ, ngày', 'goi'),
        ('ui', 'ct', 'GET lịch trống', 'goi'),
        ('ct', 'sv', 'lichTrong()', 'goi'),
        ('sv', 'db', 'SELECT KhungGio TRONG', 'goi'),
        ('db', 'sv', 'danh sách khung giờ', 'tra'),
        ('ct', 'ui', 'khung giờ trống', 'tra'),
        ('bn', 'ui', 'Chọn khung giờ, xác nhận', 'goi'),
        ('ui', 'ct', 'POST đặt lịch', 'goi'),
        ('ct', 'sv', 'datLich(nguoiDung, yeuCau)', 'goi'),
        ('sv', 'db', 'Khóa dòng khung giờ (FOR UPDATE)', 'goi'),
        ('sv', 'sv', 'Kiểm tra trùng giờ, số lịch', 'goi'),
        ('sv', 'db', 'INSERT LuotKham (Chờ xác nhận)', 'goi'),
        ('sv', 'tb', 'báo lễ tân duyệt', 'goi'),
        ('sv', 'ct', 'mã lịch hẹn', 'tra'),
        ('ct', 'ui', '200 OK / 400 lỗi nghiệp vụ', 'tra'),
        ('ui', 'bn', 'Hiển thị kết quả', 'tra'),
    ], [(12, 14, 'alt [hợp lệ]')])

    tuan_tu('tt-kham-benh', [('bs', 'Bác sĩ', True), ('ui', 'Giao diện\nKhamBenh', False),
                             ('ct', 'KhamBenh\nController', False), ('sv', 'KhamBenh\nService', False),
                             ('cb', 'CanhBao\nThuoc', False), ('db', 'CSDL MySQL', False)], [
        ('bs', 'ui', 'Gọi bệnh nhân tiếp theo', 'goi'),
        ('ui', 'ct', 'POST gọi khám', 'goi'),
        ('ct', 'sv', 'goiKham()', 'goi'),
        ('sv', 'db', 'LuotKham = DANG_KHAM', 'goi'),
        ('sv', 'ct', 'hồ sơ, lịch sử, tóm tắt tiền sử', 'tra'),
        ('bs', 'ui', 'Nhập sinh hiệu, ICD-10, chọn thuốc', 'goi'),
        ('ui', 'ct', 'POST kiểm tra đơn', 'goi'),
        ('ct', 'sv', 'kiemTraDon()', 'goi'),
        ('sv', 'cb', 'kiểm tra dị ứng, trùng hoạt chất', 'goi'),
        ('cb', 'sv', 'danh sách cảnh báo', 'tra'),
        ('ct', 'ui', 'cảnh báo (mức CAO cần lý do)', 'tra'),
        ('bs', 'ui', 'Lưu hồ sơ và đơn thuốc', 'goi'),
        ('ui', 'ct', 'PUT hồ sơ bệnh án', 'goi'),
        ('ct', 'sv', 'luuHoSo()', 'goi'),
        ('sv', 'db', 'UPDATE HoSoBenhAn, INSERT DonThuoc', 'goi'),
        ('bs', 'ui', 'Hoàn tất lượt khám', 'goi'),
        ('ui', 'ct', 'POST hoàn tất', 'goi'),
        ('ct', 'sv', 'hoanTat()', 'goi'),
        ('sv', 'db', 'HSBA = HOAN_TAT, lập HoaDon', 'goi'),
        ('ct', 'ui', 'kết quả', 'tra'),
    ])

    tuan_tu('tt-tro-ly-ai', [('bn', 'Bệnh nhân', True), ('ui', 'Giao diện\nTroLy', False),
                             ('ct', 'TroLy\nController', False), ('sv', 'TroLySucKhoe\nService', False),
                             ('kt', 'Kho kiến thức\n(bge-m3)', False), ('llm', 'Ollama\nQwen2.5 7B', False),
                             ('db', 'CSDL MySQL', False)], [
        ('bn', 'ui', 'Nhập câu hỏi', 'goi'),
        ('ui', 'ct', 'POST câu hỏi', 'goi'),
        ('ct', 'sv', 'gui(nguoiDung, cauHoi)', 'goi'),
        ('sv', 'db', 'Lưu câu hỏi (TinNhan)', 'goi'),
        ('sv', 'sv', 'Che thông tin định danh', 'goi'),
        ('sv', 'sv', 'Luật: dấu hiệu cấp cứu, chuyên khoa', 'goi'),
        ('sv', 'kt', 'Tạo vector câu hỏi, tìm đoạn gần nhất', 'goi'),
        ('kt', 'sv', 'các đoạn kiến thức liên quan', 'tra'),
        ('sv', 'llm', 'hướng dẫn + tài liệu + câu hỏi', 'goi'),
        ('llm', 'sv', 'câu trả lời', 'tra'),
        ('sv', 'sv', 'Thêm lưu ý tham khảo', 'goi'),
        ('sv', 'db', 'Lưu câu trả lời', 'goi'),
        ('ct', 'ui', 'câu trả lời + nguồn tham khảo', 'tra'),
        ('ui', 'bn', 'Hiển thị', 'tra'),
    ], [(9, 10, 'alt [có căn cứ]')])

    tuan_tu('tt-chi-dinh-cls', [('bs', 'Bác sĩ', True), ('ct', 'KhamBenh\nController', False),
                                ('sv', 'KhamBenh\nService', False), ('bh', 'BaoHiemYTe', False),
                                ('lt', 'LoTrinhCls\nService', False), ('tu', 'ToiUu\nTuyenDi', False),
                                ('db', 'CSDL MySQL', False)], [
        ('bs', 'ct', 'POST /kham/{maLK}/chi-dinh', 'goi'),
        ('ct', 'sv', 'chiDinh(maLK, dsMaDV)', 'goi'),
        ('sv', 'db', 'Kiểm tra Đang khám, chưa kê đơn', 'goi'),
        ('sv', 'sv', 'Có chẩn đoán sơ bộ, không trùng dịch vụ', 'goi'),
        ('sv', 'bh', 'chiTra(mức hưởng, giá BHYT)', 'goi'),
        ('bh', 'sv', 'phần BHYT chi trả', 'tra'),
        ('sv', 'db', 'INSERT PhieuChiDinh (Chờ thực hiện)', 'goi'),
        ('sv', 'db', 'LuotKham = CHO_CLS', 'goi'),
        ('sv', 'lt', 'sapXep(maLK)', 'goi'),
        ('lt', 'db', 'hàng chờ các phòng, sơ đồ mặt bằng', 'goi'),
        ('lt', 'lt', 'Dijkstra: thời gian đi giữa các phòng', 'goi'),
        ('lt', 'tu', 'tốt nhất(phòng, ràng buộc)', 'goi'),
        ('tu', 'tu', 'Vét cạn có cắt nhánh / tham lam', 'goi'),
        ('tu', 'lt', 'thứ tự phòng, thời gian chờ', 'tra'),
        ('lt', 'db', 'UPDATE ThuTuGoiY', 'goi'),
        ('lt', 'sv', 'lộ trình gợi ý', 'tra'),
        ('sv', 'db', 'Thông báo cho bệnh nhân', 'goi'),
        ('ct', 'bs', 'danh sách phiếu', 'tra'),
    ])

    tuan_tu('tt-tra-ket-qua-cls', [('kt', 'Bác sĩ CLS', True), ('ct', 'CanLamSang\nController', False),
                                   ('sv', 'CanLamSang\nService', False), ('db', 'CSDL MySQL', False),
                                   ('tb', 'ThongBao\nService', False)], [
        ('kt', 'ct', 'POST /cls/phieu/{maPCD}/bat-dau', 'goi'),
        ('ct', 'sv', 'batDau()', 'goi'),
        ('sv', 'db', 'Phiếu thuộc phòng phụ trách?', 'goi'),
        ('sv', 'db', 'PhieuChiDinh = DANG_THUC_HIEN', 'goi'),
        ('kt', 'ct', 'POST kết quả (chỉ số, kết luận)', 'goi'),
        ('ct', 'sv', 'traKetQua()', 'goi'),
        ('sv', 'sv', 'So chỉ số với khoảng tham chiếu', 'goi'),
        ('sv', 'db', 'INSERT KetQuaCLS, KetQuaChiSo', 'goi'),
        ('sv', 'db', 'PhieuChiDinh = CO_KET_QUA', 'goi'),
        ('sv', 'db', 'INSERT GuiKetQuaCLS', 'goi'),
        ('sv', 'tb', 'báo bác sĩ chỉ định', 'goi'),
        ('sv', 'db', 'LuotKham = DA_CO_KET_QUA', 'goi'),
        ('sv', 'tb', 'báo bệnh nhân quay lại phòng khám', 'goi'),
        ('ct', 'kt', 'kết quả đã trả', 'tra'),
    ], [(12, 13, 'alt [hết phiếu]')])

    tuan_tu('tt-thanh-toan-vnpay', [('bn', 'Bệnh nhân', True), ('ui', 'Giao diện\nHóa đơn', False),
                                    ('ct', 'ThanhToan\nController', False), ('sv', 'ThanhToanVNPay\nService', False),
                                    ('db', 'CSDL MySQL', False), ('vp', 'Cổng VNPay', False)], [
        ('bn', 'ui', 'Chọn ngân hàng, Thanh toán', 'goi'),
        ('ui', 'ct', 'POST /cua-toi/{maHD}/vnpay', 'goi'),
        ('ct', 'sv', 'taoThanhToan()', 'goi'),
        ('sv', 'db', 'Lấy số tiền còn phải thu', 'goi'),
        ('sv', 'db', 'INSERT GiaoDichVNPay', 'goi'),
        ('sv', 'sv', 'Ký URL bằng HMAC-SHA512', 'goi'),
        ('ct', 'ui', 'URL trang thanh toán', 'tra'),
        ('ui', 'vp', 'Chuyển sang VNPay', 'goi'),
        ('bn', 'vp', 'Nhập thẻ, xác nhận OTP', 'goi'),
        ('vp', 'ct', 'IPN (server-server)', 'goi'),
        ('ct', 'sv', 'xuLyIpn()', 'goi'),
        ('sv', 'sv', 'Kiểm chữ ký, số tiền', 'goi'),
        ('sv', 'db', 'Khóa giao dịch, HoaDon = DA_THANH_TOAN', 'goi'),
        ('sv', 'vp', 'RspCode 00', 'tra'),
        ('vp', 'ui', 'Quay về trang kết quả', 'tra'),
        ('ui', 'ct', 'POST /vnpay/ket-qua', 'goi'),
        ('ct', 'sv', 'xuLyKetQua(): querydr', 'goi'),
        ('ct', 'ui', 'Đã thanh toán', 'tra'),
    ], [(12, 13, 'alt [hợp lệ]')])

    tuan_tu('tt-tao-ca', [('qt', 'Quản trị viên', True), ('ui', 'Giao diện\nLịch làm việc', False),
                          ('ct', 'LichLamViec\nController', False), ('sv', 'LichLamViec\nService', False),
                          ('db', 'CSDL MySQL', False), ('tb', 'ThongBao\nService', False)], [
        ('qt', 'ui', 'Chọn bác sĩ, phòng, khoảng ngày, buổi', 'goi'),
        ('ui', 'ct', 'POST /lich-lam-viec/ca', 'goi'),
        ('ct', 'sv', 'taoCa(yeuCau)', 'goi'),
        ('sv', 'sv', 'Kiểm tra ngày, buổi, thời lượng', 'goi'),
        ('sv', 'db', 'Khóa dòng bác sĩ', 'goi'),
        ('sv', 'db', 'Kiểm tra trùng ca bác sĩ, phòng', 'goi'),
        ('sv', 'db', 'INSERT CaLamViec', 'goi'),
        ('sv', 'db', 'INSERT KhungGio theo thời lượng', 'goi'),
        ('sv', 'tb', 'Báo lịch mới cho bác sĩ', 'goi'),
        ('sv', 'ct', 'số ca tạo, ngày bị bỏ qua', 'tra'),
        ('ct', 'ui', '200 OK / 400 lỗi nghiệp vụ', 'tra'),
        ('ui', 'qt', 'Hiển thị kết quả', 'tra'),
    ], [(6, 8, 'loop [mỗi ngày, buổi hợp lệ]')])

    tuan_tu('tt-thong-ke', [('qt', 'Quản trị viên', True), ('ui', 'Giao diện\nThống kê', False),
                            ('ic', 'XacThuc\nInterceptor', False), ('ct', 'ThongKe\nController', False),
                            ('sv', 'ThongKe\nService', False), ('db', 'CSDL MySQL', False)], [
        ('qt', 'ui', 'Chọn loại, khoảng thời gian', 'goi'),
        ('ui', 'ic', 'GET /thong-ke/{loai}', 'goi'),
        ('ic', 'ic', 'Kiểm tra quyền THONG_KE.XEM', 'goi'),
        ('ic', 'ct', 'Chuyển tiếp', 'goi'),
        ('ct', 'sv', 'thongKe(loai, tu, den)', 'goi'),
        ('sv', 'sv', 'Kiểm tra khoảng ngày ≤ 366', 'goi'),
        ('sv', 'db', 'SELECT tổng hợp theo ngày, khoa', 'goi'),
        ('db', 'sv', 'Số liệu', 'tra'),
        ('ct', 'ui', 'JSON số liệu', 'tra'),
        ('ui', 'qt', 'Biểu đồ, bảng số liệu', 'tra'),
        ('qt', 'ui', 'Xuất CSV', 'goi'),
        ('ui', 'qt', 'Tệp CSV', 'tra'),
    ])

    tuan_tu('tt-xac-thuc', [('nd', 'Người dùng', True), ('ui', 'Giao diện', False),
                            ('ic', 'XacThuc\nInterceptor', False), ('ct', 'Controller', False),
                            ('sv', 'Service', False), ('db', 'CSDL MySQL', False)], [
        ('nd', 'ui', 'Nhập email/SĐT, mật khẩu', 'goi'),
        ('ui', 'ct', 'POST /auth/dang-nhap', 'goi'),
        ('ct', 'sv', 'dangNhap()', 'goi'),
        ('sv', 'db', 'Tìm tài khoản, kiểm tra khóa', 'goi'),
        ('sv', 'sv', 'So mật khẩu PBKDF2-SHA256', 'goi'),
        ('sv', 'db', 'INSERT PhienDangNhap (SHA-256 token)', 'goi'),
        ('ct', 'ui', 'token, vai trò, danh sách quyền', 'tra'),
        ('nd', 'ui', 'Mở chức năng', 'goi'),
        ('ui', 'ic', 'Yêu cầu kèm Bearer token', 'goi'),
        ('ic', 'db', 'Tra phiên theo SHA-256(token)', 'goi'),
        ('ic', 'ic', 'Quyền vai trò trừ quyền bị bớt', 'goi'),
        ('ic', 'ct', 'Chuyển tiếp nếu đủ @CanQuyen', 'goi'),
        ('ct', 'sv', 'Xử lý nghiệp vụ', 'goi'),
        ('ct', 'ui', '200 / 401 / 403', 'tra'),
    ], [(5, 6, 'alt [đúng mật khẩu]')])


# ---------------------------------------------------------------- Sơ đồ trạng thái
K_TT = 'rounded=1;arcSize=30;whiteSpace=wrap;html=1;fillColor=#ffffff;'
K_DAU = 'ellipse;fillColor=#000000;strokeColor=#000000;'
K_CUOI = 'ellipse;shape=doubleEllipse;fillColor=#000000;strokeColor=#000000;'


def trang_thai_luot_kham():
    """Vòng đời lượt khám theo trigger trg_LuotKham_bu (V3__trigger.sql)."""
    sd = SoDo('trang-thai-luot-kham')
    w, h = 150, 50
    o = {k: sd.hop(x, y, w, h, t, K_TT) for k, t, x, y in [
        ('cxn', 'Chờ xác nhận', 120, 40), ('dxn', 'Đã xác nhận', 120, 200), ('ci', 'Đã check-in', 120, 360),
        ('dk', 'Đang khám', 420, 360), ('cls', 'Chờ cận lâm sàng', 720, 360), ('kq', 'Đã có kết quả', 720, 200),
        ('ht', 'Hoàn thành', 420, 520), ('huy', 'Đã hủy', 420, 40), ('vm', 'Vắng mặt', 420, 200)]}
    dau = sd.hop(30, 130, 30, 30, '', K_DAU)
    cuoi = [sd.hop(x, y, 30, 30, '', K_CUOI) for x, y in ((480, 640), (660, 50), (660, 210))]
    k = 'endArrow=block;endFill=1;'
    for a, b, nhan in [
        (dau, o['cxn'], 'đặt trên web'), (dau, o['dxn'], 'lễ tân đặt hộ'), (o['cxn'], o['dxn'], 'lễ tân duyệt'),
        (o['cxn'], o['huy'], 'từ chối / hủy / quá giờ'), (o['dxn'], o['huy'], 'hủy'),
        (o['dxn'], o['vm'], 'quá giờ 30 phút'), (o['dxn'], o['ci'], 'check-in'), (o['ci'], o['dk'], 'bác sĩ gọi'),
        (o['dk'], o['cls'], 'chỉ định CLS'), (o['cls'], o['kq'], 'đủ kết quả'), (o['kq'], o['dk'], 'gọi lại'),
        (o['dk'], o['ht'], 'hoàn tất'), (o['ht'], cuoi[0], ''), (o['huy'], cuoi[1], ''), (o['vm'], cuoi[2], '')]:
        sd.noi(a, b, nhan, k)
    sd.luu()



# ---------------------------------------------------------------- Phân cấp tác nhân (use case tổng quát: so_do_tong_quat.py)
def phan_cap_tac_nhan():
    sd = SoDo('uc-phan-cap-tac-nhan')
    k = 'endArrow=block;endFill=0;endSize=14;'
    kh = sd.hop(150, 10, 34, 64, 'Khách', K_ACTOR)
    nd = sd.hop(520, 10, 34, 64, 'Người dùng', K_ACTOR)
    con = {}
    for i, t in enumerate(['Bệnh nhân', 'Lễ tân', 'Bác sĩ', 'Bác sĩ cận lâm sàng', 'Quản trị viên']):
        con[t] = sd.hop(150 + i * 185, 190, 34, 64, t, K_ACTOR)
    for t, c in con.items():
        sd.noi(c, nd, '', k)
    sd.noi(con['Bệnh nhân'], kh, '', k)
    sd.luu()


# ---------------------------------------------------------------- ERD sinh từ SQL thật
K_BANG = 'verticalAlign=top;align=left;overflow=fill;html=1;whiteSpace=wrap;fillColor=#ffffff;strokeColor=#333333;'
K_FK = 'endArrow=ERmandOne;startArrow=ERmany;endSize=10;startSize=10;html=1;'


def _bang(sd, x, y, ten, cot, w=240):
    dong = []
    for c, kieu, pk, fk in cot:
        nhan = ('<b>PK</b> ' if pk else '') + ('<i>FK</i> ' if fk else '') + c
        dong.append(f'{nhan} <font color="#666666">{kieu}</font>' + (f' → {fk}' if fk else ''))
    nhan = (f'<p style="margin:3px 0;text-align:center;background:#dae8fc"><b>{ten}</b></p><hr size="1">'
            f'<p style="margin:0 5px">' + '<br>'.join(dong) + '</p>')
    h = 30 + 15.5 * len(dong)
    i = sd._id()
    sd.o.append(f'<mxCell id="{i}" value="{escape(nhan)}" style="{K_BANG}fontFamily=Times New Roman;fontSize=11;" '
                f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def erd_nhom(ten, vi_tri, bang_csdl):
    """vi_tri: {tên bảng: (x, y)}. Vẽ đủ mọi cột; khóa ngoại tới bảng trong nhóm vẽ thành đường nối kiểu chân chim."""
    sd = SoDo(ten)
    ma = {}
    for b, (x, y) in vi_tri.items():
        fk = dict(bang_csdl[b]['fk'])
        cot = [(c, k, p, fk.get(c)) for c, k, p in bang_csdl[b]['cot']]
        ma[b] = _bang(sd, x, y, b, cot)
    for b in vi_tri:
        for c, dich in bang_csdl[b]['fk']:
            if dich in ma and dich != b:
                sd.noi(ma[b], ma[dich], '', K_FK)
    sd.luu()


def cac_erd():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import csdl
    b, _, _ = csdl.doc_csdl()
    erd_nhom('erd-lich-dat-lich', {
        'DangKyCa': (10, 10), 'YeuCauDoiCa': (10, 230),
        'CaLamViec': (300, 10), 'KhungGio': (300, 200),
        'LuotKham': (590, 10), 'DangKyCho': (300, 360),
        'LuotGoiSo': (880, 10),
    }, b)
    erd_nhom('erd-kham-cls', {
        'GhiChuHoSo': (10, 10), 'HoSoBenhAn': (10, 130), 'NhatKyTruyCapHoSo': (10, 600),
        'DonThuoc': (300, 10), 'ChiTietDonThuoc': (300, 110), 'TomTatTienSu': (300, 760),
        'PhieuChiDinh': (590, 10), 'TepDinhKem': (590, 450),
        'KetQuaCLS': (880, 10), 'GuiKetQuaCLS': (880, 480),
        'KetQuaChiSo': (1170, 10), 'LichSuKetQua': (1170, 130),
    }, b)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    chon = sys.argv[1:] or ['bpmn', 'uc', 'lop', 'kt', 'tt', 'erd']
    if 'bpmn' in chon:
        cac_bpmn()
    if 'uc' in chon:
        cac_usecase()
        phan_cap_tac_nhan()
    if 'erd' in chon:
        cac_erd()
    if 'kt' in chon:
        kien_truc_soa()
        kien_truc_phan_lop()
        trien_khai()
    if 'tt' in chon:
        cac_tuan_tu()
        trang_thai_luot_kham()
    # Bốn sơ đồ tổng quát (BPMN, use case, ERD, lớp) nằm ở so_do_tong_quat.py
    import so_do_tong_quat as tq
    if 'bpmn' in chon:
        tq.bpmn_tong_quat()
    if 'uc' in chon:
        tq.uc_tong_quat()
    if 'erd' in chon:
        import csdl
        tq.erd_tong_quat(csdl.doc_csdl()[0])
    if 'lop' in chon:
        tq.lop_tong_quat()
