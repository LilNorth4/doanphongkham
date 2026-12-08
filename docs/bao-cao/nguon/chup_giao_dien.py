"""Chụp ảnh giao diện thật cho báo cáo (docs/bao-cao/anh/gd-*.png) từ hệ thống đang chạy ở http://localhost.

Dùng:  python -I docs/bao-cao/nguon/chup_giao_dien.py [tên ảnh ...]
Đăng nhập bằng API /api/auth/dang-nhap rồi đặt token vào localStorage; tài khoản lấy từ docs/tai-khoan-thu-nghiem.md.
"""
import json
import os
import sys
import urllib.request

from playwright.sync_api import sync_playwright

GOC = 'http://localhost'
ANH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'anh')
MAT_KHAU = 'Phongkham123'

# (tên ảnh, tài khoản hoặc None, đường dẫn, chờ thêm ms, cỡ cửa sổ)
DS = [
    ('gd-gioi-thieu', None, '/gioi-thieu', 1500, (1440, 900)),
    ('gd-dang-nhap', None, '/dang-nhap', 800, (1440, 900)),
    ('gd-trang-chu-bn', 'an.hv@gmail.com', '/', 1500, (1440, 900)),
    ('gd-dat-lich', 'an.hv@gmail.com', '/dat-lich', 1500, (1440, 900)),
    ('gd-lich-hen-cua-toi', 'an.hv@gmail.com', '/lich-hen-cua-toi', 1500, (1440, 900)),
    ('gd-so-do-phong-kham', 'an.hv@gmail.com', '/so-do-phong-kham', 2000, (1440, 900)),
    ('gd-ho-so-suc-khoe', 'an.hv@gmail.com', '/ho-so-suc-khoe', 1500, (1440, 900)),
    ('gd-hoa-don-bn', 'an.hv@gmail.com', '/hoa-don', 1500, (1440, 900)),
    ('gd-tro-ly-ai', 'an.hv@gmail.com', '/tro-ly', 1500, (1440, 900)),
    ('gd-le-tan-lich-hen', 'lan.nt@mediflow.vn', '/le-tan/lich-hen', 1500, (1440, 900)),
    ('gd-le-tan-dat-lich-ho', 'lan.nt@mediflow.vn', '/le-tan/dat-lich', 1500, (1440, 900)),
    ('gd-thanh-toan', 'lan.nt@mediflow.vn', '/le-tan/thanh-toan', 1500, (1440, 900)),
    ('gd-bac-si-lich-kham', 'minh.tv@mediflow.vn', '/bac-si/lich-kham', 1500, (1440, 900)),
    ('gd-kham-benh', 'minh.tv@mediflow.vn', '/bac-si/kham/259', 2000, (1440, 900)),
    ('gd-can-lam-sang', 'ha.lt@mediflow.vn', '/can-lam-sang', 1500, (1440, 900)),
    ('gd-lich-lam-viec', 'admin@mediflow.vn', '/lich-lam-viec', 1500, (1440, 900)),
    ('gd-thong-ke', 'admin@mediflow.vn', '/quan-ly/thong-ke', 2500, (1440, 900)),
    ('gd-dashboard', 'admin@mediflow.vn', '/', 2500, (1440, 900)),
    ('gd-danh-muc', 'admin@mediflow.vn', '/quan-ly/danh-muc', 1500, (1440, 900)),
    ('gd-mat-bang', 'admin@mediflow.vn', '/quan-ly/mat-bang', 2000, (1440, 900)),
    ('gd-phan-quyen', 'admin@mediflow.vn', '/quan-ly/phan-quyen', 1500, (1440, 900)),
    ('gd-tai-khoan', 'admin@mediflow.vn', '/quan-ly/tai-khoan', 1500, (1440, 900)),
    ('gd-bao-cao-danh-gia', 'admin@mediflow.vn', '/quan-ly/danh-gia', 2000, (1440, 900)),
    ('gd-kho-kien-thuc', 'admin@mediflow.vn', '/quan-ly/kien-thuc', 1500, (1440, 900)),
    ('gd-dt-trang-chu', 'an.hv@gmail.com', '/', 1500, (390, 844)),
    ('gd-dt-dat-lich', 'an.hv@gmail.com', '/dat-lich', 1500, (390, 844)),
]


def dang_nhap(email):
    yc = urllib.request.Request(GOC + '/api/auth/dang-nhap', method='POST',
                                data=json.dumps({'dinh_danh': email, 'mat_khau': MAT_KHAU}).encode(),
                                headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(yc, timeout=30) as r:
        d = json.load(r)
    return d.get('Token') or d.get('token')


def ghep_dien_thoai():
    """Hai ảnh điện thoại đặt cạnh nhau thành gd-dien-thoai.png."""
    from PIL import Image
    a = Image.open(os.path.join(ANH, 'gd-dt-trang-chu.png'))
    b = Image.open(os.path.join(ANH, 'gd-dt-dat-lich.png'))
    h = max(a.height, b.height)
    nen = Image.new('RGB', (a.width + b.width + 60, h + 40), 'white')
    nen.paste(a, (20, 20))
    nen.paste(b, (a.width + 40, 20))
    nen.save(os.path.join(ANH, 'gd-dien-thoai.png'))
    for f in ('gd-dt-trang-chu.png', 'gd-dt-dat-lich.png'):
        os.remove(os.path.join(ANH, f))


def chay(chon):
    token = {}
    with sync_playwright() as p:
        tr = p.chromium.launch()
        for ten, tk, duong, cho, (w, h) in DS:
            if chon and ten not in chon:
                continue
            ctx = tr.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if w < 600 else 1,
                                 locale='vi-VN')
            if tk:
                token.setdefault(tk, dang_nhap(tk))
                ctx.add_init_script(f"localStorage.setItem('phongkham.token', {json.dumps(token[tk])})")
            trang = ctx.new_page()
            trang.goto(GOC + duong, wait_until='networkidle')
            trang.wait_for_timeout(cho)
            trang.screenshot(path=os.path.join(ANH, ten + '.png'), full_page=False)
            print('->', ten, trang.url)
            ctx.close()
        tr.close()
    if not chon or 'gd-dt-trang-chu' in chon:
        ghep_dien_thoai()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    chay(set(sys.argv[1:]))
