"""Sơ đồ lớp và ERD chi tiết theo nhóm chức năng, ba cột để chữ đủ to khi in trên trang dọc.

Bản tổng quát (so_do_tong_quat.py) chỉ ghi tên lớp, tên bảng; thuộc tính, cột nằm ở các sơ đồ nhóm này.
Lớp, bảng thuộc nhóm khác vẽ thu gọn (nền xám, chỉ tên) để thấy quan hệ ra ngoài nhóm.

Dùng:  python -I docs/bao-cao/nguon/so_do_nhom.py [lop] [erd]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so_do import SoDo, _bang, bang_cao, kieu_fk  # noqa: E402
from so_do_tong_quat import (LOP_TQ, QUAN_HE_LOP, KIEU_QH, FK_VET, THUOC_TINH_ERD,  # noqa: E402
                             lop_day_du, lop_cao, boi_so)

CO = 16                    # cỡ chữ draw.io của sơ đồ nhóm
RONG = 262                 # bề rộng một lớp / một bảng
KHOANG_X, KHOANG_Y = 74, 64
K_THU_GON = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#eeeeee;strokeColor=#888888;dashed=1;fontStyle=3;'
CAO_THU_GON = 44
SO_COT_THUONG = 2          # số cột thường (không phải khóa) tối đa hiện trong một bảng ERD


def _xep(luoi, cao):
    """luoi: các hàng, mỗi hàng 3 tên (None: ô trống). Trả {tên: (x, y)}; hàng cao bằng ô cao nhất trong hàng."""
    vi_tri, y = {}, 10
    for hang in luoi:
        h_hang = max(cao(t) for t in hang if t)
        for c, t in enumerate(hang):
            if t:
                # Ô thấp hơn hàng thì canh giữa theo chiều dọc để đường nối ngang không bị lệch
                vi_tri[t] = (10 + c * (RONG + KHOANG_X), y + (h_hang - cao(t)) / 2)
        y += h_hang + KHOANG_Y
    return vi_tri


# ---------------------------------------------------------------- Sơ đồ lớp theo nhóm
LOP = {ten: (tt, pt) for ten, _, _, tt, pt in LOP_TQ}
ENUM = '«enumeration»\nTrangThaiLuotKham'
NHOM_LOP = {  # tên sơ đồ: (lưới 3 cột, các lớp vẽ thu gọn, các cặp quan hệ không vẽ vì cắt ngang lớp khác)
    'lop-tai-khoan-lich': ([
        ['Quyen', 'VaiTro', 'NguoiThan'],
        ['NhanVien', 'TaiKhoan', 'BenhNhan'],
        ['ChuyenKhoa', 'CaLamViec', 'LuotKham'],
        ['Phong', 'KhungGio', None],
    ], {'LuotKham'}, {('NhanVien', 'LuotKham')}),
    'lop-kham-benh': ([
        ['BenhNhan', 'NhanVien', 'KhungGio'],
        ['TheBHYT', 'LuotKham', 'DichVu'],
        [ENUM, 'HoSoBenhAn', 'PhieuChiDinh'],
        ['BenhICD', 'DonThuoc', 'KetQuaCLS'],
        ['Thuoc', 'ChiTietDonThuoc', None],
    ], {'BenhNhan', 'NhanVien', 'KhungGio'}, set()),
    'lop-thanh-toan-tuong-tac': ([
        ['TinNhan', 'HoiThoai', 'ThongBao'],
        [None, 'BenhNhan', 'TaiKhoan'],
        ['DanhGia', 'LuotKham', None],
        ['GiaoDichThanhToan', 'HoaDon', 'PhieuHoanTien'],
    ], {'BenhNhan', 'TaiKhoan', 'LuotKham'}, set()),
}


def lop_nhom(ten, luoi, thu_gon, bo_qua):
    sd = SoDo(ten, CO)

    def cao(t):
        return CAO_THU_GON if t in thu_gon else lop_cao(t, *LOP[t], co=CO)
    ma, o = {}, {}
    for t, (x, y) in _xep(luoi, cao).items():
        o[t] = (x, y, RONG, cao(t))
        if t in thu_gon:
            ma[t] = sd.hop(x, y, RONG, CAO_THU_GON, t, K_THU_GON)
        else:
            ma[t] = lop_day_du(sd, x, y, t, *LOP[t], w=RONG, co=CO)
    for a, b, m1, m2, loai in QUAN_HE_LOP:
        if a in ma and b in ma and (a, b) not in bo_qua and not (a in thu_gon and b in thu_gon):
            sd.noi(ma[a], ma[b], '', KIEU_QH[loai])
            boi_so(sd, m1, m2, CO, o[a], o[b])
    sd.luu()


# ---------------------------------------------------------------- ERD theo nhóm
NHOM_ERD = {  # tên sơ đồ: (lưới 3 cột, các bảng vẽ thu gọn, các cặp (bảng, bảng đích) không vẽ đường nối)
    'erd-tai-khoan': ([
        ['VaiTroNhomChucNang', 'VaiTro', 'VaiTroQuyen'],
        ['MaOTP', 'TaiKhoan', 'Quyen'],
        ['PhienDangNhap', 'NhatKyThaoTac', 'TaiKhoanBoQuyen'],
    ], set(), set()),
    'erd-lich-dat-lich': ([
        ['DangKyCa', 'YeuCauDoiCa', None],
        ['CaLamViec', 'NhanVien', None],
        ['KhungGio', 'LuotKham', 'LuotGoiSo'],
        ['DangKyCho', 'BenhNhan', 'TheBHYT'],
        [None, 'NguoiThan', None],
    ], set(), {('DangKyCho', 'NhanVien')}),
    'erd-kham-cls': ([
        ['GhiChuHoSo', 'NhatKyTruyCapHoSo', 'GuiKetQuaCLS'],
        ['HoSoBenhAn', 'LuotKham', 'PhieuChiDinh'],
        ['DonThuoc', 'TepDinhKem', 'KetQuaCLS'],
        ['ChiTietDonThuoc', 'LichSuKetQua', 'KetQuaChiSo'],
        [None, 'TomTatTienSu', None],
    ], {'LuotKham'}, {('TomTatTienSu', 'LuotKham')}),
    'erd-thanh-toan': ([
        ['BienLaiTamThu', 'LuotKham', 'GiaoDichVNPay'],
        ['PhieuChiDinh', 'PhieuHoanTien', 'HoaDon'],
        ['Thuoc', 'ChiTietHoaDon', 'GiaoDichMoMo'],
    ], {'LuotKham', 'PhieuChiDinh', 'Thuoc'}, set()),
}


def _cot_erd(bang):
    """Cột hiện trong bảng: khóa chính, khóa ngoại nghiệp vụ, vài cột mô tả; còn lại gom thành một dòng ghi chú."""
    fk = dict(bang['fk'])
    uu_tien = THUOC_TINH_ERD.get
    khoa = [(c, k, p, fk.get(c)) for c, k, p in bang['cot'] if p or (c in fk and c not in FK_VET)]
    con_lai = [(c, k, p) for c, k, p in bang['cot'] if not p and c not in fk]
    ten = bang.get('ten', '')
    chon = [x for x in con_lai if x[0] in uu_tien(ten, [])]
    chon += [x for x in con_lai if x not in chon][:max(0, SO_COT_THUONG - len(chon))]
    an = len(bang['cot']) - len(khoa) - len(chon)
    return khoa + [(c, k, p, None) for c, k, p in chon], ([f'… {an} cột khác'] if an else [])


def erd_nhom(ten, luoi, thu_gon, bo_qua, bang_csdl):
    sd = SoDo(ten, CO)
    cot = {}
    for hang in luoi:
        for b in hang:
            if b and b not in thu_gon:
                cot[b] = _cot_erd(dict(bang_csdl[b], ten=b))

    def cao(b):
        return CAO_THU_GON if b in thu_gon else bang_cao(len(cot[b][0]) + len(cot[b][1]), CO)
    ma = {}
    for b, (x, y) in _xep(luoi, cao).items():
        if b in thu_gon:
            ma[b] = sd.hop(x, y, RONG, CAO_THU_GON, b, K_THU_GON)
        else:
            ma[b] = _bang(sd, x, y, b, cot[b][0], w=RONG, co=CO, them=cot[b][1])
    da_ve = set()
    for b in ma:
        if b in thu_gon:
            continue
        for c, dich in bang_csdl[b]['fk']:
            cap = (b, dich)
            if dich in ma and dich != b and c not in FK_VET and cap not in bo_qua and cap not in da_ve:
                da_ve.add(cap)
                sd.noi(ma[b], ma[dich], '', kieu_fk(bang_csdl[b], c))
    sd.luu()


def cac_lop_nhom():
    for ten, (luoi, thu_gon, bo_qua) in NHOM_LOP.items():
        lop_nhom(ten, luoi, thu_gon, bo_qua)


def cac_erd_nhom():
    import csdl
    bang_csdl = csdl.doc_csdl()[0]
    for ten, (luoi, thu_gon, bo_qua) in NHOM_ERD.items():
        erd_nhom(ten, luoi, thu_gon, bo_qua, bang_csdl)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    chon = sys.argv[1:] or ['lop', 'erd']
    if 'lop' in chon:
        cac_lop_nhom()
    if 'erd' in chon:
        cac_erd_nhom()
