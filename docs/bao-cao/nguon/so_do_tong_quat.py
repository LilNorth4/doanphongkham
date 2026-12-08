"""Bốn sơ đồ tổng quát của báo cáo: BPMN tổng, use case tổng, ERD tổng, sơ đồ lớp tổng.

Dùng:  python -I docs/bao-cao/nguon/so_do_tong_quat.py [bpmn] [uc] [erd] [lop]
Kết quả: docs/bao-cao/so-do/*-tong-quat.drawio và docs/bao-cao/anh/sd-*-tong-quat.png
"""
import math
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so_do import (SoDo, bpmn, K_GW, K_ACTOR, K_UC, K_BIEN,  # noqa: E402
                   K_LIENKET, _bang, kieu_fk)

# ---------------------------------------------------------------- BPMN tổng quát
K_SONG = K_GW.replace('labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;',
                      'fontSize=24;fontStyle=1;')
K_KHUNG = ('rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=8 4;fillColor=none;strokeColor=#6c8ebf;'
           'strokeWidth=2;verticalLabelPosition=bottom;verticalAlign=top;align=right;fontStyle=3;arcSize=4;')
LAN_BPMN = ['Bệnh nhân', 'Lễ tân / Thu ngân', 'Bác sĩ', 'Bác sĩ cận lâm sàng', 'Quản trị viên', 'Hệ thống']
NUT_BPMN = [
    # khóa, loại, làn, cột, nhãn
    ('s_qt', 'bd', 4, 0, 'Đầu kỳ'),
    ('qt01', 'con', 4, 1, 'QT01 Thiết lập\nlịch làm việc'),
    ('kg', 'vc', 5, 2, 'Sinh và công bố\nkhung giờ trống'),
    ('s_bn', 'bd', 0, 2, 'Cần khám'),
    ('qt02', 'con', 0, 3, 'QT02 Đặt lịch khám\n(web / lễ tân đặt hộ)'),
    ('den', 're_t', 1, 4, 'Đến đúng hẹn?'),
    ('vang', 'vc', 5, 4, 'Đánh dấu vắng mặt,\ntrả khung giờ (QT07)'),
    ('e_vang', 'kt', 5, 5, ''),
    ('qt03', 'con', 1, 5, 'QT03 Tiếp đón, kiểm\ntra BHYT, check-in'),
    ('kham', 'vc', 2, 6, 'Gọi khám, khám\nlâm sàng'),
    ('cls', 're_t', 2, 7, 'Cần CLS?'),
    ('thcls', 'vc', 3, 7, 'Thực hiện, trả\nkết quả CLS'),
    ('ketluan', 'vc', 2, 8, 'Kết luận ICD-10,\nkê đơn, hoàn tất'),
    ('hd', 'vc', 5, 9, 'Lập hóa đơn\n(trừ phần BHYT)'),
    ('qt05', 'con', 1, 10, 'QT05 Thanh toán\n(quầy, MoMo, VNPay)'),
    ('sau', 'vc', 5, 11, 'Gửi kết quả, nhắc tái\nkhám, mời đánh giá'),
    ('song', 'song', 5, 12, '+'),
    ('chamsoc', 'vc', 0, 13, 'Xem hồ sơ, hỏi trợ lý\nAI, đánh giá (QT06, 09)'),
    ('baocao', 'vc', 4, 13, 'Thống kê báo cáo, xử lý\ngóp ý (QT08, QT09)'),
    ('e_bn', 'kt', 0, 14, ''),
    ('e_qt', 'kt', 4, 14, ''),
]
CANH_BPMN = [
    ('s_qt', 'qt01'), ('qt01', 'kg', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'),
    ('kg', 'qt02', '', 'exitX=1;exitY=0.5;entryX=0.25;entryY=1;'), ('s_bn', 'qt02'),
    ('qt02', 'den', '', 'exitX=0.75;exitY=1;entryX=0;entryY=0.5;'),
    ('den', 'vang', 'Không', 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;'), ('vang', 'e_vang'),
    ('den', 'qt03', 'Có'),
    ('qt03', 'kham', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'), ('kham', 'cls'),
    ('cls', 'thcls', 'Có', 'exitX=0.5;exitY=1;entryX=0.5;entryY=0;'), ('cls', 'ketluan', 'Không'),
    ('thcls', 'ketluan', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'),
    ('ketluan', 'hd', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'),
    ('hd', 'qt05', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'),
    ('qt05', 'sau', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;'), ('sau', 'song'),
    ('song', 'chamsoc', '', 'exitX=0.5;exitY=0;entryX=0;entryY=0.5;'),
    ('song', 'baocao', '', 'exitX=1;exitY=0.5;entryX=0.5;entryY=1;'),
    ('chamsoc', 'e_bn'), ('baocao', 'e_qt'),
]


def bpmn_tong_quat():
    """Làn dọc như các BPMN chi tiết; khung nét đứt bao các bước khám và cận lâm sàng (QT04)."""
    # Bỏ ngắt dòng viết sẵn cho bố cục ngang: để draw.io tự xuống dòng theo bề rộng ô
    nut = [(k, loai, lan, c, t.replace('\n', ' ')) for k, loai, lan, c, t in NUT_BPMN]
    bpmn('bpmn-tong-quat', LAN_BPMN, nut, CANH_BPMN, cot=15, rong_lan=165, cao_hang=74, co_chu=16, w_viec=154,
         kieu_them={'song': K_SONG, 'khung': K_KHUNG}, khung=[(2, 3, 6, 8, 'QT04 Khám bệnh và cận lâm sàng')])


# ---------------------------------------------------------------- Use case tổng quát
W_UC, H_UC = 236, 64
COT_UC = {0: 300, 1: 600}                  # tâm x của hai cột use case
Y_UC = lambda r: 100 + r * 100               # noqa: E731  tâm y theo hàng
UC_TQ = [  # khóa, tên (cụm động từ), cột, hàng
    # cột trái: use case của bệnh nhân, khách, lễ tân
    ('g5', 'Tra cứu thông tin\nphòng khám', 0, 0), ('g1', 'Quản lý tài khoản\ncá nhân', 0, 1),
    ('g11', 'Xem hồ sơ\nsức khỏe', 0, 2), ('g14', 'Hỏi đáp trợ lý\nsức khỏe', 0, 3),
    ('g12', 'Đánh giá,\ngửi góp ý', 0, 4), ('g10', 'Thanh toán,\nhoàn tiền', 0, 5),
    ('g6', 'Đặt lịch, theo dõi\nlượt khám', 0, 6), ('g7', 'Tiếp đón,\nđiều phối', 0, 7),
    # cột phải: use case của bác sĩ, quản trị; hàng 4 để trống cho đường từ Quản trị viên sang cột trái
    ('g9', 'Thực hiện\ncận lâm sàng', 1, 0), ('g8', 'Khám bệnh, ghi\nhồ sơ bệnh án', 1, 1),
    ('g4', 'Quản lý lịch\nlàm việc', 1, 2), ('g2', 'Quản lý người dùng,\nphân quyền', 1, 3),
    ('g3', 'Quản lý danh mục,\ncấu hình', 1, 5), ('g13', 'Xem thống kê,\nbáo cáo', 1, 6),
    ('g15', 'Gửi thông báo, chạy\ntác vụ tự động', 1, 7),
]
TAC_NHAN = {  # khóa: (tên, phía 0 trái / 1 phải / 2 dưới, hàng hoặc tâm x với phía dưới)
    'kh': ('Khách', 0, -0.1), 'nd': ('Người dùng', 0, 1.3), 'bn': ('Bệnh nhân', 0, 3.5),
    'tt': ('Cổng thanh toán', 0, 5.3), 'lt': ('Lễ tân', 0, 7.1),
    'cls': ('Bác sĩ CLS', 1, -0.1), 'bs': ('Bác sĩ', 1, 1.5), 'qt': ('Quản trị viên', 1, 4),
    'llm': ('Claude API\n(phân tích góp ý)', 1, 6), 'tb': ('Dịch vụ thông báo', 1, 7.6),
    'gio': ('Bộ hẹn giờ', 2, 600),
}
X_TN = {0: 60, 1: 860}
LIEN_UC = [('kh', 'g5'), ('nd', 'g1'), ('bn', 'g11'), ('bn', 'g6'), ('bn', 'g14'), ('bn', 'g12'), ('bn', 'g10'),
           ('lt', 'g6'), ('lt', 'g7'), ('lt', 'g10'), ('bs', 'g8'), ('bs', 'g4'), ('cls', 'g9'),
           ('qt', 'g3'), ('qt', 'g2'), ('qt', 'g4'), ('qt', 'g14'), ('qt', 'g12'), ('qt', 'g10'), ('qt', 'g13'),
           ('llm', 'g13'), ('tt', 'g10'), ('tb', 'g15'), ('gio', 'g15')]


def _cat_elip(p, q, cx, cy, a, b, buoc=200):
    """Đoạn p→q có đi xuyên elip tâm (cx, cy), bán trục a, b không (bỏ hai đầu mút)."""
    for i in range(1, buoc):
        t = i / buoc
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 0.92:
            return True
    return False


def _vi_tri_tn(phia, v):
    return (v, Y_UC(7) + 150) if phia == 2 else (X_TN[phia], Y_UC(v))


def kiem_tra_uc():
    """Trả về các cặp (liên kết, use case) mà đường liên kết cắt ngang use case khác."""
    tam = {k: (COT_UC[c], Y_UC(r)) for k, _, c, r in UC_TQ}
    cot = {k: c for k, _, c, _ in UC_TQ}
    loi = []
    for a, u in LIEN_UC:
        _, phia, v = TAC_NHAN[a]
        p = _vi_tri_tn(phia, v)
        dich = tam[u]
        if phia in (0, 1) and cot[u] == phia:      # nối vào đầu mút elip phía tác nhân
            dich = (dich[0] + (W_UC / 2 if phia else -W_UC / 2), dich[1])
        for k, (cx, cy) in tam.items():
            if k != u and _cat_elip(p, dich, cx, cy, W_UC / 2 + 6, H_UC / 2 + 6):
                loi.append((a, u, k))
    return loi


def uc_tong_quat():
    sd = SoDo('uc-tong-quat', 16)
    sd.hop(150, 10, 600, Y_UC(7) + 60, 'Hệ thống quản lý đặt lịch và khám bệnh phòng khám đa khoa MediFlow', K_BIEN)
    ma = {}
    cot = {}
    for k, t, c, r in UC_TQ:
        ma[k] = sd.hop(COT_UC[c] - W_UC / 2, Y_UC(r) - H_UC / 2, W_UC, H_UC, t, K_UC)
        cot[k] = c
    for k, (t, phia, v) in TAC_NHAN.items():
        x, y = _vi_tri_tn(phia, v)
        ma[k] = sd.hop(x - 17, y - 32, 34, 64, t, K_ACTOR)
    for a, u in LIEN_UC:
        phia = TAC_NHAN[a][1]
        dau = ''
        if phia in (0, 1) and cot[u] == phia:
            dau = 'entryX=1;entryY=0.5;' if phia else 'entryX=0;entryY=0.5;'
        sd.noi(ma[a], ma[u], '', K_LIENKET + dau)
    loi = kiem_tra_uc()
    if loi:
        print('Cảnh báo – liên kết cắt ngang use case khác:', loi)
    sd.luu()


# ---------------------------------------------------------------- ERD tổng quát
# Các thực thể chính và ô lưới (cột, hàng); vị trí chọn bằng tìm kiếm để đường nối không cắt ngang bảng khác.
O_ERD = {
    'KetQuaCLS': (1, 0), 'KetQuaChiSo': (4, 0), 'VaiTroQuyen': (5, 0), 'ThongBao': (6, 0), 'Thuoc': (0, 1),
    'ChiTietHoaDon': (1, 1), 'PhieuHoanTien': (3, 1), 'Quyen': (4, 1), 'VaiTro': (5, 1), 'NguoiThan': (7, 1),
    'MauChiSo': (0, 2), 'ChiTietDonThuoc': (1, 2), 'HoaDon': (2, 2), 'PhieuChiDinh': (3, 2), 'TinNhan': (4, 2),
    'HoiThoai': (5, 2), 'TaiKhoan': (6, 2), 'DonThuoc': (0, 3), 'GiaoDichVNPay': (0, 5), 'GiaoDichMoMo': (0, 4), 'DichVu': (2, 3),
    'NhanVien': (5, 3), 'DanhGia': (6, 3), 'BenhNhan': (7, 3), 'Phong': (3, 4), 'ChuyenKhoa': (4, 4),
    'LuotKham': (5, 4), 'TheBHYT': (7, 4), 'Tang': (1, 5), 'BenhICD': (2, 5), 'HoSoBenhAn': (3, 5),
    'KhungGio': (4, 5), 'CaLamViec': (5, 5), 'DangKyCa': (7, 5),
}
W_ERD, H_ERD = 320, 290
# Khóa ngoại chỉ để lưu vết người thao tác: vẫn ghi trong bảng nhưng không vẽ đường để sơ đồ dễ đọc.
FK_VET = {'MaNguoiTao', 'MaNguoiDuyet', 'MaNguoiHuy', 'MaNguoiKhoa', 'MaNguoiLap', 'MaNguoiSua', 'MaTKCapNhat',
          'MaTKXacNhan', 'MaLeTanCheckIn', 'MaThuNgan', 'MaBSThucHien', 'MaNguoiGui', 'MaHDGoc', 'MaBL'}
THUOC_TINH_ERD = {  # thêm vài cột mô tả quan trọng ngoài khóa
    'TaiKhoan': ['Email', 'TrangThai'], 'NhanVien': ['HoTen', 'LoaiNhanVien'], 'BenhNhan': ['HoTen', 'NgaySinh'],
    'LuotKham': ['MaLichHen', 'TrangThai', 'SoThuTu'], 'KhungGio': ['GioBatDau', 'TrangThai'],
    'CaLamViec': ['NgayLam', 'CaLam'], 'HoSoBenhAn': ['ChanDoan', 'TrangThai'], 'HoaDon': ['TongTien', 'TrangThai'],
    'PhieuChiDinh': ['TrangThai'], 'DichVu': ['TenDV', 'GiaDichVu'], 'Thuoc': ['TenThuoc', 'DonGia'],
    'ChuyenKhoa': ['TenCK'], 'Phong': ['MaSoPhong'], 'VaiTro': ['TenVaiTro'], 'Quyen': ['TenQuyen'],
    'DanhGia': ['DiemBacSi'], 'TheBHYT': ['NgayHetHan'], 'BenhICD': ['TenBenh'], 'KetQuaCLS': ['KetLuan'],
}


K_TEN_BANG = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#333333;fontStyle=1;'
K_TEN_LOP = 'rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#333333;fontStyle=1;'
# Bản tổng quát chỉ ghi tên để chữ đủ to khi in; cột, thuộc tính xem ở các sơ đồ nhóm (so_do_nhom.py)
O_RONG, O_CAO, BUOC_X, BUOC_Y = 184, 54, 214, 150
LOP_BUOC_X = 236          # sơ đồ lớp cần khe cột rộng hơn để ghi bội số


def erd_tong_quat(bang_csdl):
    sd = SoDo('erd-tong-quat', 18)
    ma = {}
    for b, (c, r) in O_ERD.items():
        ma[b] = sd.hop(10 + c * BUOC_X, 10 + r * BUOC_Y, O_RONG, O_CAO, b, K_TEN_BANG)
    da_ve = set()
    for b in ma:
        for c, dich in bang_csdl[b]['fk']:
            if dich in ma and dich != b and c not in FK_VET and (b, dich) not in da_ve:
                da_ve.add((b, dich))
                sd.noi(ma[b], ma[dich], '', kieu_fk(bang_csdl[b], c, 'endArrow=ERmandOne;startArrow=ERmany;endSize=12;'
                                                                      'startSize=12;strokeColor=#555555;'))
    sd.luu()


# ---------------------------------------------------------------- Sơ đồ lớp tổng quát
LOP_TQ = [  # tên, cột, hàng (ô lưới chọn bằng tìm kiếm), thuộc tính, phương thức
    ('VaiTro', 6, 2, ['- maVaiTro: int', '- tenVaiTro: String'], ['+ ganQuyen(dsQuyen)']),
    ('Quyen', 6, 1, ['- maQuyen: int', '- maCode: String', '- nhomChucNang: String'], []),
    ('ChuyenKhoa', 2, 1, ['- maCK: int', '- tenCK: String', '- phiKhamCoBan: decimal'], []),
    ('Phong', 2, 0, ['- maPhong: int', '- maSoPhong: String', '- loaiPhong: enum'], ['+ hangCho()']),
    ('DichVu', 0, 4, ['- maDV: int', '- tenDV: String', '- giaDichVu, giaBHYT: decimal'], []),
    ('Thuoc', 4, 0, ['- maThuoc: int', '- tenThuoc, hoatChat: String', '- donGia: decimal'], []),

    ('TaiKhoan', 5, 3, ['- maTK: int', '- email, sdt: String', '- matKhauHash: String', '- trangThai: enum'],
     ['+ dangNhap()', '+ doiMatKhau()', '+ dangXuat()']),
    ('NhanVien', 3, 2, ['- maNV: int', '- hoTen: String', '- loaiNhanVien: enum', '- hocHamHocVi: String'],
     ['+ dangKyCa()', '+ xinDoiCa()']),
    ('CaLamViec', 1, 1, ['- maCa: int', '- ngayLam: Date', '- caLam: SANG|CHIEU'],
     ['+ sinhKhungGio()', '+ huyCa()']),
    ('KhungGio', 2, 2, ['- maKG: int', '- gioBatDau, gioKetThuc: Time', '- trangThai: enum'],
     ['+ khoa()', '+ mo()']),

    ('BenhNhan', 5, 4, ['- maBN: int', '- hoTen: String', '- ngaySinh: Date', '- diUng: String'],
     ['+ xemHoSoSucKhoe()']),
    ('LuotKham', 3, 3, ['- maLK: int', '- maLichHen: String', '- kenhDat: enum', '- trangThai: TrangThaiLuotKham',
                          '- soThuTu: int'],
     ['+ datLich()', '+ duyet()', '+ huy(lyDo)', '+ doiLich()', '+ checkIn()', '+ goiKham()', '+ hoanTat()']),
    ('PhieuChiDinh', 1, 4, ['- maPCD: int', '- giaDichVu, bhytChiTra: decimal', '- trangThai: enum',
                              '- thuTuGoiY: int'], ['+ batDau()', '+ traKetQua()']),
    ('KetQuaCLS', 2, 4, ['- maKQ: int', '- moTa, ketLuan: String', '- phienBan: int'], ['+ capNhat()']),

    ('TheBHYT', 4, 4, ['- maThe: String', '- ngayHetHan: Date', '- mucHuong: int'], ['+ conHan(): bool']),
    ('HoSoBenhAn', 4, 2, ['- maHSBA: int', '- sinhHieu, trieuChung', '- chanDoan: String',
                            '- trangThai: NHAP|HOAN_TAT'], ['+ luuHoSo()', '+ boSungGhiChu()']),
    ('BenhICD', 4, 1, ['- maICD: String', '- tenBenh: String'], []),
    ('DonThuoc', 3, 1, ['- maDon: int', '- ngayKe: DateTime'], ['+ kiemTraDon()']),
    ('ChiTietDonThuoc', 3, 0, ['- soLuong: int', '- cachDung: String', '- donGia: decimal'], []),

    ('NguoiThan', 4, 3, ['- quanHe: String', '- trangThai: enum'], ['+ xacNhanOtp()']),
    ('HoaDon', 1, 2, ['- maHD: int', '- tongTien, bhytChiTra: decimal', '- hinhThuc: enum', '- trangThai: enum'],
     ['+ lapHoaDon()', '+ thuTaiQuay()', '+ huyHoaDon()']),
    ('GiaoDichThanhToan', 0, 2, ['- maGD: int', '- congThanhToan: MOMO|VNPAY', '- soTien: decimal',
                                   '- trangThai: enum'], ['+ taoThanhToan()', '+ xuLyIpn()']),
    ('PhieuHoanTien', 1, 3, ['- maPHT: int', '- soTien: decimal', '- lyDo: String', '- trangThai: enum'],
     ['+ duyet()', '+ hoan()']),

    ('DanhGia', 2, 3, ['- maDG: int', '- diemBacSi: int', '- nhanXet: String', '- camXuc, chuDe: enum'],
     ['+ gui()']),
    ('ThongBao', 5, 2, ['- maTB: int', '- tieuDe, noiDung: String', '- daDoc: bool'], ['+ danhDauDaDoc()']),
    ('HoiThoai', 6, 4, ['- maHT: int', '- tieuDe: String'], ['+ gui(cauHoi)']),
    ('TinNhan', 6, 3, ['- maTN: int', '- vaiTro: USER|AI', '- noiDung: String'], []),
    ('«enumeration»\nTrangThaiLuotKham', 3, 4, ['CHO_XAC_NHAN', 'DA_XAC_NHAN', 'DA_CHECK_IN', 'DANG_KHAM',
                                                 'CHO_CLS', 'DA_CO_KET_QUA', 'HOAN_TAT', 'DA_HUY', 'VANG_MAT'], []),
]
# (lớp A, lớp B, bội số A, bội số B, kiểu: 'kh' kết hợp | 'hop' hợp thành | 'dung' phụ thuộc)
QUAN_HE_LOP = [
    ('VaiTro', 'Quyen', '*', '*', 'kh'), ('VaiTro', 'TaiKhoan', '1', '*', 'kh'),
    ('TaiKhoan', 'NhanVien', '1', '0..1', 'kh'), ('TaiKhoan', 'BenhNhan', '1', '0..1', 'kh'),
    ('TaiKhoan', 'ThongBao', '1', '*', 'kh'), ('TaiKhoan', 'NguoiThan', '1', '0..5', 'kh'),
    ('ChuyenKhoa', 'NhanVien', '1', '*', 'kh'), ('ChuyenKhoa', 'Phong', '1', '*', 'kh'),
    ('NhanVien', 'CaLamViec', '1', '*', 'kh'), ('Phong', 'CaLamViec', '1', '*', 'kh'),
    ('CaLamViec', 'KhungGio', '1', '1..*', 'hop'), ('KhungGio', 'LuotKham', '1', '0..*', 'kh'),
    ('BenhNhan', 'LuotKham', '1', '*', 'kh'), ('NhanVien', 'LuotKham', '1', '*', 'kh'),
    ('BenhNhan', 'TheBHYT', '1', '*', 'kh'), ('BenhNhan', 'NguoiThan', '1', '*', 'kh'),
    ('LuotKham', 'HoSoBenhAn', '1', '0..1', 'hop'), ('HoSoBenhAn', 'BenhICD', '*', '0..1', 'kh'),
    ('HoSoBenhAn', 'DonThuoc', '1', '0..1', 'hop'), ('DonThuoc', 'ChiTietDonThuoc', '1', '1..*', 'hop'),
    ('ChiTietDonThuoc', 'Thuoc', '*', '1', 'kh'), ('LuotKham', 'PhieuChiDinh', '1', '*', 'hop'),
    ('DichVu', 'PhieuChiDinh', '1', '*', 'kh'), ('PhieuChiDinh', 'KetQuaCLS', '1', '0..1', 'hop'),
    ('LuotKham', 'HoaDon', '1', '*', 'kh'), ('HoaDon', 'GiaoDichThanhToan', '1', '*', 'hop'),
    ('HoaDon', 'PhieuHoanTien', '1', '*', 'kh'), ('LuotKham', 'DanhGia', '1', '0..1', 'kh'),
    ('BenhNhan', 'HoiThoai', '1', '*', 'kh'), ('HoiThoai', 'TinNhan', '1', '*', 'hop'),
    ('LuotKham', '«enumeration»\nTrangThaiLuotKham', '', '', 'dung'),
]
KIEU_QH = {'kh': 'endArrow=none;', 'hop': 'endArrow=none;startArrow=diamondThin;startFill=1;startSize=16;',
           'dung': 'endArrow=open;dashed=1;endSize=10;'}


def lop_cao(ten, thuoc_tinh, phuong_thuc, co=12):
    """Chiều cao ô lớp ba ngăn ở cỡ chữ co (dòng cao khoảng 1,2 lần cỡ chữ)."""
    dong = 1.2 * co
    return 2.5 * co + dong * (len(ten.split('\n')) + len(thuoc_tinh)) + (0.9 * co + dong * len(phuong_thuc)
                                                                         if phuong_thuc else 0)


def lop_day_du(sd, x, y, ten, thuoc_tinh, phuong_thuc, w=250, co=12):
    """Lớp UML ba ngăn: tên, thuộc tính, phương thức."""
    tieu_de = '<br>'.join(f'<b>{escape(t)}</b>' if i == len(ten.split('\n')) - 1 else escape(t)
                          for i, t in enumerate(ten.split('\n')))
    nhan = (f'<p style="margin:4px 0;text-align:center">{tieu_de}</p><hr size="1">'
            f'<p style="margin:0 6px">' + '<br>'.join(escape(t) for t in thuoc_tinh) + '</p>')
    if phuong_thuc:
        nhan += '<hr size="1"><p style="margin:0 6px">' + '<br>'.join(escape(t) for t in phuong_thuc) + '</p>'
    h = lop_cao(ten, thuoc_tinh, phuong_thuc, co)
    i = sd._id()
    sd.o.append(f'<mxCell id="{i}" value="{escape(nhan)}" style="verticalAlign=top;align=left;overflow=fill;html=1;'
                f'whiteSpace=wrap;fillColor=#ffffff;fontFamily=Times New Roman;fontSize={co};" vertex="1" parent="1">'
                f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def _ra_khoi(o, tam_kia):
    """Tham số t (0..1) nơi đoạn từ tâm ô o tới tam_kia ra khỏi ô o = (x, y, w, h)."""
    x, y, w, h = o
    cx, cy = x + w / 2, y + h / 2
    dx, dy = tam_kia[0] - cx, tam_kia[1] - cy
    tx = (w / 2) / abs(dx) if dx else float('inf')
    ty = (h / 2) / abs(dy) if dy else float('inf')
    return min(tx, ty, 1.0)


def boi_so(sd, m1, m2, co, o1, o2, cach=6, lech=4):
    """Ghi bội số ở hai đầu đường thẳng nối tâm ô o1 với tâm ô o2 (x, y, w, h), bằng ô chữ đặt ở tọa độ tuyệt đối:
    cách mép ô `cach` và lệch khỏi đường `lech` đơn vị, để không đè lên đường và tên lớp."""
    c1 = (o1[0] + o1[2] / 2, o1[1] + o1[3] / 2)
    c2 = (o2[0] + o2[2] / 2, o2[1] + o2[3] / 2)
    dai = math.hypot(c2[0] - c1[0], c2[1] - c1[1]) or 1
    ux, uy = (c2[0] - c1[0]) / dai, (c2[1] - c1[1]) / dai
    nx, ny = -uy, ux                                         # một pháp tuyến của đường
    t1, t2 = _ra_khoi(o1, c2) * dai, (1 - _ra_khoi(o2, c1)) * dai
    # Đường quá ngắn cho hai nhãn nối đuôi: đặt hai nhãn ở hai phía của đường
    rong = sum(len(m) * co * 0.5 + 6 for m in (m1, m2) if m) * max(abs(ux), abs(uy))
    hai_phia = t2 - t1 < rong + 2 * cach
    for gia_tri, mep, huong, o in ((m1, t1, 1, o1), (m2, t2, -1, o2)):
        if not gia_tri:
            continue
        # Mép ô mà đường đi qua: lệch nhãn về phía rời xa ô đó để nhãn không chạm viền
        dx, dy = huong * ux, huong * uy
        ra_canh = abs(dx) * o[3] > abs(dy) * o[2]
        mx, my = (math.copysign(1, dx), 0) if ra_canh else (0, math.copysign(1, dy))
        px, py = (nx, ny) if nx * mx + ny * my >= 0 else (-nx, -ny)
        if hai_phia and huong < 0:
            px, py = -px, -py
        w, h = len(gia_tri) * co * 0.5 + 6, co + 4
        doc = cach + abs(ux) * w / 2 + abs(uy) * h / 2      # nửa kích thước nhãn theo hướng đường
        ngang = lech + abs(px) * w / 2 + abs(py) * h / 2    # và theo hướng vuông góc
        d = mep + huong * min(doc, (t2 - t1) / 2)
        x, y = c1[0] + ux * d + px * ngang, c1[1] + uy * d + py * ngang
        sd.hop(round(x - w / 2, 1), round(y - h / 2, 1), round(w, 1), h, gia_tri,
               'text;html=1;align=center;verticalAlign=middle;spacing=0;')


def lop_tong_quat():
    """Chỉ tên lớp và quan hệ; thuộc tính, phương thức ở ba sơ đồ lớp nhóm."""
    sd = SoDo('lop-tong-quat', 18)
    ma, o = {}, {}
    for ten, c, y, tt, pt in LOP_TQ:
        cao = O_CAO + (22 if '\n' in ten else 0)
        o[ten] = (20 + c * LOP_BUOC_X, 20 + y * BUOC_Y + (O_CAO - cao) / 2, O_RONG + 10, cao)
        ma[ten] = sd.hop(*o[ten], ten.replace('«enumeration»\n', '«enum»\n'), K_TEN_LOP)
    for a, b, m1, m2, loai in QUAN_HE_LOP:
        sd.noi(ma[a], ma[b], '', KIEU_QH[loai])
        boi_so(sd, m1, m2, 18, o[a], o[b], cach=4)  # ô chữ dùng cỡ chữ chung của sơ đồ
    sd.luu()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    chon = sys.argv[1:] or ['bpmn', 'uc', 'erd', 'lop']
    if 'bpmn' in chon:
        bpmn_tong_quat()
    if 'uc' in chon:
        loi = kiem_tra_uc()
        if loi:
            print('Cảnh báo – liên kết cắt ngang use case khác:', loi)
        uc_tong_quat()
    if 'erd' in chon:
        import csdl
        erd_tong_quat(csdl.doc_csdl()[0])
    if 'lop' in chon:
        lop_tong_quat()
