"""Đo các yêu cầu phi chức năng trên hệ thống đang chạy (http://localhost, CSDL container db) cho mục 4.7 của báo cáo.

Dùng:  python -I docs/bao-cao/nguon/do_phi_chuc_nang.py
Kết quả ghi ra docs/bao-cao/nguon/do_phi_chuc_nang.json (chương 4 đọc tệp này, không chép tay số liệu).
Lưu ý: bước khóa tài khoản dùng một tài khoản kiemthu.* do kịch bản kiểm thử tạo; tài khoản đó bị khóa 15 phút.
"""
import datetime
import json
import os
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request

GOC = 'http://localhost'
NGUON = os.path.dirname(os.path.abspath(__file__))
DU_AN = os.path.dirname(os.path.dirname(os.path.dirname(NGUON)))
MK = 'Phongkham123'
SO_LAN = 20


def goi(duong, token=None, phuong_thuc='GET', du_lieu=None):
    yc = urllib.request.Request(GOC + duong, method=phuong_thuc,
                                data=json.dumps(du_lieu).encode() if du_lieu is not None else None,
                                headers={'Content-Type': 'application/json',
                                         **({'Authorization': 'Bearer ' + token} if token else {})})
    try:
        with urllib.request.urlopen(yc, timeout=60) as r:
            return r.status, json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        return e.code, None


def dang_nhap(email, mk=MK):
    ma, d = goi('/api/auth/dang-nhap', phuong_thuc='POST', du_lieu={'dinh_danh': email, 'mat_khau': mk})
    return ma, (d or {}).get('Token')


def sql(cau):
    mk = next(l.split('=', 1)[1].strip() for l in open(os.path.join(DU_AN, '.env'), encoding='utf-8')
              if l.startswith('DB_PASSWORD='))
    kq = subprocess.run(['docker', 'compose', 'exec', '-T', '-e', 'MYSQL_PWD=' + mk, 'db', 'mysql', '-uroot',
                         'phongkham', '-N', '-e', cau], cwd=DU_AN, capture_output=True, text=True, encoding='utf-8')
    return kq.stdout.strip()


def do_thoi_gian(duong, token):
    t = []
    for _ in range(SO_LAN):
        bd = time.perf_counter()
        ma, _ = goi(duong, token)
        t.append(time.perf_counter() - bd)
        assert ma == 200, (duong, ma)
    t.sort()
    return {'p50': round(statistics.median(t), 3), 'p95': round(t[int(0.95 * len(t)) - 1], 3), 'max': round(t[-1], 3)}


def may_chu():
    ps = ('$c=Get-CimInstance Win32_Processor; $o=Get-CimInstance Win32_OperatingSystem; '
          '"$($c.Name.Trim())|$($c.NumberOfLogicalProcessors)|'
          '$([math]::Round($o.TotalVisibleMemorySize/1MB))|$($o.Caption)"')
    cpu, luong, ram, hdh = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True,
                                          text=True).stdout.strip().split('|')
    docker = subprocess.run(['docker', 'version', '--format', '{{.Server.Version}}'], capture_output=True,
                            text=True).stdout.strip()
    return {'cpu': cpu, 'luong': int(luong), 'ram_gb': int(ram), 'hdh': hdh, 'docker': docker}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    kq = {'ngay': datetime.date.today().strftime('%d/%m/%Y'), 'may': may_chu()}

    # PCN01: mật khẩu băm PBKDF2-SHA256 100.000 vòng
    tong, dung = sql("SELECT COUNT(*), SUM(MatKhauHash LIKE 'pbkdf2_sha256$100000$%') FROM TaiKhoan").split()
    kq['bam_mat_khau'] = {'tong': int(tong), 'pbkdf2_100000': int(dung)}

    # PCN02: token không lưu dạng rõ trong CSDL
    _, tk = dang_nhap('an.hv@gmail.com')
    co_ro = sql(f"SELECT COUNT(*) FROM PhienDangNhap WHERE RefreshTokenHash = '{tk}'")
    kq['token'] = {'luu_dang_ro': int(co_ro)}

    # PCN01: khóa 15 phút sau 5 lần sai (tài khoản kiểm thử)
    email = 'em.pv@yahoo.com'  # bệnh nhân thử nghiệm; mở khóa lại ngay sau khi đo
    sai = [dang_nhap(email, 'SaiMatKhau1')[0] for _ in range(5)]
    dung_mk = dang_nhap(email)[0]
    kq['khoa_tai_khoan'] = {'sai_5_lan': sai, 'lan_6_dung_mat_khau': dung_mk,
                            'khoa_den': sql(f"SELECT KhoaDen FROM TaiKhoan WHERE Email = '{email}'")}
    sql(f"UPDATE TaiKhoan SET SoLanSai = 0, KhoaDen = NULL WHERE Email = '{email}'")
    kq['khoa_tai_khoan']['sau_mo_khoa'] = dang_nhap(email)[0]

    # PCN07: thời gian phản hồi qua Apache
    tk_bn, tk_lt, tk_bs, tk_qt = (dang_nhap(e)[1] for e in ('an.hv@gmail.com', 'lan.nt@mediflow.vn',
                                                             'minh.tv@mediflow.vn', 'admin@mediflow.vn'))
    ngay = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    kq['thoi_gian'] = {
        'Khung giờ trống (GET /api/dat-lich/khung-gio)': do_thoi_gian(f'/api/dat-lich/khung-gio?ngay={ngay}&ma_ck=1',
                                                                       tk_bn),
        'Lịch hẹn của tôi (GET /api/lich-hen/cua-toi)': do_thoi_gian('/api/lich-hen/cua-toi', tk_bn),
        'Danh sách lịch hẹn lễ tân (GET /api/le-tan/lich-hen)': do_thoi_gian('/api/le-tan/lich-hen', tk_lt),
        'Hàng chờ bác sĩ (GET /api/kham/hang-cho)': do_thoi_gian('/api/kham/hang-cho', tk_bs),
        'Dashboard tổng quan (GET /api/thong-ke/tong-quan)': do_thoi_gian('/api/thong-ke/tong-quan', tk_qt),
        'Sơ đồ phòng khám (GET /api/so-do-phong-kham)': do_thoi_gian('/api/so-do-phong-kham', tk_bn),
    }
    # PCN10: cổng CSDL, Ollama chỉ mở trên 127.0.0.1
    kq['cong'] = subprocess.run(['docker', 'compose', 'ps', '--format', '{{.Service}} {{.Ports}}'], cwd=DU_AN,
                                capture_output=True, text=True).stdout.strip().splitlines()
    duong = os.path.join(NGUON, 'do_phi_chuc_nang.json')
    json.dump(kq, open(duong, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(json.dumps(kq, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
