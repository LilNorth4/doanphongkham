"""Dựng báo cáo đồ án (.docx) theo đúng định dạng của file mẫu báo cáo học máy (khuôn heading, style, bìa, số trang).

Dùng:  python -I docs/bao-cao/nguon/tao_bao_cao.py [đường dẫn file mẫu .docx]
- Lần đầu cần truyền file mẫu (báo cáo học máy). Bộ dựng làm sạch nội dung mẫu, chỉ giữ style, bìa, khung trang và lưu
  thành nguon/mau-dinh-dang.docx để các lần sau dùng lại.
- Nội dung lấy từ noi_dung.py; hình trong docs/bao-cao/anh/.
- Kết quả: "C:\\đồ án tốt nghiệp\\Báo cáo đồ án tốt nghiệp - Nguyễn Việt Bắc.docx" (thư mục cha của Project). Sau đó chạy xuat-pdf.ps1 (skill tai-lieu) để Word cập nhật mục lục.
"""
import copy
import io
import os
import shutil
import re
import sys

import docx
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image

NGUON = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(NGUON)
ANH = os.path.join(GOC, 'anh')
MAU_SACH = os.path.join(NGUON, 'mau-dinh-dang.docx')
# Ghi ra thư mục đồ án (thư mục cha của Project); bản đã nộp giữ nguyên, bản sửa theo nhận xét lưu tên riêng
KET_QUA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(GOC))),
                       'Báo cáo đồ án tốt nghiệp - Nguyễn Việt Bắc (sửa lần 2).docx')
sys.path.insert(0, NGUON)
import do_chu  # noqa: E402

RONG_TOI_DA = 15.0   # cm: khổ A4 21 cm trừ lề trái 3,5 cm và lề phải 2 cm, chừa 0,5 cm
CAO_TOI_DA = 17.0   # cm: hình cao không chiếm trọn trang, để chung trang với đoạn văn


# ------------------------------------------------------------------ làm sạch file mẫu
def _chu(e):
    return ''.join(t.text or '' for t in e.iter(qn('w:t')))


def lam_sach_mau(duong_mau):
    """Giữ: bảng bìa + đoạn ngắt mục 1, trang lời cảm ơn + ngắt mục 2, đoạn ngắt mục 3, sectPr cuối. Bỏ phần còn lại."""
    d = docx.Document(duong_mau)
    than = d.element.body
    con = list(than)
    vi_tri_ngat = [i for i, e in enumerate(con) if e.tag == qn('w:p') and e.find('.//' + qn('w:sectPr')) is not None]
    giu = set(range(0, vi_tri_ngat[1] + 1)) | {vi_tri_ngat[2], len(con) - 1}
    for i, e in enumerate(con):
        if i not in giu:
            than.remove(e)
    # ảnh không còn dùng (nội dung báo cáo cũ) thì gỡ khỏi gói
    xml = than.xml
    for r_id, rel in list(d.part.rels.items()):
        if rel.reltype.endswith('/image') and f'"{r_id}"' not in xml:
            d.part.drop_rel(r_id)
    d.save(MAU_SACH)


def _anh_gon(duong, canh_dai=2600):
    """Thu nhỏ ảnh quá lớn (đủ nét khi in khổ A4) để file Word không quá nặng."""
    im = Image.open(duong)
    if max(im.size) <= canh_dai:
        return duong
    ti_le = canh_dai / max(im.size)
    im = im.convert('RGB').resize((int(im.width * ti_le), int(im.height * ti_le)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)
    b.seek(0)
    return b


# ------------------------------------------------------------------ tiện ích đoạn văn
def dat_chu(p_el, chu):
    """Thay chữ của đoạn (giữ định dạng run đầu)."""
    runs = p_el.findall(qn('w:r'))
    dau = True
    for r in runs:
        for t in r.findall(qn('w:t')):
            if dau:
                t.text = chu
                t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                dau = False
            else:
                r.remove(t)
        for br in r.findall(qn('w:br')):
            r.remove(br)


class BaoCao:
    def __init__(self):
        self.d = docx.Document(MAU_SACH)
        self.than = self.d.element.body
        con = list(self.than)
        self.ngat_muc_3 = con[-2]          # đoạn ngắt mục sau phần MỞ ĐẦU (số trang La Mã -> Ả Rập)
        self.than.remove(self.ngat_muc_3)
        self.sect_cuoi = con[-1]
        self.chuong = 0
        self.dem_hinh = 0
        self.dem_bang = 0
        self.dau_chuong = True
        self.ds_hinh = []                  # (số hình, tên file, chú thích) để chép ra thư mục Sơ đồ
        self.so_hieu = {}                  # 'H:tên-file' / 'B:mã' -> số, để giải {H:...} {B:...} trong văn bản

    # ---- chèn phần tử trước sectPr cuối
    def _them(self, el):
        self.sect_cuoi.addprevious(el)
        return el

    def _p(self, style=None):
        p = self.d.add_paragraph(style=style)  # python-docx tự chèn trước sectPr
        return p

    @staticmethod
    def _van_xuoi(chu):
        """Văn bản trong đoạn: không in đậm; giữ trích dẫn [n] và mã truy vết (QT-01, YC-05, UC5.3...)."""
        return chu.replace('**', '')

    def _chu_dinh_dang(self, p, chu):
        """**đậm** và *nghiêng* trong chuỗi."""
        for phan in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', chu):
            if not phan:
                continue
            if phan.startswith('**'):
                p.add_run(phan[2:-2]).bold = True
            elif phan.startswith('*'):
                p.add_run(phan[1:-1]).italic = True
            else:
                p.add_run(phan)

    # ---- tiêu đề
    def tieu_de_khong_so(self, chu, ngat_trang=True):
        p = self._p('1_Chapter_c5')
        ppr = p._p.get_or_add_pPr()
        num = OxmlElement('w:numPr')
        for ten, gt in (('w:ilvl', '0'), ('w:numId', '0')):
            x = OxmlElement(ten)
            x.set(qn('w:val'), gt)
            num.append(x)
        ppr.append(num)
        if ngat_trang:
            ppr.append(OxmlElement('w:pageBreakBefore'))
        p.add_run(chu)
        return p

    def chuong_moi(self, chu):
        self.chuong += 1
        self.dem_hinh = 0
        self.dem_bang = 0
        p = self._p('1_Chapter_c5')
        if not self.dau_chuong:
            p._p.get_or_add_pPr().append(OxmlElement('w:pageBreakBefore'))
        self.dau_chuong = False
        p.add_run(chu.upper())

    def muc(self, chu):
        self._p('2_1_Level2_c2').add_run(chu)

    def tieu_muc(self, chu):
        self._p('3_1_1_Level3_c3').add_run(chu)

    # ---- văn bản
    def doan(self, chu):
        self._chu_dinh_dang(self._p('0_TEXT_c1'), self._van_xuoi(chu))

    def gach(self, ds):
        for chu in ds:
            p = self._p('0_TEXT_c1')
            pf = p.paragraph_format
            pf.left_indent = Cm(1.2)
            pf.first_line_indent = Cm(-0.5)
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            self._chu_dinh_dang(p, '– ' + self._van_xuoi(chu))

    def so_thu_tu(self, ds):
        for i, chu in enumerate(ds, 1):
            p = self._p('0_TEXT_c1')
            pf = p.paragraph_format
            pf.left_indent = Cm(1.2)
            pf.first_line_indent = Cm(-0.6)
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            self._chu_dinh_dang(p, f'{i}. ' + self._van_xuoi(chu))

    # ---- trang ngang cho hình rộng
    def _sect(self, ngang, giu_bat_dau):
        """Bản sao sectPr của phần nội dung; ngang: xoay trang; giu_bat_dau: giữ 'đánh số lại từ 1'."""
        s = copy.deepcopy(self.sect_cuoi)
        pg = s.find(qn('w:pgNumType'))
        if pg is not None and not giu_bat_dau and pg.get(qn('w:start')) is not None:
            del pg.attrib[qn('w:start')]
        if ngang:
            sz = s.find(qn('w:pgSz'))
            w, h = sz.get(qn('w:w')), sz.get(qn('w:h'))
            sz.set(qn('w:w'), h)
            sz.set(qn('w:h'), w)
            sz.set(qn('w:orient'), 'landscape')
        return s

    def _ngat_muc(self, sect):
        p = self._p('0_TEXT_c1')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 0.5
        p._p.get_or_add_pPr().append(sect)

    def hinh_ngang(self, *ds):
        """Đặt một hoặc nhiều hình rất rộng (ten_file, chu_thich) trên các trang xoay ngang liên tiếp, mỗi hình một
        trang; số trang vẫn liên tục."""
        if isinstance(ds[0], str):
            ds = [tuple(ds)]
        lan_dau = not getattr(self, 'da_xoay', False)
        self._ngat_muc(self._sect(False, lan_dau))
        self.da_xoay = True
        for i, (ten_file, chu_thich) in enumerate(ds):
            self.hinh(ten_file, chu_thich, rong=24.0, cao=12.3, sang_trang=i > 0, tu_xoay=False)
        self._ngat_muc(self._sect(True, False))

    # ---- hình
    def hinh(self, ten_file, chu_thich, rong=None, cao=CAO_TOI_DA, sang_trang=False, tu_xoay=True):
        duong = os.path.join(ANH, ten_file)
        w, h = Image.open(duong).size
        rong = rong or RONG_TOI_DA
        if w / h * cao < rong:
            rong = w / h * cao
        if tu_xoay and do_chu.nen_xoay(ten_file, rong):
            # Sơ đồ rộng: đặt trên trang ngang để chữ đủ lớn khi in
            self.hinh_ngang(ten_file, chu_thich)
            return self.so_hieu['H:' + os.path.splitext(ten_file)[0].removeprefix('sd-').removeprefix('gd-')]
        p = self._p('0_TEXT_c1')
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.keep_with_next = True
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        pf.page_break_before = sang_trang
        p.alignment = 1
        p.add_run().add_picture(_anh_gon(duong), width=Cm(rong))
        self.dem_hinh += 1
        so = f'{self.chuong}.{self.dem_hinh}'
        self._p('4_Figures_c6').add_run(f'Hình {so}. {chu_thich}')
        self.ds_hinh.append((so, ten_file, chu_thich))
        self.so_hieu['H:' + os.path.splitext(ten_file)[0].removeprefix('sd-').removeprefix('gd-')] = so
        return so

    # ---- bảng
    def _dang_ky_bang(self, ma):
        self.dem_bang += 1
        so = f'{self.chuong}.{self.dem_bang}'
        if ma:
            assert 'B:' + ma not in self.so_hieu, 'Trùng mã bảng ' + ma
            self.so_hieu['B:' + ma] = so
        return so

    def bang(self, chu_thich, cot, hang, ti_le=None, can_giua=(), ma=None):
        so = self._dang_ky_bang(ma)
        cap = self._p('5_Tables_c7')
        cap.paragraph_format.keep_with_next = True
        cap.add_run(f'Bảng {so}. {chu_thich}')
        self._bang_tho(cot, hang, ti_le, can_giua)
        return so

    def _bang_tho(self, cot, hang, ti_le=None, can_giua=(), dau_bang=True):
        n = len(cot)
        ti_le = ti_le or [1] * n
        tong = sum(ti_le)
        rong = [int(8640 * t / tong) for t in ti_le]
        t = self.d.add_table(rows=0, cols=n)
        t.style = self.d.styles['Table Grid']
        tbl = t._tbl
        tblpr = tbl.tblPr
        jc = OxmlElement('w:jc')
        jc.set(qn('w:val'), 'center')
        tblpr.append(jc)
        lay = OxmlElement('w:tblLayout')
        lay.set(qn('w:type'), 'fixed')
        tblpr.append(lay)
        tat_ca = ([cot] if dau_bang else []) + [list(r) for r in hang]
        for chi_so, dong in enumerate(tat_ca):
            la_dau = dau_bang and chi_so == 0
            r = t.add_row()
            trpr = r._tr.get_or_add_trPr()
            trpr.append(OxmlElement('w:tblHeader' if la_dau else 'w:cantSplit'))
            for j, o in enumerate(r.cells):
                o.width = Cm(rong[j] / 567)
                tcpr = o._tc.get_or_add_tcPr()
                va = OxmlElement('w:vAlign')
                va.set(qn('w:val'), 'center')
                tcpr.append(va)
                gia_tri = str(dong[j]) if j < len(dong) else ''
                dong_chu = gia_tri.split('\n')
                p = o.paragraphs[0]
                for k, chu in enumerate(dong_chu):
                    if k:
                        p = o.add_paragraph()
                    pf = p.paragraph_format
                    pf.space_before = Pt(2)
                    pf.space_after = Pt(2)
                    pf.line_spacing = 1.2
                    if la_dau or j in can_giua:
                        p.alignment = 1
                    if la_dau:
                        run = p.add_run(chu)
                        run.bold = True
                        run.font.size = Pt(13)
                    else:
                        self._chu_dinh_dang(p, chu)
                        for run in p.runs:
                            run.font.size = Pt(13)
        # đoạn trống nhỏ sau bảng
        p = self._p('0_TEXT_c1')
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        return t

    def dac_ta(self, chu_thich, dong, ma=None):
        """Bảng đặc tả 2 cột không có hàng tiêu đề màu: dòng đầu là tên use case."""
        so = self._dang_ky_bang(ma)
        cap = self._p('5_Tables_c7')
        cap.paragraph_format.keep_with_next = True
        cap.add_run(f'Bảng {so}. {chu_thich}')
        t = self._bang_tho(['Mục', 'Nội dung'], dong, [1, 4])
        for r in t.rows[1:]:
            for run in r.cells[0].paragraphs[0].runs:
                run.bold = True
        return so

    # ---- mục lục, danh sách
    def truong(self, lenh):
        p = self._p('0_TEXT_c1')
        p.paragraph_format.first_line_indent = Cm(0)

        def ky(loai):
            r = OxmlElement('w:r')
            f = OxmlElement('w:fldChar')
            f.set(qn('w:fldCharType'), loai)
            if loai == 'begin':
                f.set(qn('w:dirty'), 'true')
            r.append(f)
            return r
        p._p.append(ky('begin'))
        r = OxmlElement('w:r')
        it = OxmlElement('w:instrText')
        it.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        it.text = lenh
        r.append(it)
        p._p.append(r)
        p._p.append(ky('separate'))
        r = OxmlElement('w:r')
        t = OxmlElement('w:t')
        t.text = 'Nhấn chuột phải, chọn Update Field để cập nhật.'
        r.append(t)
        p._p.append(r)
        p._p.append(ky('end'))

    def ngat_muc_noi_dung(self):
        self._them(copy.deepcopy(self.ngat_muc_3))

    def tai_lieu(self, ds):
        for chu in ds:
            p = self._p()
            ppr = p._p.get_or_add_pPr()
            num = OxmlElement('w:numPr')
            for ten, gt in (('w:ilvl', '0'), ('w:numId', '2')):
                x = OxmlElement(ten)
                x.set(qn('w:val'), gt)
                num.append(x)
            ppr.append(num)
            pf = p.paragraph_format
            pf.left_indent = Cm(1.2)
            pf.first_line_indent = Cm(-1.2)
            pf.space_before = Pt(3)
            pf.space_after = Pt(6)
            pf.line_spacing = 1.5
            p.alignment = 3
            run = p.add_run(chu)
            run.font.size = Pt(13)

    # ---- bìa, lời cảm ơn
    def bia_va_loi_cam_on(self, thong_tin, loi_cam_on):
        con = list(self.than)
        bang_bia = con[0]
        doi = thong_tin['thay_bia']
        for p in list(bang_bia.iter(qn('w:p'))):
            chu = _chu(p).strip()
            if chu in doi:
                gia_tri = doi[chu]
                if gia_tri is None:
                    p.getparent().remove(p)
                else:
                    dat_chu(p, gia_tri)
        # trang lời cảm ơn: con[2] tiêu đề, con[3..6] đoạn, con[7] bảng chữ ký
        self.tieu_de_cam_on = con[2]       # lời cam đoan chèn trước tiêu đề này
        doan = [e for e in con[3:7]]
        mau = doan[0]
        for chu in loi_cam_on['doan']:
            moi = copy.deepcopy(mau)
            dat_chu(moi, chu)
            doan[2].addprevious(moi)
        for e in doan[:2]:
            self.than.remove(e)
        dat_chu(doan[3], loi_cam_on['ngay'])
        # bảng chữ ký: ô có chữ "Sinh viên", ghi họ tên vào đoạn cuối của ô đó
        for tc in con[7].iter(qn('w:tc')):
            ds_p = tc.findall(qn('w:p'))
            if any(_chu(p).strip() == 'Sinh viên' for p in ds_p):
                p_sv = ds_p[[_chu(p).strip() for p in ds_p].index('Sinh viên')]
                moi = copy.deepcopy(p_sv)
                dat_chu(moi, thong_tin['ho_ten'])
                p_sv.addnext(moi)
                for _ in range(3):          # chừa chỗ ký
                    trong = copy.deepcopy(p_sv)
                    dat_chu(trong, '')
                    p_sv.addnext(trong)

    # ---- lời cam đoan, tiêu đề phụ, từ viết tắt, nhận xét GVHD
    def _doan_giua(self, chu, dam=False, nghieng=False, co=13, sau=0):
        p = self._p('0_TEXT_c1')
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_after = Pt(sau)
        p.alignment = 1
        r = p.add_run(chu)
        r.bold, r.italic, r.font.size = dam, nghieng, Pt(co)
        return p

    def loi_cam_doan(self, ho_ten, nam):
        """Trang lời cam đoan theo mẫu kiểm tra mức độ tương đồng của trường, đặt trước lời cảm ơn."""
        bat_dau = len(self.than)
        t = self.d.add_table(rows=1, cols=2)
        for o, dong in zip(t.rows[0].cells, (('ĐẠI HỌC THÁI NGUYÊN', 'TRƯỜNG ĐẠI HỌC CÔNG NGHỆ', 'THÔNG TIN VÀ TRUYỀN THÔNG'),
                                            ('CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM', 'Độc lập - Tự do - Hạnh phúc'))):
            for k, chu in enumerate(dong):
                p = o.paragraphs[0] if k == 0 else o.add_paragraph()
                p.alignment = 1
                r = p.add_run(chu)
                r.bold = k > 0 or len(dong) == 2
                r.font.size = Pt(12)
        self._doan_giua('')
        self._doan_giua('LỜI CAM ĐOAN', dam=True, co=14, sau=0)
        self._doan_giua(f'(kèm theo Thông báo số: ……/TB-ĐH CNTT&TT ngày …… tháng …… năm {nam}', nghieng=True)
        self._doan_giua('của Hiệu trưởng Trường ĐH CNTT&TT)', nghieng=True, sau=12)
        for chu in ('Em xin cam đoan đã thực hiện việc kiểm tra mức độ tương đồng nội dung đồ án tốt nghiệp qua phần mềm '
                    'Turnitin một cách trung thực và đạt kết quả mức độ tương đồng ………… %. Bản đồ án tốt nghiệp kiểm '
                    'tra qua phần mềm là bản cứng đã nộp để bảo vệ trước hội đồng.',
                    'Nếu sai em xin hoàn toàn chịu trách nhiệm.', 'Xin chân thành cảm ơn./.'):
            self.doan(chu)
        for chu, dam, nghieng in ((f'Thái Nguyên, ngày …… tháng …… năm {nam}', False, True),
                                  ('TÁC GIẢ CỦA SẢN PHẨM', True, False), ('(Ký và ghi rõ họ tên)', False, True),
                                  ('', False, False), ('', False, False), ('', False, False), (ho_ten, True, False)):
            p = self._p('0_TEXT_c1')
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(5.5)
            p.alignment = 1
            r = p.add_run(chu)
            r.bold, r.italic = dam, nghieng
        ngat = self._p()
        ngat.add_run().add_break(WD_BREAK.PAGE)
        moi = list(self.than)[bat_dau - 1:-1]
        for e in moi:
            self.tieu_de_cam_on.addprevious(e)

    def tieu_de_phu(self, chu):
        """Tiêu đề không đánh số, không vào mục lục (dùng trong MỞ ĐẦU, KẾT LUẬN)."""
        p = self._p('0_TEXT_c1')
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.keep_with_next = True
        pf.space_before = Pt(6)
        p.add_run(chu).bold = True
        return p

    def tu_viet_tat(self, ds):
        self.tieu_de_khong_so('DANH MỤC TỪ VIẾT TẮT')
        self._bang_tho(['Từ viết tắt', 'Diễn giải'], sorted(ds, key=lambda x: x[0].upper()), [1.2, 4])

    def nhan_xet_gvhd(self, nam):
        self.tieu_de_khong_so('NHẬN XÉT CỦA GIÁO VIÊN HƯỚNG DẪN')
        for _ in range(16):
            p = self._p('0_TEXT_c1')
            p.paragraph_format.first_line_indent = Cm(0)
            p.add_run('.' * 118)
        for chu, dam, nghieng in ((f'Thái Nguyên, ngày …… tháng …… năm {nam}', False, True),
                                  ('GIÁO VIÊN HƯỚNG DẪN', True, False), ('(Ký và ghi rõ họ tên)', False, True)):
            p = self._p('0_TEXT_c1')
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(5.5)
            p.alignment = 1
            r = p.add_run(chu)
            r.bold, r.italic = dam, nghieng

    def _giai_tham_chieu(self):
        """Thay {H:tên-hình} -> 'Hình x.y', {B:mã} -> 'Bảng x.y' trong mọi run (văn bản và bảng)."""
        thieu = set()

        def thay(m):
            khoa = m.group(1) + ':' + m.group(2)
            if khoa not in self.so_hieu:
                thieu.add(khoa)
                return m.group(0)
            return ('Hình ' if m.group(1) == 'H' else 'Bảng ') + self.so_hieu[khoa]
        for t in self.than.iter(qn('w:t')):
            if t.text and '{' in t.text:
                t.text = re.sub(r'\{([HB]):([\w.-]+)\}', thay, t.text)
        if thieu:
            raise SystemExit('Tham chiếu chưa có hình/bảng: ' + ', '.join(sorted(thieu)))

    def luu(self):
        self._giai_tham_chieu()
        if getattr(self, 'da_xoay', False):
            pg = self.sect_cuoi.find(qn('w:pgNumType'))
            if pg is not None and pg.get(qn('w:start')) is not None:
                del pg.attrib[qn('w:start')]
        cp = self.d.core_properties
        cp.author = 'Nguyễn Việt Bắc'
        cp.title = 'Báo cáo đồ án tốt nghiệp'
        cp.comments = ''
        cp.last_modified_by = 'Nguyễn Việt Bắc'
        self.d.save(KET_QUA)


# Thư mục "Sơ đồ" cạnh file báo cáo: ảnh chép theo loại, đặt tên theo số hình trong báo cáo để dễ tìm.
THU_MUC_SO_DO = os.path.join(os.path.dirname(KET_QUA), 'Sơ đồ')
LOAI_HINH = (  # (tiền tố tên file, thư mục con)
    ('sd-bpmn', '1. BPMN quy trình'),
    ('sd-uc', '2. Use case'),
    ('sd-kien-truc', '3. Kiến trúc và triển khai'),
    ('sd-trien-khai', '3. Kiến trúc và triển khai'),
    ('sd-lop', '4. Lớp và cơ sở dữ liệu'),
    ('sd-erd', '4. Lớp và cơ sở dữ liệu'),
    ('sd-tt', '5. Tuần tự và trạng thái'),
    ('sd-trang-thai', '5. Tuần tự và trạng thái'),
    ('gd-', '6. Giao diện'),
)


def _ten_an_toan(chu):
    return re.sub(r'[\/:*?"<>|]', '-', chu).strip()


def chep_so_do(ds_hinh):
    """Dựng lại thư mục Sơ đồ từ danh sách hình của lần dựng này (kèm file .drawio để sửa)."""
    if os.path.isdir(THU_MUC_SO_DO):
        shutil.rmtree(THU_MUC_SO_DO)
    so_do_drawio = os.path.join(GOC, 'so-do')
    for so, ten_file, chu_thich in ds_hinh:
        con = next((t for tien_to, t in LOAI_HINH if ten_file.startswith(tien_to)), '7. Khác')
        dich = os.path.join(THU_MUC_SO_DO, con)
        os.makedirs(dich, exist_ok=True)
        ten = _ten_an_toan(f'Hình {so} - {chu_thich}')
        shutil.copyfile(os.path.join(ANH, ten_file), os.path.join(dich, ten + '.png'))
        drawio = os.path.join(so_do_drawio, ten_file[3:-4] + '.drawio')
        if ten_file.startswith('sd-') and os.path.exists(drawio):
            shutil.copyfile(drawio, os.path.join(dich, ten + '.drawio'))
    return len(ds_hinh)


def chay():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) > 1:
        lam_sach_mau(sys.argv[1])
    if not os.path.exists(MAU_SACH):
        sys.exit('Chưa có mau-dinh-dang.docx: chạy lần đầu kèm đường dẫn file báo cáo mẫu.')
    import noi_dung
    bc = BaoCao()
    noi_dung.viet(bc)
    bc.luu()
    print('Đã tạo', KET_QUA, '| chương:', bc.chuong)
    print('Đã chép', chep_so_do(bc.ds_hinh), 'hình vào', THU_MUC_SO_DO)


if __name__ == '__main__':
    chay()
