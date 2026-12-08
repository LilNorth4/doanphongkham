"""Dựng bản LaTeX của báo cáo theo mẫu ĐA/KLTN của trường (reportICTU.cls), dùng chung nội dung nd_*.py với bản Word.

Dùng:  python -I docs/bao-cao/nguon/tao_latex.py <thư mục mẫu Template_DA_KLTN_ICTU>
- Lần đầu cần truyền thư mục mẫu: lớp reportICTU.cls, các tệp .sty, logo và trang lời cam đoan, nhận xét được chép
  sang thư mục kết quả. Các lần sau chỉ cần chạy không tham số.
- Kết quả: "C:\\đồ án tốt nghiệp\\Báo cáo LaTeX" (main.tex + chuong/*.tex + Figures/) và tệp .zip để tải lên Overleaf.
  Biên dịch bằng pdfLaTeX (gói vietnam).
"""
import os
import re
import shutil
import sys
import unicodedata

from PIL import Image

NGUON = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(NGUON)
ANH = os.path.join(GOC, 'anh')
THU_MUC_DO_AN = os.path.dirname(os.path.dirname(os.path.dirname(GOC)))
KET_QUA = os.path.join(THU_MUC_DO_AN, 'Báo cáo LaTeX (sửa lần 2)')
sys.path.insert(0, NGUON)
from tao_bao_cao import BaoCao  # noqa: E402  (dùng chung cách làm sạch văn xuôi)
import do_chu  # noqa: E402


def _bao_chu_nho(ten_file, rong_cm):
    """In cảnh báo khi chữ trong sơ đồ in ra nhỏ hơn mức đọc được."""
    pt = do_chu.co_chu_in(ten_file, rong_cm)
    if pt is not None and pt < do_chu.CHU_TOI_THIEU:
        print(f'  Cảnh báo: {ten_file} in ra chữ khoảng {pt:.1f} pt (nên >= {do_chu.CHU_TOI_THIEU})')

RONG_TOI_DA = 15.5   # cm: khổ A4 21 cm trừ lề trái 3 cm, lề phải 2 cm
CAO_TOI_DA = 17.0   # cm: giống bản Word, hình cao không chiếm trọn trang
TEP_MAU = ('reportICTU.cls', 'titledot.sty', 'titlesec.sty', 'titletoc.sty', 'Figures/logo_ictu.jpg',
           'chuong/loi_cam_doan.tex', 'chuong/nhan_xet_gvhd.tex')

# Ký tự không có trong bảng mã T5 của gói vietnam -> lệnh LaTeX tương đương
KY_TU = {
    '→': r'$\rightarrow$', '←': r'$\leftarrow$', '↔': r'$\leftrightarrow$', '×': r'$\times$', '≥': r'$\geq$',
    '≤': r'$\leq$', '−': '-', '…': r'\ldots{}', '≈': r'$\approx$', '•': r'\textbullet{}', '±': r'$\pm$',
    '✓': r'$\checkmark$', '↑': r'$\uparrow$', '↓': r'$\downarrow$', '°': r'\textdegree{}', '≠': r'$\neq$', 'Σ': r'$\Sigma$', 'α': r'$\alpha$', 'β': r'$\beta$', 'λ': r'$\lambda$',
    '\u00a0': '~', '\u2009': r'\,', '\u200b': '',
}
DAC_BIET = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_', '{': r'\{',
            '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
TRICH_DAN = re.compile(r'\[(\d+)\]')   # [n] trong văn bản -> \cite{tln} (danh mục đánh số theo thứ tự xuất hiện)
THAM_CHIEU = re.compile(r'\{([HB]):([\w.-]+)\}')


def _thoat(chu):
    """Thoát ký tự đặc biệt của LaTeX trong một đoạn chữ thường (không chứa tham chiếu)."""
    ra = []
    for c in chu:
        ra.append(DAC_BIET.get(c) or KY_TU.get(c) or c)
    return ''.join(ra)


def _nhan(ten_file):
    return 'h:' + os.path.splitext(ten_file)[0].removeprefix('sd-').removeprefix('gd-')


def tex(chu, dinh_dang=True):
    """Chuỗi nội dung -> LaTeX: {H:x}/{B:x} thành \\ref, **đậm**, *nghiêng*, thoát ký tự đặc biệt."""
    ra = []
    for phan in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', chu) if dinh_dang else [chu]:
        if not phan:
            continue
        lenh = None
        if dinh_dang and phan.startswith('**'):
            lenh, phan = r'\textbf', phan[2:-2]
        elif dinh_dang and phan.startswith('*') and len(phan) > 1:
            lenh, phan = r'\textit', phan[1:-1]
        manh, dau = [], 0
        for m in THAM_CHIEU.finditer(phan):
            manh.append(_thoat(phan[dau:m.start()]))
            if m.group(1) == 'H':
                manh.append(r'Hình~\ref{h:' + m.group(2) + '}')
            else:
                manh.append(r'Bảng~\ref{b:' + m.group(2) + '}')
            dau = m.end()
        manh.append(_thoat(phan[dau:]))
        noi = TRICH_DAN.sub(lambda m: r'\cite{tl' + m.group(1) + '}', ''.join(manh))
        ra.append(f'{lenh}{{{noi}}}' if lenh else noi)
    return ''.join(ra)


class BaoCaoTex:
    """Cùng giao diện với BaoCao (bản Word): mỗi lời gọi ghi thêm mã LaTeX vào tệp đang mở."""

    def __init__(self):
        self.tep = {}
        self.dang_ghi = None
        self.chuong = 0
        self.nhan_hinh = set()
        self.nhan_bang = set()
        self.anh_dung = []
        self.thong_tin = {}
        self.cam_on = {}

    # ---- quản lý tệp
    def mo(self, ten):
        self.dang_ghi = self.tep.setdefault(ten, [])

    def _ghi(self, *dong):
        self.dang_ghi.extend(dong)

    # ---- văn bản
    _van_xuoi = staticmethod(BaoCao._van_xuoi)

    def tieu_de_khong_so(self, chu, ngat_trang=True):
        self._ghi(r'\newpage' if ngat_trang else '', rf'\addcontentsline{{toc}}{{chapter}}{{{tex(chu)}}}',
                  r'\vspace*{15pt}', r'\begin{center}', rf'\large{{\textbf{{{tex(chu)}}}}}', r'\end{center}', '')

    def chuong_moi(self, chu):
        self.chuong += 1
        self._ghi(rf'\chapter{{{tex(chu.upper())}}}', '')

    def muc(self, chu):
        self._ghi(rf'\section{{{tex(chu)}}}', '')

    def tieu_muc(self, chu):
        self._ghi(rf'\subsection{{{tex(chu)}}}', '')

    def tieu_de_phu(self, chu):
        self._ghi(rf'\section*{{{tex(chu)}}}', '')

    def doan(self, chu):
        self._ghi(tex(self._van_xuoi(chu)), '')

    def _danh_sach(self, moi_truong, ds):
        self._ghi(rf'\begin{{{moi_truong}}}')
        self._ghi(*[r'    \item ' + tex(self._van_xuoi(c)) for c in ds])
        self._ghi(rf'\end{{{moi_truong}}}', '')

    def gach(self, ds):
        self._danh_sach('itemize', ds)

    def so_thu_tu(self, ds):
        self._danh_sach('enumerate', ds)

    # ---- hình
    def _anh(self, ten_file):
        if ten_file not in self.anh_dung:
            self.anh_dung.append(ten_file)
        return 'Figures/' + ten_file

    def hinh(self, ten_file, chu_thich, rong=None, cao=CAO_TOI_DA, tu_xoay=True):
        w, h = Image.open(os.path.join(ANH, ten_file)).size
        rong = min(rong or RONG_TOI_DA, RONG_TOI_DA, w / h * cao)
        if tu_xoay and do_chu.nen_xoay(ten_file, rong):
            return self.hinh_ngang(ten_file, chu_thich)
        _bao_chu_nho(ten_file, rong)
        nhan = _nhan(ten_file)
        self.nhan_hinh.add(nhan)
        self._ghi(r'\begin{figure}[H]', r'\centering',
                  rf'\includegraphics[width={rong:.2f}cm]{{{self._anh(ten_file)}}}',
                  rf'\caption{{{tex(chu_thich)}}}', rf'\label{{{nhan}}}', r'\end{figure}', '')

    def hinh_ngang(self, *ds):
        """Hình rất rộng: mỗi hình một trang xoay ngang."""
        if isinstance(ds[0], str):
            ds = [tuple(ds)]
        for ten_file, chu_thich in ds:
            nhan = _nhan(ten_file)
            self.nhan_hinh.add(nhan)
            _bao_chu_nho(ten_file, do_chu.kich_thuoc(ten_file, *do_chu.NGANG))
            self._ghi(r'\begin{landscape}', r'\begin{figure}[p]', r'\centering',
                      rf'\includegraphics[width={do_chu.NGANG[0]}cm,height={do_chu.NGANG[1]}cm,keepaspectratio]'
                      rf'{{{self._anh(ten_file)}}}',
                      rf'\caption{{{tex(chu_thich)}}}', rf'\label{{{nhan}}}', r'\end{figure}', r'\end{landscape}', '')

    # ---- bảng
    def _bang_tho(self, cot, hang, ti_le=None, can_giua=(), chu_thich=None, ma=None, dam_cot_dau=False):
        n = len(cot)
        ti_le = ti_le or [1] * n
        tong = sum(ti_le)
        rong = [RONG_TOI_DA * t / tong - 0.25 for t in ti_le]
        dinh = ''.join((r'>{\centering\arraybackslash}' if j in can_giua else r'>{\raggedright\arraybackslash}')
                       + f'p{{{r:.2f}cm}}|' for j, r in enumerate(rong))
        dau = ' & '.join(r'\multicolumn{1}{|c|}{\textbf{' + tex(c) + '}}' if j == 0 else
                         r'\multicolumn{1}{c|}{\textbf{' + tex(c) + '}}' for j, c in enumerate(cot))
        self._ghi(r'{\renewcommand{\arraystretch}{1.25}\small', rf'\begin{{longtable}}{{|{dinh}}}')
        if chu_thich:
            nhan = rf'\label{{b:{ma}}}' if ma else ''
            self._ghi(rf'\caption{{{tex(chu_thich)}}}{nhan}\\')
        self._ghi(r'\hline', dau + r' \\', r'\hline', r'\endfirsthead', r'\hline', dau + r' \\', r'\hline',
                  r'\endhead')
        for dong in hang:
            o = []
            for j in range(n):
                gia_tri = str(dong[j]) if j < len(dong) else ''
                chu = r'\newline '.join(tex(x) for x in gia_tri.split('\n'))
                o.append(rf'\textbf{{{chu}}}' if dam_cot_dau and j == 0 and chu else chu)
            self._ghi(' & '.join(o) + r' \\ \hline')
        self._ghi(r'\end{longtable}}', '')

    def bang(self, chu_thich, cot, hang, ti_le=None, can_giua=(), ma=None):
        if ma:
            self.nhan_bang.add('b:' + ma)
        self._bang_tho(cot, hang, ti_le, can_giua, chu_thich, ma)

    def dac_ta(self, chu_thich, dong, ma=None):
        if ma:
            self.nhan_bang.add('b:' + ma)
        self._bang_tho(['Mục', 'Nội dung'], dong, [1, 4], (), chu_thich, ma, dam_cot_dau=True)

    # ---- phần đầu, cuối (lấy dữ liệu, trình bày theo mẫu trường)
    def bia_va_loi_cam_on(self, thong_tin, loi_cam_on):
        self.thong_tin, self.cam_on = thong_tin, loi_cam_on

    def loi_cam_doan(self, ho_ten, nam):
        pass  # dùng nguyên trang lời cam đoan của mẫu

    def tu_viet_tat(self, ds):
        self.tieu_de_khong_so('DANH MỤC TỪ VIẾT TẮT', ngat_trang=False)
        self._bang_tho(['Từ viết tắt', 'Diễn giải'], sorted(ds, key=lambda x: x[0].upper()), [1.2, 4])

    def tai_lieu(self, ds):
        self._ghi(r'\begin{thebibliography}{99}')
        self._ghi(*[rf'\bibitem{{tl{i}}} {tex(c, dinh_dang=False)}' for i, c in enumerate(ds, 1)])
        self._ghi(r'\end{thebibliography}', '')

    def truong(self, lenh):
        pass

    def ngat_muc_noi_dung(self):
        pass

    def nhan_xet_gvhd(self, nam):
        pass


# ------------------------------------------------------------------ bìa, lời cảm ơn, tệp chính
def _bia(ten_de_tai, ho_ten, nam, phu=False):
    khoang = ('1.5cm', '2cm', '2cm') if phu else ('1cm', '2.5cm', '2.5cm')
    return rf"""\begin{{titlepage}}
\begin{{tikzpicture}}[remember picture,overlay]
    \draw [line width=1pt] ($ (current page.north west) + (3cm,-2.5cm) $) rectangle ($ (current page.south east) + (-1.5cm,2.5cm) $);
    \draw [line width=3pt] ($ (current page.north west) + (3.15cm,-2.65cm) $) rectangle ($ (current page.south east) + (-1.65cm,2.65cm) $);
\end{{tikzpicture}}
\begin{{center}}
\begin{{spacing}}{{1}}
\textbf{{TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG}} \\
\textbf{{KHOA CÔNG NGHỆ THÔNG TIN\\[{khoang[0]}]}}
\end{{spacing}}
\includegraphics[scale=0.04]{{\figpath logo_ictu.jpg}}\\[1cm]
\begin{{large}}
\begin{{spacing}}{{1}}
\textbf{{ĐỒ ÁN TỐT NGHIỆP}} \\[{khoang[1]}]
\end{{spacing}}
\end{{large}}
\textbf{{ĐỀ TÀI:}} \\[0.3cm]
\begin{{spacing}}{{1.2}}
\textbf{{\Large {tex(ten_de_tai.upper())}}} \\[{khoang[2]}]
\end{{spacing}}
\begin{{tabular}}{{ r l }}
\textbf{{Giảng viên hướng dẫn:}} & \textbf{{TS. Hà Thị Thanh}} \\
\textbf{{Sinh viên thực hiện:}} & \textbf{{{tex(ho_ten)}}} \\
\textbf{{Lớp:}} & \textbf{{CNTT K22A CN}} \\
\textbf{{Mã sinh viên:}} & \textbf{{DTC235200060}} \\
\end{{tabular}}
\\[4.5cm]
\textbf{{Thái Nguyên, năm {nam}}}
\end{{center}}
\end{{titlepage}}
"""


def _loi_cam_on(cam_on, ho_ten):
    doan = '\n\n'.join(tex(c) for c in cam_on['doan'])
    return rf"""\addcontentsline{{toc}}{{chapter}}{{LỜI CẢM ƠN}}
\vspace*{{15pt}}
\begin{{center}}
\large{{\textbf{{LỜI CẢM ƠN}}}}
\end{{center}}

{doan}

\vspace{{1cm}}
\begin{{flushright}}
\begin{{tabular}}{{c}}
\textit{{{tex(cam_on['ngay'])}}} \\
\textbf{{Sinh viên}} \\[2.5cm]
\textbf{{{tex(ho_ten)}}}
\end{{tabular}}
\end{{flushright}}
"""


def _sua_main(mau):
    """Tệp chính lấy từ mẫu: thêm gói cần cho bảng dài, trang ngang; đủ 4 chương; tài liệu tham khảo dạng thebibliography."""
    s = open(mau, encoding='utf-8').read()
    s = s.replace(r'\usepackage{makecell}', r'\usepackage{makecell}' + '\n'
                  r'\usepackage{float,longtable,array,pdflscape}' + '\n' r'\usepackage{url}' + '\n'
                  r'\setlength{\emergencystretch}{3em}')
    s = s.replace(r'\usepackage[unicode]{hyperref}', r'\usepackage[unicode,hidelinks]{hyperref}')
    s = s.replace(r'\begin{document}', r'\begin{document}' + '\n'
                  r'\renewcommand{\contentsname}{MỤC LỤC}\renewcommand{\listtablename}{DANH SÁCH CÁC BẢNG}'
                  r'\renewcommand{\listfigurename}{DANH SÁCH CÁC HÌNH}', 1)
    s = s.replace(r'\captionsetup{margin=10pt,font=small}',
                  r'\captionsetup{margin=10pt,font=small}' + '\n' r'\captionsetup[table]{position=top}')
    s = s.replace(r'\input{chuong/chuong_3.tex} % Nội dung chương 3' + '\n',
                  r'\input{chuong/chuong_3.tex} % Nội dung chương 3' + '\n'
                  r' \input{chuong/chuong_4.tex} % Nội dung chương 4' + '\n', 1)
    dau = s.index(r'%%%%\printbibliography')
    cuoi = s.index(r'\bibliographystyle{abbrv}')
    cuoi = s.index('\n', cuoi)
    s = s[:dau] + r'\input{chuong/tai_lieu_tham_khao}' + s[cuoi:]
    s = s.replace(r'\addcontentsline{toc}{chapter}{Danh sách bảng}', r'\addcontentsline{toc}{chapter}{DANH SÁCH CÁC BẢNG}')
    s = s.replace(r'\addcontentsline{toc}{chapter}{Danh sách hình vẽ}', r'\addcontentsline{toc}{chapter}{DANH SÁCH CÁC HÌNH}')
    # Chú thích dạng "Hình 1.1. ..." theo mẫu của Khoa; tiêu đề danh mục tài liệu viết hoa
    s = s.replace(r'\captionsetup[table]{position=top}', r'\captionsetup[table]{position=top}' + '\n'
                  r'\captionsetup{labelsep=period}', 1)
    s = s.replace(r'\renewcommand{\refname}{TÀI LIỆU THAM KHẢO}',
                  r'\renewcommand{\refname}{TÀI LIỆU THAM KHẢO}\renewcommand{\bibname}{TÀI LIỆU THAM KHẢO}')
    # Thứ tự phần đầu theo mẫu: Mục lục -> Danh sách bảng -> Danh sách hình -> Danh mục từ viết tắt
    s = s.replace(r'\input{chuong/tu_viet_tat} %DANH MỤC TỪ VIẾT TẮT' + '\n', '', 1)
    s = s.replace(r'\listoffigures', r'\listoffigures' + '\n' r'\newpage' + '\n' r'\input{chuong/tu_viet_tat}', 1)
    s = s.replace(r'\addcontentsline{toc}{chapter}{Tài liệu tham khảo}', r'\addcontentsline{toc}{chapter}{TÀI LIỆU THAM KHẢO}')
    return s


def _ky_tu_la(noi_dung):
    """Ký tự ngoài ASCII và ngoài tiếng Việt còn sót (pdfLaTeX với gói vietnam sẽ báo lỗi)."""
    cho_phep = set('“”‘’–—')
    la = set()
    for c in noi_dung:
        if ord(c) < 128 or c in cho_phep:
            continue
        if unicodedata.name(c, '').startswith('LATIN'):   # chữ Việt có dấu
            continue
        la.add(c)
    return la


def chay():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) > 1:
        mau = sys.argv[1]
        os.makedirs(KET_QUA, exist_ok=True)
        for tep in TEP_MAU:
            os.makedirs(os.path.join(KET_QUA, os.path.dirname(tep)), exist_ok=True)
            shutil.copyfile(os.path.join(mau, tep), os.path.join(KET_QUA, tep))
        shutil.copyfile(os.path.join(mau, 'Main_DA_KLTN_ICTU.tex'), os.path.join(KET_QUA, 'mau_main.tex'))
    if not os.path.exists(os.path.join(KET_QUA, 'reportICTU.cls')):
        sys.exit('Chưa có mẫu: chạy lần đầu kèm đường dẫn thư mục Template_DA_KLTN_ICTU.')
    import nd_c1
    import nd_c2
    import nd_c3
    import nd_c4
    import nd_dau

    bc = BaoCaoTex()
    bc.mo('bia')
    nd_dau.bia_loi_cam_on(bc)
    bc.mo('tu_viet_tat')
    bc.tu_viet_tat(nd_dau.TU_VIET_TAT)
    bc.mo('phan_mo_dau')
    nd_dau.mo_dau(bc)
    for so, mo_dun in enumerate((nd_c1, nd_c2, nd_c3, nd_c4), 1):
        bc.mo(f'chuong_{so}')
        mo_dun.viet(bc)
    bc.mo('ket_luan')
    nd_c4.ket_luan(bc)
    bc.mo('tai_lieu_tham_khao')
    nd_c4.tai_lieu_tham_khao(bc)

    thieu = set()
    for dong in bc.tep.values():
        for d in dong:
            for loai, nhan in re.findall(r'\\ref\{([hb]):([\w.-]+)\}', d):
                if f'{loai}:{nhan}' not in (bc.nhan_hinh | bc.nhan_bang):
                    thieu.add(f'{loai}:{nhan}')
    if thieu:
        sys.exit('Tham chiếu chưa có hình/bảng: ' + ', '.join(sorted(thieu)))

    # tiêu đề không số đầu tệp đã có \newpage trong tệp chính
    bc.tep['phan_mo_dau'] = [d for d in bc.tep['phan_mo_dau'] if d != r'\newpage'][:]
    bc.tep['ket_luan'] = [d for d in bc.tep['ket_luan'] if d != r'\newpage']
    bc.tep['tai_lieu_tham_khao'] = [d for d in bc.tep['tai_lieu_tham_khao']
                                    if not d.startswith((r'\newpage', r'\addcontentsline', r'\vspace*', r'\begin{center}',
                                                         r'\large', r'\end{center}'))]
    ho_ten, nam = nd_dau.HO_TEN, nd_dau.NAM
    tep_ra = {
        'bia/bia_chinh.tex': _bia(nd_dau.TEN_DE_TAI, ho_ten, nam),
        'bia/bia_phu.tex': _bia(nd_dau.TEN_DE_TAI, ho_ten, nam, phu=True),
        'chuong/loi_cam_on.tex': _loi_cam_on(bc.cam_on, ho_ten),
        'Main_DA_KLTN_ICTU.tex': _sua_main(os.path.join(KET_QUA, 'mau_main.tex')),
    }
    # Lời cam đoan dùng trang của mẫu, chỉ thay chữ viết tắt (ĐA/KLTN) để khớp loại đề tài
    with open(os.path.join(KET_QUA, 'chuong', 'loi_cam_doan.tex'), encoding='utf-8') as f:
        tep_ra['chuong/loi_cam_doan.tex'] = (f.read().replace('nội dung (ĐA/KLTN)', 'nội dung đồ án tốt nghiệp')
                                             .replace('Bản đề tài (ĐA/KLTN)', 'Bản đồ án'))
    for ten in ('tu_viet_tat', 'phan_mo_dau', 'chuong_1', 'chuong_2', 'chuong_3', 'chuong_4', 'ket_luan',
                'tai_lieu_tham_khao'):
        tep_ra[f'chuong/{ten}.tex'] = '\n'.join(bc.tep[ten]).replace('\n\n\n', '\n\n') + '\n'
    tep_ra['chuong/chuong_1.tex'] = (r'\setcounter{chapter}{0}' + '\n' + tep_ra['chuong/chuong_1.tex'])

    la = set()
    for ten, noi_dung in tep_ra.items():
        duong = os.path.join(KET_QUA, ten)
        os.makedirs(os.path.dirname(duong), exist_ok=True)
        with open(duong, 'w', encoding='utf-8', newline='\n') as f:
            f.write(noi_dung)
        la |= _ky_tu_la(noi_dung)
    os.makedirs(os.path.join(KET_QUA, 'Figures'), exist_ok=True)
    for ten_file in bc.anh_dung:
        shutil.copyfile(os.path.join(ANH, ten_file), os.path.join(KET_QUA, 'Figures', ten_file))
    zip_ra = shutil.make_archive(KET_QUA, 'zip', KET_QUA)
    print('Đã tạo', KET_QUA, '| chương:', bc.chuong, '| hình:', len(bc.anh_dung), '| bảng:', len(bc.nhan_bang))
    print('Tệp nén để tải lên Overleaf:', zip_ra)
    if la:
        print('CẢNH BÁO – ký tự có thể lỗi khi biên dịch:', ' '.join(sorted(la)))


if __name__ == '__main__':
    chay()
