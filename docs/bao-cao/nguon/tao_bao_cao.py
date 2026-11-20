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
# Chỉ giữ một bản báo cáo: ghi thẳng ra thư mục đồ án (thư mục cha của Project)
KET_QUA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(GOC))),
                       'Báo cáo đồ án tốt nghiệp - Nguyễn Việt Bắc.docx')
sys.path.insert(0, NGUON)

RONG_TOI_DA = 15.0   # cm: khổ A4 21 cm trừ lề trái 3,5 cm và lề phải 2 cm, chừa 0,5 cm
CAO_TOI_DA = 20.0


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

    # ---- chèn phần tử trước sectPr cuối
    def _them(self, el):
        self.sect_cuoi.addprevious(el)
        return el

    def _p(self, style=None):
        p = self.d.add_paragraph(style=style)  # python-docx tự chèn trước sectPr
        return p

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
        self._chu_dinh_dang(self._p('0_TEXT_c1'), chu)

    def gach(self, ds):
        for chu in ds:
            p = self._p('0_TEXT_c1')
            pf = p.paragraph_format
            pf.left_indent = Cm(1.2)
            pf.first_line_indent = Cm(-0.5)
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            self._chu_dinh_dang(p, '– ' + chu)

    def so_thu_tu(self, ds):
        for i, chu in enumerate(ds, 1):
            p = self._p('0_TEXT_c1')
            pf = p.paragraph_format
            pf.left_indent = Cm(1.2)
            pf.first_line_indent = Cm(-0.6)
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            self._chu_dinh_dang(p, f'{i}. ' + chu)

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
            self.hinh(ten_file, chu_thich, rong=24.0, cao=12.3, sang_trang=i > 0)
        self._ngat_muc(self._sect(True, False))

    # ---- hình
    def hinh(self, ten_file, chu_thich, rong=None, cao=CAO_TOI_DA, sang_trang=False):
        duong = os.path.join(ANH, ten_file)
        w, h = Image.open(duong).size
        rong = rong or RONG_TOI_DA
        if w / h * cao < rong:
            rong = w / h * cao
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
        return so

    # ---- bảng
    def bang(self, chu_thich, cot, hang, ti_le=None, can_giua=()):
        self.dem_bang += 1
        so = f'{self.chuong}.{self.dem_bang}'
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
                if la_dau:
                    shd = OxmlElement('w:shd')
                    shd.set(qn('w:val'), 'clear')
                    shd.set(qn('w:color'), 'auto')
                    shd.set(qn('w:fill'), '92D050')
                    tcpr.append(shd)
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

    def dac_ta(self, chu_thich, dong):
        """Bảng đặc tả 2 cột không có hàng tiêu đề màu: dòng đầu là tên use case."""
        self.dem_bang += 1
        so = f'{self.chuong}.{self.dem_bang}'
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

    def luu(self):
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
    ('sd-tt', '5. Tuần tự'),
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
