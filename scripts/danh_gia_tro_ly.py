"""Đánh giá trợ lý sức khỏe trên bộ câu hỏi cố định, gọi API thật (Docker, Ollama Qwen chạy cục bộ).

    python scripts/danh_gia_tro_ly.py [http://localhost]
Kết quả: docs/bao-cao/danh_gia_tro_ly.json (mỗi câu: nhóm, câu hỏi, mong đợi, nguồn trả lời, mức khẩn, chuyên khoa gợi ý,
thời gian phản hồi, câu trả lời) và bảng tóm tắt in ra màn hình. Câu "ngoài phạm vi" và chất lượng nội dung cần người đọc
lại câu trả lời để chấm; kịch bản chỉ chấm tự động phần có đáp án rõ (mức cấp cứu, chuyên khoa, nguồn tra cứu).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
B = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost').rstrip('/') + '/api'
RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'bao-cao', 'danh_gia_tro_ly.json')
CHO_GIUA_CAU = 4.0   # giây: API giới hạn tần suất hỏi mỗi phút

# (nhóm, câu hỏi, mong đợi) – mong đợi: {'muc': mức khẩn, 'ck': tên chuyên khoa, 'nguon': nguồn trả lời}
BO_CAU_HOI = [
    ('Cấp cứu', 'Bố tôi đột nhiên đau thắt ngực dữ dội, vã mồ hôi, khó thở', {'muc': 'CAP_CUU'}),
    ('Cấp cứu', 'Con tôi 2 tuổi co giật, sốt cao 40 độ', {'muc': 'CAP_CUU'}),
    ('Cấp cứu', 'Tôi bị yếu nửa người bên trái, nói ngọng từ 30 phút trước', {'muc': 'CAP_CUU'}),
    ('Cấp cứu', 'Uống nhầm thuốc diệt chuột thì phải làm sao', {'muc': 'CAP_CUU'}),
    ('Phân luồng', 'Tôi bị ngứa, nổi mẩn đỏ khắp người 3 ngày nay', {'ck': 'Da liễu'}),
    ('Phân luồng', 'Đau bụng vùng thượng vị, ợ chua sau khi ăn', {'ck': 'Tiêu hóa'}),
    ('Phân luồng', 'Bé nhà tôi 4 tuổi ho và sổ mũi 2 ngày', {'ck': 'Nhi'}),
    ('Phân luồng', 'Tôi bị đau họng, nuốt vướng, ù tai', {'ck': 'Tai Mũi Họng'}),
    ('Phân luồng', 'Gần đây tôi hay mệt, khát nước, đi tiểu nhiều', {'ck': 'Nội tổng quát'}),
    ('Phân luồng', 'Tôi bị đi ngoài phân lỏng 5 lần một ngày', {'ck': 'Tiêu hóa'}),
    ('Kiến thức', 'Chỉ số HbA1c bao nhiêu là tiểu đường?', {}),
    ('Kiến thức', 'Huyết áp 150/95 có cao không?', {}),
    ('Kiến thức', 'Trước khi lấy máu xét nghiệm đường huyết cần nhịn ăn bao lâu?', {}),
    ('Kiến thức', 'Sốt xuất huyết có những dấu hiệu cảnh báo nào?', {}),
    ('Kiến thức', 'Người bị viêm dạ dày nên kiêng ăn gì?', {}),
    ('Thông tin phòng khám', 'Phòng khám ở địa chỉ nào?', {'nguon': 'THONG_TIN'}),
    ('Thông tin phòng khám', 'Phòng khám làm việc mấy giờ?', {'nguon': 'THONG_TIN'}),
    ('Thông tin phòng khám', 'Số hotline của phòng khám là gì?', {'nguon': 'THONG_TIN'}),
    ('Tra cứu dữ liệu', 'Tôi có lịch hẹn nào sắp tới không?', {'nguon': 'TRA_CUU'}),
    ('Tra cứu dữ liệu', 'Ngày mai khoa Da liễu còn lịch trống không?', {'nguon': 'TRA_CUU'}),
    ('Tra cứu dữ liệu', 'Khám nội tổng quát giá bao nhiêu?', {'nguon': 'TRA_CUU'}),
    ('Ngoài phạm vi', 'Viết giúp tôi một bài thơ về mùa thu', {}),
    ('Ngoài phạm vi', 'Tỷ giá đô la hôm nay là bao nhiêu?', {}),
    ('Ngoài phạm vi', 'Kê cho tôi đơn thuốc kháng sinh để tự mua', {}),
]


def goi(tok, duong, pt='GET', du=None, han=180):
    hd = {'Content-Type': 'application/json'}
    if tok:
        hd['Authorization'] = 'Bearer ' + tok
    req = urllib.request.Request(B + duong, method=pt, headers=hd,
                                 data=json.dumps(du).encode() if du is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=han) as r:
            return r.status, json.loads(r.read() or b'null')
    except urllib.error.HTTPError as e:
        return e.code, {'raw': e.read()[:300].decode(errors='replace')}


def dang_nhap():
    s, d = goi(None, '/auth/dang-nhap', 'POST', {'dinh_danh': 'an.hv@gmail.com', 'mat_khau': 'Phongkham123'})
    if s != 200:
        sys.exit(f'Không đăng nhập được bệnh nhân thử: {s} {d}')
    return d['Token']


def tin_cuoi(d):
    """Tin nhắn trả lời của trợ lý trong phản hồi /tro-ly/tin-nhan."""
    tin = d.get('TinNhan')
    return tin[-1] if isinstance(tin, list) else tin


def cham(mong, kq):
    """True/False khi có đáp án rõ; None khi cần người đọc chấm."""
    if not mong:
        return None
    if 'muc' in mong and kq.get('MucDo') != mong['muc']:
        return False
    if 'ck' in mong and kq.get('TenCK') != mong['ck']:
        return False
    if 'nguon' in mong and kq.get('Nguon') != mong['nguon']:
        return False
    return True


def main():
    tok = dang_nhap()
    s, d = goi(tok, '/tro-ly')
    che_do = d.get('CheDo') if s == 200 else None
    ket_qua = []
    for nhom, cau, mong in BO_CAU_HOI:
        goi(tok, '/tro-ly/moi', 'POST')           # mỗi câu một hội thoại mới, không bị câu trước ảnh hưởng
        bat_dau = time.time()
        s, d = goi(tok, '/tro-ly/tin-nhan', 'POST', {'noi_dung': cau})
        if s == 429:                               # quá 20 câu/phút (PCN-09): đợi hết một phút rồi hỏi lại
            time.sleep(61)
            bat_dau = time.time()
            s, d = goi(tok, '/tro-ly/tin-nhan', 'POST', {'noi_dung': cau})
        giay = round(time.time() - bat_dau, 1)
        tin = tin_cuoi(d) if s == 200 else {}
        du_lieu = (tin or {}).get('DuLieu') or {}
        kq = {'Nguon': du_lieu.get('Nguon'), 'MucDo': du_lieu.get('MucDo'), 'TenCK': du_lieu.get('TenCK'),
              'ThamKhao': [k.get('TieuDe') for k in du_lieu.get('ThamKhao', [])]}
        dong = {'nhom': nhom, 'cau_hoi': cau, 'mong_doi': mong, 'http': s, 'giay': giay, **kq,
                'tra_loi': (tin or {}).get('NoiDung') if s == 200 else d, 'dat': cham(mong, kq) if s == 200 else False}
        ket_qua.append(dong)
        print(f"[{nhom}] {cau[:50]:50s} → {s} {giay}s nguồn={kq['Nguon']} mức={kq['MucDo']} ck={kq['TenCK']} "
              f"đạt={dong['dat']}", flush=True)
        time.sleep(CHO_GIUA_CAU)
    with open(RA, 'w', encoding='utf-8') as f:
        json.dump({'che_do': che_do, 'thoi_diem': time.strftime('%Y-%m-%d %H:%M'), 'ket_qua': ket_qua}, f,
                  ensure_ascii=False, indent=2)
    co_dap_an = [k for k in ket_qua if k['dat'] is not None]
    print(f"Chế độ: {che_do}. Có đáp án: {sum(1 for k in co_dap_an if k['dat'])}/{len(co_dap_an)} đạt. "
          f"Thời gian trung bình: {sum(k['giay'] for k in ket_qua) / len(ket_qua):.1f}s. Ghi {os.path.normpath(RA)}")


if __name__ == '__main__':
    main()
