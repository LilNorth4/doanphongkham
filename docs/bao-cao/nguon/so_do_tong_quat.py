"""Bốn sơ đồ tổng quát của báo cáo: BPMN tổng, use case tổng, ERD tổng, sơ đồ lớp tổng.

Dùng:  python -I docs/bao-cao/nguon/so_do_tong_quat.py [bpmn] [uc] [erd] [lop]
Kết quả: docs/bao-cao/so-do/*-tong-quat.drawio và docs/bao-cao/anh/sd-*-tong-quat.png
"""
import os
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so_do import (SoDo, K_TASK, K_SUB, K_GW, K_START, K_END, K_LANE, K_DONG, K_ACTOR, K_UC, K_BIEN,  # noqa: E402
                   K_LIENKET, _bang)

# ---------------------------------------------------------------- BPMN tổng quát
K_SONG = K_GW.replace('labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;',
                      'fontSize=24;fontStyle=1;')
K_KHUNG = ('rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=8 4;fillColor=none;strokeColor=#6c8ebf;'
           'strokeWidth=2;verticalAlign=bottom;align=left;spacingLeft=8;spacingBottom=4;fontStyle=3;arcSize=4;')
LAN_BPMN = ['Bệnh nhân', 'Lễ tân / Thu ngân', 'Bác sĩ', 'Bác sĩ cận lâm sàng', 'Quản trị viên', 'Hệ thống']
NUT_BPMN = [
    # khóa, loại, làn, cột, nhãn
    ('s_qt', 'bd', 4, 0, 'Đầu kỳ lập lịch'),
    ('qt01', 'con', 4, 1, 'QT01 Thiết lập\nlịch làm việc'),
    ('kg', 'vc', 5, 2, 'Sinh và công bố\nkhung giờ trống'),
    ('s_bn', 'bd', 0, 2, 'Có nhu cầu khám'),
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
    sd = SoDo('bpmn-tong-quat')
    cot, cao_lan, rong_cot = 15, 132, 168
    for i, t in enumerate(LAN_BPMN):
        sd.hop(0, i * cao_lan, 60 + cot * rong_cot, cao_lan, t, K_LANE)
    # Khung nhóm quy trình QT04 bao các bước khám và cận lâm sàng
    sd.hop(60 + 6 * rong_cot + 4, 2 * cao_lan + 6, 3 * rong_cot - 8, 2 * cao_lan - 12,
           'QT04 Khám bệnh và cận lâm sàng', K_KHUNG)
    kieu = {'bd': K_START, 'kt': K_END, 're': K_GW, 'vc': K_TASK, 'con': K_SUB, 'song': K_SONG,
            're_t': K_GW.replace('verticalLabelPosition=bottom;', 'verticalLabelPosition=top;')
            .replace('verticalAlign=top;', 'verticalAlign=bottom;')}
    ma = {}
    for k, loai, lan, c, nhan in NUT_BPMN:
        w, h = {'bd': (40, 40), 'kt': (40, 40), 're': (54, 54), 're_t': (54, 54), 'song': (54, 54)}.get(loai, (150, 64))
        cx, cy = 60 + c * rong_cot + rong_cot / 2, lan * cao_lan + cao_lan / 2
        ma[k] = sd.hop(cx - w / 2, cy - h / 2, w, h, nhan + (' [+]' if loai == 'con' else ''), kieu[loai])
    for a, b, *nh in CANH_BPMN:
        sd.noi(ma[a], ma[b], nh[0] if nh else '', K_DONG + (nh[1] if len(nh) > 1 else ''))
    sd.luu()


# ---------------------------------------------------------------- Use case tổng quát
W_UC, H_UC = 230, 58
COT_UC = {0: 400, 1: 800, 2: 1200}          # tâm x của ba cột use case
Y_UC = lambda r: 95 + r * 72                 # noqa: E731  tâm y theo hàng (hàng lẻ xen giữa hàng chẵn)
UC_TQ = [  # khóa, tên, cột, hàng
    ('g5', 'Tra cứu thông tin\nphòng khám', 0, 10), ('g1', 'Quản lý tài khoản\ncá nhân', 0, 0),
    ('g11', 'Hồ sơ sức khỏe\ncá nhân', 0, 2), ('g6', 'Đặt lịch, theo dõi\nlượt khám', 0, 4),
    ('g7', 'Tiếp đón và\nđiều phối', 0, 6),
    ('g14', 'Trợ lý AI', 0, 8), ('g12', 'Đánh giá và\nphản hồi', 1, 3),
    ('g10', 'Thanh toán,\nhoàn tiền', 1, 7), ('g15', 'Thông báo và\ntác vụ tự động', 1, 10),
    ('g3', 'Quản lý danh mục\nvà cấu hình', 2, 6), ('g2', 'Quản lý người dùng,\nphân quyền', 2, 8),
    ('g4', 'Quản lý lịch\nlàm việc', 2, 3.5), ('g8', 'Khám bệnh,\nhồ sơ bệnh án', 2, 1),
    ('g9', 'Cận lâm sàng', 1, 0), ('g13', 'Thống kê\nbáo cáo', 2, 10),
]
TAC_NHAN = {  # khóa: (tên, x tâm, y tâm) – vị trí chọn bằng tìm kiếm để đường nối không cắt use case
    'nd': ('Người dùng', 90, Y_UC(0.5)), 'bn': ('Bệnh nhân', 90, Y_UC(3.5)), 'lt': ('Lễ tân', 90, Y_UC(7)),
    'kh': ('Khách', 90, Y_UC(10)),
    'cls': ('Bác sĩ cận lâm sàng', 1560, Y_UC(0)), 'bs': ('Bác sĩ', 1560, Y_UC(2)),
    'qt': ('Quản trị viên', 1560, Y_UC(7)),
    'tt': ('Cổng thanh toán', 460, Y_UC(13)), 'llm': ('Dịch vụ LLM', 700, Y_UC(13)),
    'tb': ('Dịch vụ thông báo', 900, Y_UC(13)), 'gio': ('Bộ hẹn giờ', 1100, Y_UC(13)),
}
LIEN_UC = [('kh', 'g5'), ('nd', 'g1'), ('bn', 'g11'), ('bn', 'g6'), ('bn', 'g14'), ('bn', 'g12'), ('bn', 'g10'),
           ('lt', 'g6'), ('lt', 'g7'), ('lt', 'g10'), ('bs', 'g8'), ('bs', 'g4'), ('cls', 'g9'),
           ('qt', 'g3'), ('qt', 'g2'), ('qt', 'g4'), ('qt', 'g14'), ('qt', 'g12'), ('qt', 'g10'), ('qt', 'g13'),
           ('llm', 'g14'), ('llm', 'g13'), ('tt', 'g10'), ('tb', 'g15'), ('gio', 'g15')]


def _cat_elip(p, q, cx, cy, a, b, buoc=200):
    """Đoạn p→q có đi xuyên elip tâm (cx, cy), bán trục a, b không (bỏ hai đầu mút)."""
    for i in range(1, buoc):
        t = i / buoc
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 0.92:
            return True
    return False


def kiem_tra_uc():
    """Trả về các cặp (liên kết, use case) mà đường liên kết cắt ngang use case khác."""
    tam = {k: (COT_UC[c], Y_UC(r)) for k, _, c, r in UC_TQ}
    loi = []
    for a, u in LIEN_UC:
        p = TAC_NHAN[a][1:]
        for k, (cx, cy) in tam.items():
            if k != u and _cat_elip(p, tam[u], cx, cy, W_UC / 2 + 6, H_UC / 2 + 6):
                loi.append((a, u, k))
    return loi


def uc_tong_quat():
    sd = SoDo('uc-tong-quat')
    sd.hop(230, 10, 1200, Y_UC(10) + 55, 'Hệ thống quản lý đặt lịch và khám bệnh phòng khám đa khoa MediFlow', K_BIEN)
    ma = {}
    for k, t, c, r in UC_TQ:
        ma[k] = sd.hop(COT_UC[c] - W_UC / 2, Y_UC(r) - H_UC / 2, W_UC, H_UC, t, K_UC)
    for k, (t, x, y) in TAC_NHAN.items():
        ma[k] = sd.hop(x - 17, y - 32, 34, 64, t, K_ACTOR)
    for a, u in LIEN_UC:
        sd.noi(ma[a], ma[u], '', K_LIENKET)
    sd.luu()


# ---------------------------------------------------------------- ERD tổng quát
# Các thực thể chính và ô lưới (cột, hàng); vị trí chọn bằng tìm kiếm để đường nối không cắt ngang bảng khác.
O_ERD = {
    'BenhICD': (2, 0), 'DanhGia': (3, 0), 'TinNhan': (4, 0), 'HoiThoai': (5, 0), 'ThongBao': (6, 0), 'Quyen': (7, 0),
    'ChiTietDonThuoc': (0, 1), 'DonThuoc': (1, 1), 'HoSoBenhAn': (2, 1), 'LuotKham': (3, 1), 'BenhNhan': (5, 1),
    'TaiKhoan': (6, 1), 'VaiTroQuyen': (7, 1),
    'Thuoc': (0, 2), 'ChiTietHoaDon': (1, 2), 'CaLamViec': (4, 2), 'NhanVien': (5, 2), 'NguoiThan': (6, 2),
    'VaiTro': (7, 2),
    'HoaDon': (0, 3), 'TheBHYT': (1, 3), 'KhungGio': (2, 3), 'PhieuChiDinh': (3, 3), 'Phong': (4, 3),
    'ChuyenKhoa': (5, 3), 'DangKyCa': (6, 3), 'KetQuaChiSo': (7, 3),
    'GiaoDichVNPay': (0, 4), 'PhieuHoanTien': (2, 4), 'DichVu': (3, 4), 'MauChiSo': (4, 4), 'KetQuaCLS': (5, 4),
    'Tang': (6, 4),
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


def erd_tong_quat(bang_csdl):
    sd = SoDo('erd-tong-quat')
    ma = {}
    for b, (c, r) in O_ERD.items():
        fk = dict(bang_csdl[b]['fk'])
        them = THUOC_TINH_ERD.get(b, [])
        cot = [(ten, kieu, pk, fk.get(ten)) for ten, kieu, pk in bang_csdl[b]['cot'] if pk or ten in fk or ten in them]
        ma[b] = _bang(sd, 10 + c * W_ERD, 10 + r * H_ERD, b, cot, w=250)
    for b in ma:
        for c, dich in bang_csdl[b]['fk']:
            if dich in ma and dich != b and c not in FK_VET:
                sd.noi(ma[b], ma[dich], '', 'endArrow=ERmandOne;startArrow=ERmany;endSize=10;startSize=10;'
                                            'strokeColor=#555555;')
    sd.luu()


# ---------------------------------------------------------------- Sơ đồ lớp tổng quát
LOP_TQ = [  # tên, cột, hàng (ô lưới chọn bằng tìm kiếm), thuộc tính, phương thức
    ('VaiTro', 3, 4, ['- maVaiTro: int', '- tenVaiTro: String'], ['+ ganQuyen(dsQuyen)']),
    ('Quyen', 2, 4, ['- maQuyen: int', '- maCode: String', '- nhomChucNang: String'], []),
    ('ChuyenKhoa', 1, 4, ['- maCK: int', '- tenCK: String', '- phiKhamCoBan: decimal'], []),
    ('Phong', 0, 3, ['- maPhong: int', '- maSoPhong: String', '- loaiPhong: enum'], ['+ hangCho()']),
    ('DichVu', 4, 1, ['- maDV: int', '- tenDV: String', '- giaDichVu, giaBHYT: decimal'], []),
    ('Thuoc', 0, 1, ['- maThuoc: int', '- tenThuoc, hoatChat: String', '- donGia: decimal'], []),

    ('TaiKhoan', 3, 3, ['- maTK: int', '- email, sdt: String', '- matKhauHash: String', '- trangThai: enum'],
     ['+ dangNhap()', '+ doiMatKhau()', '+ dangXuat()']),
    ('NhanVien', 2, 3, ['- maNV: int', '- hoTen: String', '- loaiNhanVien: enum', '- hocHamHocVi: String'],
     ['+ dangKyCa()', '+ xinDoiCa()']),
    ('CaLamViec', 1, 3, ['- maCa: int', '- ngayLam: Date', '- caLam: SANG|CHIEU'],
     ['+ sinhKhungGio()', '+ huyCa()']),
    ('KhungGio', 2, 2, ['- maKG: int', '- gioBatDau, gioKetThuc: Time', '- trangThai: enum'],
     ['+ khoa()', '+ mo()']),

    ('BenhNhan', 4, 2, ['- maBN: int', '- hoTen: String', '- ngaySinh: Date', '- diUng: String'],
     ['+ xemHoSoSucKhoe()']),
    ('LuotKham', 3, 1, ['- maLK: int', '- maLichHen: String', '- kenhDat: enum', '- trangThai: TrangThaiLuotKham',
                          '- soThuTu: int'],
     ['+ datLich()', '+ duyet()', '+ huy(lyDo)', '+ doiLich()', '+ checkIn()', '+ goiKham()', '+ hoanTat()']),
    ('PhieuChiDinh', 4, 0, ['- maPCD: int', '- giaDichVu, bhytChiTra: decimal', '- trangThai: enum',
                              '- thuTuGoiY: int'], ['+ batDau()', '+ traKetQua()']),
    ('KetQuaCLS', 5, 0, ['- maKQ: int', '- moTa, ketLuan: String', '- phienBan: int'], ['+ capNhat()']),

    ('TheBHYT', 5, 2, ['- maThe: String', '- ngayHetHan: Date', '- mucHuong: int'], ['+ conHan(): bool']),
    ('HoSoBenhAn', 2, 0, ['- maHSBA: int', '- sinhHieu, trieuChung', '- chanDoan: String',
                            '- trangThai: NHAP|HOAN_TAT'], ['+ luuHoSo()', '+ boSungGhiChu()']),
    ('BenhICD', 1, 1, ['- maICD: String', '- tenBenh: String'], []),
    ('DonThuoc', 1, 0, ['- maDon: int', '- ngayKe: DateTime'], ['+ kiemTraDon()']),
    ('ChiTietDonThuoc', 0, 0, ['- soLuong: int', '- cachDung: String', '- donGia: decimal'], []),

    ('NguoiThan', 4, 3, ['- quanHe: String', '- trangThai: enum'], ['+ xacNhanOtp()']),
    ('HoaDon', 6, 1, ['- maHD: int', '- tongTien, bhytChiTra: decimal', '- hinhThuc: enum', '- trangThai: enum'],
     ['+ lapHoaDon()', '+ thuTaiQuay()', '+ huyHoaDon()']),
    ('GiaoDichThanhToan', 6, 2, ['- maGD: int', '- congThanhToan: MOMO|VNPAY', '- soTien: decimal',
                                   '- trangThai: enum'], ['+ taoThanhToan()', '+ xuLyIpn()']),
    ('PhieuHoanTien', 6, 0, ['- maPHT: int', '- soTien: decimal', '- lyDo: String', '- trangThai: enum'],
     ['+ duyet()', '+ hoan()']),

    ('DanhGia', 2, 1, ['- maDG: int', '- diemBacSi: int', '- nhanXet: String', '- camXuc, chuDe: enum'],
     ['+ gui()']),
    ('ThongBao', 4, 4, ['- maTB: int', '- tieuDe, noiDung: String', '- daDoc: bool'], ['+ danhDauDaDoc()']),
    ('HoiThoai', 5, 3, ['- maHT: int', '- tieuDe: String'], ['+ gui(cauHoi)']),
    ('TinNhan', 5, 4, ['- maTN: int', '- vaiTro: USER|AI', '- noiDung: String'], []),
    ('«enumeration»\nTrangThaiLuotKham', 3, 0, ['CHO_XAC_NHAN', 'DA_XAC_NHAN', 'DA_CHECK_IN', 'DANG_KHAM',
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


def lop_day_du(sd, x, y, ten, thuoc_tinh, phuong_thuc, w=250):
    """Lớp UML ba ngăn: tên, thuộc tính, phương thức."""
    tieu_de = '<br>'.join(f'<b>{escape(t)}</b>' if i == len(ten.split('\n')) - 1 else escape(t)
                          for i, t in enumerate(ten.split('\n')))
    nhan = (f'<p style="margin:4px 0;text-align:center">{tieu_de}</p><hr size="1">'
            f'<p style="margin:0 6px">' + '<br>'.join(escape(t) for t in thuoc_tinh) + '</p>')
    if phuong_thuc:
        nhan += '<hr size="1"><p style="margin:0 6px">' + '<br>'.join(escape(t) for t in phuong_thuc) + '</p>'
    h = 30 + 17 * len(ten.split('\n')) + 17 * len(thuoc_tinh) + (10 + 17 * len(phuong_thuc) if phuong_thuc else 0)
    i = sd._id()
    sd.o.append(f'<mxCell id="{i}" value="{escape(nhan)}" style="verticalAlign=top;align=left;overflow=fill;html=1;'
                f'whiteSpace=wrap;fillColor=#ffffff;fontFamily=Times New Roman;fontSize=12;" vertex="1" parent="1">'
                f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


def lop_tong_quat():
    sd = SoDo('lop-tong-quat')
    ma = {}
    for ten, c, y, tt, pt in LOP_TQ:
        ma[ten] = lop_day_du(sd, 20 + c * 330, 20 + y * 290, ten, tt, pt)
    for a, b, m1, m2, loai in QUAN_HE_LOP:
        e = sd.noi(ma[a], ma[b], '', KIEU_QH[loai])
        for gia_tri, vi_tri in ((m1, -0.8), (m2, 0.8)):
            if not gia_tri:
                continue
            i = sd._id()
            sd.o.append(f'<mxCell id="{i}" value="{gia_tri}" style="edgeLabel;html=1;fontSize=11;labelBackgroundColor=#ffffff;" '
                        f'vertex="1" connectable="0" parent="{e}"><mxGeometry x="{vi_tri}" relative="1" as="geometry">'
                        f'<mxPoint as="offset"/></mxGeometry></mxCell>')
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
