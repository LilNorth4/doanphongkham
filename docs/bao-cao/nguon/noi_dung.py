"""Nội dung báo cáo đồ án: ghép các phần theo đúng khung heading của báo cáo mẫu.

Khung: bìa → LỜI CẢM ƠN → MỤC LỤC → DANH SÁCH CÁC BẢNG → DANH SÁCH CÁC HÌNH → MỞ ĐẦU
       → CHƯƠNG 1..4 → KẾT LUẬN → TÀI LIỆU THAM KHẢO
"""
import nd_c1
import nd_c2
import nd_c3
import nd_c4
import nd_dau


def viet(bc):
    nd_dau.bia_loi_cam_on(bc)
    bc.tieu_de_khong_so('MỤC LỤC', ngat_trang=False)
    bc.truong(' TOC \\h \\z \\t "1_Chapter_c5,1,2_1_Level2_c2,2" ')
    bc.tieu_de_khong_so('DANH SÁCH CÁC BẢNG')
    bc.truong(' TOC \\h \\z \\t "5_Tables_c7,1" ')
    bc.tieu_de_khong_so('DANH SÁCH CÁC HÌNH')
    bc.truong(' TOC \\h \\z \\t "4_Figures_c6,1" ')
    bc.tu_viet_tat(nd_dau.TU_VIET_TAT)
    nd_dau.mo_dau(bc)
    bc.ngat_muc_noi_dung()
    nd_c1.viet(bc)
    nd_c2.viet(bc)
    nd_c3.viet(bc)
    nd_c4.viet(bc)
    nd_c4.ket_luan(bc)
    nd_c4.tai_lieu_tham_khao(bc)
    bc.nhan_xet_gvhd(nd_dau.NAM)
