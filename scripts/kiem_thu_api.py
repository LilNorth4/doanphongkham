"""Kiem thu tong hop qua API (nhom 1-21). Chay lai nhieu lan duoc, luc nao cung duoc: ngoai gio lam viec / Chu nhat
thi kich ban dat dong ho may chu (CHE_DO_THU=1) toi dau ngay lam viec ke tiep roi tra ve gio that khi xong.
    python scripts/kiem_thu_api.py [http://localhost]   -> mac dinh ban Docker (Apache cong 80); ghi vao CSDL cua may chu do, ket qua ra ket_qua.json
    KT_DOI_GIO=1 python scripts/kiem_thu_api.py               -> luon doi dong ho (thu nhanh nhanh ngoai gio)
    KT_GIU_DU_LIEU=1 python scripts/kiem_thu_api.py           -> khong don du lieu thu (de xem tren giao dien); chay lai binh thuong se don
"""
import atexit, datetime, json, os, struct, sys, traceback, urllib.error, urllib.parse, urllib.request, uuid, zlib

sys.stdout.reconfigure(encoding='utf-8')
B = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost').rstrip('/') + '/api'
KQ = []
NGAY = datetime.date.today()
LECH = datetime.timedelta()  # gio may chu - gio that, khac 0 khi da doi dong ho


def bay_gio():
    return datetime.datetime.now() + LECH


TAO = {'ma_bn': set(), 'email': set()}  # hồ sơ, tài khoản do lần chạy này tạo; chỉ những hồ sơ này được dọn khi xong


def ghi_ho_so_tao(pt, duong, du, kq):
    if pt != 'POST':
        return
    if duong in ('/le-tan/benh-nhan', '/nguoi-than') and isinstance(kq, dict) and kq.get('ma_bn'):
        TAO['ma_bn'].add(kq['ma_bn'])
    elif duong == '/auth/dang-ky' and du and du.get('email'):
        TAO['email'].add(du['email'])


def goi(tok, duong, pt='GET', du=None, tep=None):
    hd = {'Authorization': 'Bearer ' + tok} if tok else {}
    data = None
    if tep:
        bien = uuid.uuid4().hex
        phan = []
        for ten, gt in tep.items():
            # Chuỗi là trường văn bản; bộ (tên tệp, nội dung, kiểu) là tệp; danh sách là nhiều tệp cùng tên trường
            if isinstance(gt, str):
                phan.append(f'--{bien}\r\nContent-Disposition: form-data; name="{ten}"\r\n\r\n{gt}\r\n'.encode())
                continue
            for tentep, noi_dung, kieu in (gt if isinstance(gt, list) else [gt]):
                phan.append(f'--{bien}\r\nContent-Disposition: form-data; name="{ten}"; filename="{tentep}"\r\n'
                        f'Content-Type: {kieu}\r\n\r\n'.encode() + noi_dung + b'\r\n')
        data = b''.join(phan) + f'--{bien}--\r\n'.encode()
        hd['Content-Type'] = 'multipart/form-data; boundary=' + bien
    elif du is not None:
        data = json.dumps(du).encode()
        hd['Content-Type'] = 'application/json'
    req = urllib.request.Request(B + duong, method=pt, data=data, headers=hd)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            kq = json.loads(body) if body else None
            ghi_ho_so_tao(pt, duong, du, kq)
            return r.status, kq
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {'raw': body[:200].decode(errors='replace')}


def dn(dinh_danh, mk='Phongkham123'):
    s, d = goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': dinh_danh, 'mat_khau': mk})
    return d.get('Token') if s == 200 else None


def tc(ma, nhom, mo_ta, ham):
    try:
        ok, ghi_chu = ham()
    except Exception as e:
        ok, ghi_chu = False, 'Ngoai le: ' + ''.join(traceback.format_exception_only(type(e), e)).strip()
    KQ.append({'ma': ma, 'nhom': nhom, 'mo_ta': mo_ta, 'dat': bool(ok), 'ghi_chu': ghi_chu})
    print(('DAT  ' if ok else 'LOI  ') + ma, mo_ta, '|', ghi_chu)


def loi(s, d, ma=400, chua=None):
    """Mong doi loi ma `ma`, thong bao chua `chua`."""
    msg = (d or {}).get('detail', '') if isinstance(d, dict) else ''
    return s == ma and (chua is None or chua.lower() in msg.lower()), f'{s} {msg}'


def png():
    raw = b''.join(b'\x00' + bytes([40, 120, 200]) * 32 for _ in range(32))
    c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', 32, 32, 8, 2, 0, 0, 0)) + \
        c(b'IDAT', zlib.compress(raw)) + c(b'IEND', b'')


T = {}  # token theo vai tro
S = {}  # gia tri dung chung giua cac test

# ===================== 1. Xac thuc, phan quyen =====================
N = '1. Xác thực và phân quyền'


def t_dang_nhap():
    for k, e in [('admin', 'admin@mediflow.vn'), ('letan', 'lan.nt@mediflow.vn'), ('bs', 'minh.tv@mediflow.vn'),
                 ('xn', 'ha.lt@mediflow.vn'), ('cdha', 'huy.pq@mediflow.vn'), ('ns', 'tuan.dm@mediflow.vn'),
                 ('bn', 'an.hv@gmail.com'), ('bn2', 'uyen.pt@gmail.com'), ('bn3', 'son.nv@gmail.com')]:
        T[k] = dn(e)
    thieu = [k for k, v in T.items() if not v]
    return not thieu, 'thiếu: ' + ', '.join(thieu) if thieu else 'đăng nhập đủ 9 tài khoản mẫu'


tc('XT01', N, 'Đăng nhập email các vai trò', t_dang_nhap)
tc('XT02', N, 'Đăng nhập bằng số điện thoại', lambda: (bool(dn('0912345678')), 'an.hv qua SĐT'))
tc('XT03', N, 'Sai mật khẩu báo lỗi chung (401)', lambda: loi(*goi(None, '/auth/dang-nhap', 'POST',
    {'dinh_danh': 'an.hv@gmail.com', 'mat_khau': 'SaiMatKhau1'}), 401, 'không đúng'))
tc('XT04', N, 'Tài khoản bị khóa không đăng nhập được (403)', lambda: (lambda r: (r[0] == 403 and 'khóa' in r[1].get('detail', ''), f"{r[0]} {r[1].get('detail')}"))(
    goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': 'vinh.dv@gmail.com', 'mat_khau': 'Phongkham123'})))
tc('XT05', N, 'Tài khoản chưa xác thực email bị yêu cầu OTP (403)', lambda: (lambda r: (r[0] == 403 and 'xác thực' in json.dumps(r[1], ensure_ascii=False).lower(), f"{r[0]} {json.dumps(r[1], ensure_ascii=False)[:120]}"))(
    goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': 'lananh.mt@gmail.com', 'mat_khau': 'Phongkham123'})))
tc('XT06', N, 'Không có token gọi API cần đăng nhập → 401', lambda: loi(*goi(None, '/auth/toi'), 401))
tc('XT07', N, 'Bệnh nhân gọi API lễ tân → 403', lambda: loi(*goi(T['bn'], '/le-tan/lich-hen'), 403))
tc('XT08', N, 'Bác sĩ gọi API quản trị tài khoản → 403', lambda: loi(*goi(T['bs'], '/tai-khoan'), 403))


def ve_gio_that():
    goi(T['admin'], '/dev/dong-ho', 'POST', {'den': None})


def t_dong_ho():
    """Luồng khám cần khung giờ chưa bắt đầu trong hôm nay. Hết giờ làm / Chủ nhật: đưa đồng hồ máy chủ tới 06:50
    ngày làm việc kế tiếp (chế độ thử, tự về giờ thật sau 60 phút; kịch bản trả về ngay khi kết thúc)."""
    global NGAY, LECH
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if kg and not os.environ.get('KT_DOI_GIO'):
        return True, f'hôm nay còn {len(kg)} khung giờ, dùng giờ thật'
    s, ds = goi(T['letan'], '/dat-lich/ngay-trong?ma_ck=1')
    ngay = next((x['Ngay'] for x in ds or [] if x['Ngay'] > str(NGAY) and int(x.get('SoKhungTrong') or 0) > 0), None)
    if not ngay:
        return False, 'không có ngày làm việc nào còn khung trống trong 30 ngày tới'
    s, d = goi(T['admin'], '/dev/dong-ho', 'POST', {'den': f'{ngay}T06:50:00'})
    if s != 200:
        return False, f'không đổi được đồng hồ ({s} {d}): cần CHE_DO_THU=1 và backend đã cập nhật'
    atexit.register(ve_gio_that)
    LECH = datetime.datetime.fromisoformat(d['bay_gio']) - datetime.datetime.now()
    NGAY = datetime.date.fromisoformat(ngay)
    return True, f"ngoài giờ làm việc: đồng hồ máy chủ → {d['bay_gio']}"


def t_dang_ky():
    sdt = '09' + str(uuid.uuid4().int)[:8]
    email = f'kiemthu.{sdt}@gmail.com'
    S['dk_email'], S['dk_sdt'] = email, sdt
    s, d = goi(None, '/auth/dang-ky', 'POST', {'ho_ten': 'Nguyễn Hoàng Minh Khoa', 'ngay_sinh': '1995-05-05', 'gioi_tinh': 'NAM',
                                                'sdt': sdt, 'email': email, 'mat_khau': 'MatKhau123'})
    if s != 200:
        return False, f'{s} {d}'
    s, thu = goi(None, f'/dev/hop-thu?dinh_danh={email}')
    import re
    ma = next((m.group(0) for t in (thu or []) for m in [re.search(r'\b\d{6}\b', json.dumps(t, ensure_ascii=False))] if m), None)
    if not ma:
        return False, 'không thấy OTP trong hộp thư giả lập'
    s, d = goi(None, '/auth/xac-thuc-email', 'POST', {'dinh_danh': email, 'ma_otp': ma})
    tok = dn(email, 'MatKhau123')
    return s == 200 and bool(tok), f'xác thực {s}, đăng nhập {"được" if tok else "không"}'


tc('XT09', N, 'Đăng ký bệnh nhân mới + xác thực OTP', t_dang_ky)
tc('XT10', N, 'Đăng ký trùng email bị chặn', lambda: loi(*goi(None, '/auth/dang-ky', 'POST', {
    'ho_ten': 'Trùng', 'ngay_sinh': '1990-01-01', 'gioi_tinh': 'NU', 'sdt': '0999888777', 'email': 'an.hv@gmail.com',
    'mat_khau': 'MatKhau123'})))
tc('XT11', N, 'Mật khẩu yếu bị chặn (BR15)', lambda: loi(*goi(None, '/auth/dang-ky', 'POST', {
    'ho_ten': 'Yếu', 'ngay_sinh': '1990-01-01', 'gioi_tinh': 'NU', 'sdt': '0999888776', 'email': 'yeu.mk@gmail.com',
    'mat_khau': 'abcdefgh'})))
tc('XT16', N, 'Mật khẩu dưới 8 ký tự bị chặn (BR15)', lambda: loi(*goi(None, '/auth/dang-ky', 'POST', {
    'ho_ten': 'Ngắn', 'ngay_sinh': '1990-01-01', 'gioi_tinh': 'NU', 'sdt': '0999888775', 'email': 'ngan.mk@gmail.com',
    'mat_khau': 'Ab12345'}), 400, '8 ký tự'))


def t_quen_mk():
    email = S['dk_email']
    s, _ = goi(None, '/auth/quen-mat-khau', 'POST', {'dinh_danh': email})
    import re
    s2, thu = goi(None, f'/dev/hop-thu?dinh_danh={email}')
    ma = None
    for t in thu or []:
        m = re.search(r'\b\d{6}\b', json.dumps(t, ensure_ascii=False))
        if m and ('khôi phục' in json.dumps(t, ensure_ascii=False).lower() or 'mật khẩu' in json.dumps(t, ensure_ascii=False).lower()):
            ma = m.group(0)
            break
    if not ma:
        return False, f'quên mk {s}, không thấy OTP'
    s3, d3 = goi(None, '/auth/dat-lai-mat-khau', 'POST', {'dinh_danh': email, 'ma_otp': ma, 'mat_khau_moi': 'MatKhauMoi123'})
    return s3 == 200 and bool(dn(email, 'MatKhauMoi123')), f'đặt lại {s3} {d3}'


tc('XT12', N, 'Quên mật khẩu → OTP → đặt lại → đăng nhập mật khẩu mới', t_quen_mk)


def t_doi_mk_dang_xuat():
    email = S['dk_email']
    tok = dn(email, 'MatKhauMoi123')
    s, d = goi(tok, '/auth/doi-mat-khau', 'POST', {'mat_khau_cu': 'MatKhauMoi123', 'mat_khau_moi': 'MatKhau456'})
    tok2 = dn(email, 'MatKhau456')
    s2, _ = goi(tok2, '/auth/dang-xuat', 'POST')
    s3, _ = goi(tok2, '/auth/toi')
    return s == 200 and s2 == 200 and s3 == 401, f'đổi {s}, đăng xuất {s2}, token cũ {s3}'


tc('XT13', N, 'Đổi mật khẩu, đăng xuất làm token hết hiệu lực', t_doi_mk_dang_xuat)
# Bệnh nhân vừa đăng ký dùng cho các test đặt lịch, khám, hồ sơ: luôn chưa có lịch nên chạy lại nhiều lần được
T['bn2'] = dn(S['dk_email'], 'MatKhau456')
tc('XT14', N, 'Nhân viên mới phải đổi mật khẩu tạm trước khi dùng chức năng', lambda: (lambda tok: loi(*goi(tok, '/le-tan/lich-hen'), 403))(dn('hoa.pt@mediflow.vn')))
tc('XT15', N, 'Chuẩn bị giờ máy chủ cho luồng khám (đổi đồng hồ thử nếu ngoài giờ)', t_dong_ho)

# ===================== 2. Dat lich (benh nhan) =====================
N = '2. Đặt lịch khám (bệnh nhân)'


def t_tim_khung():
    s, ds = goi(T['bn2'], '/dat-lich/ngay-trong?ma_ck=1')
    ngay = [x for x in ds if x.get('SoKhung', 0) > 0 and x['Ngay'] > str(NGAY)]
    if not ngay:
        return False, f'không có ngày trống: {ds[:2]}'
    S['ngay_dat'] = ngay[0]['Ngay']
    S['kg'], S['kg_bs'], dung = [], {}, set()
    for n in ngay[:8]:
        s, kg = goi(T['bn2'], f"/dat-lich/khung-gio?ngay={n['Ngay']}&ma_ck=1")
        for k in kg[2:3]:
            if (k['MaBS'], n['Ngay']) not in dung:
                dung.add((k['MaBS'], n['Ngay']))
                S['kg'].append(k['MaKG'])
                S['kg_bs'][k['MaKG']] = (k['MaBS'], n['Ngay'])
    return len(S['kg']) >= 7, f"{len(ngay)} ngày trống; lấy {len(S['kg'])} khung ở {len(S['kg'])} ngày khác nhau"


tc('DL01', N, 'Xem bác sĩ, ngày còn trống, khung giờ theo chuyên khoa', t_tim_khung)


def t_dat():
    s, d = goi(T['bn2'], '/lich-hen', 'POST', {'ma_kg': S['kg'][0], 'ly_do': 'Đau đầu kéo dài', 'trieu_chung': 'Chóng mặt'})
    S['lk_bn2'] = (d or {}).get('ma_lk')
    s2, ds = goi(T['bn2'], '/lich-hen/cua-toi')
    lh = next((x for x in ds if x['MaLK'] == S['lk_bn2']), None)
    return s == 200 and lh and lh['TrangThai'] == 'CHO_XAC_NHAN', f"{s} → {lh and lh['TrangThai']}"


tc('DL02', N, 'Đặt lịch trên web → Chờ xác nhận (UC6.1), hiện trong Lịch hẹn của tôi', t_dat)
tc('DL03', N, 'Người khác đặt trùng khung giờ bị chặn', lambda: loi(*goi(T['bn3'], '/lich-hen', 'POST', {'ma_kg': S['kg'][0]})))


def t_br03():
    r = [goi(T['bn2'], '/lich-hen', 'POST', {'ma_kg': k}) for k in S['kg'][1:3]]
    S['lk_bn2_them'] = [x[1].get('ma_lk') for x in r]
    s, d = goi(T['bn2'], '/lich-hen', 'POST', {'ma_kg': S['kg'][3]})
    ok, gc = loi(s, d, 400, '3')
    return ok and [x[0] for x in r] == [200, 200], f'2 lịch thêm {[x[0] for x in r]}; lịch thứ 4: {gc}'


tc('DL04', N, 'Tối đa 3 lịch chưa hoàn thành (BR03)', t_br03)


def t_doi():
    S['lk_bn2_ds'] = S['lk_bn2_them']
    s, d = goi(T['bn2'], f"/lich-hen/{S['lk_bn2_ds'][-1]}/doi", 'POST', {'ma_kg': S['kg'][4]})
    return s == 200, f'{s} {d}'


tc('DL05', N, 'Đổi lịch sang khung giờ khác', t_doi)


def t_huy():
    s, d = goi(T['bn2'], f"/lich-hen/{S['lk_bn2_ds'][-1]}/huy", 'POST', {'ly_do': 'Bận việc đột xuất'})
    return s == 200, f'{s} {d}'


tc('DL06', N, 'Hủy lịch (khi chưa duyệt / trong 15 phút)', t_huy)


def t_cho():
    s, d = goi(T['bn3'], '/danh-sach-cho', 'POST', {'ma_ck': 1, 'ngay': S['ngay_dat'], 'buoi': 'SANG', 'ly_do': 'Muốn khám sớm'})
    s2, ds = goi(T['bn3'], '/danh-sach-cho')
    return s == 200 and len(ds) >= 1, f'{s} {d}; danh sách {len(ds or [])}'


tc('DL07', N, 'Không cho vào danh sách chờ khi ngày còn khung trống (UC6.8)', lambda: loi(*goi(T['bn3'], '/danh-sach-cho', 'POST',
    {'ma_ck': 1, 'ngay': S['ngay_dat'], 'buoi': 'CA_NGAY'}), 400, 'còn khung'))

# ===================== 3. Le tan =====================
N = '3. Lễ tân: lịch hẹn, tiếp đón'


def t_cho_duyet():
    # Lịch web vừa đặt nằm trong danh sách chờ duyệt của lễ tân
    s, ds = goi(T['letan'], '/le-tan/lich-hen?trang_thai=CHO_XAC_NHAN')
    return s == 200 and any(x['MaLK'] == S['lk_bn2'] for x in ds), f"{len(ds)} lịch chờ duyệt"


def t_duyet():
    s, d = goi(T['letan'], f"/le-tan/lich-hen/{S['lk_bn2']}/duyet", 'POST')
    s2, ds = goi(T['bn2'], '/lich-hen/cua-toi')
    lh = next((x for x in ds if x['MaLK'] == S['lk_bn2']), {})
    lai = loi(*goi(T['letan'], f"/le-tan/lich-hen/{S['lk_bn2']}/duyet", 'POST'), 400, 'thay đổi')
    return s == 200 and lh.get('TrangThai') == 'DA_XAC_NHAN' and lai[0], f"{s} → {lh.get('TrangThai')}; duyệt lại: {lai[1]}"


tc('LT01', N, 'Lịch đặt trên web nằm trong danh sách chờ lễ tân duyệt', t_cho_duyet)
tc('LT02', N, 'Lễ tân duyệt → Đã xác nhận; duyệt lại bị chặn', t_duyet)
tc('LT03', N, 'Hủy thay bệnh nhân phải có lý do', lambda: loi(*goi(T['letan'], f"/le-tan/lich-hen/{S['lk_bn2_ds'][0]}/huy", 'POST', {'ly_do': ''})))


def t_bn_moi():
    sdt = '08' + str(uuid.uuid4().int)[:8]
    s, d = goi(T['letan'], '/le-tan/benh-nhan', 'POST', {'ho_ten': 'Trần Văn Quốc Lực', 'ngay_sinh': '1970-03-03', 'gioi_tinh': 'NAM',
                                                        'sdt': sdt, 'dia_chi': 'Đà Nẵng'})
    S['bn_moi'], S['bn_moi_sdt'] = (d or {}).get('ma_bn'), sdt
    s2, ds = goi(T['letan'], f'/le-tan/benh-nhan?sdt={sdt}')
    return s == 200 and ds and ds[0]['MaBN'] == S['bn_moi'], f'{s} {d}; tìm thấy {len(ds or [])}'


tc('LT04', N, 'Tạo hồ sơ bệnh nhân chưa có tài khoản, tìm theo SĐT', lambda: (lambda tok: t_bn_moi())(None) if True else None)


def t_dat_ho():
    s, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': S['bn_moi'], 'ma_kg': S['kg'][6], 'kenh': 'DIEN_THOAI', 'ly_do': 'Gọi điện đặt'})
    S['lk_dat_ho'] = (d or {}).get('ma_lk')
    s2, ds = goi(T['letan'], f"/le-tan/lich-hen?ngay={S['kg_bs'][S['kg'][6]][1]}")
    lh = next((x for x in ds if x['MaLK'] == S['lk_dat_ho']), {})
    return s == 200 and lh.get('TrangThai') == 'DA_XAC_NHAN', f"{s} → {lh.get('TrangThai')}"


tc('LT05', N, 'Đặt lịch hộ qua điện thoại → xác nhận ngay (BR23)', t_dat_ho)


def t_cung_bs_khac_gio():
    """Cùng bệnh nhân được đặt thêm lịch với cùng bác sĩ trong ngày nếu khác giờ (VD sáng 10h, chiều 15h30)."""
    ma_bs, ngay = S['kg_bs'][S['kg'][6]]
    s, kg = goi(T['letan'], f"/dat-lich/khung-gio?ngay={ngay}&ma_bs={ma_bs}&ma_bn={S['bn_moi']}")
    khac = next((k for k in kg or [] if k['MaBS'] == ma_bs and not k.get('LyDoTrung')), None)
    if not khac:
        return False, f'không còn khung trống khác của bác sĩ {ma_bs} ngày {ngay}'
    s, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': S['bn_moi'], 'ma_kg': khac['MaKG'], 'kenh': 'DIEN_THOAI',
                                                       'ly_do': 'Khám thêm buổi chiều'})
    ma_lk = (d or {}).get('ma_lk')
    if ma_lk:
        goi(T['letan'], f'/le-tan/lich-hen/{ma_lk}/huy', 'POST', {'ly_do': 'Hủy theo yêu cầu'})
    return s == 200, f"lịch 2 lúc {khac['GioBatDau']} cùng bác sĩ: {s} {d}"


tc('LT09', N, 'Cùng bệnh nhân đặt 2 lịch cùng bác sĩ trong ngày, khác giờ → được phép', t_cung_bs_khac_gio)


def t_vang_lai():
    """Lễ tân xếp bệnh nhân vừa đăng ký vào khung giờ còn trống hôm nay (UC7.7), dùng cho phần khám bên dưới."""
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if not kg:
        return False, 'hôm nay không còn khung giờ chưa bắt đầu (chạy test trong giờ làm việc)'
    s, ds = goi(T['letan'], f"/le-tan/benh-nhan?sdt={S['dk_sdt']}")
    s, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': ds[0]['MaBN'], 'ma_kg': kg[0]['MaKG'], 'kenh': 'TAI_QUAY',
                                                       'ly_do': 'Khám vãng lai', 'trieu_chung': 'Mệt, khát nhiều'})
    S['lk_kham'], S['bs_kham'] = (d or {}).get('ma_lk'), kg[0]['MaBS']
    return s == 200, f"{s} → lượt {S['lk_kham']}, {kg[0]['GioBatDau']} với {kg[0].get('BacSi')}"


tc('LT06', N, 'Xếp bệnh nhân vãng lai vào khung giờ hôm nay', t_vang_lai)


def t_checkin():
    s, d = goi(T['letan'], f"/le-tan/lich-hen/{S['lk_kham']}/check-in", 'POST', {})
    return s == 200 and d.get('so_thu_tu'), f"STT {d.get('so_thu_tu')}, BHYT {d.get('TrangThaiBHYT')}"


tc('LT06b', N, 'Check-in, cấp số thứ tự, vào hàng chờ bác sĩ', t_checkin)
tc('LT07', N, 'Check-in lại lần hai bị chặn', lambda: loi(*goi(T['letan'], f"/le-tan/lich-hen/{S['lk_kham']}/check-in", 'POST', {})))
tc('LT08', N, 'Check-in lịch ngày khác bị chặn', lambda: loi(*goi(T['letan'], f"/le-tan/lich-hen/{S['lk_dat_ho']}/check-in", 'POST', {})))

# ===================== 4. Kham benh =====================
N = '4. Bác sĩ khám bệnh'
def email_nhan_vien(ma_nv):
    """Email của nhân viên theo MaNV, tra qua danh sách tài khoản của quản trị (mã tự tăng khác nhau giữa các CSDL)."""
    if 'email_nv' not in S:
        s, ds = goi(T['admin'], '/tai-khoan?tu_khoa=mediflow.vn')
        S['email_nv'] = {x['MaNV']: x['Email'] for x in ds or [] if x.get('MaNV')}
    return S['email_nv'][ma_nv]


BS = lambda: T['bs'] if S.get('bs_kham') in (None, 4) else dn(email_nhan_vien(S['bs_kham']))


def t_hang_cho():
    T['bsk'] = BS()
    s, ds = goi(T['bsk'], '/kham/hang-cho')
    return s == 200 and any(x['MaLK'] == S['lk_kham'] for x in ds), f'{len(ds)} người trong hàng chờ'


tc('KB01', N, 'Hàng chờ hôm nay có bệnh nhân vừa check-in', t_hang_cho)
tc('KB02', N, 'Bác sĩ khác không mở được lượt khám', lambda: loi(*goi(dn('mai.nt@mediflow.vn') if S.get('bs_kham') != 6 else T['bs'], f"/kham/{S['lk_kham']}"), 403))
tc('KB03', N, 'Gọi bệnh nhân vào khám', lambda: (lambda r: (r[0] == 200, f'{r[0]} {r[1]}'))(goi(T['bsk'], f"/kham/{S['lk_kham']}/goi", 'POST')))
tc('KB04', N, 'Huyết áp sai định dạng bị chặn', lambda: loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', {'huyet_ap': '120-80'})))


HO_SO_KB = {'mach': 82, 'huyet_ap': '130/85', 'nhiet_do': 37.2, 'can_nang': 60, 'chieu_cao': 160, 'trieu_chung': 'Mệt, khát nhiều',
            'kham_lam_sang': 'Tỉnh, tiếp xúc tốt', 'chan_doan_so_bo': 'Theo dõi đái tháo đường týp 2', 'loi_dan': 'Hạn chế đồ ngọt'}
# Kết luận sau khi có kết quả CLS: chẩn đoán xác định có mã ICD
KET_LUAN_KB = {**HO_SO_KB, 'ma_icd': 'E11.9', 'chan_doan': 'Đái tháo đường týp 2'}


def t_luu_ho_so():
    s, d = goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', HO_SO_KB)
    s2, ct = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    hs = ct.get('HoSo') or {}
    return s == 200 and hs.get('ChanDoanSoBo') == HO_SO_KB['chan_doan_so_bo'] and hs.get('MaICD') is None,         f"{s} sơ bộ: {hs.get('ChanDoanSoBo')}, ICD: {hs.get('MaICD')}"


tc('KB05', N, 'Lưu tạm hồ sơ với chẩn đoán sơ bộ bằng chữ, chưa cần mã ICD', t_luu_ho_so)


def t_tim_icd_benh_nhe():
    tim = lambda k: [x['MaICD'] for x in goi(T['bsk'], f'/kham/danh-muc/icd?tu_khoa={urllib.parse.quote(k)}')[1]]
    xay_xuoc, dau_dau, bong_gan, ma, tu_van = tim('xay xuoc'), tim('dau dau'), tim('bong gan co chan'), tim('t14'), tim('tu van')
    ok = 'T14.0' in xay_xuoc and dau_dau[:1] == ['R51'] and 'S93.4' in bong_gan and 'T14.0' in ma and 'Z71.9' in tu_van
    return ok, f'xây xước {xay_xuoc}, đau đầu {dau_dau}, bong gân {bong_gan}, T14 {ma}, tư vấn {tu_van}'


tc('KB05b', N, 'Tìm mã ICD bệnh nhẹ theo tên không dấu (xây xước, đau đầu, bong gân, tư vấn) hoặc mã', t_tim_icd_benh_nhe)


def don_metformin():
    s, thuoc = goi(T['bsk'], '/kham/danh-muc/thuoc')
    # Đái tháo đường týp 2: thuốc đầu tay là Metformin
    thuoc = [t for t in thuoc if 'metformin' in (t['HoatChat'] or '').lower()] or thuoc
    return [{'ma_thuoc': thuoc[0]['MaThuoc'], 'so_luong': 60, 'lieu_dung': '1 viên x 2 lần/ngày',
             'cach_dung': 'Uống ngay sau ăn sáng, tối', 'so_ngay_dung': 30}]


def t_chi_dinh():
    s, d = goi(T['bsk'], f"/kham/{S['lk_kham']}/chi-dinh", 'POST', {'ma_dv': [7, 6, 9, 11], 'yeu_cau': 'Làm theo thứ tự'})
    S['pcd'] = (d or {}).get('ma_pcd', [])
    s2, ct = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    icd = (ct.get('HoSo') or {}).get('MaICD')
    return s == 200 and len(S['pcd']) == 4 and icd is None, f'{s} {d}; mã ICD: {icd}'


tc('KB06', N, 'Chỉ định 4 dịch vụ CLS khi chưa có mã ICD (chỉ cần chẩn đoán sơ bộ)', t_chi_dinh)
tc('KB07', N, 'Hoàn tất bị chặn khi còn phiếu CLS chưa có kết quả', lambda: loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/hoan-tat", 'POST')))

# ===================== 5. Thu tien CLS cuoi buoi =====================
N = '5. Thu tiền CLS cuối buổi'
PCD = lambda ma_dv: S['pcd'][[7, 6, 9, 11].index(ma_dv)]


def t_khong_tam_thu():
    s, ds = goi(T['letan'], '/thu-ngan/tam-thu')
    s2, ct = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    tt = {p['TrangThai'] for p in ct['ChiDinh']}
    return s == 200 and not any(x['MaLK'] == S['lk_kham'] for x in ds) and tt == {'CHO_THUC_HIEN'}, f'trạng thái phiếu: {tt}'


tc('TT01', N, 'Chỉ định xong phiếu vào thẳng hàng chờ, không phải tạm thu', t_khong_tam_thu)


def t_thu_tu_goi_y():
    s, ct = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    thu_tu = [p['MaPCD'] for p in sorted(ct['ChiDinh'], key=lambda p: p.get('ThuTuGoiY') or 99)]
    # Đường huyết (nhịn ăn) đầu tiên, máu cùng phòng P103 làm luôn, rồi nội soi (sau đường huyết), X-quang cuối
    return thu_tu == [PCD(7), PCD(6), PCD(11), PCD(9)], f'{thu_tu}'


tc('TT06', N, 'Lộ trình tối ưu: nhịn ăn sớm, cùng phòng làm liền, nội soi sau đường huyết (BR18)', t_thu_tu_goi_y)


def tuyen_di(**tham_so):
    q = urllib.parse.urlencode({k: v for k, v in tham_so.items() if v is not None})
    return goi(T['bn2'], f"/lich-hen/hom-nay/{S['lk_kham']}/tuyen-di" + (f'?{q}' if q else ''))


def t_tuyen_di():
    s, d = tuyen_di()
    if s != 200:
        return False, f'{s} {d}'
    loai = [b['Loai'] for b in d['Buoc']]
    cls = [b['MaPCD'] for b in d['Buoc'] if b['Loai'] == 'CLS']
    s2, ct = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    luu = [p['MaPCD'] for p in sorted(ct['ChiDinh'], key=lambda p: p.get('ThuTuGoiY') or 99)]
    co_duong = sum(1 for b in d['Buoc'] if b['Duong'])
    ok = loai == ['CLS'] * 4 + ['KHAM', 'THU_NGAN'] and cls == luu and d['GoiY'] == cls[0] and co_duong >= 4 \
        and d['TongGiay'] > 0 and len(d['LuaChon']) == 4
    return ok, f"{loai}; CLS {cls} (đã lưu {luu}); {co_duong} chặng có đường; xong sau {d['TongGiay']} giây"


def t_tuyen_di_chon_phong():
    s, d = tuyen_di()
    khac = [c for c in d['LuaChon'] if c['HopLe'] and c['MaPCD'] != d['GoiY']]
    if not khac:
        return False, f"không có phòng khác đi đầu được: {d['LuaChon']}"
    s2, d2 = tuyen_di(tiep_theo=khac[0]['MaPCD'])
    dau = d2['Buoc'][0]['MaPCD'] if s2 == 200 else None
    # Gợi ý tối ưu (xong sớm + làm sớm dịch vụ nhịn ăn): chọn khác mà xong sớm hơn thì phải có lưu ý về nhịn ăn
    ok_lech = d2.get('ChamHonGiay', -1) >= 0 or bool(khac[0].get('LuuY'))
    return s2 == 200 and dau == khac[0]['MaPCD'] and ok_lech and d2['DaChon'] == dau, \
        f"{s2}: đi đầu {dau}, chậm hơn gợi ý {d2.get('ChamHonGiay')} giây, lưu ý: {khac[0].get('LuuY')}"


tc('TT07', N, 'Gợi ý tuyến đi: 4 phòng CLS → phòng khám → thu ngân, khớp thứ tự đã lưu, có đường trên sơ đồ', t_tuyen_di)
tc('TT08', N, 'Bệnh nhân chọn phòng khác đi trước: phòng đó đứng đầu, phần còn lại xếp lại, báo chậm hơn bao lâu', t_tuyen_di_chon_phong)
tc('TT09', N, 'Chọn nội soi trước đường huyết bị chặn (BR18)', lambda: loi(*tuyen_di(tiep_theo=PCD(11)), 400, 'trước'))
tc('TT10', N, 'Tránh cầu thang bộ vẫn có tuyến (đi thang máy)', lambda: (lambda r: (
    r[0] == 200 and r[1]['TranhCauThang'] and all(b['Duong'] or b['DiChuyenGiay'] == 0 for b in r[1]['Buoc']),
    f"{r[0]} đi bộ {r[1].get('TongDiBoGiay')} giây"))(tuyen_di(tranh_cau_thang='true')))
tc('TT11', N, 'Người khác không xem được tuyến đi của lượt khám này',
   lambda: loi(*goi(T['bn3'], f"/lich-hen/hom-nay/{S['lk_kham']}/tuyen-di"), 404))


def t_so_do_benh_nhan():
    s, sd = goi(T['bn2'], '/so-do-phong-kham')
    diem = [d for t in (sd or {}).get('Tang', []) for d in t['Diem']]
    sanh = next((d['MaDiem'] for d in diem if d['LoaiDiem'] == 'SANH'), None)
    p204 = next((d['MaDiem'] for d in diem if d.get('MaSoPhong') == 'P204'), None)
    s2, duong = goi(T['bn2'], f'/so-do-phong-kham/chi-duong?tu={sanh}&den={p204}')
    s3 = goi(T['bn2'], '/quan-ly/mat-bang')[0]
    return s == 200 and len(sd['Tang']) >= 1 and s2 == 200 and duong['Diem'][0] == sanh and duong['Diem'][-1] == p204 \
        and s3 == 403, f"{len(sd['Tang'])} tầng; sảnh → P204 {s2} {duong.get('TongGiay')} giây; trang quản trị {s3}"


tc('TT12', N, 'Bệnh nhân xem sơ đồ phòng khám và tự tìm đường (không vào được trang quản trị sơ đồ)', t_so_do_benh_nhan)

# ===================== 6. Can lam sang =====================
N = '6. Cận lâm sàng'
PCD = lambda ma_dv: S['pcd'][[7, 6, 9, 11].index(ma_dv)]


def t_bs_truc():
    """UC4.5: phòng CLS có ca trực thì chỉ bác sĩ đang trực thao tác được; đổi tài khoản thử sang người đang trực."""
    doi = []
    for k in ('xn', 'cdha', 'ns'):
        s, hc = goi(T[k], '/cls/hang-cho')
        truc = (hc or {}).get('CaTruc')
        if truc and not truc.get('LaToi'):
            S[f'{k}_khong_truc'] = T[k]
            T[k] = dn(email_nhan_vien(truc['MaBS']))
            doi.append(f"{k} → {truc['HoTen']}")
    return all(T[k] for k in ('xn', 'cdha', 'ns')), '; '.join(doi) or 'các tài khoản thử đang trực (hoặc phòng chưa xếp ca)'


def t_khong_truc_bi_chan():
    tk = S.get('xn_khong_truc')
    if not tk:
        return True, 'bỏ qua: bác sĩ xét nghiệm mẫu đang trực hoặc phòng chưa xếp ca trực'
    xem = goi(tk, '/cls/hang-cho')[0]
    return (lambda r: (r[0] and xem == 200, f'xem hàng chờ {xem}; bắt đầu phiếu: {r[1]}'))(
        loi(*goi(tk, f'/cls/phieu/{PCD(7)}/bat-dau', 'POST'), 403, 'ca trực'))


tc('CLS00', N, 'Đăng nhập bác sĩ đang trực của từng phòng CLS', t_bs_truc)
tc('CLS00b', N, 'Bác sĩ cùng phòng không có ca trực: xem được, không thao tác được phiếu', t_khong_truc_bi_chan)
tc('CLS01', N, 'Hàng chờ phòng xét nghiệm có 2 phiếu vừa chỉ định', lambda: (lambda r: (sum(1 for p in r[1]['DangCho'] if p['MaLK'] == S['lk_kham']) == 2, f"phòng {r[1]['Phong']['MaSoPhong']}: {len(r[1]['DangCho'])} phiếu"))(goi(T['xn'], '/cls/hang-cho')))
tc('CLS02', N, 'Nội soi bị chặn khi chưa làm đường huyết (BR18)', lambda: loi(*goi(T['ns'], f'/cls/phieu/{PCD(11)}/bat-dau', 'POST'), 400, 'trước'))
tc('CLS03', N, 'Phòng khác không mở được phiếu (BR11)', lambda: loi(*goi(T['xn'], f'/cls/phieu/{PCD(9)}'), 403))


def t_xn():
    r = []
    for dv, cs in [(7, [{'ma_chi_so': 6, 'gia_tri': 7.4}]), (6, [{'ma_chi_so': i, 'gia_tri': v} for i, v in [(1, 11.2), (2, 4.6), (3, 135), (4, 260), (5, 72)]])]:
        r.append(goi(T['xn'], f'/cls/phieu/{PCD(dv)}/bat-dau', 'POST')[0])
        r.append(goi(T['xn'], f'/cls/phieu/{PCD(dv)}/ket-qua', 'POST', {'chi_so': cs, 'nhan_xet': 'Mẫu đạt yêu cầu'})[0])
    return r == [200] * 4, f'{r}'


tc('CLS04', N, 'Xét nghiệm: bắt đầu và trả kết quả chỉ số', t_xn)


def t_chua_du_ket_qua():
    """Mới có kết quả xét nghiệm, X-quang và nội soi chưa xong: lượt vẫn Chờ CLS, bác sĩ chưa gọi lại được."""
    s, lk = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    goi_lai = loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/goi", 'POST'), 400, 'đã có kết quả')
    tt = (lk or {}).get('TrangThai')
    return tt == 'CHO_CLS' and goi_lai[0], f'trạng thái {tt}; gọi lại: {goi_lai[1]}'


tc('CLS04b', N, 'Mới có một phần kết quả → vẫn Chờ CLS, bác sĩ chưa gọi lại được', t_chua_du_ket_qua)
tc('CLS05', N, 'Thiếu kết luận CĐHA bị chặn', lambda: (goi(T['cdha'], f'/cls/phieu/{PCD(9)}/bat-dau', 'POST'),
                                                        loi(*goi(T['cdha'], f'/cls/phieu/{PCD(9)}/ket-qua', 'POST', {'mo_ta': 'Phim'})))[1])


KQ_XQ = {'mo_ta': 'Hai phế trường sáng', 'ket_luan': 'Chưa thấy bất thường'}
tc('CLS06a', N, 'X-quang chưa có ảnh thì không trả được kết quả (UC9.3 4a)',
   lambda: loi(*goi(T['cdha'], f'/cls/phieu/{PCD(9)}/ket-qua', 'POST', KQ_XQ), 400, 'ảnh'))


def t_xq():
    # Luồng UC9.3: tải ảnh phim ngay khi đang chụp, sau đó mới trả kết quả
    s2, t = goi(T['cdha'], f'/cls/phieu/{PCD(9)}/tep', 'POST', tep={'tep': ('phim.png', png(), 'image/png'), 'mo_ta': 'Phim thẳng'})
    s3, _ = goi(T['cdha'], f'/cls/phieu/{PCD(9)}/tep', 'POST', tep={'tep': ('gia.png', b'khong phai anh', 'image/png')})
    s, d = goi(T['cdha'], f'/cls/phieu/{PCD(9)}/ket-qua', 'POST', KQ_XQ)
    S['tep_xq'] = (t or {}).get('DuongDan')
    return s == 200 and s2 == 200 and s3 == 400, f'ảnh {s2}, tệp giả {s3}, trả kết quả {s}'


tc('CLS06', N, 'X-quang: tải ảnh khi đang chụp, chặn tệp giả, rồi trả kết quả', t_xq)


def t_tep_bao_mat():
    goc = B[:-4]   # bỏ /api
    duong = S['tep_xq']
    with urllib.request.urlopen(goc + duong, timeout=30) as r:
        ok = r.status == 200 and r.headers.get('Content-Type', '').startswith('image/png')
    sai = goi(None, duong.replace('/api', '', 1).replace('ky=', 'ky=0'))[0]
    tren_dia = goi(None, '/tep/ket-qua-cls/' + duong.split('/')[-1])[0]   # đường lưu trữ cũ không còn mở công khai
    return ok and sai in (401, 403) and tren_dia == 404, f'có chữ ký 200 ảnh PNG: {ok}; chữ ký sai {sai}; đường dẫn trực tiếp {tren_dia}'


tc('CLS06b', N, 'Ảnh kết quả chỉ mở được bằng đường dẫn có chữ ký', t_tep_bao_mat)


def t_ns():
    a = goi(T['ns'], f'/cls/phieu/{PCD(11)}/bat-dau', 'POST')[0]
    b = loi(*goi(T['ns'], f'/cls/phieu/{PCD(11)}/ket-qua', 'POST', {'ket_luan': 'Viêm dạ dày', 'da_nhin_an': True, 'da_ky_dong_y': False}), 400, 'cam kết')
    goi(T['ns'], f'/cls/phieu/{PCD(11)}/tep', 'POST', tep={'tep': ('hang-vi.png', png(), 'image/png'), 'mo_ta': 'Hang vị'})
    c = goi(T['ns'], f'/cls/phieu/{PCD(11)}/ket-qua', 'POST', {'mo_ta': 'Hang vị xung huyết', 'ket_luan': 'Viêm dạ dày', 'da_nhin_an': True,
                                                            'da_ky_dong_y': True, 'co_sinh_thiet': True, 'so_mau_sinh_thiet': 2, 'vi_tri_sinh_thiet': 'Hang vị'})[0]
    return a == 200 and b[0] and c == 200, f'bắt đầu {a}; thiếu cam kết: {b[1]}; trả {c}'


tc('CLS07', N, 'Nội soi: bắt buộc cam kết, ghi sinh thiết', t_ns)
tc('CLS07b', N, 'Bác sĩ chỉ định thấy ảnh kết quả và nhận thông báo từng kết quả', lambda: (lambda ct, tb: (
    any(p.get('Tep') for p in ct['ChiDinh']) and any('Có kết quả' in x['TieuDe'] for x in tb.get('ds', tb) if isinstance(x, dict)),
    f"phiếu có ảnh: {sum(1 for p in ct['ChiDinh'] if p.get('Tep'))}"))(goi(T['bsk'], f"/kham/{S['lk_kham']}")[1], goi(T['bsk'], '/thong-bao')[1]))
LOI_NHAN = 'Nghi tổn thương thùy dưới phổi phải, đề nghị chụp CT ngực'


def t_gui_bac_si():
    s, _ = goi(T['cdha'], f'/cls/phieu/{PCD(9)}/gui-bac-si', 'POST', {'loi_nhan': LOI_NHAN, 'khan_cap': True})
    s2, ct = goi(T['cdha'], f'/cls/phieu/{PCD(9)}')
    g = next((x for x in ct.get('DaGui', []) if x['LoiNhan'] == LOI_NHAN), {})
    return s == 200 and g.get('KhanCap') and g.get('ThoiDiemXem') is None, f"{s}, {len(ct.get('DaGui', []))} lần gửi, khẩn {g.get('KhanCap')}"


def t_bs_thay_loi_nhan():
    s, ct = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    p = next(x for x in ct['ChiDinh'] if x['MaPCD'] == PCD(9))
    s2, tb = goi(T['bsk'], '/thong-bao')
    ds_tb = tb.get('ds', tb) if isinstance(tb, dict) else tb
    co_tb = any(x['TieuDe'].startswith('KHẨN') and LOI_NHAN in x['NoiDung'] for x in ds_tb if isinstance(x, dict))
    return any(g['LoiNhan'] == LOI_NHAN for g in p.get('GuiBS', [])) and co_tb, f"lời nhắn trên màn hình khám, thông báo khẩn: {co_tb}"


def t_da_xem():
    s, d = goi(T['bsk'], f"/kham/{S['lk_kham']}/ket-qua-cls/da-xem", 'POST')
    s2, ct = goi(T['cdha'], f'/cls/phieu/{PCD(9)}')
    return s == 200 and d['so_luong'] >= 1 and all(g['ThoiDiemXem'] for g in ct['DaGui']), f"{s} đánh dấu {d.get('so_luong')} lần gửi"


def t_bn_khong_thay_loi_nhan():
    s, d = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    s2, ds = goi(T['admin'], f"/tai-khoan?tu_khoa={d['BenhNhan']['SDT']}")
    email = next((x['Email'] for x in ds if x.get('MaBN') == d['BenhNhan']['MaBN']), None)
    if not email:
        return True, 'bệnh nhân không có tài khoản (bỏ qua)'
    tok = T['bn2'] if email == S.get('dk_email') else dn(email)
    s3, ct = goi(tok, f"/ho-so-suc-khoe/{S['lk_kham']}")
    lo = [p['MaPCD'] for p in ct.get('ChiDinh', []) if 'GuiBS' in p or LOI_NHAN in json.dumps(p, ensure_ascii=False)]
    return s3 == 200 and not lo, f"{s3}, phiếu lộ lời nhắn: {lo}"


tc('GK01', N, 'CĐHA gửi kết quả cho bác sĩ chỉ định kèm lời nhắn, đánh dấu khẩn', t_gui_bac_si)
tc('GK02', N, 'Gửi không có lời nhắn bị chặn', lambda: loi(*goi(T['cdha'], f'/cls/phieu/{PCD(9)}/gui-bac-si', 'POST', {'loi_nhan': ' '}), 400, 'lời nhắn'))
tc('GK03', N, 'Phòng khác không gửi được kết quả phiếu này', lambda: loi(*goi(T['xn'], f'/cls/phieu/{PCD(9)}/gui-bac-si', 'POST', {'loi_nhan': 'x'}), 403))
tc('GK04', N, 'Bác sĩ thấy lời nhắn trên màn hình khám và thông báo KHẨN', t_bs_thay_loi_nhan)
tc('GK05', N, 'Bác sĩ mở kết quả → phòng CĐHA thấy Đã xem', t_da_xem)
tc('CLS08', N, 'Đủ kết quả → lượt khám về hàng chờ bác sĩ (Đã có kết quả)', lambda: (lambda r: (r[1]['TrangThai'] == 'DA_CO_KET_QUA', r[1]['TrangThai']))(goi(T['bsk'], f"/kham/{S['lk_kham']}")))


def t_dieu_chinh():
    s, d = goi(T['xn'], f'/cls/phieu/{PCD(7)}/ket-qua', 'PUT', {'chi_so': [{'ma_chi_so': 6, 'gia_tri': 7.1}], 'nhan_xet': 'Sửa', 'ly_do_dieu_chinh': 'Nhập nhầm'})
    s2, ct = goi(T['xn'], f'/cls/phieu/{PCD(7)}')
    return s == 200 and ct['KetQua']['PhienBan'] == 2 and len(ct['KetQua']['LichSu']) == 1, f"{s}, bản {ct['KetQua']['PhienBan']}"


tc('CLS09', N, 'Điều chỉnh kết quả lưu bản cũ (UC14.7)', t_dieu_chinh)

# ===================== 4b. Hoan tat kham =====================
N = '4. Bác sĩ khám bệnh'


def t_hoan_tat():
    a = goi(T['bsk'], f"/kham/{S['lk_kham']}/goi", 'POST')[0]
    don = don_metformin()
    chan_icd = loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', KET_LUAN_KB), 400, 'kết luận')
    chan_don = loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', {**HO_SO_KB, 'don_thuoc': don}), 400, 'xác nhận')
    chan_ht = loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/hoan-tat", 'POST'), 400, 'xác nhận')
    x = goi(T['bsk'], f"/kham/{S['lk_kham']}/xac-nhan-ket-qua-cls", 'POST')[0]
    # Đã xác nhận, kê đơn nhưng chưa chọn mã ICD: hoàn tất bị chặn
    k0 = goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', {**HO_SO_KB, 'don_thuoc': don})[0]
    thieu_icd = loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/hoan-tat", 'POST'), 400, 'ICD')
    k = goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', {**KET_LUAN_KB, 'don_thuoc': don})[0]
    b, d = goi(T['bsk'], f"/kham/{S['lk_kham']}/hoan-tat", 'POST')
    hs = goi(T['bsk'], f"/kham/{S['lk_kham']}")[1].get('HoSo') or {}
    ok = a == 200 and chan_icd[0] and chan_don[0] and chan_ht[0] and x == 200 and k0 == 200 and thieu_icd[0] and k == 200         and b == 200 and hs.get('MaICD') == 'E11.9' and hs.get('ChanDoanSoBo') == HO_SO_KB['chan_doan_so_bo']
    return ok, (f'gọi lại {a}; chặn chọn ICD trước kết luận: {chan_icd[1]}; chặn kê đơn: {chan_don[1]}; chặn hoàn tất: {chan_ht[1]}; '
                f'xác nhận {x}; thiếu ICD: {thieu_icd[1]}; kết luận + kê đơn {k}; hoàn tất {b} {d}; ICD {hs.get("MaICD")}')


tc('KB08', N, 'Chưa xác nhận CLS thì chặn chọn ICD, kê đơn, hoàn tất; thiếu ICD chặn hoàn tất; kết luận ICD rồi hoàn tất', t_hoan_tat)


def t_hoa_don_co_cls():
    s, ds = goi(T['letan'], '/thanh-toan/hoa-don')
    hd = next((x for x in ds if x['MaLK'] == S['lk_kham']), None)
    if not hd:
        return False, 'không thấy hóa đơn của lượt khám'
    s2, ct = goi(T['letan'], f"/thanh-toan/hoa-don/{hd['MaHD']}")
    cls = [d for d in ct.get('ChiTiet', ct.get('Dong', [])) if d.get('LoaiMuc') == 'CLS']
    return len(cls) == 4 and float(hd['DaTamThu']) == 0, f"{len(cls)} dòng CLS, đã tạm thu {hd['DaTamThu']}, còn phải thu {hd['ConPhaiThu']}"


tc('KB08b', N, 'Hóa đơn cuối buổi gộp đủ 4 dịch vụ CLS chưa thu', t_hoa_don_co_cls)
tc('KB09', N, 'Sửa hồ sơ sau khi hoàn tất bị chặn (BR06)', lambda: loi(*goi(T['bsk'], f"/kham/{S['lk_kham']}/ho-so", 'PUT', {'chan_doan': 'Sửa'})))
tc('KB10', N, 'Bổ sung ghi chú sau hoàn tất', lambda: (lambda r: (r[0] == 200, f'{r[0]}'))(goi(T['bsk'], f"/kham/{S['lk_kham']}/ghi-chu", 'POST', {'noi_dung': 'Hẹn xét nghiệm lại sau 3 tháng'})))
tc('KB11', N, 'Kết quả CLS không sửa được sau khi hoàn tất', lambda: loi(*goi(T['xn'], f'/cls/phieu/{PCD(7)}/ket-qua', 'PUT', {'chi_so': [{'ma_chi_so': 6, 'gia_tri': 6}], 'ly_do_dieu_chinh': 'x'})))


def t_ho_so_bn():
    s, d = goi(T['bsk'], f"/kham/{S['lk_kham']}")
    tk = None
    # Benh nhan cua luot kham dang nhap: tim tai khoan qua admin
    s2, ds = goi(T['admin'], f"/tai-khoan?tu_khoa={d['BenhNhan']['SDT']}")
    email = next((x['Email'] for x in ds if x.get('MaBN') == d['BenhNhan']['MaBN']), None)
    if not email:
        return True, 'bệnh nhân không có tài khoản (bỏ qua phần xem của bệnh nhân)'
    tok = T['bn2'] if email == S.get('dk_email') else dn(email)
    s3, hs = goi(tok, '/ho-so-suc-khoe')
    s4, ct = goi(tok, f"/ho-so-suc-khoe/{S['lk_kham']}")
    return s4 == 200 and any(p.get('Tep') for p in ct['ChiDinh']), f'{len(hs)} lần khám; chi tiết có ảnh: {any(p.get("Tep") for p in ct["ChiDinh"])}'


tc('KB12', N, 'Bệnh nhân xem hồ sơ sức khỏe có kết quả CLS và ảnh', t_ho_so_bn)
tc('GK06', '6. Cận lâm sàng', 'Bệnh nhân không thấy lời nhắn nội bộ trong hồ sơ', t_bn_khong_thay_loi_nhan)

# ===================== 7. Lich lam viec =====================
N = '7. Lịch làm việc'
def ngay_ca_trong():
    tu, den = NGAY + datetime.timedelta(days=8), NGAY + datetime.timedelta(days=60)
    s, ca = goi(T['bs'], f'/lich-lam-viec/ca?tu_ngay={tu}&den_ngay={den}&ma_bs=4')
    s, dk = goi(T['admin'], '/lich-lam-viec/dang-ky?trang_thai=CHO_DUYET&ma_bs=4')
    da_co = {(str(c.get('NgayLam')), c.get('CaLam')) for c in ca + dk}
    d = tu
    while d.weekday() == 6 or (str(d), 'CHIEU') in da_co:
        d += datetime.timedelta(days=1)
    return d


NGAY_CA = ngay_ca_trong()


def t_dang_ky_ca():
    s, d = goi(T['bs'], '/lich-lam-viec/dang-ky', 'POST', {'ngay': str(NGAY_CA), 'ca_lam': 'CHIEU', 'ghi_chu': 'Đăng ký thêm buổi chiều'})
    S['dk_ca'] = (d or {}).get('ma_dk')
    s2, ds = goi(T['admin'], '/lich-lam-viec/dang-ky?trang_thai=CHO_DUYET')
    S['dk_thay'] = any(x['MaDK'] == S['dk_ca'] for x in ds)
    return s == 200 and S['dk_thay'], f'{s} {d}; quản trị thấy trong danh sách chờ duyệt: {S["dk_thay"]}'


tc('LV01', N, 'Bác sĩ đăng ký ca, quản trị thấy chờ duyệt', t_dang_ky_ca)


def t_duyet_ca():
    s, phong = goi(T['admin'], f'/lich-lam-viec/phong?ma_bs=4&ngay={NGAY_CA}&ca_lam=CHIEU')
    trong = [p for p in phong if not p.get('BacSiDangDung')]
    s, d = goi(T['admin'], f"/lich-lam-viec/dang-ky/{S['dk_ca']}/duyet", 'POST', {'ma_phong': trong[0]['MaPhong'], 'thoi_luong': 15})
    s2, ca = goi(T['bs'], f'/lich-lam-viec/ca?tu_ngay={NGAY_CA}&den_ngay={NGAY_CA}')
    S['ca'] = next((c['MaCa'] for c in ca if c.get('CaLam') == 'CHIEU' and c.get('MaBS') == 4), None)
    return s == 200 and S['ca'], f'{s} {d}; ca {S["ca"]}'


tc('LV02', N, 'Duyệt đăng ký → tạo ca và khung giờ', t_duyet_ca)


def t_khoa():
    s, ct = goi(T['bs'], f"/lich-lam-viec/ca/{S['ca']}")
    kg = [k['MaKG'] for k in ct['KhungGio'][:2]]
    a = goi(T['bs'], '/lich-lam-viec/khung-gio/khoa', 'POST', {'ma_kg': kg, 'ly_do': 'Họp chuyên môn'})[0]
    b = goi(T['bs'], '/lich-lam-viec/khung-gio/mo', 'POST', {'ma_kg': kg})[0]
    return a == 200 and b == 200, f'khóa {a}, mở {b}'


tc('LV03', N, 'Bác sĩ khóa / mở khung giờ của mình', t_khoa)
tc('LV04', N, 'Hủy ca (bác sĩ nghỉ)', lambda: (lambda r: (r[0] == 200, f'{r[0]} {r[1]}'))(goi(T['admin'], f"/lich-lam-viec/ca/{S['ca']}/huy", 'POST', {'ly_do': 'Nghỉ phép'})))

# UC4.5: xin nghi / doi ca. Dung cap bac si moi cung khoa (dữ liệu thử V2) va ngay 16-30 ngay toi (chua co lich mau),
# moi lan chay tu tao ca rieng nen chay lai nhieu lan van duoc.
CAP_BS = [('quan.dh@mediflow.vn', 'yen.ptt@mediflow.vn'), ('kien.lt@mediflow.vn', 'thao.nm@mediflow.vn'),
          ('son.hv@mediflow.vn', 'linh.dk@mediflow.vn'), ('phuc.tm@mediflow.vn', 'giang.vt@mediflow.vn'),
          ('dung.na@mediflow.vn', 'hanh.lt@mediflow.vn')]


def dn_nv(email):
    s, d = goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': email, 'mat_khau': 'Phongkham123'})
    return (d.get('Token'), d.get('MaNV')) if s == 200 else (None, None)


def ca_cua(ma_bs, ngay):
    s, ds = goi(T['admin'], f'/lich-lam-viec/ca?tu_ngay={ngay}&den_ngay={ngay}&ma_bs={ma_bs}')
    return {c['CaLam']: c for c in ds or []}


def phong_trong(ma_bs, ngay, ca):
    s, ds = goi(T['admin'], f'/lich-lam-viec/phong?ma_bs={ma_bs}&ngay={ngay}&ca_lam={ca}')
    return [x['MaPhong'] for x in ds or [] if not x.get('BacSiDangDung')]


def tao_ca(ma_bs, ngay, ca, tru=()):
    phong = [x for x in phong_trong(ma_bs, ngay, ca) if x not in tru]
    if not phong:
        return None, None
    goi(T['admin'], '/lich-lam-viec/ca', 'POST', {'ma_bs': ma_bs, 'ma_phong': phong[0], 'ca_lam': [ca], 'tu_ngay': str(ngay),
                                                 'den_ngay': str(ngay), 'thu': [], 'thoi_luong': 15})
    return ca_cua(ma_bs, ngay).get(ca, {}).get('MaCa'), phong[0]


def chuan_bi_doi_ca():
    """Tim cap bac si cung khoa va ngay ca hai chua co ca nao; tao ca sang cho ca hai (phong khac nhau)."""
    for e1, e2 in CAP_BS:
        (t1, nv1), (t2, nv2) = dn_nv(e1), dn_nv(e2)
        if not t1 or not t2:
            continue
        for lech in range(16, 29):
            d = NGAY + datetime.timedelta(days=lech)
            if d.weekday() == 6 or ca_cua(nv1, d) or ca_cua(nv2, d):
                continue
            ca1, p1 = tao_ca(nv1, d, 'SANG')
            ca2, _ = tao_ca(nv2, d, 'SANG', tru=(p1,))
            if ca1 and ca2:
                S['dc'] = {'t1': t1, 'nv1': nv1, 't2': t2, 'nv2': nv2, 'ngay': d, 'ca1': ca1, 'ca2': ca2}
                return True
    return False


def t_nghi_chuyen_lich():
    if not chuan_bi_doi_ca():
        return False, 'không tìm được cặp bác sĩ và ngày trống để thử'
    dc = S['dc']
    s, ct = goi(T['admin'], f"/lich-lam-viec/ca/{dc['ca1']}")
    kg = ct['KhungGio'][4]
    sdt = '08' + str(uuid.uuid4().int)[:8]
    s, bn = goi(T['letan'], '/le-tan/benh-nhan', 'POST', {'ho_ten': 'Nguyễn Văn Đông Hải', 'ngay_sinh': '1980-01-01',
                                                         'gioi_tinh': 'NAM', 'sdt': sdt, 'dia_chi': 'Thái Nguyên'})
    s, lh = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': (bn or {}).get('ma_bn'), 'ma_kg': kg['MaKG'],
                                                        'kenh': 'DIEN_THOAI', 'ly_do': 'Đau họng, sốt nhẹ'})
    S['dc']['lk'] = (lh or {}).get('ma_lk')
    s, yc = goi(dc['t1'], '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': dc['ca1'], 'loai': 'NGHI', 'ly_do': 'Đi hội thảo'})
    s2, kq = goi(T['admin'], f"/lich-lam-viec/yeu-cau/{(yc or {}).get('ma_yc')}/duyet", 'POST')
    s3, ds = goi(T['letan'], f"/le-tan/lich-hen?ngay={dc['ngay']}")
    lk = next((x for x in ds or [] if x['MaLK'] == S['dc']['lk']), {})
    con_ca = ca_cua(dc['nv1'], dc['ngay'])
    # Bác sĩ nhận là bác sĩ cùng khoa có ca trống ít lịch nhất đúng giờ đó (có thể không phải bác sĩ thứ hai vừa tạo ca)
    ok = s2 == 200 and (kq or {}).get('so_chuyen') == 1 and lk.get('MaBS') not in (None, dc['nv1']) \
        and lk.get('TrangThai') == 'DA_XAC_NHAN' and lk.get('GioBatDau', '')[:5] == kg['GioBatDau'][:5] and not con_ca
    return ok, f"duyệt {s2} {kq}; lịch {lk.get('MaLichHen')} → BS {lk.get('MaBS')} lúc {lk.get('GioBatDau')} ({lk.get('TrangThai')}); ca cũ còn: {bool(con_ca)}"


def t_doi_ca():
    dc = S.get('dc')
    if not dc:
        return False, 'bỏ qua: LV06 không chuẩn bị được ca'
    ca_chieu, _ = tao_ca(dc['nv1'], dc['ngay'], 'CHIEU')
    sai = loi(*goi(T['bs'], '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': ca_chieu, 'loai': 'NGHI', 'ly_do': 'x'}), 403)
    s, yc = goi(dc['t1'], '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': ca_chieu, 'loai': 'DOI', 'ngay_moi': str(dc['ngay']),
                                                             'ca_moi': 'SANG', 'ly_do': 'Đổi lịch cá nhân'})
    trung = loi(*goi(dc['t1'], '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': ca_chieu, 'loai': 'NGHI', 'ly_do': 'x'}), 400, 'chờ duyệt')
    s2, kq = goi(T['admin'], f"/lich-lam-viec/yeu-cau/{(yc or {}).get('ma_yc')}/duyet", 'POST')
    ca = ca_cua(dc['nv1'], dc['ngay'])
    ok = sai[0] and trung[0] and s2 == 200 and 'SANG' in ca and 'CHIEU' not in ca and (kq or {}).get('ma_ca_moi') == ca['SANG']['MaCa']
    if 'SANG' in ca:
        goi(T['admin'], f"/lich-lam-viec/ca/{ca['SANG']['MaCa']}/huy", 'POST', {'ly_do': 'Hủy theo yêu cầu'})
    return ok, f"BS khác gửi: {sai[1]}; gửi trùng: {trung[1]}; duyệt {s2} {kq}; ca sau duyệt: {sorted(ca)}"


def t_tu_choi_va_rut():
    dc = S.get('dc')
    if not dc:
        return False, 'bỏ qua: LV06 không chuẩn bị được ca'
    ca_chieu, _ = tao_ca(dc['nv1'], dc['ngay'], 'CHIEU')
    s, yc = goi(dc['t1'], '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': ca_chieu, 'loai': 'NGHI', 'ly_do': 'Việc gia đình'})
    ma = (yc or {}).get('ma_yc')
    thieu = loi(*goi(T['admin'], f'/lich-lam-viec/yeu-cau/{ma}/tu-choi', 'POST', {'ly_do': ' '}), 400, 'lý do')
    s2, _ = goi(T['admin'], f'/lich-lam-viec/yeu-cau/{ma}/tu-choi', 'POST', {'ly_do': 'Không còn bác sĩ thay thế'})
    con = 'CHIEU' in ca_cua(dc['nv1'], dc['ngay'])
    s3, yc2 = goi(dc['t1'], '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': ca_chieu, 'loai': 'NGHI', 'ly_do': 'Gửi lại'})
    s4, _ = goi(dc['t1'], f"/lich-lam-viec/yeu-cau/{(yc2 or {}).get('ma_yc')}/rut", 'POST')
    s5, ds = goi(dc['t1'], '/lich-lam-viec/yeu-cau/cua-toi')
    tt = {x['MaYC']: x['TrangThai'] for x in ds or []}
    goi(T['admin'], f'/lich-lam-viec/ca/{ca_chieu}/huy', 'POST', {'ly_do': 'Hủy theo yêu cầu'})
    ok = thieu[0] and s2 == 200 and con and s4 == 200 and tt.get(ma) == 'TU_CHOI' and tt.get((yc2 or {}).get('ma_yc')) == 'DA_HUY'
    return ok, f'thiếu lý do: {thieu[1]}; từ chối {s2}, ca còn: {con}; rút {s4}; trạng thái {tt.get(ma)}/{tt.get((yc2 or {}).get("ma_yc"))}'


def t_ca_truc_cls():
    """Bac si CLS co ca truc phong CLS (khong sinh khung gio) va xin nghi duoc."""
    t_xn, nv_xn = dn_nv('ha.lt@mediflow.vn')
    for lech in range(16, 29):
        d = NGAY + datetime.timedelta(days=lech)
        if d.weekday() == 6 or 'CHIEU' in ca_cua(nv_xn, d):
            continue
        s, kq = goi(T['admin'], '/lich-lam-viec/ca', 'POST', {'ma_bs': nv_xn, 'ma_phong': 3, 'ca_lam': ['CHIEU'],
                                                            'tu_ngay': str(d), 'den_ngay': str(d), 'thu': [], 'thoi_luong': 15})
        if s != 200 or not (kq or {}).get('so_ca'):
            continue
        ca = ca_cua(nv_xn, d)['CHIEU']
        s1, yc = goi(t_xn, '/lich-lam-viec/yeu-cau', 'POST', {'ma_ca': ca['MaCa'], 'loai': 'NGHI', 'ly_do': 'Nghỉ phép'})
        s2, kq2 = goi(T['admin'], f"/lich-lam-viec/yeu-cau/{(yc or {}).get('ma_yc')}/duyet", 'POST')
        ok = kq['so_khung_gio'] == 0 and ca['LoaiPhong'] == 'XET_NGHIEM' and s1 == 200 and s2 == 200 \
            and 'CHIEU' not in ca_cua(nv_xn, d)
        return ok, f"tạo ca trực {d}: {kq['so_khung_gio']} khung giờ, phòng {ca['MaSoPhong']}; xin nghỉ {s1}, duyệt {s2} {kq2}"
    return False, 'không tạo được ca trực xét nghiệm trong 16-30 ngày tới'


tc('LV05', N, 'Bác sĩ khám xin nghỉ: lịch hẹn chuyển sang bác sĩ cùng khoa, giữ giờ (UC4.5)', t_nghi_chuyen_lich)
tc('LV06', N, 'Xin đổi ca: chặn bác sĩ khác và gửi trùng; duyệt tạo ca mới, bỏ ca cũ', t_doi_ca)
tc('LV07', N, 'Từ chối bắt buộc lý do, ca giữ nguyên; bác sĩ rút yêu cầu', t_tu_choi_va_rut)
tc('LV08', N, 'Bác sĩ xét nghiệm có ca trực (không khung giờ), xin nghỉ được', t_ca_truc_cls)

# ===================== 8. Quan tri =====================
N = '8. Quản trị tài khoản, phân quyền, nhật ký'


def t_tao_nv():
    email = f'nv.{uuid.uuid4().hex[:6]}@mediflow.vn'
    s, d = goi(T['admin'], '/tai-khoan/nhan-vien', 'POST', {'ho_ten': 'Lê Văn Phúc', 'email': email, 'sdt': '07' + str(uuid.uuid4().int)[:8],
                                                            'loai_nhan_vien': 'LE_TAN'})
    S['nv'] = email
    s2, ds = goi(T['admin'], f'/tai-khoan?tu_khoa={email}')
    S['nv_tk'] = ds[0]['MaTK'] if ds else None
    return s == 200 and d.get('mat_khau_tam'), f'{s}, có mật khẩu tạm: {bool(d.get("mat_khau_tam"))}'


tc('QT01', N, 'Tạo tài khoản nhân viên, cấp mật khẩu tạm', t_tao_nv)


def t_khoa_tk():
    a = goi(T['admin'], f"/tai-khoan/{S['nv_tk']}/khoa", 'POST', {'ly_do': 'Không còn nhu cầu'})[0]
    s, d = goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': S['nv'], 'mat_khau': 'x'})
    b = goi(T['admin'], f"/tai-khoan/{S['nv_tk']}/mo-khoa", 'POST')[0]
    return a == 200 and b == 200 and s in (401, 403), f'khóa {a}, đăng nhập khi khóa {s}, mở {b}'


tc('QT02', N, 'Khóa / mở khóa tài khoản', t_khoa_tk)
tc('QT03', N, 'Cấp lại mật khẩu', lambda: (lambda r: (r[0] == 200 and r[1].get('mat_khau_tam'), f'{r[0]}'))(goi(T['admin'], f"/tai-khoan/{S['nv_tk']}/cap-lai-mat-khau", 'POST')))
tc('QT04', N, 'Xóa tài khoản chưa phát sinh dữ liệu', lambda: (lambda r: (r[0] == 200, f'{r[0]} {r[1]}'))(goi(T['admin'], f"/tai-khoan/{S['nv_tk']}", 'DELETE')))
tc('QT05', N, 'Không xóa được tài khoản đã có dữ liệu nghiệp vụ', lambda: loi(*goi(T['admin'], '/tai-khoan/4', 'DELETE')))
tc('QT06', N, 'Bảng phân quyền', lambda: (lambda r: (r[0] == 200, f'{r[0]}'))(goi(T['admin'], '/phan-quyen')))
tc('QT07', N, 'Nhật ký thao tác ghi các thao tác vừa test', lambda: (lambda r: (r[0] == 200 and any(x.get('HanhDong') in ('CHI_DINH_CLS', 'XAC_NHAN_KET_QUA_CLS', 'HOAN_TAT_KHAM') for x in r[1]), f'{len(r[1])} dòng'))(goi(T['admin'], f'/nhat-ky/thao-tac?tu_ngay={NGAY}')))
tc('QT08', N, 'Nhật ký truy cập hồ sơ bệnh án', lambda: (lambda r: (r[0] == 200 and len(r[1]) > 0, f'{len(r[1])} dòng'))(goi(T['admin'], f'/nhat-ky/truy-cap-ho-so?tu_ngay={NGAY}')))


def t_tk_chi_tiet_luot():
    """Bấm một ô của thống kê lượt khám: danh sách lượt khớp đúng con số (tổng và từng nhóm trạng thái)."""
    tu = NGAY - datetime.timedelta(days=10)
    s, kq = goi(T['admin'], f'/thong-ke/LUOT_KHAM?tu_ngay={tu}&den_ngay={NGAY}')
    sai = []
    for cot, nhom in [('TongLich', None), ('HoanThanh', 'HOAN_THANH'), ('DaHuy', 'DA_HUY'), ('VangMat', 'VANG_MAT'), ('CoBHYT', 'CO_BHYT')]:
        q = f'/thong-ke/chi-tiet/luot-kham?tu_ngay={tu}&den_ngay={NGAY}' + (f'&nhom={nhom}' if nhom else '')
        s2, ds = goi(T['admin'], q)
        if s2 != 200 or len(ds) != min(500, int(kq['TongHop'][cot])):
            sai.append(f'{cot}: {kq["TongHop"][cot]} ≠ {len(ds) if isinstance(ds, list) else ds}')
    ck = (kq.get('TheoChuyenKhoa') or [{}])[0]
    s3, ds_ck = goi(T['admin'], f"/thong-ke/chi-tiet/luot-kham?tu_ngay={tu}&den_ngay={NGAY}&ten_ck={urllib.parse.quote(str(ck.get('Nhom')))}")
    if len(ds_ck) != min(500, int(ck.get('TongLich', 0))):
        sai.append(f"chuyên khoa {ck.get('Nhom')}: {ck.get('TongLich')} ≠ {len(ds_ck)}")
    S['tk_luot'] = ds_ck[0]['MaLK'] if ds_ck else None
    return s == 200 and not sai, '; '.join(sai) or f"khớp tổng {kq['TongHop']['TongLich']} lượt và các nhóm trạng thái, chuyên khoa"


def t_tk_chi_tiet_mot_luot():
    s, ct = goi(T['admin'], f"/thong-ke/chi-tiet/luot-kham/{S.get('tk_luot')}")
    cam = loi(*goi(T['bs'], f"/thong-ke/chi-tiet/luot-kham/{S.get('tk_luot')}"), 403)
    return s == 200 and ct.get('MaLK') == S.get('tk_luot') and 'DonThuoc' in ct and cam[0],         f"{s} {ct.get('MaLichHen')} {ct.get('TrangThai')}; bác sĩ xem: {cam[1]}"


def t_tk_thu_chi():
    tu = NGAY - datetime.timedelta(days=10)
    s, kq = goi(T['admin'], f'/thong-ke/DOANH_THU?tu_ngay={tu}&den_ngay={NGAY}')
    s2, ds = goi(T['admin'], f'/thong-ke/chi-tiet/thu-chi?tu_ngay={tu}&den_ngay={NGAY}')
    thuan = sum((-1 if x['Loai'] == 'HOAN_TIEN' else 1) * float(x['SoTien']) for x in ds or [])
    return s2 == 200 and abs(thuan - float(kq['TongHop']['Thuan'])) < 1, f"thuần thống kê {kq['TongHop']['Thuan']}, cộng danh sách {thuan:.0f} ({len(ds)} khoản)"


tc('QT12', N, 'Thống kê lượt khám: bấm ô ra danh sách lượt khớp số liệu', t_tk_chi_tiet_luot)
tc('QT13', N, 'Chi tiết một lượt từ thống kê; bác sĩ không xem được', t_tk_chi_tiet_mot_luot)
tc('QT14', N, 'Thống kê doanh thu: danh sách thu, hoàn khớp doanh thu thuần', t_tk_thu_chi)
tc('QT09', N, 'Quản trị xem lịch hẹn / lịch khám ở chế độ giám sát', lambda: (lambda a, b: (a[0] == 200 and b[0] == 200, f'{len(a[1])} lịch hẹn, {len(b[1])} lịch khám'))(
    goi(T['admin'], f'/le-tan/lich-hen?ngay={NGAY}'), goi(T['admin'], f'/bac-si/lich-kham?ngay={NGAY}&ma_bs=4')))
# V24: quản trị viên có toàn quyền -> qua được kiểm tra quyền, vẫn bị chặn bởi quy tắc nghiệp vụ như lễ tân (lịch đã xác nhận)
tc('QT10', N, 'Quản trị toàn quyền: duyệt lịch không bị chặn quyền, vẫn theo quy tắc trạng thái', lambda: loi(*goi(T['admin'], f"/le-tan/lich-hen/{S['lk_bn2']}/duyet", 'POST'), 400, 'thay đổi'))

# ===================== 9. Danh muc, mat bang =====================
N = '9. Danh mục và sơ đồ mặt bằng'


def t_ck():
    ten = 'Mắt ' + uuid.uuid4().hex[:4]
    s, d = goi(T['admin'], '/quan-ly/chuyen-khoa', 'POST', {'ten_ck': ten, 'mo_ta': 'Khám mắt', 'phi_kham': 160000})
    ma = (d or {}).get('ma_ck') or (d or {}).get('MaCK')
    s2, ds = goi(T['admin'], '/quan-ly/chuyen-khoa')
    ma = ma or next((x['MaCK'] for x in ds if x['TenCK'] == ten), None)
    s3 = goi(T['admin'], f'/quan-ly/chuyen-khoa/{ma}/trang-thai', 'POST', {'hoat_dong': False})[0]
    # Xóa luôn để danh mục không tích chuyên khoa "Mắt ..." sau mỗi lần chạy
    s4 = goi(T['admin'], f'/quan-ly/chuyen-khoa/{ma}', 'DELETE')[0]
    s5, ds = goi(T['admin'], '/quan-ly/chuyen-khoa')
    con = any(x['TenCK'] == ten for x in ds)
    return s == 200 and s3 == 200 and s4 == 200 and not con, f'thêm {s}, ngừng {s3}, xóa {s4}, còn trong danh sách: {con}'


tc('DM01', N, 'Thêm / ngừng / xóa chuyên khoa chưa dùng', t_ck)
tc('DM01b', N, 'Không xóa được chuyên khoa đã có bác sĩ, lịch hẹn', lambda: loi(*goi(T['admin'], '/quan-ly/chuyen-khoa/1', 'DELETE'), 400, 'ngừng'))
tc('DM02', N, 'Phí khám âm bị chặn', lambda: loi(*goi(T['admin'], '/quan-ly/chuyen-khoa', 'POST', {'ten_ck': 'Âm', 'phi_kham': -1})))
def t_thuoc():
    s, d = goi(T['admin'], '/quan-ly/thuoc', 'POST', {'ten_thuoc': 'Hapacol 325 lô ' + uuid.uuid4().hex[:3], 'hoat_chat': 'Paracetamol',
                                                     'ham_luong': '500mg', 'don_vi_tinh': 'Viên', 'don_gia': 1200})
    # Xóa ngay để danh mục thuốc của bác sĩ không tích thuốc giả sau mỗi lần chạy
    s2 = goi(T['admin'], f"/quan-ly/thuoc/{(d or {}).get('ma_thuoc')}", 'DELETE')[0]
    s3, d3 = goi(T['admin'], '/quan-ly/thuoc/1', 'DELETE')
    return s == 200 and s2 == 200 and s3 == 400, f'thêm {s} {d}, xóa {s2}; xóa thuốc đã kê: {s3} {(d3 or {}).get("detail")}'


tc('DM03', N, 'Thêm / xóa thuốc chưa kê; thuốc đã kê không xóa được', t_thuoc)
tc('DM04', N, 'Giá BHYT lớn hơn giá thuốc bị chặn', lambda: loi(*goi(T['admin'], '/quan-ly/thuoc', 'POST', {
    'ten_thuoc': 'Sai giá', 'don_vi_tinh': 'Viên', 'don_gia': 1000, 'gia_bhyt': 2000})))
def t_icd():
    # U99.x: nhóm U dành cho mã tạm, không trùng mã bệnh thật
    ma = 'U99.' + str(uuid.uuid4().int)[:2]
    s, d = goi(T['admin'], '/quan-ly/icd', 'POST', {'ma_icd': ma, 'ten_benh': 'Bệnh chưa phân loại'})
    s2 = goi(T['admin'], f'/quan-ly/icd/{ma}', 'DELETE')[0]
    s3 = goi(T['admin'], '/quan-ly/icd/I10', 'DELETE')[0]
    return s == 200 and s2 == 200 and s3 == 400, f'thêm {ma} {s}, xóa {s2}; xóa I10 đã dùng: {s3}'


tc('DM05', N, 'Thêm / xóa mã ICD chưa dùng; mã đã dùng không xóa được', t_icd)
tc('DM06', N, 'Xem dịch vụ, mẫu chỉ số', lambda: (lambda a, b: (a[0] == 200 and b[0] == 200 and len(b[1]) > 0, f'{len(a[1])} dịch vụ, CBC {len(b[1])} chỉ số'))(
    goi(T['admin'], '/quan-ly/dich-vu'), goi(T['admin'], '/quan-ly/dich-vu/6/chi-so')))
tc('DM07', N, 'Chỉ đường từ sảnh tới phòng nội soi (tầng 2)', lambda: (lambda r: (r[0] == 200 and r[1], json.dumps(r[1], ensure_ascii=False)[:90]))(goi(T['admin'], '/quan-ly/mat-bang/chi-duong?tu=1&den=20')))
tc('DM08', N, 'Thông tin phòng khám', lambda: (lambda r: (r[0] == 200 and r[1].get('TenPhongKham'), r[1].get('TenPhongKham')))(goi(T['admin'], '/quan-ly/thong-tin')))

# ===================== 10. Ho so ca nhan, thong bao =====================
N = '10. Hồ sơ cá nhân, thông báo'
tc('HS01', N, 'Xem và cập nhật hồ sơ cá nhân', lambda: (lambda a: (lambda b: (a[0] == 200 and b[0] == 200, f'{b[0]}'))(goi(T['bn2'], '/ho-so', 'PUT', {'ho_ten': a[1]['HoTen'], 'ngay_sinh': a[1]['NgaySinh'], 'gioi_tinh': a[1]['GioiTinh'], 'cccd': a[1].get('CCCD'), 'dia_chi': '12 Lê Lợi, Đà Nẵng'})))(goi(T['bn2'], '/ho-so')))
tc('HS02', N, 'Đổi ảnh đại diện', lambda: (lambda r: (r[0] == 200, f'{r[0]}'))(goi(T['bn2'], '/ho-so/anh-dai-dien', 'POST', tep={'anh': ('a.png', png(), 'image/png')})))
tc('HS03', N, 'Thông báo của bệnh nhân sau khi lịch được duyệt', lambda: (lambda r: (r[0] == 200 and r[1]['ds'], f"{len(r[1]['ds'])} thông báo, {r[1]['chua_doc']} chưa đọc"))(goi(T['bn2'], '/thong-bao')))
tc('HS04', N, 'Đánh dấu đọc hết', lambda: (lambda a: (lambda b: (a[0] == 200 and b[1]['chua_doc'] == 0, f"còn {b[1]['chua_doc']}"))(goi(T['bn2'], '/thong-bao')))(goi(T['bn2'], '/thong-bao/doc-het', 'POST')))


def t_sua_mot_phan():
    """PUT /ho-so chỉ gửi địa chỉ: họ tên, ngày sinh, giới tính giữ nguyên."""
    s0, a = goi(T['bn2'], '/ho-so')
    s, b = goi(T['bn2'], '/ho-so', 'PUT', {'dia_chi': 'Số 5 đường Lương Ngọc Quyến, Thái Nguyên'})
    giu = b and all(b.get(k) == a.get(k) for k in ('HoTen', 'NgaySinh', 'GioiTinh', 'SDTNguoiLienHe'))
    return s == 200 and giu and b.get('DiaChi') == 'Số 5 đường Lương Ngọc Quyến, Thái Nguyên', f"{s} {b.get('HoTen') if b else b}, {b.get('DiaChi') if b else ''}"


tc('HS05', N, 'Sửa hồ sơ một phần: trường không gửi giữ nguyên', t_sua_mot_phan)

# ===================== 12. Bao hiem y te (chay truoc nhom 11 de khong anh huong luot danh gia) =====================
N = '12. Bảo hiểm y tế'
LCS15 = 379500 if NGAY >= datetime.date(2026, 7, 1) else 351000   # 15% lương cơ sở
S['the'] = 'GD419' + str(uuid.uuid4().int)[:10]                    # hộ gia đình, mức 4 (80%), tỉnh 19
tra_cuu = lambda so: goi(T['letan'], f'/le-tan/bhyt/tra-cuu?so_the={so}')

tc('BH01', N, 'Số thẻ không đủ 15 ký tự bị chặn', lambda: loi(*tra_cuu('GD41901234567'), 400, '15 ký tự'))
tc('BH02', N, 'Mã đối tượng không khớp mức hưởng (DN phải là mức 4) bị chặn', lambda: loi(*tra_cuu('DN3190123456789'), 400, 'mức hưởng'))
tc('BH03', N, 'Mã tỉnh 00 bị chặn', lambda: loi(*tra_cuu('GD4000123456789'), 400, 'mã tỉnh'))


def t_tra_cuu():
    s, d = tra_cuu(S['the'])
    return s == 200 and d['MaMucHuong'] == 4 and d['MucHuong'] == 80 and d['TrenCong'] is None and d['MaSoBHXH'] == S['the'][5:], \
        f"{s} {d.get('TenDoiTuong')}, mức {d.get('MaMucHuong')} ({d.get('MucHuong')}%), tỉnh {d.get('MaTinh')}, BHXH {d.get('MaSoBHXH')}"


tc('BH04', N, 'Giải mã 4 ô của thẻ hợp lệ chưa có trên cổng giả lập', t_tra_cuu)


def t_luu_the():
    s, ds = goi(T['letan'], f"/le-tan/benh-nhan?sdt={S['dk_sdt']}")
    S['bn_kt'] = ds[0]['MaBN']
    tu, den = str(NGAY - datetime.timedelta(days=30)), str(NGAY + datetime.timedelta(days=335))
    s, d = goi(T['letan'], f"/le-tan/benh-nhan/{S['bn_kt']}/the-bhyt", 'POST',
               {'so_the': S['the'], 'tu_ngay': tu, 'den_ngay': den, 'noi_dkkcb': 'MediFlow'})
    s2, d2 = tra_cuu(S['the'])
    return s == 200 and d2.get('TrenCong'), f'lưu {s} {d}; có trên cổng: {bool(d2.get("TrenCong"))}'


tc('BH05', N, 'Lễ tân nhập thẻ cho bệnh nhân', t_luu_the)
tc('BH06', N, 'Mã số BHXH đã gắn với bệnh nhân khác bị chặn', lambda: loi(*goi(T['letan'], f"/le-tan/benh-nhan/{S['bn_kt']}/the-bhyt", 'POST',
    {'so_the': 'GD4190123456789', 'tu_ngay': str(NGAY), 'den_ngay': str(NGAY + datetime.timedelta(days=30))}), 400, 'đã gắn'))
tc('BH07', N, 'Giấy miễn cùng chi trả với thẻ mức 1 (đã 100%) bị chặn', lambda: loi(*goi(T['letan'], f"/le-tan/benh-nhan/{S['bn_kt']}/the-bhyt", 'POST',
    {'so_the': 'TE119' + str(uuid.uuid4().int)[:10], 'tu_ngay': str(NGAY), 'den_ngay': str(NGAY + datetime.timedelta(days=30)),
     'mien_cung_chi_tra_tu': str(NGAY)}), 400, 'không cần giấy'))
tc('BH08', N, 'Bệnh nhân xem thẻ trong hồ sơ cá nhân', lambda: (lambda r: (r[0] == 200 and any(t['MaThe'] == S['the'] for t in r[1].get('TheBHYT', [])),
    f"{len(r[1].get('TheBHYT', []))} thẻ"))(goi(T['bn2'], '/ho-so')))


def kham_co_the(don, ma_bn=None, ma_the=None):
    """Một lượt vãng lai hôm nay có dùng thẻ: check-in -> khám -> kê đơn -> hoàn tất; trả (kết quả check-in, hóa đơn)."""
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if not kg:
        raise RuntimeError('hôm nay không còn khung giờ chưa bắt đầu (chạy test trong giờ làm việc)')
    s, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': ma_bn or S['bn_kt'], 'ma_kg': kg[0]['MaKG'], 'kenh': 'TAI_QUAY',
                                                       'ly_do': 'Tái khám đái tháo đường'})
    lk = d['ma_lk']
    s, ci = goi(T['letan'], f'/le-tan/lich-hen/{lk}/check-in', 'POST', {'ma_the': ma_the or S['the']})
    S['bs_kham'] = kg[0]['MaBS']
    bs = BS()
    goi(bs, f'/kham/{lk}/goi', 'POST')
    thuoc = {t['TenThuoc']: t['MaThuoc'] for t in goi(bs, '/kham/danh-muc/thuoc')[1]}
    goi(bs, f'/kham/{lk}/ho-so', 'PUT', {'ma_icd': 'E11.9', 'chan_doan': 'Đái tháo đường týp 2', 'don_thuoc': [
        {'ma_thuoc': thuoc[ten], 'so_luong': sl, 'lieu_dung': ld, 'so_ngay_dung': 30} for ten, sl, ld in don]})
    s, d = goi(bs, f'/kham/{lk}/hoan-tat', 'POST')
    if s != 200:
        raise RuntimeError(f'hoàn tất {s} {d}')
    s, ds = goi(T['letan'], '/thanh-toan/hoa-don?trang_thai=CHUA_THANH_TOAN')
    hd = next(h for h in ds if h['MaLK'] == lk)
    return ci, goi(T['letan'], f"/thanh-toan/hoa-don/{hd['MaHD']}")[1]


def t_duoi_nguong():
    # Khám 36.500 + Metformin 60 viên x 2.500 = 186.500 đ trong phạm vi BHYT < 15% lương cơ sở
    ci, hd = kham_co_the([('Glucophage 850', 60, '1 viên x 2 lần/ngày')])
    ok_ci = ci.get('TrangThaiBHYT') == 'HOP_LE' and ci.get('MucHuong') == 80 and ci.get('MaMucHuong') == 4
    kham = next(c for c in hd['ChiTiet'] if c['LoaiMuc'] == 'KHAM')
    return ok_ci and float(kham['BHYTChiTra']) == float(kham['GiaBHYT']) and hd.get('GhiChuBHYT'), \
        f"check-in {ci.get('TrangThaiBHYT')} {ci.get('MucHuong')}%; khám BHYT trả {kham['BHYTChiTra']}/{kham['GiaBHYT']}; {hd.get('GhiChuBHYT')}"


tc('BH09', N, 'Check-in có thẻ mức 4; chi phí dưới 15% lương cơ sở thì BHYT trả 100%', t_duoi_nguong)


def t_tren_nguong():
    # Thêm Diamicron 90 viên x 3.000 = 270.000 đ: tổng phạm vi 456.500 đ vượt ngưỡng nên chỉ trả 80%
    ci, hd = kham_co_the([('Glucophage 850', 60, '1 viên x 2 lần/ngày'), ('Diamicron MR 30', 90, '1 viên x 3 lần/ngày')])
    kham = next(c for c in hd['ChiTiet'] if c['LoaiMuc'] == 'KHAM')
    mong = round(float(kham['GiaBHYT']) * 0.8)
    return float(kham['BHYTChiTra']) == mong and not hd.get('GhiChuBHYT'), \
        f"khám BHYT trả {kham['BHYTChiTra']} (mong {mong}); tổng BHYT {hd['BHYTChiTra']}/{hd['TongTien']}; ngưỡng {LCS15}"


tc('BH10', N, 'Chi phí vượt ngưỡng: BHYT trả 80% theo mức hưởng', t_tren_nguong)


# ===================== 15. BHYT xac minh sau (BR27) =====================
N = '15. BHYT xác minh sau (BR27)'


def t_cho_xac_minh():
    """Thẻ đúng định dạng nhưng cổng chưa có (thẻ mới cấp): check-in chờ xác minh, hóa đơn theo giá dịch vụ."""
    s, d = goi(T['letan'], '/le-tan/benh-nhan', 'POST', {'ho_ten': 'Lê Thị Thanh Hà', 'ngay_sinh': '1985-06-15',
                                                       'gioi_tinh': 'NU', 'sdt': '09' + str(uuid.uuid4().int)[:8]})
    S['bn_xm'], S['the_xm'] = d['ma_bn'], 'GD419' + str(uuid.uuid4().int)[:10]
    ci, hd = kham_co_the([('Glucophage 850', 60, '1 viên x 2 lần/ngày')], ma_bn=S['bn_xm'], ma_the=S['the_xm'])
    S['hd_xm'] = hd['MaHD']
    return ci.get('TrangThaiBHYT') == 'CHO_XAC_MINH' and hd.get('ChoHoanBHYT') and float(hd['BHYTChiTra']) == 0, \
        f"check-in {ci.get('TrangThaiBHYT')}; hóa đơn {hd['MaSoHoaDon']} tổng {hd['TongTien']}, BHYT {hd['BHYTChiTra']}, chờ hoàn {hd.get('ChoHoanBHYT')}"


tc('XM01', N, 'Thẻ chưa có trên cổng: chờ xác minh, hóa đơn tính theo giá dịch vụ', t_cho_xac_minh)
XAC_MINH = lambda: goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd_xm']}/xac-minh-bhyt", 'POST')
tc('XM02', N, 'Chưa thu tiền thì chưa xác minh được', lambda: loi(*XAC_MINH(), 400, 'Thu hóa đơn'))


def t_thu_roi_xac_minh():
    hd = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd_xm']}")[1]
    s, d = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd_xm']}/thu", 'POST',
               {'hinh_thuc': 'TIEN_MAT', 'tien_khach_dua': hd['ConPhaiThu']})
    s2, v = XAC_MINH()
    ds = goi(T['letan'], '/thanh-toan/hoa-don/cho-xac-minh-bhyt')[1]
    co = any(h['MaHD'] == S['hd_xm'] for h in ds)
    return s == 200 and s2 == 200 and v['TrangThaiBHYT'] == 'CHO_XAC_MINH' and co, \
        f"thu {s}; xác minh khi cổng chưa có thẻ: {v.get('TrangThaiBHYT')}; trong danh sách chờ: {co}"


tc('XM03', N, 'Đã thu, cổng vẫn chưa có thẻ: giữ chờ xác minh', t_thu_roi_xac_minh)


def t_xac_minh_hoan():
    tu, den = str(NGAY - datetime.timedelta(days=30)), str(NGAY + datetime.timedelta(days=335))
    s0, d0 = goi(T['letan'], f"/le-tan/benh-nhan/{S['bn_xm']}/the-bhyt", 'POST', {'so_the': S['the_xm'], 'tu_ngay': tu, 'den_ngay': den})
    s, v = XAC_MINH()
    hd = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd_xm']}")[1]
    phieu = [p for p in hd.get('PhieuHoanTien', []) if p['LyDo'] == 'BHYT_XAC_MINH']
    hoan = float(v.get('so_tien_hoan') or 0)
    tong_phieu = sum(float(p['SoTien']) for p in phieu)
    return s0 == 200 and s == 200 and v['TrangThaiBHYT'] == 'HOP_LE' and hoan > 0 and abs(tong_phieu - hoan) < 1 \
        and float(hd['SoTienHoanBHYT'] or 0) == hoan, \
        f"thẻ lên cổng {s0}; xác minh {v.get('TrangThaiBHYT')}, hoàn {hoan:,.0f} đ, {len(phieu)} phiếu BHYT_XAC_MINH; {hd.get('GhiChuBHYT')}"


tc('XM04', N, 'Thẻ lên cổng, xác minh lại: hợp lệ, lập phiếu hoàn phần BHYT', t_xac_minh_hoan)
tc('XM05', N, 'Xác minh lần hai bị chặn', lambda: loi(*XAC_MINH(), 400, 'không có thẻ'))

# ===================== 13. Ho so nguoi than (UC1.7), bieu do chi so (UC11.3) =====================
N = '13. Người thân, biểu đồ chỉ số'


def t_them_con():
    s, d = goi(T['bn2'], '/nguoi-than', 'POST', {'ho_ten': 'Nguyễn Ngọc Bảo Anh', 'ngay_sinh': '2020-05-01', 'gioi_tinh': 'NU', 'quan_he': 'Con'})
    S['nt_con'] = (d or {}).get('ma_bn')
    s2, ds = goi(T['bn2'], '/nguoi-than')
    return s == 200 and d.get('trang_thai') == 'DA_LIEN_KET' and any(x['MaBN'] == S['nt_con'] for x in ds), f'{s} {d}; {len(ds)} người thân'


tc('NT01', N, 'Thêm người thân chưa có hồ sơ (trẻ không SĐT) → tạo hồ sơ, liên kết ngay', t_them_con)


def t_them_co_san():
    s, d = goi(T['bn2'], '/nguoi-than', 'POST', {'ho_ten': 'Trần Văn Quốc Lực', 'ngay_sinh': '1970-03-03', 'quan_he': 'Bố',
                                                 'sdt': S['bn_moi_sdt']})
    S['nt_otp'] = (d or {}).get('otp_thu')
    return s == 200 and d.get('trang_thai') == 'CHO_OTP' and d.get('ma_bn') == S['bn_moi'],         f"{s} {d.get('trang_thai')}, gửi tới {d.get('sdt_an')}; OTP thử: {'có' if S['nt_otp'] else 'không (cần CHE_DO_THU=1)'}"


tc('NT02', N, 'Hồ sơ đã có tại phòng khám (trùng SĐT + ngày sinh) → chờ OTP gửi tới SĐT của hồ sơ', t_them_co_san)


def t_sms_otp():
    """OTP liên kết hồ sơ đi qua SMS tới số của hồ sơ; chế độ thử chỉ giả lập (hộp thư SMS), không gửi thật."""
    s, ds = goi(T['admin'], f"/dev/hop-thu-sms?sdt={S['bn_moi_sdt']}")
    tin = next((x for x in ds or [] if S.get('nt_otp') and S['nt_otp'] in (x.get('NoiDung') or '')), {})
    s2, lh = goi(T['admin'], f"/dev/hop-thu-sms?sdt={S['bn_moi_sdt']}")
    co_lich = any('Lịch hẹn' in (x.get('NoiDung') or '') or 'lịch' in (x.get('TieuDe') or '').lower() for x in lh or [])
    return s == 200 and bool(tin) and tin.get('TrangThai') in ('CHO_GUI', 'DA_GUI') and co_lich,         f"tin OTP: {tin.get('TieuDe')} ({tin.get('TrangThai')}, giả lập {tin.get('GiaLap')}); có SMS lịch hẹn đặt hộ: {co_lich}"


tc('NT02b', N, 'OTP và lịch hẹn của hồ sơ chưa có tài khoản đi qua SMS (chế độ thử: giả lập)', t_sms_otp)
tc('NT03', N, 'Đặt lịch cho hồ sơ chưa xác thực OTP bị chặn', lambda: loi(*goi(T['bn2'], '/lich-hen', 'POST',
    {'ma_kg': S['kg'][5], 'ma_bn': S['bn_moi']}), 404))
tc('NT04', N, 'Sai mã OTP bị chặn', lambda: loi(*goi(T['bn2'], f"/nguoi-than/{S['bn_moi']}/otp", 'POST', {'ma_otp': '000000'}), 400, 'không đúng'))
tc('NT05', N, 'Nhập đúng OTP → liên kết hồ sơ cùng lịch sử khám', lambda: (lambda r: (r[0] == 200 and any(
    x['MaBN'] == S['bn_moi'] and x['TrangThai'] == 'DA_LIEN_KET' for x in goi(T['bn2'], '/nguoi-than')[1]), f'{r[0]} {r[1]}'))(
    goi(T['bn2'], f"/nguoi-than/{S['bn_moi']}/otp", 'POST', {'ma_otp': S.get('nt_otp') or ''})))


def t_dat_cho_con():
    s, kg = goi(T['bn2'], f"/dat-lich/khung-gio?ngay={S['kg_bs'][S['kg'][5]][1]}&ma_ck=1")
    kg_trong = next((k['MaKG'] for k in kg or [] if k['MaKG'] != S['kg'][5]), S['kg'][5])
    s, d = goi(T['bn2'], '/lich-hen', 'POST', {'ma_kg': kg_trong, 'ly_do': 'Khám cho con, sốt 2 ngày', 'ma_bn': S['nt_con']})
    S['lk_con'] = (d or {}).get('ma_lk')
    s2, ds = goi(T['bn2'], '/lich-hen/cua-toi')
    lh = next((x for x in ds if x['MaLK'] == S['lk_con']), {})
    return s == 200 and lh.get('MaBN') == S['nt_con'], f"{s} {d}; lịch hiện trong Lịch hẹn của tôi với người khám {lh.get('BenhNhan')}"


tc('NT06', N, 'Đặt lịch cho người thân; lịch hiện trong Lịch hẹn của tôi', t_dat_cho_con)
tc('NT07', N, 'Đặt lịch cho hồ sơ không thuộc tài khoản bị chặn', lambda: loi(*goi(T['bn2'], '/lich-hen', 'POST',
    {'ma_kg': S['kg'][5], 'ma_bn': 1}), 404))
tc('NT08', N, 'Xem hồ sơ sức khỏe của người thân; người khác không xem được', lambda: (lambda a, b: (a[0] == 200 and b[0] == 404, f'người thân {a[0]}, người lạ {b[0]}'))(
    goi(T['bn2'], f"/ho-so-suc-khoe?ma_bn={S['bn_moi']}"), goi(T['bn2'], '/ho-so-suc-khoe?ma_bn=1')))
tc('NT09', N, 'Hủy liên kết khi người thân còn lịch hẹn chưa diễn ra bị chặn', lambda: loi(*goi(T['bn2'], f"/nguoi-than/{S['nt_con']}", 'DELETE'), 400, 'lịch hẹn'))


def t_huy_lien_ket():
    a = goi(T['bn2'], f"/lich-hen/{S['lk_con']}/huy", 'POST', {'ly_do': 'Không còn nhu cầu'})[0]
    b = goi(T['bn2'], f"/nguoi-than/{S['nt_con']}", 'DELETE')[0]
    c = goi(T['bn2'], f"/nguoi-than/{S['bn_moi']}", 'DELETE')
    con = [x['MaBN'] for x in goi(T['bn2'], '/nguoi-than')[1]]
    return a == 200 and b == 200 and c[0] in (200, 400) and S['nt_con'] not in con, f'hủy lịch {a}, hủy liên kết con {b}; còn {len(con)} người thân'


tc('NT10', N, 'Hủy lịch rồi hủy liên kết; hồ sơ không còn trong tài khoản', t_huy_lien_ket)


def t_chi_so():
    s, ds = goi(T['bn2'], '/ho-so-suc-khoe/chi-so')
    ma = {d['Ma']: d for d in ds or []}
    ha = ma.get('HUYET_AP')
    xn = [d for d in ds or [] if d['Ma'].startswith('XN_')]
    ok = s == 200 and ha and ha['Diem'][0].get('GiaTri2') is not None and xn and all('Duoi' in d and 'Tren' in d for d in xn)
    return ok, f"{s}: {len(ds or [])} dãy ({', '.join(d['Ten'] for d in (ds or [])[:6])}…); huyết áp {len(ha['Diem']) if ha else 0} điểm"


tc('CS01', N, 'Dãy chỉ số theo lần khám: huyết áp 2 đường, xét nghiệm kèm khoảng tham chiếu', t_chi_so)

# ===================== 14. Danh gia tu do (khong can sau kham) =====================
N = '14. Đánh giá tự do'


def t_bieu_mau_tu_do():
    s, d = goi(T['bn2'], '/danh-gia/tu-do')
    loai = {n['Nhom'] for n in d.get('NhanVien', [])}
    bs_khoa = {n['TenCK'] for n in d.get('NhanVien', []) if n['Nhom'] == 'KHAM_BENH'}
    S['td_le_tan'] = next((n['MaNV'] for n in d['NhanVien'] if n['Nhom'] == 'LE_TAN'), None)
    S['td_bac_si'] = next((n['MaNV'] for n in d['NhanVien'] if n['Nhom'] == 'KHAM_BENH'), None)
    return s == 200 and {'LE_TAN', 'KHAM_BENH', 'XET_NGHIEM'} <= loai and len(d['TieuChi']) == 6, \
        f"{s}: {len(d['NhanVien'])} nhân viên, nhóm {sorted(loai)}, bác sĩ thuộc {len(bs_khoa)} chuyên khoa"


tc('TD01', N, 'Biểu mẫu đánh giá tự do: 6 tiêu chí, danh sách lễ tân và bác sĩ', t_bieu_mau_tu_do)
tc('TD02', N, 'Gửi trống bị chặn', lambda: loi(*goi(T['bn2'], '/danh-gia/tu-do', 'POST', {'diem_dich_vu': {}, 'nhan_vien': [], 'gop_y': ' '}), 400, 'ít nhất'))


def t_gui_tu_do():
    s, d = goi(T['bn2'], '/danh-gia/tu-do', 'POST', {
        'diem_dich_vu': {'DiemCoSoVatChat': 4, 'DiemThoiGianCho': 2},
        'nhan_vien': [{'ma_nv': S['td_le_tan'], 'diem': 5, 'nhan_xet': 'Hướng dẫn tận tình'}, {'ma_nv': S['td_bac_si'], 'diem': 4}],
        'gop_y': 'Phòng chờ hơi nóng, nên thêm quạt.'})
    s2, ds = goi(T['bn2'], '/danh-gia/cua-toi')
    dg = next((x for x in ds['DaDanhGia'] if x['MaDG'] == (d or {}).get('ma_dg')), {})
    return s == 200 and dg.get('LoaiDanhGia') == 'TU_DO' and len(dg.get('NhanVien', [])) == 2, \
        f"{s} {d}; đã gửi: {dg.get('LoaiDanhGia')}, chấm {len(dg.get('NhanVien', []))} nhân viên (không cần chấm hết)"


tc('TD03', N, 'Gửi đánh giá không cần đã khám: cơ sở vật chất, 1 lễ tân, 1 bác sĩ, góp ý', t_gui_tu_do)
tc('TD04', N, 'Gửi lần 2 trong 24 giờ bị chặn', lambda: loi(*goi(T['bn2'], '/danh-gia/tu-do', 'POST', {'gop_y': 'Lần 2'}), 400, '24 giờ'))
tc('TD05', N, 'Báo cáo đánh giá có điểm của lễ tân', lambda: (lambda r: (r[0] == 200 and any(
    b['MaNV'] == S['td_le_tan'] for b in r[1]['BacSi']), f"{len(r[1]['BacSi'])} nhân viên trong xếp hạng"))(
    goi(T['admin'], f'/danh-gia/bao-cao?tu_ngay={NGAY}&den_ngay={NGAY}')))

# ===================== 11. Danh gia sau kham, gop y - khieu nai =====================
N = '11. Đánh giá, góp ý'
LK = lambda: S['lk_kham']
if not any(k['ma'] == 'KB08' and k['dat'] for k in KQ):
    # Ngoai gio lam viec (khong kham duoc luot moi): dung luot da hoan tat, chua thanh toan cua benh nhan kiem thu lan truoc
    _, _ds = goi(T['letan'], '/thanh-toan/hoa-don?trang_thai=CHUA_THANH_TOAN')
    for _h in _ds or []:
        _tok = dn(f"kiemthu.{_h['SDT']}@gmail.com", 'MatKhau456')
        if _tok:
            S['lk_kham'], T['bn2'] = _h['MaLK'], _tok
            print(f"(Dùng lượt {_h['MaLK']} của kiemthu.{_h['SDT']} cho phần đánh giá)")
            break
DIEM = {'DiemThoiGianCho': '2', 'DiemThaiDoNhanVien': '5', 'DiemChiPhi': '4'}


def t_chua_tra():
    s, d = goi(T['bn2'], f'/danh-gia/luot/{LK()}')
    return s == 200 and d['LyDoKhongDuoc'] and 'thanh toán' in d['LyDoKhongDuoc'], f"{s} {d.get('LyDoKhongDuoc')}"


def t_thu_hoa_don():
    s, ds = goi(T['bn2'], '/thanh-toan/cua-toi')
    hd = next((h for h in ds if h['MaLK'] == LK()), None)
    if not hd:
        return False, 'không thấy hóa đơn của lượt khám'
    s1, _ = goi(T['letan'], f"/thanh-toan/hoa-don/{hd['MaHD']}/thu", 'POST', {'hinh_thuc': 'CHUYEN_KHOAN'})
    s2, d = goi(T['bn2'], '/danh-gia/cua-toi')
    co = any(x['MaLK'] == LK() for x in d['ChoDanhGia'])
    return s1 == 200 and co, f"thu {s1}; {len(d['ChoDanhGia'])} lượt chờ đánh giá"


def t_gui_danh_gia():
    s, d = goi(T['bn2'], f'/danh-gia/luot/{LK()}', 'POST', tep={
        'diem_bac_si': '5', 'nhan_xet_bac_si': 'Bác sĩ khám kỹ, tư vấn rõ ràng, rất tận tình',
        'nhan_xet_dich_vu': 'Phải chờ lâu ở quầy tiếp đón nhưng nhân viên vui vẻ', **DIEM,
        'anh': ('a.png', png(), 'image/png')})
    s2, m = goi(T['bn2'], f'/danh-gia/luot/{LK()}')
    dg = (m or {}).get('DanhGia') or {}
    return s == 200 and dg.get('DiemBacSi') == 5 and len(dg.get('Anh', [])) == 1 and dg.get('DiemDichVuCLS') is None, \
        f"{s} → MaDG {(d or {}).get('ma_dg')}, {len(dg.get('Anh', []))} ảnh, CLS bỏ qua"


def t_phan_tich():
    """Mỗi lần bấm "Phân tích ngay" chỉ chạy tối đa 20 giây: bấm lại như quản trị viên cho tới khi hết hàng chờ
    hoặc đánh giá của lượt khám thử đã được phân tích (tối đa 5 lần)."""
    tong, dg = 0, {}
    for _ in range(5):
        s, d = goi(T['admin'], '/danh-gia/phan-tich', 'POST')
        tong += (d or {}).get('so_luong', 0)
        _, ds = goi(T['admin'], f'/danh-gia?tu_ngay={NGAY}&den_ngay={NGAY}')
        dg = next((x for x in ds if x['MaLK'] == LK()), {})
        if s != 200 or dg.get('CamXuc') or not (d or {}).get('con_lai'):
            break
    return s == 200 and dg.get('CamXuc') and dg.get('ChuDe'), f"phân tích {tong}; {dg.get('CamXuc')} {dg.get('ChuDe')} {dg.get('MucDoNghiemTrong')}"


def t_bao_cao():
    s, d = goi(T['admin'], f'/danh-gia/bao-cao?tu_ngay={NGAY.replace(day=1) - datetime.timedelta(days=90)}&den_ngay={NGAY}')
    t = d['TongQuan']
    return s == 200 and t['SoDanhGia'] > 0 and 'TongHop' in d, \
        f"{t['SoDanhGia']} đánh giá, bác sĩ {t['DiemBacSi']}★, {len(d['ChuDe'])} chủ đề, tổng hợp: {d['TongHop'].get('CoTongHop')}"


tc('DG01', N, 'Lượt chưa thanh toán chưa đánh giá được (BR24)', t_chua_tra)
def t_tro_ly_hoa_don():
    """Lúc lượt khám vừa có hóa đơn chưa trả: hỏi trợ lý thì câu trả lời có nút thanh toán đúng hóa đơn và số tiền đó."""
    _, ds = goi(T['bn2'], '/thanh-toan/cua-toi')
    hd = next((h for h in ds if h['MaLK'] == LK()), None)
    if not hd or hd['TrangThai'] != 'CHUA_THANH_TOAN':
        return False, f"không có hóa đơn chưa trả của lượt khám: {hd and hd['TrangThai']}"
    s, d = goi(T['bn2'], '/tro-ly/tin-nhan', 'POST', {'noi_dung': 'Tôi còn hóa đơn nào chưa thanh toán?', 'ma_bn': hd['MaBN']})
    tn = (d or {}).get('TinNhan', {})
    nut = (tn.get('DuLieu') or {}).get('HoaDon') or []
    khop = next((n for n in nut if n['MaHD'] == hd['MaHD']), None)
    ok = s == 200 and khop is not None and float(khop['ConPhaiThu']) == float(hd['ConPhaiThu']) \
        and hd['MaSoHoaDon'] in tn.get('NoiDung', '')
    return ok, f"{s} nút {[n['MaSoHoaDon'] for n in nut]}, cần {hd['MaSoHoaDon']} {hd['ConPhaiThu']}"


tc('DG01b', N, 'Trợ lý liệt kê hóa đơn chưa trả kèm nút thanh toán', t_tro_ly_hoa_don)


def hd_chua_tra_bn2():
    _, ds = goi(T['bn2'], '/thanh-toan/cua-toi')
    return next((h for h in ds if h['MaLK'] == LK() and h['TrangThai'] == 'CHUA_THANH_TOAN'), None)


def t_ds_ngan_hang():
    """Danh sách chọn trước khi sang VNPay: đủ 3 phương thức chung; ngân hàng (nếu VNPay trả về) chỉ nội địa / quốc tế."""
    s, d = goi(T['bn2'], '/thanh-toan/vnpay/ngan-hang')
    nh = (d or {}).get('NganHang') or []
    ok = s == 200 and set((d or {}).get('PhuongThuc', {})) == {'VNPAYQR', 'VNBANK', 'INTCARD'} \
        and all(n['loai'] in ('NOI_DIA', 'QUOC_TE') and n['ma'] for n in nh)
    return ok, f"{s} {len(nh)} ngân hàng, có NCB: {any(n['ma'] == 'NCB' for n in nh)}"


def t_vnpay_chon_ngan_hang():
    """Chọn ngân hàng NCB: URL VNPay đã ký có vnp_BankCode=NCB; không chọn thì tạo lệnh mới không kèm mã (không dùng lại lệnh NCB)."""
    hd = hd_chua_tra_bn2()
    if not hd:
        return False, 'không có hóa đơn chưa trả'
    s1, a = goi(T['bn2'], f"/thanh-toan/cua-toi/{hd['MaHD']}/vnpay", 'POST', {'ngan_hang': 'NCB'})
    s2, b = goi(T['bn2'], f"/thanh-toan/cua-toi/{hd['MaHD']}/vnpay", 'POST', {'ngan_hang': None})
    if s1 == 400 and 'chưa bật' in (a or {}).get('detail', ''):
        return True, 'bỏ qua: phòng khám chưa cấu hình VNPay'
    ok = s1 == 200 and 'vnp_BankCode=NCB&' in a['pay_url'] and s2 == 200 and 'vnp_BankCode' not in b['pay_url'] \
        and a['ma_don'] != b['ma_don']
    return ok, f"{s1} {s2} {(a or {}).get('ma_don')} / {(b or {}).get('ma_don')}"


tc('VN01', N, 'Danh sách ngân hàng / phương thức để chọn trước khi sang VNPay', t_ds_ngan_hang)
tc('VN02', N, 'Chọn ngân hàng: URL VNPay kèm vnp_BankCode, đổi lựa chọn thì tạo lệnh mới', t_vnpay_chon_ngan_hang)
tc('VN03', N, 'Mã ngân hàng lạ (chèn tham số) bị chặn', lambda: loi(*goi(
    T['bn2'], f"/thanh-toan/cua-toi/{(hd_chua_tra_bn2() or {}).get('MaHD', 0)}/vnpay", 'POST',
    {'ngan_hang': 'NCB&vnp_Amount=100'}), 400, 'không hợp lệ'))
tc('DG02', N, 'Thanh toán xong → lượt vào danh sách chờ đánh giá', t_thu_hoa_don)
tc('DG03', N, 'Thiếu điểm bác sĩ bị chặn', lambda: loi(*goi(T['bn2'], f'/danh-gia/luot/{LK()}', 'POST', tep=dict(DIEM)), 400, 'bác sĩ'))
# DG04 (bắt chấm ít nhất một tiêu chí dịch vụ) đã bỏ: tiêu chí dịch vụ giờ không bắt buộc
tc('DG05', N, 'Điểm ngoài 1–5 bị chặn', lambda: loi(*goi(T['bn2'], f'/danh-gia/luot/{LK()}', 'POST', tep={'diem_bac_si': '6', **DIEM}), 400, '1 đến 5'))
tc('DG06', N, 'Gửi đánh giá kèm ảnh, bỏ qua tiêu chí CLS', t_gui_danh_gia)
tc('DG07', N, 'Đánh giá lần hai bị chặn', lambda: loi(*goi(T['bn2'], f'/danh-gia/luot/{LK()}', 'POST', tep={'diem_bac_si': '3', **DIEM}), 400, 'đã được đánh giá'))
tc('DG08', N, 'Bệnh nhân khác không mở được lượt khám', lambda: loi(*goi(T.get('bn') or dn('an.hv@gmail.com'), f'/danh-gia/luot/{LK()}'), 404))
tc('DG09', N, 'Phân tích cảm xúc, chủ đề (UC15.8)', t_phan_tich)
tc('DG10', N, 'Báo cáo đánh giá (UC13.3)', t_bao_cao)
tc('DG11', N, 'Lễ tân không xem được báo cáo đánh giá', lambda: loi(*goi(T['letan'], f'/danh-gia/bao-cao?tu_ngay={NGAY}&den_ngay={NGAY}'), 403))


def t_gui_gop_y():
    s, d = goi(T['bn2'], '/gop-y', 'POST', tep={'loai': 'KHIEU_NAI', 'chu_de': 'Thời gian chờ', 'ma_lk': str(LK()),
                                                'noi_dung': 'Tôi phải chờ hơn 1 tiếng dù đã đặt lịch trước, nhân viên không giải thích.',
                                                'tep': ('anh.png', png(), 'image/png')})
    S['gy'] = (d or {}).get('ma_phieu')
    han = datetime.datetime.fromisoformat(d['han_phan_hoi']) if s == 200 else None
    gio = round((han - bay_gio()).total_seconds() / 3600) if han else None
    return s == 200 and d['ma_so_phieu'].startswith('GY') and gio == 48, f"{s} {d.get('ma_so_phieu')}, hạn sau {gio} giờ"


def t_ghi_chu_an():
    a = goi(T['admin'], f"/gop-y/{S['gy']}/ghi-chu", 'POST', {'noi_dung': 'Chuyển lễ tân kiểm tra ca sáng'})[0]
    s, p = goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}")
    s2, q = goi(T['admin'], f"/gop-y/{S['gy']}")
    return a == 200 and len(p['TraoDoi']) == 0 and len(q['TraoDoi']) == 1 and 'CamXuc' not in p, \
        f"bệnh nhân thấy {len(p['TraoDoi'])}, quản trị thấy {len(q['TraoDoi'])} trao đổi"


def t_phan_hoi():
    e = goi(T['admin'], f"/gop-y/{S['gy']}/phan-hoi", 'POST', {'noi_dung': '  '})[0]
    a = goi(T['admin'], f"/gop-y/{S['gy']}/tiep-nhan", 'POST')[0]
    b = goi(T['admin'], f"/gop-y/{S['gy']}/phan-hoi", 'POST', {'noi_dung': 'Phòng khám xin lỗi, đã bổ sung nhân sự ca sáng.'})[0]
    s, p = goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}")
    return e == 400 and a == 200 and b == 200 and p['TrangThai'] == 'DA_PHAN_HOI', f"trống {e}, tiếp nhận {a}, phản hồi {b} → {p['TrangThai']}"


def t_bo_sung_dong():
    a = goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}/bo-sung", 'POST', {'noi_dung': 'Mong phòng khám báo trước khi trễ giờ.'})[0]
    t1 = goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}")[1]['TrangThai']
    goi(T['admin'], f"/gop-y/{S['gy']}/phan-hoi", 'POST', {'noi_dung': 'Đã ghi nhận, sẽ nhắn tin khi bác sĩ trễ quá 15 phút.'})
    b = goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}/hai-long", 'POST')[0]
    t2 = goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}")[1]['TrangThai']
    return a == 200 and t1 == 'DANG_XU_LY' and b == 200 and t2 == 'DA_DONG', f"bổ sung → {t1}; hài lòng → {t2}"


tc('GY01', N, 'Góp ý nội dung trống bị chặn', lambda: loi(*goi(T['bn2'], '/gop-y', 'POST', tep={'loai': 'GOP_Y', 'chu_de': 'Khác', 'noi_dung': ' '}), 400, 'nội dung'))
tc('GY02', N, 'Gửi khiếu nại kèm lượt khám, ảnh; hạn phản hồi 48 giờ (BR25)', t_gui_gop_y)
tc('GY03', N, 'Gắn lượt khám của người khác bị chặn', lambda: loi(*goi(T['bn2'], '/gop-y', 'POST', tep={'loai': 'GOP_Y', 'chu_de': 'Khác', 'ma_lk': '1', 'noi_dung': 'x'}), 400, 'không thuộc'))
tc('GY04', N, 'Quản trị thấy phiếu mới, số chờ xử lý', lambda: (lambda a, b: (any(x['MaPhieu'] == S['gy'] for x in a[1]) and b[1]['so_luong'] > 0, f"{len(a[1])} phiếu cần xử lý, {b[1]['qua_han']} quá hạn"))(
    goi(T['admin'], '/gop-y?trang_thai=MOI&trang_thai=DANG_XU_LY'), goi(T['admin'], '/gop-y/so-cho')))
tc('GY05', N, 'Ghi chú nội bộ ẩn với bệnh nhân', t_ghi_chu_an)
tc('GY06', N, 'Phản hồi trống bị chặn; phản hồi → Đã phản hồi', t_phan_hoi)
tc('GY07', N, 'Bổ sung → Đang xử lý; xác nhận hài lòng → Đã đóng', t_bo_sung_dong)
tc('GY08', N, 'Bổ sung vào phiếu đã đóng bị chặn', lambda: loi(*goi(T['bn2'], f"/gop-y/cua-toi/{S['gy']}/bo-sung", 'POST', {'noi_dung': 'thêm'}), 400, 'đã đóng'))
tc('GY09', N, 'Bệnh nhân không vào được trang xử lý góp ý', lambda: loi(*goi(T['bn2'], '/gop-y'), 403))

# ===================== 17. Tro ly suc khoe (UC14.1) =====================
N = '17. Trợ lý sức khỏe'
TL = lambda cau, bn=None: goi(T['bn'], '/tro-ly/tin-nhan', 'POST', {'noi_dung': cau, 'ma_bn': bn})


def t_tl_cap_cuu():
    s, d = TL('Bố mình đột nhiên đau ngực dữ dội lan ra tay trái, vã mồ hôi')
    tn = (d or {}).get('TinNhan', {})
    return s == 200 and tn['DuLieu']['MucDo'] == 'CAP_CUU' and '115' in tn['NoiDung'], f"{s} {tn.get('DuLieu')}"


def t_tl_thuong_gap():
    s, d = TL('bi ho khan va dau hong 2 ngay nay')
    du = d['TinNhan']['DuLieu']
    return s == 200 and du['MucDo'] == 'TU_CHAM_SOC' and du.get('TenCK') == 'Tai Mũi Họng', f"{s} {du}"


def t_tl_ket_qua():
    s, d = TL('Đọc kết quả xét nghiệm của tôi')
    nd = d['TinNhan']['NoiDung']
    return s == 200 and ('chỉ số' in nd or 'chưa có kết quả' in nd), f"{s} {nd[:70]}"


def t_tl_lich_su():
    s, d = goi(T['bn'], '/tro-ly')
    return s == 200 and len(d['TinNhan']) >= 6 and d['CheDo'] in ('LLM', 'LUAT'), f"{len(d['TinNhan'])} tin, chế độ {d['CheDo']}"


tc('TL01', N, 'Đau ngực → cấp cứu, nhắc gọi 115', t_tl_cap_cuu)
tc('TL02', N, 'Ho, đau họng (gõ không dấu) → tự chăm sóc, gợi ý Tai Mũi Họng', t_tl_thuong_gap)
tc('TL03', N, 'Đọc kết quả xét nghiệm của hồ sơ', t_tl_ket_qua)
tc('TL04', N, 'Câu hỏi trống bị chặn', lambda: loi(*TL('   '), 400, 'nhập câu hỏi'))
tc('TL05', N, 'Hồ sơ không thuộc tài khoản bị chặn', lambda: loi(*TL('Đọc kết quả', 999999), 404))
tc('TL06', N, 'Lễ tân không dùng được trợ lý', lambda: loi(*goi(T['letan'], '/tro-ly'), 403))
tc('TL07', N, 'Lịch sử hội thoại được lưu', t_tl_lich_su)


def su_kien_luong(tok, cau):
    """Gọi /tro-ly/tin-nhan/luong, trả (mã HTTP, danh sách (tên sự kiện, dữ liệu))."""
    req = urllib.request.Request(B + '/tro-ly/tin-nhan/luong', method='POST', data=json.dumps({'noi_dung': cau}).encode(),
                                 headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            khoi = r.read().decode().split('\n\n')
            ds = []
            for k in khoi:
                dong = dict(d.split(': ', 1) for d in k.split('\n') if ': ' in d)
                if 'event' in dong:
                    ds.append((dong['event'], json.loads(dong.get('data', 'null'))))
            return r.status, ds
    except urllib.error.HTTPError as e:
        return e.code, []


def t_tl_luong():
    s, ds = su_kien_luong(T['bn'], 'Đau đầu chóng mặt 2 ngày nay')
    ten = [t for t, _ in ds]
    if s != 200 or not ten or ten[-1] != 'xong':
        return False, f'{s} {ten[-3:]}'
    tin = ds[-1][1]['TinNhan']
    nguon = (tin.get('DuLieu') or {}).get('Nguon')
    so_doan = ten.count('chu')
    # Mô hình trên máy trả lời thì phải có chữ hiện dần; trả lời bằng luật thì chỉ có sự kiện xong
    dung = so_doan > 0 if nguon == 'LLM' else True
    return dung and tin['NguoiGui'] == 'TRO_LY' and tin['NoiDung'], f'nguồn {nguon}, {so_doan} đoạn hiện dần'


def t_tl_luong_trong():
    s, d = goi(T['bn'], '/tro-ly/tin-nhan/luong', 'POST', {'noi_dung': '  '})
    return s == 400 and 'nhập câu hỏi' in str(d), f'{s} {d}'


def t_tl_tin_cu():
    s, d = goi(T['bn'], '/tro-ly')
    if s != 200 or not d['TinNhan'] or len(d['TinNhan']) > 40:
        return False, f"{s} {len(d.get('TinNhan', []))} tin"
    dau = d['TinNhan'][0]['MaTN']
    s2, d2 = goi(T['bn'], f"/tro-ly/{d['MaHT']}/tin-cu?truoc={dau}")
    if s2 != 200:
        return False, f'tin cũ {s2}'
    cu_hon = all(t['MaTN'] < dau for t in d2['TinNhan'])
    khop = bool(d2['TinNhan']) == d['ConTinCu']
    s3, _ = goi(T['bn2'], f"/tro-ly/{d['MaHT']}/tin-cu?truoc={dau}")
    return cu_hon and khop and s3 == 400, (f"trang đầu {len(d['TinNhan'])} tin (còn cũ: {d['ConTinCu']}), "
                                           f"trang trước {len(d2['TinNhan'])} tin, tài khoản khác {s3}")


tc('TL17', N, 'Trả lời dạng luồng: chữ hiện dần, kết thúc bằng câu trả lời hoàn chỉnh', t_tl_luong)
tc('TL18', N, 'Trả lời dạng luồng: câu hỏi trống bị chặn trước khi mở luồng', t_tl_luong_trong)
tc('TL19', N, 'Mở trợ lý chỉ tải 40 tin gần nhất; tin cũ tải theo trang, chỉ của chính mình', t_tl_tin_cu)
tc('TL08', N, 'Hỏi giờ, thứ, ngày: trả lời theo đồng hồ máy chủ', lambda: (lambda r: (r[0] == 200 and 'Bây giờ là' in r[1]['TinNhan']['NoiDung']
    and NGAY.strftime('%d/%m/%Y') in r[1]['TinNhan']['NoiDung'], r[1]['TinNhan']['NoiDung'][:60]))(TL('Hôm nay thứ mấy?')))
tc('TL09', N, 'Hỏi giờ mở cửa vẫn trả lời giờ làm việc, không phải giờ hiện tại', lambda: (lambda r: (r[0] == 200
    and 'Bây giờ là' not in r[1]['TinNhan']['NoiDung'], r[1]['TinNhan']['NoiDung'][:60]))(TL('Phòng khám mấy giờ mở cửa?')))


def tra_cuu(cau, can, ma_ck=None):
    """Trợ lý trả lời bằng dữ liệu thật (Nguon TRA_CUU), nội dung có các cụm can, kèm đúng chuyên khoa nếu yêu cầu."""
    s, d = TL(cau)
    tn = (d or {}).get('TinNhan', {})
    nd, dl = tn.get('NoiDung', ''), tn.get('DuLieu') or {}
    thieu = [x for x in can if x.lower() not in nd.lower()]
    ok = s == 200 and dl.get('Nguon') == 'TRA_CUU' and not thieu and (ma_ck is None or dl.get('MaCK') == ma_ck)
    return ok, f"{dl.get('Nguon')} MaCK {dl.get('MaCK')}; thiếu {thieu}: {nd[:90]}"


tc('TL10', N, 'Hỏi lịch hẹn của tôi: liệt kê lịch thật của hồ sơ', lambda: tra_cuu('Lịch hẹn của tôi khi nào?', ['lịch hẹn']))
tc('TL11', N, 'Hỏi lịch trống theo chuyên khoa: trả lời bằng khung giờ thật, kèm nút đặt lịch',
   lambda: tra_cuu('Khoa da liễu còn lịch trống không?', ['da liễu'], 4))
tc('TL12', N, 'Hỏi giá dịch vụ: trả lời đúng bảng giá', lambda: tra_cuu('Siêu âm ổ bụng giá bao nhiêu tiền?', ['siêu âm', '180.000']))
tc('TL13', N, 'Hỏi bác sĩ theo chuyên khoa: danh sách bác sĩ thật', lambda: tra_cuu('Khoa nhi có những bác sĩ nào?', ['BS.', 'Nhi'], 2))
tc('TL14', N, 'Hỏi bác sĩ theo triệu chứng: suy ra chuyên khoa', lambda: tra_cuu('Bị nổi mẩn ngứa thì có bác sĩ nào khám?', ['BS.'], 4))


def tl15():
    """Gửi dồn quá 20 câu/phút từ một tài khoản (bn3, không dùng trợ lý ở ca khác) → 429. Câu trống không gọi mô hình."""
    kq = [goi(T['bn3'], '/tro-ly/tin-nhan', 'POST', {'noi_dung': ' '}) for _ in range(21)]
    return loi(*kq[-1], 429, 'hơi nhanh') if all(s == 400 for s, _ in kq[:20]) else (False, f"{[s for s, _ in kq]}")


tc('TL15', N, 'Gửi dồn dập quá 20 câu mỗi phút bị chặn (429)', tl15)


def tl16():
    """Hỏi hóa đơn chưa trả: trả lời bằng dữ liệu thật, nút Thanh toán chỉ gồm hóa đơn chưa trả có trong 'Hóa đơn của tôi'."""
    s, d = TL('Tôi còn hóa đơn nào chưa thanh toán không?')
    tn = (d or {}).get('TinNhan', {})
    dl = tn.get('DuLieu') or {}
    nut = dl.get('HoaDon') or []
    _, ds = goi(T['bn'], '/thanh-toan/cua-toi')
    chua_tra = {h['MaHD'] for h in ds if h['TrangThai'] == 'CHUA_THANH_TOAN' and float(h['ConPhaiThu']) > 0}
    ok = (s == 200 and dl.get('Nguon') == 'TRA_CUU' and 'hóa đơn' in tn.get('NoiDung', '').lower()
          and {h['MaHD'] for h in nut} <= chua_tra and all(float(h['ConPhaiThu']) > 0 for h in nut))
    return ok, f"{s} {dl.get('Nguon')} nút {[h.get('MaSoHoaDon') for h in nut]}, chưa trả {sorted(chua_tra)}: {tn.get('NoiDung', '')[:80]}"


tc('TL16', N, 'Hỏi hóa đơn chưa thanh toán: tra dữ liệu thật, kèm nút thanh toán', tl16)

# ===================== 18. Kho kien thuc tro ly (UC12.6) =====================
N = '18. Kho kiến thức trợ lý'
# Từ lạ để thử tìm không trùng với mục có sẵn; mỗi lần chạy một từ mới vì mục thử chỉ ngừng hoạt động, không xóa
TU_THU = 'kiemthu' + uuid.uuid4().hex[:6]
MUC_THU = {'chu_de': 'CHAM_SOC', 'tieu_de': f'Mục thử {TU_THU}', 'tu_khoa': TU_THU, 'nguon': 'Tài liệu nội bộ phòng khám',
           'noi_dung': f'Nội dung thử {TU_THU} dùng để kiểm tra kho kiến thức của trợ lý sức khỏe.'}
# Tìm theo từ khóa cần cặp từ trùng tiêu đề mới qua ngưỡng (một từ đơn chỉ được 2 điểm)
TIM_THU = lambda: goi(T['admin'], '/kien-thuc/tim?q=' + urllib.parse.quote(f'thử {TU_THU}'))


def t_kt_ds():
    s, d = goi(T['admin'], '/kien-thuc?chu_de=SO_CUU')
    return s == 200 and len(d['ds']) >= 10 and all(x['ChuDe'] == 'SO_CUU' for x in d['ds']), \
        f"{s} {len(d['ds'])} mục sơ cứu, tìm theo nghĩa: {d['tim_theo_nghia']}"


def t_kt_them():
    s, d = goi(T['admin'], '/kien-thuc', 'POST', MUC_THU)
    S['kt'] = (d or {}).get('ma_kt')
    s2, tim = TIM_THU()
    return s == 200 and any(x['MaKT'] == S['kt'] for x in tim), f"{s} mã {S['kt']}, tìm thấy {[x['MaKT'] for x in tim]}"


def t_kt_sua():
    s, _ = goi(T['admin'], f"/kien-thuc/{S['kt']}", 'PUT', {**MUC_THU, 'tieu_de': f'Mục thử đã sửa {TU_THU}'})
    s2, d = goi(T['admin'], f'/kien-thuc?tu_khoa={TU_THU}')
    muc = next((x for x in d['ds'] if x['MaKT'] == S['kt']), {})
    return s == 200 and muc.get('TieuDe', '').startswith('Mục thử đã sửa') and not muc.get('CoVector'), \
        f"{s} {muc.get('TieuDe')}, có vector: {muc.get('CoVector')}"


def t_kt_ngung():
    s, _ = goi(T['admin'], f"/kien-thuc/{S['kt']}/trang-thai", 'POST', {'hoat_dong': False})
    s2, tim = TIM_THU()
    return s == 200 and not any(x['MaKT'] == S['kt'] for x in tim), f"{s} còn tìm thấy {[x['MaKT'] for x in tim]}"


tc('KT01', N, 'Danh sách lọc theo chủ đề (có dữ liệu mẫu)', t_kt_ds)
tc('KT02', N, 'Thêm mục mới → tìm thử thấy ngay', t_kt_them)
tc('KT03', N, 'Nội dung quá ngắn bị chặn', lambda: loi(*goi(T['admin'], '/kien-thuc', 'POST', {**MUC_THU, 'noi_dung': 'ngắn'}), 400, '30 đến 5000'))
tc('KT04', N, 'Chủ đề không hợp lệ bị chặn', lambda: loi(*goi(T['admin'], '/kien-thuc', 'POST', {**MUC_THU, 'chu_de': 'KHAC'}), 400, 'chủ đề'))
tc('KT05', N, 'Sửa mục → xóa vector cũ để tính lại', t_kt_sua)
tc('KT06', N, 'Ngừng hoạt động → trợ lý không dùng mục đó nữa', t_kt_ngung)
tc('KT07', N, 'Sửa mục không tồn tại → 404', lambda: loi(*goi(T['admin'], '/kien-thuc/999999', 'PUT', MUC_THU), 404))
tc('KT08', N, 'Bác sĩ không quản lý được kho kiến thức', lambda: loi(*goi(T['bs'], '/kien-thuc'), 403))

# ===================== 19. Bac si chung vai tro, chia theo khoa =====================
N = '19. Bác sĩ chia theo khoa'


def t_khoa_quyen(tok, khoa, co, khong):
    s, d = goi(tok, '/auth/toi')
    q = set(d.get('Quyen', []))
    ok = s == 200 and d['VaiTro'] == 'BAC_SI' and d['Khoa'] == khoa and co <= q and not (khong & q)
    return ok, f"{d.get('VaiTro')} · {d.get('TenKhoa')}: {sorted(q)}"


def t_tao_bs_cls():
    email = f'bs.{uuid.uuid4().hex[:6]}@mediflow.vn'
    s, d = goi(T['admin'], '/tai-khoan/nhan-vien', 'POST', {'ho_ten': 'Phan Thanh Tùng', 'email': email, 'sdt': '07' + str(uuid.uuid4().int)[:8],
                                                            'loai_nhan_vien': 'BAC_SI', 'khoa': 'CHAN_DOAN_HINH_ANH', 'ma_phong_phu_trach': 7})
    s2, ds = goi(T['admin'], f'/tai-khoan?tu_khoa={email}')
    S['bs_cls_tk'] = ds[0]['MaTK'] if ds else None
    return s == 200 and ds and ds[0]['VaiTro'] == 'BAC_SI' and ds[0]['Khoa'] == 'CHAN_DOAN_HINH_ANH', f"{s} {ds and ds[0].get('Khoa')}"


def t_dat_lich_khong_co_bs_cls():
    s, ds = goi(T['bn'], '/dat-lich/bac-si')
    s2, xn = goi(T['xn'], '/auth/toi')
    return s == 200 and ds and all(b['HoTen'] != xn['HoTen'] for b in ds), f"{len(ds)} bác sĩ khám, không có {xn['HoTen']}"


# UC4.5: bác sĩ CLS cũng có ca trực nên được xem lịch, đăng ký, xin nghỉ / đổi ca (LICH_LV.*)
tc('PB01', N, 'Bác sĩ xét nghiệm: vai trò Bác sĩ, khoa Xét nghiệm, quyền CLS và lịch làm việc, không quyền khám',
   lambda: t_khoa_quyen(T['xn'], 'XET_NGHIEM', {'CLS.THUC_HIEN', 'LICH_LV.DANG_KY', 'LICH_LV.XEM'}, {'KHAM.THUC_HIEN', 'KHAM.KE_DON'}))
tc('PB02', N, 'Bác sĩ khám: khoa Khám bệnh, không có quyền trả kết quả CLS',
   lambda: t_khoa_quyen(T['bs'], 'KHAM_BENH', {'KHAM.THUC_HIEN', 'KHAM.CHI_DINH'}, {'CLS.THUC_HIEN'}))
tc('PB03', N, 'Bác sĩ nội soi không mở được hàng chờ khám', lambda: loi(*goi(T['ns'], '/kham/hang-cho'), 403))
tc('PB04', N, 'Bác sĩ khám không mở được hàng chờ CLS', lambda: loi(*goi(T['bs'], '/cls/hang-cho'), 403))
tc('PB05', N, 'Tạo bác sĩ khoa Nội soi với phòng X-quang bị chặn (BR11)', lambda: loi(*goi(T['admin'], '/tai-khoan/nhan-vien', 'POST', {
    'ho_ten': 'Sai Phòng', 'email': f'sai.{uuid.uuid4().hex[:6]}@mediflow.vn', 'sdt': '07' + str(uuid.uuid4().int)[:8],
    'loai_nhan_vien': 'BAC_SI', 'khoa': 'NOI_SOI', 'ma_phong_phu_trach': 4}), 400, 'không thuộc khoa'))
tc('PB06', N, 'Tạo bác sĩ khoa Chẩn đoán hình ảnh phụ trách phòng siêu âm', t_tao_bs_cls)
tc('PB07', N, 'Chuyển sang khoa Khám bệnh mà thiếu chuyên khoa bị chặn', lambda: loi(*goi(T['admin'], f"/tai-khoan/{S['bs_cls_tk']}/vai-tro", 'POST', {
    'vai_tro': 'BAC_SI', 'khoa': 'KHAM_BENH'}), 400, 'chuyên khoa'))


def t_xoa_bs_cls():
    """Xóa bác sĩ vừa tạo ở PB06 để mỗi lần chạy không để lại tài khoản thử."""
    if not S.get('bs_cls_tk'):
        return False, 'bỏ qua: PB06 không tạo được tài khoản'
    s, d = goi(T['admin'], f"/tai-khoan/{S['bs_cls_tk']}", 'DELETE')
    s2, _ = goi(T['admin'], f"/tai-khoan/{S['bs_cls_tk']}")
    return s == 200 and s2 in (400, 404), f'xóa {s} {d}; xem lại {s2}'


tc('PB07b', N, 'Quản trị xóa tài khoản bác sĩ chưa có dữ liệu (dọn tài khoản thử)', t_xoa_bs_cls)
tc('PB08', N, 'Danh sách đặt lịch chỉ có bác sĩ khoa Khám bệnh', t_dat_lich_khong_co_bs_cls)
tc('PB09', N, 'Không còn vai trò bác sĩ CLS riêng', lambda: (lambda r: (r[0] == 200 and not {'BS_XET_NGHIEM', 'BS_CDHA', 'BS_NOI_SOI'} & {v['MaCode'] for v in r[1]['vai_tro']},
    f"{[v['MaCode'] for v in r[1]['vai_tro']]}"))(goi(T['admin'], '/phan-quyen')))

# ===================== 20. Hang cho, goi so, tu van sau kham =====================
N = '20. Hàng chờ, gọi số, tư vấn sau khám'


def t_man_hinh():
    s, tang = goi(T['letan'], '/man-hinh-goi-so/tang')
    ds = [goi(T['letan'], f"/man-hinh-goi-so?tang={t['MaTang']}&sau=0")[1] for t in tang]
    goi_so = [g for d in ds for g in d['LuotGoi']]
    s2, hs = goi(T['bn2'], '/ho-so')
    lo_ten = hs['HoTen'] in json.dumps(ds, ensure_ascii=False)
    phong = sum(len(d['Phong']) for d in ds)
    return s == 200 and phong > 0 and goi_so and not lo_ten, f"{len(tang)} tầng, {phong} phòng, {len(goi_so)} lượt gọi gần đây, lộ họ tên: {lo_ten}"


def t_man_hinh_bac_si():
    """Bác sĩ có ca hôm nay chỉ thấy phòng mình, lượt gọi cũng chỉ của phòng đó."""
    s, d = goi(T.get('bsk', T['bs']), '/man-hinh-goi-so/phong-cua-toi?sau=0')
    phong = {p['MaSoPhong'] for p in (d or {}).get('Phong', [])}
    goi_khac = [g for g in (d or {}).get('LuotGoi', []) if g['MaSoPhong'] not in phong]
    return s == 200 and len(phong) == 1 and not goi_khac, f"{s} phòng {phong}, lượt gọi phòng khác: {len(goi_khac)}"


def t_dat_hen_hom_nay():
    """Lễ tân đặt cho bệnh nhân đã từng khám một khung giờ còn trống hôm nay (đã xác nhận)."""
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if not kg:
        return True, 'hôm nay không còn khung giờ trống (bỏ qua phần check-in)'
    s2, hs = goi(T['bn2'], '/ho-so')
    s3, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': hs['MaBN'], 'ma_kg': kg[0]['MaKG'], 'kenh': 'DIEN_THOAI',
                                                         'ly_do': 'Tái khám huyết áp'})
    S['lk_hom_nay'] = (d or {}).get('ma_lk')
    return s3 == 200, f"{s3} lượt {S['lk_hom_nay']} lúc {kg[0]['GioBatDau']}"


def t_check_in_quay():
    if not S.get('lk_hom_nay'):
        return True, 'bỏ qua (không có lượt)'
    s, d = goi(T['letan'], f"/le-tan/lich-hen/{S['lk_hom_nay']}/check-in", 'POST', {})
    return s == 200 and (d or {}).get('so_thu_tu'), f"{s} số {(d or {}).get('so_thu_tu')}"


def t_bao_bs_huy_sat_gio():
    """Lễ tân hủy giúp một lịch hôm nay: bác sĩ của lịch nhận thông báo có họ tên, lý do, ghi sát giờ."""
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if not kg:
        return True, 'hôm nay không còn khung giờ trống (bỏ qua)'
    s2, hs = goi(T['bn3'], '/ho-so')    # bn2 có thể đã đủ 3 lịch chưa hoàn thành (BR03)
    s3, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': hs['MaBN'], 'ma_kg': kg[0]['MaKG'], 'kenh': 'DIEN_THOAI',
                                                         'ly_do': 'Đau thượng vị'})
    lk = (d or {}).get('ma_lk')
    s4, _ = goi(T['letan'], f'/le-tan/lich-hen/{lk}/huy', 'POST', {'ly_do': 'Bệnh nhân bận việc đột xuất'})
    cu, S['bs_kham'] = S.get('bs_kham'), kg[0]['MaBS']
    bs = BS()
    S['bs_kham'] = cu
    tb = next((x for x in goi(bs, '/thong-bao')[1]['ds'] if x.get('MaDoiTuong') == lk), {})
    nd = tb.get('NoiDung', '')
    return s4 == 200 and tb.get('TieuDe', '').startswith('Lễ tân hủy lịch hẹn') and hs['HoTen'] in nd         and 'bận việc đột xuất' in nd, f"đặt {s3}, hủy {s4}; {tb.get('TieuDe')}: {nd[:110]}"


def t_bao_bn_vang_mat():
    """Qua giờ hẹn lễ tân đánh dấu vắng mặt: bệnh nhân nhận thông báo Vắng mặt kèm hướng dẫn ra quầy."""
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if not kg:
        return True, 'hôm nay không còn khung giờ trống (bỏ qua)'
    s2, hs = goi(T['bn3'], '/ho-so')
    s3, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': hs['MaBN'], 'ma_kg': kg[0]['MaKG'], 'kenh': 'DIEN_THOAI',
                                                         'ly_do': 'Ho kéo dài'})
    lk = (d or {}).get('ma_lk')
    # Đưa đồng hồ thử tới 1 phút sau giờ hẹn (chưa tới mốc tự động 30 phút), đánh dấu xong trả đồng hồ như cũ
    gio = datetime.datetime.combine(NGAY, datetime.time.fromisoformat(kg[0]['GioBatDau'])) + datetime.timedelta(minutes=1)
    s0, _ = goi(T['admin'], '/dev/dong-ho', 'POST', {'den': gio.isoformat(timespec='seconds')})
    try:
        s4, d4 = goi(T['letan'], f'/le-tan/lich-hen/{lk}/vang-mat', 'POST')
    finally:
        goi(T['admin'], '/dev/dong-ho', 'POST', {'den': None if LECH == datetime.timedelta()
                                                  else (datetime.datetime.now() + LECH).isoformat(timespec='seconds')})
    tb = next((x for x in goi(T['bn3'], '/thong-bao')[1]['ds'] if x.get('MaDoiTuong') == lk), {})
    nd = tb.get('NoiDung', '')
    return s4 == 200 and 'Vắng mặt' in tb.get('TieuDe', '') and 'quầy lễ tân' in nd,         f"đặt {s3}, đồng hồ {s0}, đánh dấu {s4}; {tb.get('TieuDe')}: {nd[:100]}"


def t_theo_doi():
    if not S.get('lk_hom_nay'):
        return True, 'bỏ qua (không có lượt)'
    s, ds = goi(T['bn2'], '/lich-hen/hom-nay')
    lk = next((x for x in ds if x['MaLK'] == S['lk_hom_nay']), {})
    return s == 200 and lk.get('SoThuTu') and lk.get('SoNguoiTruoc') is not None and lk.get('GioDuKienVaoKham'), \
        f"số {lk.get('SoThuTu')}, đang khám {lk.get('SoDangKham')}, trước {lk.get('SoNguoiTruoc')} người, dự kiến {lk.get('GioDuKienVaoKham')}"


def t_giai_thich():
    s, d = goi(T['bn2'], f"/tro-ly/luot-kham/{S['lk_kham']}", 'POST')
    tn = (d or {}).get('TinNhan', {})
    nd = tn.get('NoiDung', '')
    s2, hs = goi(T['bn2'], '/ho-so')
    return s == 200 and len(nd) > 80 and hs['HoTen'] not in nd and 'tham khảo' in nd, \
        f"{s} nguồn {(tn.get('DuLieu') or {}).get('Nguon')}: {nd[:70]}"


tc('HC01', N, 'Màn hình gọi số theo tầng: phòng, lượt gọi, chỉ tên viết tắt (BR38)', t_man_hinh)
tc('HC02', N, 'Bác sĩ xem màn hình gọi số của riêng phòng mình', t_man_hinh_bac_si)
tc('HC03', N, 'Bác sĩ không xem được màn hình cả tầng', lambda: loi(*goi(T['bs'], '/man-hinh-goi-so?tang=1'), 403))
tc('HC04', N, 'Lễ tân đặt lịch tái khám hôm nay', t_dat_hen_hom_nay)
tc('HC05', N, 'Bệnh nhân check-in tại quầy: lễ tân cấp số', t_check_in_quay)
tc('HC05b', N, 'Hủy lịch: bác sĩ nhận thông báo có tên bệnh nhân, người hủy, lý do, sát giờ', t_bao_bs_huy_sat_gio)
tc('HC05c', N, 'Đánh dấu vắng mặt: bệnh nhân nhận thông báo kèm hướng dẫn ra quầy', t_bao_bn_vang_mat)
tc('HC06', N, 'Không còn tự check-in bằng mã QR', lambda: (lambda r: (r[0] in (404, 405), f'{r[0]}'))(goi(T['bn2'], '/check-in?ma=bat-ky')))
tc('HC07', N, 'Theo dõi lượt khám hôm nay: số của mình, người trước, giờ dự kiến', t_theo_doi)
tc('HC08', N, 'Bệnh nhân không mở được màn hình gọi số', lambda: loi(*goi(T['bn2'], '/man-hinh-goi-so?tang=1'), 403))
tc('HC08b', N, 'Bệnh nhân không mở được màn hình gọi số của phòng', lambda: loi(*goi(T['bn2'], '/man-hinh-goi-so/phong-cua-toi'), 403))
tc('HC09', N, 'Hỏi AI về kết quả lần khám: tóm tắt không lộ họ tên, kèm lưu ý (UC14.2)', t_giai_thich)
tc('HC10', N, 'Không hỏi được về lần khám của người khác', lambda: loi(*goi(T['bn'], f"/tro-ly/luot-kham/{S['lk_kham']}", 'POST'), 404))

# ===================== 21. Tac vu dinh ky theo thoi gian (che do thu) =====================
# Đẩy đồng hồ máy chủ tới mốc cần (/dev/dong-ho), chạy ngay tác vụ (/dev/tac-vu/<ten>), kiểm tra rồi trả đồng hồ.
N = '21. Tác vụ định kỳ theo thời gian'


def dat_gio(dt):
    return goi(T['admin'], '/dev/dong-ho', 'POST', {'den': dt.isoformat(timespec='seconds')})


def tra_gio():
    goi(T['admin'], '/dev/dong-ho', 'POST', {'den': None if LECH == datetime.timedelta()
                                              else (datetime.datetime.now() + LECH).isoformat(timespec='seconds')})


def tac_vu(ten):
    return goi(T['admin'], f'/dev/tac-vu/{ten}', 'POST')


def khung_tuong_lai(so=2):
    """Các khung giờ trống của một ngày làm việc 2-12 ngày tới (Nội tổng quát), mỗi khung một bác sĩ khác nhau."""
    for lech in range(2, 13):
        d = NGAY + datetime.timedelta(days=lech)
        if d.weekday() == 6:
            continue
        s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={d}&ma_ck=1')
        kg = [k for k in kg or [] if k['GioBatDau'] >= '08:00']
        if len(kg) >= so:
            return d, kg[:so]
    return None, []


def benh_nhan_moi(ten):
    s, bn = goi(T['letan'], '/le-tan/benh-nhan', 'POST', {'ho_ten': ten, 'ngay_sinh': '1985-05-05', 'gioi_tinh': 'NU',
                                                         'sdt': '08' + str(uuid.uuid4().int)[:8], 'dia_chi': 'Thái Nguyên'})
    return (bn or {}).get('ma_bn')


def luot(ngay, ma_lk):
    s, ds = goi(T['letan'], f'/le-tan/lich-hen?ngay={ngay}')
    return next((x for x in ds or [] if x['MaLK'] == ma_lk), {})


def t_tu_huy_chua_duyet():
    d, kg = khung_tuong_lai(1)
    if not kg:
        return False, 'không có khung giờ trống trong 2-12 ngày tới'
    k = kg[0]
    s, lh = goi(T['bn3'], '/lich-hen', 'POST', {'ma_kg': k['MaKG'], 'ly_do': 'Nổi mẩn ngứa'})
    if s != 200:
        return False, f'đặt lịch web {s} {lh}'
    ma = lh['ma_lk']
    gio = datetime.datetime.combine(d, datetime.time.fromisoformat(k['GioBatDau']))
    try:
        dat_gio(gio - datetime.timedelta(minutes=5))
        truoc = tac_vu('tu-huy-lich-chua-duyet')[1]
        tt_truoc = luot(d, ma).get('TrangThai')
        dat_gio(gio + datetime.timedelta(minutes=1))
        sau = tac_vu('tu-huy-lich-chua-duyet')[1]
        l = luot(d, ma)
        s2, ds = goi(T['letan'], f"/dat-lich/khung-gio?ngay={d}&ma_ck=1&kem_khong_trong=true")
        tt_khung = next((x.get('TrangThai') for x in ds or [] if x['MaKG'] == k['MaKG']), None)
    finally:
        tra_gio()
    ok = tt_truoc == 'CHO_XAC_NHAN' and l.get('TrangThai') == 'DA_HUY' and 'chưa xác nhận' in (l.get('LyDoHuy') or '')         and tt_khung == 'TRONG'
    return ok, f"5 phút trước giờ: {tt_truoc}; tới giờ: {l.get('TrangThai')} ({l.get('LyDoHuy')}), khung {tt_khung}; tác vụ {truoc} / {sau}"


def t_tu_vang_mat():
    d, kg = khung_tuong_lai(1)
    if not kg:
        return False, 'không có khung giờ trống trong 2-12 ngày tới'
    k = kg[0]
    s, lh = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': benh_nhan_moi('Trần Thị Mỹ Duyên'), 'ma_kg': k['MaKG'],
                                                        'kenh': 'DIEN_THOAI', 'ly_do': 'Đau lưng'})
    if s != 200:
        return False, f'đặt lịch hộ {s} {lh}'
    ma = lh['ma_lk']
    gio = datetime.datetime.combine(d, datetime.time.fromisoformat(k['GioBatDau']))
    try:
        dat_gio(gio + datetime.timedelta(minutes=20))
        tac_vu('tu-dong-vang-mat')
        tt20 = luot(d, ma).get('TrangThai')
        dat_gio(gio + datetime.timedelta(minutes=31))
        tac_vu('tu-dong-vang-mat')
        tt31 = luot(d, ma).get('TrangThai')
    finally:
        tra_gio()
    return tt20 == 'DA_XAC_NHAN' and tt31 == 'VANG_MAT', f'quá giờ 20 phút: {tt20}; quá 31 phút: {tt31} (BR05)'


def t_tu_khong_hoan_tat():
    d, kg = khung_tuong_lai(1)
    if not kg:
        return False, 'không có khung giờ trống trong 2-12 ngày tới'
    k = kg[0]
    ma_bn = benh_nhan_moi('Trần Thị Kim Ngân')
    s, lh = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': ma_bn, 'ma_kg': k['MaKG'], 'kenh': 'DIEN_THOAI',
                                                        'ly_do': 'Chóng mặt, buồn nôn'})
    if s != 200:
        return False, f'đặt lịch hộ {s} {lh}'
    ma = lh['ma_lk']
    gio = datetime.datetime.combine(d, datetime.time.fromisoformat(k['GioBatDau']))
    try:
        dat_gio(gio - datetime.timedelta(minutes=10))
        s_ci, ci = goi(T['letan'], f'/le-tan/lich-hen/{ma}/check-in', 'POST', {})
        dat_gio(datetime.datetime.combine(d, datetime.time(23, 30)))
        tac_vu('tu-dong-khong-hoan-tat')
        tt_toi = luot(d, ma).get('TrangThai')
        dat_gio(datetime.datetime.combine(d + datetime.timedelta(days=1), datetime.time(7, 0)))
        tac_vu('tu-dong-khong-hoan-tat')
        tt_sau = luot(d, ma).get('TrangThai')
    finally:
        tra_gio()
    return s_ci == 200 and tt_toi == 'DA_CHECK_IN' and tt_sau == 'KHONG_HOAN_TAT', \
        f'check-in {s_ci}; 23:30 cùng ngày: {tt_toi}; sáng hôm sau: {tt_sau}'


def t_tu_dong_gop_y():
    s, d = goi(T['bn2'], '/gop-y', 'POST', tep={'loai': 'GOP_Y', 'chu_de': 'Cơ sở vật chất',
                                               'noi_dung': 'Nên thêm ghế chờ ở tầng 2.'})
    ma = (d or {}).get('ma_phieu')
    goi(T['admin'], f'/gop-y/{ma}/tiep-nhan', 'POST')
    s2, _ = goi(T['admin'], f'/gop-y/{ma}/phan-hoi', 'POST', {'noi_dung': 'Cảm ơn bạn, phòng khám sẽ bổ sung ghế chờ.'})
    goc = datetime.datetime.now() + LECH
    try:
        dat_gio(goc + datetime.timedelta(days=6))
        tac_vu('tu-dong-dong-gop-y')
        tt6 = goi(T['bn2'], f'/gop-y/cua-toi/{ma}')[1].get('TrangThai')
        dat_gio(goc + datetime.timedelta(days=7, minutes=5))
        tac_vu('tu-dong-dong-gop-y')
        tt7 = goi(T['bn2'], f'/gop-y/cua-toi/{ma}')[1].get('TrangThai')
    finally:
        tra_gio()
    return s == 200 and s2 == 200 and tt6 == 'DA_PHAN_HOI' and tt7 == 'DA_DONG',         f'phiếu {ma}: sau 6 ngày {tt6}; sau 7 ngày {tt7} (BR25)'


def t_moi_danh_gia():
    goc = datetime.datetime.now() + LECH
    try:
        dat_gio(goc + datetime.timedelta(hours=3))
        s1, a = tac_vu('moi-danh-gia')
        s2, b = tac_vu('moi-danh-gia')
    finally:
        tra_gio()
    return s1 == 200 and s2 == 200 and b.get('so_luong') == 0,         f"lần 1 gửi {a.get('so_luong')} lời mời, lần 2 gửi {b.get('so_luong')} (không gửi lặp)"


tc('TV01', N, 'Lịch chờ duyệt tới giờ khám chưa được xác nhận → tự hủy, trả khung giờ', t_tu_huy_chua_duyet)
tc('TV02', N, 'Quá giờ hẹn 30 phút chưa check-in → tự chuyển Vắng mặt, chưa tới 30 phút thì chưa (BR05)', t_tu_vang_mat)
tc('TV03', N, 'Góp ý đã phản hồi quá 7 ngày → tự đóng, 6 ngày thì chưa (BR25)', t_tu_dong_gop_y)
tc('TV04', N, 'Mời đánh giá lượt đã thanh toán quá 2 giờ, không mời lặp (UC15.10)', t_moi_danh_gia)
tc('TV05', N, 'Lượt đã check-in hết ngày khám chưa xong → tự chuyển Không hoàn tất, trong ngày thì chưa', t_tu_khong_hoan_tat)

# ===================== 16. Thanh toan MoMo, huy hoa don, hoan tien, check-in dong thoi =====================
# Đặt cuối kịch bản (trước bước dọn) để các lượt check-in đồng thời không chen vào hàng chờ của các nhóm khác
N = '16. MoMo, hủy hóa đơn, hoàn tiền, check-in đồng thời'


def ho_so_moi(ten):
    s, bn = goi(T['letan'], '/le-tan/benh-nhan', 'POST', {'ho_ten': ten, 'ngay_sinh': '1990-09-09', 'gioi_tinh': 'NAM',
                                                         'sdt': '08' + str(uuid.uuid4().int)[:8], 'dia_chi': 'Thái Nguyên'})
    return (bn or {}).get('ma_bn')


def hoa_don_moi():
    """Lượt vãng lai không thẻ hôm nay: check-in -> khám -> kê đơn -> hoàn tất; trả hóa đơn chưa thu."""
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    if not kg:
        raise RuntimeError('hôm nay không còn khung giờ chưa bắt đầu (chạy test trong giờ làm việc)')
    s, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': ho_so_moi('Đinh Văn Quang Huy'), 'ma_kg': kg[0]['MaKG'],
                                                       'kenh': 'TAI_QUAY', 'ly_do': 'Ho, sốt nhẹ'})
    lk = d['ma_lk']
    goi(T['letan'], f'/le-tan/lich-hen/{lk}/check-in', 'POST', {})
    S['bs_kham'] = kg[0]['MaBS']
    bs = BS()
    goi(bs, f'/kham/{lk}/goi', 'POST')
    thuoc = {t['TenThuoc']: t['MaThuoc'] for t in goi(bs, '/kham/danh-muc/thuoc')[1]}
    goi(bs, f'/kham/{lk}/ho-so', 'PUT', {'ma_icd': 'E11.9', 'chan_doan': 'Đái tháo đường týp 2', 'don_thuoc': [
        {'ma_thuoc': thuoc['Glucophage 850'], 'so_luong': 60, 'lieu_dung': '1 viên x 2 lần/ngày', 'so_ngay_dung': 30}]})
    s, d = goi(bs, f'/kham/{lk}/hoan-tat', 'POST')
    if s != 200:
        raise RuntimeError(f'hoàn tất {s} {d}')
    s, ds = goi(T['letan'], '/thanh-toan/hoa-don?trang_thai=CHUA_THANH_TOAN')
    return next(h for h in ds if h['MaLK'] == lk)


def t_momo():
    hd = hoa_don_moi()
    S['hd16'] = hd['MaHD']
    s, d = goi(T['letan'], f"/thanh-toan/hoa-don/{hd['MaHD']}/momo", 'POST')
    if s != 200:
        return False, f'{s} {d}'
    s2, d2 = goi(T['letan'], f"/thanh-toan/hoa-don/{hd['MaHD']}/momo", 'POST')
    url = d.get('pay_url') or ''
    return url.startswith('https://test-payment.momo.vn') and d2.get('ma_don') == d.get('ma_don'), \
        f"đơn {d.get('ma_don')}, {d.get('so_tien')} đ, cổng {url.split('/')[2] if '//' in url else url}; bấm lại trong 10 phút: " \
        f"{'dùng lại đơn cũ' if d2.get('ma_don') == d.get('ma_don') else 'tạo đơn mới'}"


def t_momo_cho():
    s, d = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd16']}")
    gd = (d or {}).get('GiaoDichMoMo') or []
    return s == 200 and d.get('TrangThai') == 'CHUA_THANH_TOAN' and len(gd) == 1, \
        f"hóa đơn {d.get('TrangThai')}, {len(gd)} giao dịch MoMo ({gd[0].get('TrangThai') if gd else '-'})"


def t_huy_hoa_don():
    hd = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd16']}")[1]
    s0, _ = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd16']}/thu", 'POST',
                {'hinh_thuc': 'TIEN_MAT', 'tien_khach_dua': hd['ConPhaiThu']})
    s, moi = goi(T['admin'], f"/thanh-toan/hoa-don/{S['hd16']}/huy", 'POST', {'ly_do': 'Ghi sai hình thức thanh toán'})
    cu = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd16']}")[1]
    S['hd16_moi'] = (moi or {}).get('MaHD')
    return s0 == 200 and s == 200 and cu.get('TrangThai') == 'DA_HUY' and moi.get('TrangThai') == 'DA_THANH_TOAN' \
        and float(moi['ConPhaiThu']) == float(hd['ConPhaiThu']), \
        f"thu {s0}; hủy {s}: {hd['MaSoHoaDon']} → {cu.get('TrangThai')}, thay bằng {moi.get('MaSoHoaDon')} " \
        f"({moi.get('TrangThai')}, {moi.get('ConPhaiThu')} đ)"


def t_hoan_thu_cong():
    s, d = goi(T['letan'], '/hoan-tien', 'POST', {'ma_hd': S['hd16_moi'], 'ly_do': 'CHUYEN_KHOAN_THUA', 'so_tien': 20000,
                                                 'ghi_chu': 'Bệnh nhân chuyển khoản thừa 20.000 đ'})
    S['pht16'] = (d or {}).get('ma_pht')
    s2, p = goi(T['letan'], f"/hoan-tien/{S['pht16']}/hoan", 'POST', {'hinh_thuc': 'CHUYEN_KHOAN', 'ngan_hang': 'Vietcombank',
                                                                      'so_tai_khoan': '0123456789', 'ten_tai_khoan': 'DINH VAN QUANG HUY'})
    return s == 200 and s2 == 200 and p.get('TrangThai') == 'DA_HOAN', \
        f"lập phiếu {s} ({p.get('MaSoPhieu')}); chi {s2}: {p.get('TrangThai')}, {p.get('HinhThuc')}"


def t_hoan_vuot():
    hd = goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd16_moi']}")[1]
    return loi(*goi(T['letan'], '/hoan-tien', 'POST', {'ma_hd': S['hd16_moi'], 'ly_do': 'KHAC', 'so_tien': float(hd['ConPhaiThu'])}),
               400, 'vượt')


def t_checkin_dong_thoi():
    import threading
    s, kg = goi(T['letan'], f'/dat-lich/khung-gio?ngay={NGAY}&ma_ck=1&vang_lai=true')
    theo_bs = {}
    for k in kg or []:
        theo_bs.setdefault(k['MaBS'], []).append(k)
    kg = max(theo_bs.values(), key=len, default=[])[:4]
    if len(kg) < 2:
        return False, f'chỉ còn {len(kg)} khung giờ vãng lai của một bác sĩ hôm nay'
    ten = ['Đỗ Minh Tuấn', 'Vũ Thị Lan Anh', 'Hoàng Văn Nam', 'Bùi Thị Hồng Hoa']
    lk = []
    for i, k in enumerate(kg):
        s, d = goi(T['letan'], '/le-tan/lich-hen', 'POST', {'ma_bn': ho_so_moi(ten[i]), 'ma_kg': k['MaKG'],
                                                           'kenh': 'TAI_QUAY', 'ly_do': 'Khám tổng quát'})
        lk.append(d['ma_lk'])
    # Mỗi lượt hai lễ tân cùng bấm check-in: 2 x số lượt yêu cầu gửi cùng lúc
    rao, kq = threading.Barrier(2 * len(lk)), []

    def bam(ma):
        rao.wait()
        kq.append((ma, *goi(T['letan'], f'/le-tan/lich-hen/{ma}/check-in', 'POST', {})))
    ds = [threading.Thread(target=bam, args=(m,)) for m in lk for _ in range(2)]
    for t in ds:
        t.start()
    for t in ds:
        t.join()
    dat = [(m, d.get('so_thu_tu')) for m, s, d in kq if s == 200]
    bi_chan = [s for m, s, d in kq if s != 200]
    stt = [x[1] for x in dat]
    ok = sorted(m for m, _ in dat) == sorted(lk) and len(set(stt)) == len(stt) and all(s == 400 for s in bi_chan)
    return ok, f'{len(kq)} yêu cầu cho {len(lk)} lượt: {len(dat)} thành công, số thứ tự {sorted(stt)}; ' \
               f'{len(bi_chan)} bị chặn (mã {sorted(set(bi_chan))})'


tc('HT01', N, 'Tạo lệnh thanh toán MoMo trên cổng thử (sandbox), bấm lại trong 10 phút dùng lại đơn cũ', t_momo)
tc('HT02', N, 'Lệnh MoMo chưa thanh toán thì hóa đơn vẫn chưa thu', t_momo_cho)
tc('HT03', N, 'Quản trị viên hủy hóa đơn đã thu: hóa đơn cũ Đã hủy, lập hóa đơn thay thế giữ số đã thu', t_huy_hoa_don)
tc('HT03b', N, 'Lễ tân không có quyền hủy hóa đơn',
   lambda: loi(*goi(T['letan'], f"/thanh-toan/hoa-don/{S['hd16_moi']}/huy", 'POST', {'ly_do': 'Thử'}), 403))
tc('HT04', N, 'Hủy hóa đơn không ghi lý do bị chặn',
   lambda: loi(*goi(T['admin'], f"/thanh-toan/hoa-don/{S['hd16_moi']}/huy", 'POST', {'ly_do': ' '}), 400, 'lý do'))
tc('HT05', N, 'Hủy lại hóa đơn đã hủy bị chặn',
   lambda: loi(*goi(T['admin'], f"/thanh-toan/hoa-don/{S['hd16']}/huy", 'POST', {'ly_do': 'Thử hủy lần hai'}), 400, 'đã bị hủy'))
tc('HT06', N, 'Lập phiếu hoàn tiền thủ công (chuyển khoản thừa) rồi chi chuyển khoản', t_hoan_thu_cong)
tc('HT07', N, 'Chi lại phiếu đã hoàn bị chặn',
   lambda: loi(*goi(T['letan'], f"/hoan-tien/{S['pht16']}/hoan", 'POST', {'hinh_thuc': 'TIEN_MAT'}), 400, 'đã được xử lý'))
tc('HT08', N, 'Số tiền hoàn vượt phần còn hoàn được bị chặn', t_hoan_vuot)
tc('HT09', N, 'Check-in đồng thời: mỗi lượt chỉ check-in một lần, số thứ tự không trùng', t_checkin_dong_thoi)

# Dọn dữ liệu thử: chỉ xóa hồ sơ do chính lần chạy này tạo (theo mã hồ sơ, email đã ghi lại) và mang tên kiểm thử;
# hồ sơ cũ trùng tên trong CSDL không bị đụng tới
TEN_THU = ['Đinh Văn Quang Huy', 'Đỗ Minh Tuấn', 'Vũ Thị Lan Anh', 'Hoàng Văn Nam', 'Bùi Thị Hồng Hoa',
           'Nguyễn Hoàng Minh Khoa', 'Lê Thị Thanh Hà', 'Nguyễn Ngọc Bảo Anh', 'Trần Văn Quốc Lực', 'Nguyễn Văn Đông Hải',
           'Trần Thị Mỹ Duyên', 'Trần Thị Kim Ngân']
if os.environ.get('KT_GIU_DU_LIEU'):
    # Giữ lại để xem trên giao diện (hóa đơn chưa trả, lượt khám...); lần chạy sau không có cờ này sẽ dọn
    print(f"\nGiu du lieu thu: dang nhap {S.get('dk_email')} / MatKhau456 de xem")
else:
    s_don, kq_don = goi(T.get('admin'), '/dev/tac-vu/don-du-lieu-thu', 'POST', {'ho_ten': TEN_THU, 'ma_bn': sorted(TAO['ma_bn']), 'email': sorted(TAO['email'])})
    print(f"\nDon du lieu thu: {s_don} {json.dumps(kq_don, ensure_ascii=False)[:300]}")

json.dump(KQ, open('ket_qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"\nTONG: {sum(k['dat'] for k in KQ)}/{len(KQ)} dat")
