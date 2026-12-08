"""Sinh dữ liệu khám chữa bệnh bằng chính các luồng nghiệp vụ của hệ thống (gọi API thật, không chèn SQL).

    python scripts/sinh_du_lieu_kham.py [so_luot_moi_ngay] [tu_ngay] [den_ngay]
    VD: python scripts/sinh_du_lieu_kham.py 15 2026-11-20 2026-12-05

Cần CHE_DO_THU=1 (đồng hồ thử). Với mỗi ngày làm việc trong khoảng, kịch bản đưa đồng hồ máy chủ về ngày đó rồi chạy đủ
luồng cho từng lượt: lễ tân đặt lịch tại quầy / qua điện thoại cho bệnh nhân có sẵn hồ sơ → check-in → bác sĩ gọi khám,
ghi sinh hiệu, chẩn đoán sơ bộ → (một phần lượt) chỉ định cận lâm sàng → phòng CLS bắt đầu, tải tệp kết quả (PDF phiếu xét
nghiệm, ảnh X-quang, ảnh nội soi), trả kết quả → bác sĩ xác nhận kết quả, kết luận mã ICD, kê đơn (đã kiểm tra dị ứng) →
hoàn tất → thu ngân thu tiền. Mọi bản ghi, trigger, nhật ký, tệp do hệ thống tự tạo; dữ liệu được GIỮ LẠI.
Bệnh nhân, bác sĩ là hồ sơ thử nghiệm có sẵn; ảnh và PDF là ảnh minh họa có ghi "dữ liệu thử nghiệm".
Kết thúc: trả đồng hồ về giờ thật; in số lượt hoàn tất, số tệp đã tải.
"""
import datetime
import io
import json
import os
import random
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
B = 'http://localhost/api'
MOI_NGAY = int(sys.argv[1]) if len(sys.argv) > 1 else 15
TU = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.date(2026, 11, 20)
DEN = datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.date.today() - datetime.timedelta(days=1)
TI_LE_CLS = 0.45
MAT_KHAU = 'Phongkham123'
r = random.Random(20261207)
FONT = 'C:/Windows/Fonts/arial.ttf'


# ------------------------------------------------------------------ gọi API
def goi(tok, duong, pt='GET', du=None, tep=None):
    hd = {'Authorization': 'Bearer ' + tok} if tok else {}
    data = None
    if tep:
        bien = uuid.uuid4().hex
        phan = []
        for ten, gt in tep.items():
            if isinstance(gt, str):
                phan.append(f'--{bien}\r\nContent-Disposition: form-data; name="{ten}"\r\n\r\n{gt}\r\n'.encode())
                continue
            tentep, noi_dung, kieu = gt
            phan.append(f'--{bien}\r\nContent-Disposition: form-data; name="{ten}"; filename="{tentep}"\r\n'
                        f'Content-Type: {kieu}\r\n\r\n'.encode() + noi_dung + b'\r\n')
        data = b''.join(phan) + f'--{bien}--\r\n'.encode()
        hd['Content-Type'] = 'multipart/form-data; boundary=' + bien
    elif du is not None:
        data = json.dumps(du).encode()
        hd['Content-Type'] = 'application/json'
    req = urllib.request.Request(B + duong, method=pt, data=data, headers=hd)
    try:
        with urllib.request.urlopen(req, timeout=60) as kq:
            body = kq.read()
            return kq.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body)
        except ValueError:
            return e.code, {'detail': body[:200].decode(errors='replace')}


TOK = {}


def tok(email):
    if email not in TOK:
        s, d = goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': email, 'mat_khau': MAT_KHAU})
        if s != 200:
            raise RuntimeError(f'Không đăng nhập được {email}: {s} {d}')
        TOK[email] = d['Token']
    return TOK[email]


def dat_gio(ngay, gio):
    s, d = goi(tok('admin@mediflow.vn'), '/dev/dong-ho', 'POST', {'den': f'{ngay}T{gio}'})
    if s != 200:
        raise RuntimeError(f'Không đặt được đồng hồ thử ({s} {d}): cần CHE_DO_THU=1')


def cong_phut(gio, phut):
    t = datetime.datetime.combine(datetime.date.today(), datetime.time.fromisoformat(gio)) + datetime.timedelta(minutes=phut)
    return t.strftime('%H:%M:%S')


# ------------------------------------------------------------------ tệp minh họa
def _font(co):
    return ImageFont.truetype(FONT, co)


def pdf_xet_nghiem(ten_dv, ho_ten, ngay, chi_so):
    """Phiếu kết quả xét nghiệm 1 trang A5 (PDF) từ chính các giá trị sẽ nhập."""
    anh = Image.new('RGB', (1240, 1748), 'white')
    v = ImageDraw.Draw(anh)
    v.text((80, 70), 'PHÒNG KHÁM ĐA KHOA MEDIFLOW – PHÒNG XÉT NGHIỆM', font=_font(34), fill='black')
    v.text((80, 140), 'PHIẾU KẾT QUẢ ' + ten_dv.upper(), font=_font(44), fill='black')
    v.text((80, 220), f'Bệnh nhân: {ho_ten}    Ngày: {ngay:%d/%m/%Y}', font=_font(30), fill='black')
    v.line((80, 280, 1160, 280), fill='black', width=3)
    y = 310
    v.text((80, y), 'Chỉ số', font=_font(30), fill='black')
    v.text((640, y), 'Kết quả', font=_font(30), fill='black')
    v.text((900, y), 'Tham chiếu', font=_font(30), fill='black')
    for cs in chi_so:
        y += 60
        mau = 'red' if cs['bat_thuong'] else 'black'
        v.text((80, y), cs['ten'], font=_font(28), fill='black')
        v.text((640, y), f"{cs['gia_tri']:g} {cs['don_vi'] or ''}", font=_font(28), fill=mau)
        v.text((900, y), cs['tham_chieu'], font=_font(28), fill='black')
    v.text((80, 1640), 'Dữ liệu thử nghiệm của đồ án – không dùng cho chẩn đoán', font=_font(24), fill='gray')
    ra = io.BytesIO()
    anh.save(ra, 'PDF', resolution=150)
    return ra.getvalue()


def png_x_quang(nhan):
    """Ảnh minh họa X-quang ngực: nền tối, hai phế trường sáng hơn, nhiễu hạt."""
    anh = Image.new('L', (900, 1000), 15)
    v = ImageDraw.Draw(anh)
    v.ellipse((140, 160, 430, 860), fill=70)
    v.ellipse((470, 160, 760, 860), fill=70)
    v.rectangle((420, 80, 480, 900), fill=150)
    for k in range(11):
        v.arc((120, 140 + k * 60, 780, 420 + k * 60), 200, 340, fill=120, width=6)
    nhieu = Image.effect_noise((900, 1000), 18)
    anh = Image.blend(anh, nhieu, 0.18).filter(ImageFilter.GaussianBlur(3))
    v = ImageDraw.Draw(anh)
    v.text((30, 950), f'{nhan} – ảnh minh họa, dữ liệu thử nghiệm', font=_font(22), fill=230)
    ra = io.BytesIO()
    anh.save(ra, 'PNG')
    return ra.getvalue()


def png_noi_soi(nhan):
    """Ảnh minh họa nội soi: khung tròn, niêm mạc hồng."""
    anh = Image.new('RGB', (800, 800), 'black')
    v = ImageDraw.Draw(anh)
    v.ellipse((60, 60, 740, 740), fill=(205, 105, 100))
    for k in range(9):
        x = r.randint(150, 600)
        y = r.randint(150, 600)
        v.ellipse((x, y, x + r.randint(40, 120), y + r.randint(30, 90)), fill=(225, 140, 130))
    v.ellipse((330, 330, 470, 470), fill=(120, 40, 40))
    anh = anh.filter(ImageFilter.GaussianBlur(6))
    v = ImageDraw.Draw(anh)
    v.text((20, 760), f'{nhan} – ảnh minh họa, dữ liệu thử nghiệm', font=_font(20), fill='white')
    ra = io.BytesIO()
    anh.save(ra, 'PNG')
    return ra.getvalue()


# ------------------------------------------------------------------ mẫu bệnh theo chuyên khoa
def th(ma, sl, lieu, cach, ngay):
    return {'ma_thuoc': ma, 'so_luong': sl, 'lieu_dung': lieu, 'cach_dung': cach, 'so_ngay_dung': ngay}


# (triệu chứng, khám, sơ bộ, ICD, chẩn đoán, lời dặn, đơn, CLS có thể chỉ định, hướng kết quả: 'BT' | tên bệnh lý)
MAU = {
    1: [('Mệt, khát nhiều, tiểu nhiều 1 tháng', 'Tỉnh, thể trạng trung bình', 'Theo dõi đái tháo đường týp 2', 'E11.9',
         'Đái tháo đường týp 2', 'Ăn giảm tinh bột, đồ ngọt; đi bộ 30 phút mỗi ngày',
         [th(8, 60, '1 viên x 2 lần/ngày', 'Uống sau ăn sáng, tối', 30)], [7, 12, 6], 'DTD'),
        ('Đau đầu vùng chẩm, chóng mặt khi đứng dậy', 'Tim đều, phổi không ran', 'Theo dõi tăng huyết áp', 'I10',
         'Tăng huyết áp vô căn', 'Ăn nhạt dưới 5 g muối/ngày; đo huyết áp sáng tối',
         [th(9, 30, '1 viên/ngày', 'Uống buổi sáng', 30)], [6, 8], 'BT'),
        ('Sốt 38,5 độ, đau mỏi người 2 ngày', 'Họng đỏ nhẹ, phổi không ran', 'Theo dõi nhiễm virus', 'B34.9',
         'Nhiễm virus, không đặc hiệu', 'Uống nhiều nước, nghỉ ngơi; tái khám nếu sốt quá 3 ngày',
         [th(1, 10, '1 viên khi sốt trên 38,5 độ', 'Cách nhau ít nhất 4 giờ', 3), th(5, 10, '1 viên/ngày', 'Uống sau ăn', 10)],
         [6], 'VIRUS'),
        ('Ho khạc đờm, sốt nhẹ 5 ngày', 'Ran ẩm rải rác hai phế trường', 'Theo dõi viêm phế quản cấp', 'J20.9',
         'Viêm phế quản cấp', 'Giữ ấm, uống nhiều nước ấm',
         [th(17, 14, '1 viên x 2 lần/ngày', 'Uống sau ăn', 7), th(24, 21, '1 gói x 3 lần/ngày', 'Pha với nước', 7)],
         [9, 6], 'VPQ'),
        ('Đau lưng vùng thắt lưng khi cúi', 'Ấn đau cơ cạnh sống thắt lưng', 'Đau thắt lưng cơ học', 'M54.5',
         'Đau vùng thắt lưng', 'Tránh mang vác nặng, chườm ấm',
         [th(7, 10, '1 viên x 2 lần/ngày', 'Uống sau ăn no', 5)], [], 'BT')],
    2: [('Sốt, ho, sổ mũi 2 ngày', 'Họng đỏ, phổi không ran', 'Viêm mũi họng cấp', 'J00', 'Viêm mũi họng cấp',
         'Rửa mũi bằng nước muối sinh lý, cho trẻ uống nhiều nước',
         [th(14, 10, '1 gói khi sốt trên 38,5 độ', 'Cách 4-6 giờ', 3), th(31, 2, 'Nhỏ mũi 3 lần/ngày', 'Mỗi bên 2 giọt', 5)],
         [6], 'VIRUS'),
        ('Ho nhiều về đêm, khò khè', 'Ran rít hai phổi', 'Theo dõi viêm phế quản', 'J20.9', 'Viêm phế quản cấp',
         'Tránh khói bụi, giữ ấm cổ ngực', [th(11, 1, '5 ml x 2 lần/ngày', 'Uống sau ăn', 7)], [9, 6], 'VPQ'),
        ('Tiêu chảy 4 lần/ngày, nôn 1 lần', 'Bụng mềm, không mất nước', 'Tiêu chảy cấp', 'A09',
         'Tiêu chảy, viêm dạ dày ruột nhiễm trùng', 'Bù nước bằng Oresol, ăn cháo loãng',
         [th(44, 6, 'Pha 1 gói với 200 ml nước', 'Uống từng ngụm sau mỗi lần đi ngoài', 3),
          th(45, 10, '1 ống x 2 lần/ngày', 'Uống', 5)], [], 'BT'),
        ('Nổi mụn nước ở tay, chân, miệng; sốt nhẹ', 'Bóng nước lòng bàn tay, chân', 'Tay chân miệng', 'B08.4',
         'Bệnh tay, chân, miệng', 'Cách ly ở nhà 7-10 ngày; theo dõi sốt cao, giật mình',
         [th(14, 8, '1 gói khi sốt trên 38,5 độ', 'Cách 4-6 giờ', 3)], [6], 'BT')],
    3: [('Đau họng, nuốt vướng, sốt nhẹ', 'Amidan sưng đỏ, có mủ', 'Viêm amidan cấp', 'J03.9', 'Viêm amidan cấp',
         'Súc họng nước muối ấm, ăn đồ mềm',
         [th(2, 14, '1 viên x 2 lần/ngày', 'Uống sau ăn', 7), th(1, 10, '1 viên khi sốt hoặc đau', 'Cách 4-6 giờ', 3)],
         [13], 'VIEM'),
        ('Ngạt mũi, chảy mũi trong, hắt hơi buổi sáng', 'Niêm mạc mũi nhợt, phù nề', 'Viêm mũi dị ứng', 'J30.4',
         'Viêm mũi dị ứng', 'Tránh bụi, lông vật nuôi; rửa mũi hằng ngày',
         [th(26, 10, '1 viên/ngày', 'Uống buổi tối', 10), th(30, 1, 'Xịt mỗi bên 2 nhát/ngày', 'Xịt buổi sáng', 30)],
         [13], 'VIEM'),
        ('Đau tai phải, nghe kém 3 ngày', 'Màng nhĩ phải đỏ, phồng', 'Viêm tai giữa cấp', 'H66.9', 'Viêm tai giữa',
         'Không để nước vào tai', [th(17, 14, '1 viên x 2 lần/ngày', 'Uống sau ăn', 7)], [], 'BT'),
        ('Chảy mũi đặc, đau nhức vùng má 10 ngày', 'Mủ khe giữa hai bên', 'Viêm xoang cấp', 'J01.9', 'Viêm xoang cấp',
         'Rửa mũi nước muối 2 lần/ngày', [th(17, 20, '1 viên x 2 lần/ngày', 'Uống sau ăn', 10)], [13, 6], 'VIEM')],
    4: [('Ngứa, nổi mẩn đỏ từng đám 3 ngày', 'Sẩn phù rải rác thân mình', 'Mày đay cấp', 'L50.9', 'Mày đay',
         'Tránh gãi, tránh hải sản trong thời gian điều trị', [th(26, 10, '1 viên/ngày', 'Uống buổi tối', 10)], [6], 'BT'),
        ('Mụn viêm vùng mặt kéo dài', 'Sẩn, mụn mủ hai má', 'Trứng cá thông thường', 'L70.0', 'Trứng cá thông thường',
         'Rửa mặt sữa rửa mặt dịu nhẹ 2 lần/ngày', [th(52, 1, 'Bôi mỏng buổi tối', 'Bôi vùng mụn', 30)], [], 'BT'),
        ('Ngứa nhiều về đêm, mụn nước kẽ ngón tay', 'Rãnh ghẻ kẽ ngón', 'Bệnh ghẻ', 'B86', 'Bệnh ghẻ',
         'Giặt, phơi nắng chăn màn; điều trị cả người sống cùng',
         [th(53, 1, 'Bôi toàn thân từ cổ xuống', 'Để 8-12 giờ rồi tắm', 1)], [], 'BT'),
        ('Mảng da khô, ngứa ở khuỷu tay', 'Mảng đỏ, dày da, vảy mịn', 'Viêm da cơ địa', 'L20.9', 'Viêm da cơ địa',
         'Dưỡng ẩm nhiều lần trong ngày', [th(48, 1, 'Bôi 2 lần/ngày', 'Bôi lớp mỏng', 7)], [6], 'BT')],
    5: [('Đau thượng vị, ợ chua sau ăn', 'Ấn đau nhẹ thượng vị', 'Theo dõi viêm dạ dày', 'K29.7', 'Viêm dạ dày',
         'Ăn đúng giờ, chia nhỏ bữa; tránh cay, rượu bia, cà phê',
         [th(4, 28, '1 viên/ngày', 'Uống trước ăn sáng 30 phút', 28), th(12, 14, '1 gói khi đau', 'Uống sau ăn', 7)],
         [11, 6], 'DD'),
        ('Ợ nóng, nóng rát sau xương ức', 'Bụng mềm', 'Trào ngược dạ dày thực quản', 'K21.9',
         'Trào ngược dạ dày - thực quản', 'Không nằm ngay sau ăn, kê cao đầu giường',
         [th(38, 28, '1 viên/ngày', 'Uống trước ăn sáng 30 phút', 28)], [11], 'TN'),
        ('Đi ngoài phân lỏng 5 lần/ngày, đau quặn bụng', 'Bụng mềm, nhu động tăng', 'Tiêu chảy cấp', 'A09',
         'Tiêu chảy, viêm dạ dày ruột nhiễm trùng', 'Bù nước, ăn chín uống sôi',
         [th(42, 9, '1 gói x 3 lần/ngày', 'Pha với nước', 3), th(44, 6, 'Pha 1 gói với 200 ml nước', 'Uống sau mỗi lần đi ngoài', 3)],
         [6], 'VIRUS'),
        ('Đau bụng âm ỉ, đầy hơi, đại tiện thất thường', 'Bụng mềm, không điểm đau khu trú', 'Hội chứng ruột kích thích',
         'K58.9', 'Hội chứng ruột kích thích', 'Ăn nhiều chất xơ, giảm căng thẳng',
         [th(41, 30, '1 viên x 3 lần/ngày', 'Uống trước ăn 20 phút', 10)], [], 'BT')],
}
LOAI_CLS = {6: 'XN', 7: 'XN', 8: 'XN', 12: 'XN', 9: 'XQ', 11: 'NS', 13: 'NS'}


def gia_tri_chi_so(ma_dv, huong):
    """Giá trị chỉ số theo hướng bệnh của mẫu (các giá trị chỉ dùng để thử)."""
    u = lambda a, b, n=1: round(r.uniform(a, b), n)
    if ma_dv == 6:
        wbc = u(11, 15) if huong in ('VPQ', 'VIEM') else u(4.5, 9)
        return [(1, wbc), (2, u(4.0, 5.2, 2)), (3, round(r.uniform(125, 155))), (4, round(r.uniform(170, 350))),
                (5, u(76, 85) if huong in ('VPQ', 'VIEM') else u(45, 70))]
    if ma_dv == 7:
        return [(6, u(7.2, 9.5) if huong == 'DTD' else u(4.2, 6.0))]
    if ma_dv == 8:
        return [(7, u(5.5, 7.0)), (8, round(r.uniform(1.010, 1.025), 3)), (9, 0), (10, 0)]
    if ma_dv == 12:
        return [(11, u(6.8, 8.4) if huong == 'DTD' else u(4.8, 5.9))]
    return []


MAU_CS = {}   # MaChiSo -> (tên, đơn vị, dưới, trên)


# ------------------------------------------------------------------ một lượt khám
class LuotKham:
    def __init__(self, ngay, ck, kg, bn):
        self.ngay, self.ck, self.kg, self.bn = ngay, ck, kg, bn
        self.mau = r.choice(MAU[ck])
        self.cls = [dv for dv in self.mau[7] if r.random() < 0.9] if self.mau[7] and r.random() < TI_LE_CLS * 1.6 else []
        self.ma_lk = None
        self.tep = 0


def bs_tok(ma_bs):
    return tok(EMAIL_NV[ma_bs])


def thuc_hien_cls(lk, ma_pcd, ma_dv, gio):
    """Phòng CLS: thử lần lượt bác sĩ CLS cho tới người đang trực phòng đó; bắt đầu, tải tệp, trả kết quả."""
    loai = LOAI_CLS[ma_dv]
    for email in CLS_EMAIL:
        s, _ = goi(tok(email), f'/cls/phieu/{ma_pcd}/bat-dau', 'POST')
        if s == 200:
            break
    else:
        raise RuntimeError(f'Không bác sĩ CLS nào bắt đầu được phiếu {ma_pcd}')
    t = tok(email)
    ho_ten = lk.bn['HoTen']
    if loai == 'XN':
        cs = gia_tri_chi_so(ma_dv, lk.mau[8])
        bang = []
        for ma, gt in cs:
            ten, dv, duoi, tren = MAU_CS[ma]
            bang.append({'ten': ten, 'gia_tri': gt, 'don_vi': dv, 'tham_chieu': f'{duoi:g} – {tren:g}',
                         'bat_thuong': not (duoi <= gt <= tren)})
        pdf = pdf_xet_nghiem(TEN_DV[ma_dv], ho_ten, lk.ngay, bang)
        s1, _ = goi(t, f'/cls/phieu/{ma_pcd}/tep', 'POST', tep={'tep': (f'phieu-xn-{ma_pcd}.pdf', pdf, 'application/pdf'),
                                                               'mo_ta': 'Phiếu kết quả máy xét nghiệm'})
        lk.tep += s1 == 200
        s, d = goi(t, f'/cls/phieu/{ma_pcd}/ket-qua', 'POST', {'chi_so': [{'ma_chi_so': m, 'gia_tri': g} for m, g in cs],
                                                              'nhan_xet': 'Mẫu đạt yêu cầu'})
    elif loai == 'XQ':
        s1, _ = goi(t, f'/cls/phieu/{ma_pcd}/tep', 'POST', tep={'tep': (f'xq-{ma_pcd}.png', png_x_quang('X-quang ngực thẳng'),
                                                                       'image/png'), 'mo_ta': 'Phim ngực thẳng'})
        lk.tep += s1 == 200
        bat = lk.mau[8] == 'VPQ'
        s, d = goi(t, f'/cls/phieu/{ma_pcd}/ket-qua', 'POST', {
            'mo_ta': 'Tăng đậm rốn phổi hai bên, rải rác nốt mờ nhỏ' if bat else 'Hai phế trường sáng, bóng tim không to',
            'ket_luan': 'Hình ảnh viêm phế quản' if bat else 'Chưa thấy bất thường trên phim'})
    else:
        ten = 'Nội soi dạ dày' if ma_dv == 11 else 'Nội soi tai mũi họng'
        so_anh = 2 if ma_dv == 11 else 1
        for k in range(so_anh):
            s1, _ = goi(t, f'/cls/phieu/{ma_pcd}/tep', 'POST', tep={
                'tep': (f'ns-{ma_pcd}-{k + 1}.png', png_noi_soi(ten), 'image/png'), 'mo_ta': ['Hang vị', 'Thân vị'][k]
                if ma_dv == 11 else 'Hốc mũi, vòm họng'})
            lk.tep += s1 == 200
        if ma_dv == 11:
            ket_luan = {'DD': 'Viêm dạ dày xung huyết hang vị', 'TN': 'Viêm thực quản trào ngược độ A'}.get(lk.mau[8],
                                                                                                        'Niêm mạc bình thường')
            s, d = goi(t, f'/cls/phieu/{ma_pcd}/ket-qua', 'POST', {
                'mo_ta': 'Niêm mạc hang vị xung huyết, không ổ loét' if lk.mau[8] == 'DD' else 'Đã quan sát thực quản, dạ dày, tá tràng',
                'ket_luan': ket_luan, 'da_nhin_an': True, 'da_ky_dong_y': True, 'co_sinh_thiet': False})
        else:
            s, d = goi(t, f'/cls/phieu/{ma_pcd}/ket-qua', 'POST', {
                'mo_ta': 'Niêm mạc mũi phù nề, amidan sưng' if lk.mau[8] == 'VIEM' else 'Hốc mũi thông thoáng',
                'ket_luan': 'Viêm niêm mạc mũi họng' if lk.mau[8] == 'VIEM' else 'Chưa thấy bất thường',
                'da_ky_dong_y': True})
    if s != 200:
        raise RuntimeError(f'Trả kết quả phiếu {ma_pcd} ({TEN_DV[ma_dv]}): {s} {d}')


def don_an_toan(bs, ma_lk, don):
    """Bỏ thuốc trùng dị ứng của bệnh nhân (kiểm tra bằng API kiểm tra đơn trước khi lưu)."""
    s, cb = goi(bs, f'/kham/{ma_lk}/kiem-tra-don', 'POST', {'ma_thuoc': [t['ma_thuoc'] for t in don]})
    cao = {c.get('ma_thuoc') for c in (cb or []) if isinstance(c, dict) and c.get('muc') == 'CAO'}
    return [t for t in don if t['ma_thuoc'] not in cao]


def chay_luot(lk):
    letan = tok('lan.nt@mediflow.vn')
    gio = lk.kg['GioBatDau']
    trieu, kham, so_bo, icd, chan_doan, loi_dan, don, _, _ = lk.mau
    dat_gio(lk.ngay, cong_phut(gio, -20))
    s, d = goi(letan, '/le-tan/lich-hen', 'POST', {'ma_bn': lk.bn['MaBN'], 'ma_kg': lk.kg['MaKG'],
                                                  'kenh': r.choice(['TAI_QUAY', 'DIEN_THOAI']), 'ly_do': trieu,
                                                  'trieu_chung': trieu})
    if s != 200:
        return f'đặt lịch: {s} {d}'
    lk.ma_lk = d['ma_lk']
    dat_gio(lk.ngay, cong_phut(gio, -10))
    s, d = goi(letan, f'/le-tan/lich-hen/{lk.ma_lk}/check-in', 'POST', {})
    if s != 200:
        return f'check-in: {s} {d}'
    bs = bs_tok(lk.kg['MaBS'])
    dat_gio(lk.ngay, gio)
    s, d = goi(bs, f'/kham/{lk.ma_lk}/goi', 'POST')
    if s != 200:
        return f'gọi khám: {s} {d}'
    tre = lk.bn['Tuoi'] < 16
    sinh_hieu = {'mach': r.randint(72, 98), 'huyet_ap': None if tre else
                 (f'{r.randint(140, 160)}/{r.randint(90, 100)}' if icd == 'I10' else f'{r.randint(105, 130)}/{r.randint(65, 85)}'),
                 'nhiet_do': round(r.uniform(38.0, 38.9), 1) if lk.mau[8] in ('VIRUS', 'VPQ', 'VIEM') else round(r.uniform(36.4, 37.2), 1),
                 'can_nang': r.randint(12, 40) if tre else r.randint(45, 78),
                 'chieu_cao': r.randint(90, 150) if tre else r.randint(150, 178),
                 'trieu_chung': trieu, 'kham_lam_sang': kham, 'chan_doan_so_bo': so_bo, 'loi_dan': loi_dan}
    s, d = goi(bs, f'/kham/{lk.ma_lk}/ho-so', 'PUT', sinh_hieu)
    if s != 200:
        return f'lưu hồ sơ: {s} {d}'
    phut = 5
    if lk.cls:
        dat_gio(lk.ngay, cong_phut(gio, phut))
        s, d = goi(bs, f'/kham/{lk.ma_lk}/chi-dinh', 'POST', {'ma_dv': lk.cls, 'yeu_cau': ''})
        if s != 200:
            return f'chỉ định {lk.cls}: {s} {d}'
        # xét nghiệm (có dịch vụ cần nhịn ăn) trước, chẩn đoán hình ảnh, nội soi sau
        phieu = sorted(zip(d['ma_pcd'], lk.cls), key=lambda x: {'XN': 0, 'XQ': 1, 'NS': 2}[LOAI_CLS[x[1]]])
        for ma_pcd, ma_dv in phieu:
            phut += 12
            dat_gio(lk.ngay, cong_phut(gio, phut))
            thuc_hien_cls(lk, ma_pcd, ma_dv, gio)
        phut += 8
        dat_gio(lk.ngay, cong_phut(gio, phut))
        s, d = goi(bs, f'/kham/{lk.ma_lk}/goi', 'POST')
        if s != 200:
            return f'gọi lại sau CLS: {s} {d}'
        goi(bs, f'/kham/{lk.ma_lk}/ket-qua-cls/da-xem', 'POST')
        s, d = goi(bs, f'/kham/{lk.ma_lk}/xac-nhan-ket-qua-cls', 'POST')
        if s != 200:
            return f'xác nhận CLS: {s} {d}'
    phut += 6
    dat_gio(lk.ngay, cong_phut(gio, phut))
    don = don_an_toan(bs, lk.ma_lk, don)
    ngay_tai_kham = (lk.ngay + datetime.timedelta(days=30)).isoformat() if icd in ('E11.9', 'I10') else None
    s, d = goi(bs, f'/kham/{lk.ma_lk}/ho-so', 'PUT', {**sinh_hieu, 'ma_icd': icd, 'chan_doan': chan_doan,
                                                      'ngay_tai_kham': ngay_tai_kham, 'don_thuoc': don})
    if s != 200:
        return f'kết luận: {s} {d}'
    s, d = goi(bs, f'/kham/{lk.ma_lk}/hoan-tat', 'POST')
    if s != 200:
        return f'hoàn tất: {s} {d}'
    dat_gio(lk.ngay, cong_phut(gio, phut + 5))
    s, ds = goi(letan, '/thanh-toan/hoa-don')
    hd = next((x for x in ds or [] if x.get('MaLK') == lk.ma_lk), None)
    if not hd:
        return 'không thấy hóa đơn'
    hinh_thuc = r.choice(['TIEN_MAT', 'TIEN_MAT', 'CHUYEN_KHOAN'])
    s, d = goi(letan, f"/thanh-toan/hoa-don/{hd['MaHD']}/thu", 'POST',
               {'hinh_thuc': hinh_thuc, 'tien_khach_dua': hd['ConPhaiThu'] if hinh_thuc == 'TIEN_MAT' else None})
    if s != 200:
        return f'thu tiền: {s} {d}'
    return None


# ------------------------------------------------------------------ chọn khung giờ trong ngày
def chon_khung(ngay, so_luot):
    letan = tok('lan.nt@mediflow.vn')
    dat_gio(ngay, '06:30:00')
    tat_ca = []
    for ck in MAU:
        s, kg = goi(letan, f'/dat-lich/khung-gio?ngay={ngay}&ma_ck={ck}&vang_lai=true')
        tat_ca += [(ck, k) for k in (kg or []) if not k.get('LyDoTrung')]
    if not tat_ca:
        return []
    # mỗi bác sĩ cách nhau ít nhất 45 phút để lượt trước xong trước khi lượt sau tới
    r.shuffle(tat_ca)
    chon, gio_bs = [], {}
    for ck, k in tat_ca:
        phut = int(k['GioBatDau'][:2]) * 60 + int(k['GioBatDau'][3:5])
        if all(abs(phut - p) >= 45 for p in gio_bs.get(k['MaBS'], [])):
            gio_bs.setdefault(k['MaBS'], []).append(phut)
            chon.append((ck, k))
        if len(chon) >= so_luot:
            break
    return sorted(chon, key=lambda x: x[1]['GioBatDau'])


def doc_csdl(sql):
    """Chỉ ĐỌC danh mục từ container db (API không có danh sách toàn bộ bệnh nhân, chỉ tìm theo SĐT/CCCD)."""
    lenh = ['docker', 'compose', 'exec', '-T', 'db', 'sh', '-c',
            'mysql --default-character-set=utf8mb4 -N -uroot -p"$MYSQL_ROOT_PASSWORD" phongkham -e "$0"', sql]
    ra = subprocess.run(lenh, capture_output=True, cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    if ra.returncode != 0:
        raise RuntimeError('Đọc CSDL lỗi: ' + ra.stderr.decode(errors='replace')[-300:])
    return [dong.split('\t') for dong in ra.stdout.decode('utf-8').splitlines() if dong]


def benh_nhan():
    """Hồ sơ bệnh nhân có sẵn kèm tuổi."""
    hom_nay = datetime.date.today()
    return [{'MaBN': int(ma), 'HoTen': ten, 'Tuoi': hom_nay.year - int(ns[:4]) if ns != 'NULL' else 30}
            for ma, ten, ns in doc_csdl('SELECT MaBN, HoTen, NgaySinh FROM BenhNhan')]


def nap_danh_muc():
    global EMAIL_NV, CLS_EMAIL, TEN_DV
    s, ds = goi(tok('admin@mediflow.vn'), '/tai-khoan?tu_khoa=mediflow.vn')
    EMAIL_NV = {x['MaNV']: x['Email'] for x in ds or [] if x.get('MaNV')}
    bs = tok('minh.tv@mediflow.vn')
    s, dv = goi(bs, '/kham/danh-muc/dich-vu-cls')
    TEN_DV = {x['MaDV']: x['TenDV'] for x in dv or []}
    for ma, ten, don_vi, duoi, tren in doc_csdl('SELECT MaChiSo, TenChiSo, DonVi, GioiHanDuoi, GioiHanTren FROM MauChiSo'):
        MAU_CS[int(ma)] = (ten, None if don_vi == 'NULL' else don_vi, float(duoi), float(tren))
    CLS_EMAIL = [EMAIL_NV[m] for m in (10, 45, 46, 11, 47, 48, 12, 13, 49, 50, 51, 52) if m in EMAIL_NV]


def main():
    nap_danh_muc()
    if not MAU_CS:
        sys.exit('Danh mục dịch vụ CLS không kèm chỉ số (ChiSo) – kiểm tra API /kham/danh-muc/dich-vu-cls')
    ds_bn = benh_nhan()
    nguoi_lon = [b for b in ds_bn if b['Tuoi'] >= 16]
    tre_em = [b for b in ds_bn if b['Tuoi'] < 16]
    xong, loi, tep = 0, [], 0
    try:
        ngay = TU
        while ngay <= DEN:
            if ngay.weekday() != 6:
                da_dung = set()
                for ck, kg in chon_khung(ngay, MOI_NGAY):
                    nhom = [b for b in (tre_em if ck == 2 else nguoi_lon) if b['MaBN'] not in da_dung] or ds_bn
                    bn = r.choice(nhom)
                    da_dung.add(bn['MaBN'])
                    lk = LuotKham(ngay, ck, kg, bn)
                    try:
                        sai = chay_luot(lk)
                    except RuntimeError as e:
                        sai = str(e)
                    tep += lk.tep
                    if sai:
                        loi.append(f'{ngay} {kg["GioBatDau"]} lượt {lk.ma_lk}: {sai}')
                        print('LỖI', loi[-1], flush=True)
                    else:
                        xong += 1
                print(f'{ngay}: tổng hoàn tất {xong}, tệp {tep}', flush=True)
            ngay += datetime.timedelta(days=1)
    finally:
        goi(tok('admin@mediflow.vn'), '/dev/dong-ho', 'POST', {'den': None})
    print(f'XONG: {xong} lượt hoàn tất, {tep} tệp tải lên, {len(loi)} lượt lỗi')


if __name__ == '__main__':
    main()
