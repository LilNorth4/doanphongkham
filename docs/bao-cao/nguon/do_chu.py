"""Ước lượng cỡ chữ (pt) của một sơ đồ khi in vào báo cáo, để chọn trang dọc hay ngang và cảnh báo hình khó đọc.

Ảnh sd-*.png xuất từ draw.io với hệ số 2 (so_do.py: -s 2 -b 10), nên bề rộng sơ đồ = (px - 20) / 2 đơn vị draw.io.
Cỡ chữ khi in = cỡ chữ draw.io × bề rộng in (pt) / bề rộng sơ đồ. Cỡ chữ draw.io lấy theo giá trị fontSize gặp nhiều
nhất trong tệp .drawio (wireframe dùng nhiều cỡ, lấy cỡ phổ biến nhất).
"""
import os
import re
from collections import Counter

from PIL import Image

NGUON = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(NGUON)
ANH = os.path.join(GOC, 'anh')
SO_DO = os.path.join(GOC, 'so-do')
PT_MOI_CM = 28.3465
CHU_TOI_THIEU = 7.5          # pt: nhỏ hơn thì khó đọc khi in
DOC = (15.5, 20.0)           # cm: bề rộng, bề cao tối đa của hình trên trang dọc
NGANG = (24.0, 13.5)         # cm: trên trang xoay ngang (chừa chỗ cho chú thích)
CHU_XOAY = 4.5               # pt: chỉ xoay ngang hình có chữ nhỏ hơn mức này (giữ báo cáo ~90 trang)


def _co_drawio(ten_file):
    duong = os.path.join(SO_DO, os.path.splitext(ten_file)[0].removeprefix('sd-') + '.drawio')
    if not os.path.exists(duong):
        return None
    with open(duong, encoding='utf-8') as f:
        co = Counter(int(float(c)) for c in re.findall(r'fontSize=(\d+(?:\.\d+)?)', f.read()))
    return co.most_common(1)[0][0] if co else 12


def kich_thuoc(ten_file, rong_toi_da, cao_toi_da):
    """Bề rộng in (cm) khi đặt hình vừa khung rong_toi_da × cao_toi_da."""
    w, h = Image.open(os.path.join(ANH, ten_file)).size
    return min(rong_toi_da, w / h * cao_toi_da)


def co_chu_in(ten_file, rong_cm):
    """Cỡ chữ (pt) khi in hình ten_file rộng rong_cm; None nếu không phải sơ đồ draw.io."""
    co = _co_drawio(ten_file)
    if co is None:
        return None
    w = Image.open(os.path.join(ANH, ten_file)).size[0]
    return co * rong_cm * PT_MOI_CM / max(1, (w - 20) / 2)


def nen_xoay(ten_file, rong_cm):
    """Hình đặt dọc rộng rong_cm có chữ nhỏ quá và đặt ngang thì chữ to hơn rõ rệt: nên xoay ngang."""
    doc = co_chu_in(ten_file, rong_cm)
    if doc is None or doc >= CHU_XOAY:
        return False
    return co_chu_in(ten_file, kich_thuoc(ten_file, *NGANG)) > doc * 1.15
