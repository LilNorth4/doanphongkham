package vn.azumedica.phongkham.chung;

import java.util.ArrayList;
import java.util.List;

/**
 * Tri thức của trợ lý sức khỏe khi không gọi được Claude (UC14.1): nhận biết dấu hiệu cấp cứu, nhóm triệu chứng thường
 * gặp kèm cách sơ cứu, bệnh có thể gặp, chuyên khoa nên khám; giải thích chỉ số xét nghiệm theo khoảng tham chiếu.
 * Văn bản so khớp sau khi bỏ dấu (PhanTichCamXuc.boDau) nên bệnh nhân gõ không dấu vẫn nhận ra.
 * Nội dung chỉ mang tính hướng dẫn ban đầu, không thay thế chẩn đoán của bác sĩ.
 */
public final class TroLyLuat {

    /** Mức độ khẩn, từ nặng tới nhẹ (thứ tự dùng để so sánh). */
    public static final List<String> MUC_DO = List.of("CAP_CUU", "KHAM_SOM", "THEO_DOI", "TU_CHAM_SOC");

    /** chuyenKhoa: từ khóa tên chuyên khoa trong danh mục (VD "Nội", "Nhi"), null nếu không gợi ý. */
    public record Nhom(String ma, String ten, String mucDo, String chuyenKhoa, List<String> tuKhoa, List<String> soCuu,
                       List<String> coTheLa, List<String> diKhamNgay) {
    }

    public record KetLuan(String mucDo, String chuyenKhoa, List<Nhom> nhom) {
    }

    private static Nhom n(String ma, String ten, String mucDo, String ck, List<String> tuKhoa, List<String> soCuu,
                          List<String> coTheLa, List<String> diKhamNgay) {
        return new Nhom(ma, ten, mucDo, ck, tuKhoa, soCuu, coTheLa, diKhamNgay);
    }

    // ================= Dấu hiệu cấp cứu: gọi 115 trước =================

    static final List<Nhom> CAP_CUU = List.of(
            n("DAU_NGUC", "Đau ngực, nghi bệnh tim", "CAP_CUU", "Nội",
                    List.of("dau nguc", "tuc nguc", "that nguc", "dau that nguc", "nhoi tim", "dau lan tay trai", "nguc bi ep"),
                    List.of("Gọi cấp cứu 115 ngay, không tự lái xe đến viện.",
                            "Cho người bệnh ngồi nghỉ, tư thế nửa nằm nửa ngồi, nới lỏng quần áo, giữ bình tĩnh.",
                            "Không tự ý dùng thuốc khi chưa có hướng dẫn của nhân viên y tế.",
                            "Nếu người bệnh ngừng thở, mất ý thức: ép tim ngoài lồng ngực (ấn mạnh, nhanh giữa ngực 100-120 lần/phút) tới khi cấp cứu đến."),
                    List.of("Nhồi máu cơ tim", "Cơn đau thắt ngực", "Bóc tách động mạch chủ"), List.of()),
            n("DOT_QUY", "Dấu hiệu đột quỵ", "CAP_CUU", "Nội",
                    List.of("meo mieng", "lech mieng", "liet nua nguoi", "yeu nua nguoi", "te nua nguoi", "noi ngong",
                            "noi kho dot ngot", "yeu tay chan mot ben", "dot quy", "tai bien"),
                    List.of("Gọi 115 ngay và ghi lại thời điểm bắt đầu có triệu chứng (thời gian vàng là 4,5 giờ đầu).",
                            "Đặt người bệnh nằm nghiêng an toàn, đầu hơi cao; không cho ăn uống, không cạo gió, chích máu đầu ngón tay.",
                            "Kiểm tra theo F.A.S.T: Mặt méo, Tay yếu, Nói khó → Thời gian gọi cấp cứu."),
                    List.of("Đột quỵ não (nhồi máu não, xuất huyết não)"), List.of()),
            n("KHO_THO", "Khó thở nặng", "CAP_CUU", "Nội",
                    List.of("kho tho nang", "khong tho duoc", "ngat tho", "tho rit", "tim tai", "moi tim", "tho doc"),
                    List.of("Gọi 115. Cho người bệnh ngồi thẳng, hơi cúi ra trước, nới lỏng quần áo, mở thoáng.",
                            "Nếu có thuốc xịt cắt cơn hen do bác sĩ đã kê thì dùng theo hướng dẫn.",
                            "Nghi hóc dị vật: người lớn vỗ lưng 5 lần rồi ép bụng (Heimlich) 5 lần, lặp lại; trẻ dưới 1 tuổi vỗ lưng và ấn ngực."),
                    List.of("Cơn hen nặng", "Phản vệ", "Hóc dị vật đường thở", "Suy tim cấp", "Viêm phổi nặng"), List.of()),
            n("PHAN_VE", "Phản vệ (dị ứng nặng)", "CAP_CUU", "Da liễu",
                    List.of("sung moi", "sung luoi", "sung mat sau khi", "phu hong", "phan ve", "soc phan ve",
                            "di ung kho tho", "ong dot kho tho"),
                    List.of("Gọi 115 ngay. Ngừng tiếp xúc với thứ nghi gây dị ứng (thuốc, thức ăn, ong đốt).",
                            "Cho nằm, kê cao chân; nếu khó thở thì để ngồi. Có bút tiêm adrenalin được kê sẵn thì tiêm vào mặt ngoài đùi.",
                            "Theo dõi nhịp thở; ngừng thở thì ép tim, thổi ngạt tới khi cấp cứu đến."),
                    List.of("Sốc phản vệ"), List.of()),
            n("CO_GIAT", "Co giật", "CAP_CUU", "Nội",
                    List.of("co giat", "len con dong kinh", "giat tay chan", "sui bot mep", "co giat do sot"),
                    List.of("Đặt người bệnh nằm nghiêng trên nền phẳng, dẹp vật cứng xung quanh, nới cổ áo.",
                            "Không nhét bất cứ thứ gì vào miệng, không giữ chặt tay chân, không cho uống gì khi chưa tỉnh.",
                            "Ghi lại thời gian cơn giật; quá 5 phút, giật liên tiếp hoặc lần đầu bị: gọi 115."),
                    List.of("Động kinh", "Co giật do sốt cao (trẻ nhỏ)", "Hạ đường huyết", "Tổn thương não"), List.of()),
            n("BAT_TINH", "Bất tỉnh, ngất không tỉnh lại", "CAP_CUU", "Nội",
                    List.of("bat tinh", "ngat xiu khong tinh", "mat y thuc", "hon me", "goi khong tinh", "lo mo"),
                    List.of("Gọi 115. Kiểm tra nhịp thở; còn thở thì đặt nằm nghiêng an toàn.",
                            "Không thở hoặc thở ngáp cá: ép tim ngoài lồng ngực ngay, 100-120 lần/phút.",
                            "Người bị đái tháo đường đã tỉnh, nuốt được: cho uống nước đường (nghi hạ đường huyết)."),
                    List.of("Ngừng tuần hoàn", "Hạ đường huyết nặng", "Đột quỵ", "Chấn thương đầu"), List.of()),
            n("CHAY_MAU", "Chảy máu nhiều, nôn ra máu", "CAP_CUU", "Tiêu hóa",
                    List.of("chay mau nhieu", "mau khong cam", "non ra mau", "oi ra mau", "di ngoai phan den",
                            "phan den nhu ba ca phe", "ho ra mau"),
                    List.of("Vết thương chảy máu: ép trực tiếp bằng gạc/vải sạch liên tục ít nhất 10 phút, kê cao chi.",
                            "Nôn ra máu, đi ngoài phân đen: nằm nghỉ đầu nghiêng một bên, nhịn ăn uống, gọi 115 hoặc đến viện ngay."),
                    List.of("Xuất huyết tiêu hóa", "Chấn thương mạch máu"), List.of()),
            n("NGO_DOC", "Ngộ độc, uống nhầm hóa chất", "CAP_CUU", "Nội",
                    List.of("uong nham", "ngo doc", "uong thuoc tru sau", "uong thuoc chuot", "uong qua lieu",
                            "uong nhieu thuoc", "nuot pin"),
                    List.of("Gọi 115, mang theo vỏ chai/hộp thuốc nghi gây ngộ độc.",
                            "Không tự gây nôn khi uống phải chất ăn mòn, xăng dầu hoặc khi người bệnh lơ mơ."),
                    List.of("Ngộ độc cấp"), List.of()),
            n("BONG_NANG", "Bỏng rộng, bỏng hóa chất, điện giật", "CAP_CUU", "Da liễu",
                    List.of("bong rong", "bong nang", "bong hoa chat", "bong axit", "dien giat", "bong do dien"),
                    List.of("Điện giật: ngắt nguồn điện trước khi chạm vào người bị nạn.",
                            "Xả nước mát sạch lên vùng bỏng 20 phút (hóa chất: xả liên tục, cởi bỏ quần áo dính hóa chất).",
                            "Che vết bỏng bằng gạc sạch, không bôi kem đánh răng, nước mắm, mỡ; gọi 115."),
                    List.of("Bỏng độ II-III"), List.of()),
            n("CHAN_THUONG_DAU", "Chấn thương đầu kèm dấu hiệu nặng", "CAP_CUU", "Nội",
                    List.of("nga dap dau non", "chan thuong dau non", "dap dau lo mo", "dap dau co giat", "tai nan giao thong"),
                    List.of("Gọi 115, giữ cổ thẳng trục, hạn chế di chuyển người bị nạn.",
                            "Theo dõi tri giác, nhịp thở; nôn thì cho nằm nghiêng giữ thẳng đầu cổ thân."),
                    List.of("Chấn thương sọ não"), List.of()),
            n("SOT_NGUY_HIEM", "Sốt kèm dấu hiệu nguy hiểm", "CAP_CUU", "Nhi",
                    List.of("sot 40", "sot 41", "sot cao co giat", "cung co", "ban xuat huyet", "tre so sinh sot",
                            "be 2 thang sot", "sot li bi"),
                    List.of("Đưa đến cơ sở y tế ngay hoặc gọi 115.",
                            "Trong lúc chờ: cởi bớt quần áo, chườm ấm nách bẹn, cho uống nước nếu tỉnh táo."),
                    List.of("Nhiễm khuẩn huyết", "Viêm màng não", "Sốt xuất huyết nặng"), List.of()),
            n("TU_HAI", "Ý nghĩ tự làm hại bản thân", "CAP_CUU", null,
                    List.of("muon chet", "tu tu", "khong muon song", "tu lam hai", "cat tay"),
                    List.of("Bạn không phải một mình. Hãy gọi ngay 115 hoặc nói với người thân, bạn bè đang ở gần.",
                            "Tránh xa vật dụng có thể gây hại; ở cạnh người bạn tin tưởng cho tới khi được hỗ trợ."),
                    List.of(), List.of()));

    // ================= Triệu chứng thường gặp =================

    static final List<Nhom> THUONG_GAP = List.of(
            n("SOT", "Sốt", "THEO_DOI", "Nội",
                    List.of("sot", "nong nguoi", "bi sot", "phat sot", "than nhiet cao"),
                    List.of("Đo nhiệt độ: từ 38,5°C có thể dùng thuốc hạ sốt paracetamol đúng liều ghi trên bao bì (trẻ em tính theo cân nặng), cách nhau ít nhất 4-6 giờ.",
                            "Uống nhiều nước, oresol; mặc quần áo thoáng, chườm ấm vùng nách, bẹn (không chườm đá, không ủ ấm).",
                            "Ăn thức ăn mềm, nghỉ ngơi."),
                    List.of("Cảm cúm, nhiễm virus", "Viêm họng, viêm đường hô hấp", "Sốt xuất huyết", "Nhiễm khuẩn tiết niệu"),
                    List.of("Sốt trên 3 ngày hoặc trên 39,5°C không hạ", "Chảy máu cam, chân răng, chấm xuất huyết dưới da, đau bụng, nôn nhiều (nghi sốt xuất huyết)",
                            "Lừ đừ, co giật, cứng cổ, khó thở", "Trẻ dưới 3 tháng tuổi bị sốt")),
            n("HO_HONG", "Ho, đau họng, sổ mũi", "TU_CHAM_SOC", "Tai Mũi Họng",
                    List.of("bi ho", "ho khan", "ho co dom", "ho nhieu", "ho keo dai", "ho sot", "con ho", "dau hong", "rat hong", "vuong hong", "so mui", "nghet mui", "chay nuoc mui", "hat hoi",
                            "khan tieng", "cam lanh", "cam cum"),
                    List.of("Súc họng nước muối sinh lý 2-3 lần/ngày, uống nước ấm, mật ong pha chanh (trẻ trên 1 tuổi).",
                            "Rửa mũi bằng nước muối sinh lý; giữ ấm cổ, tránh khói thuốc, điều hòa quá lạnh.",
                            "Không tự ý dùng kháng sinh."),
                    List.of("Cảm lạnh thông thường", "Viêm họng cấp", "Viêm mũi dị ứng", "Viêm xoang", "Viêm phế quản"),
                    List.of("Ho kéo dài trên 2 tuần, ho ra máu", "Khó thở, thở nhanh, đau ngực", "Sốt cao trên 3 ngày", "Nuốt đau không ăn uống được")),
            n("TAI", "Đau tai, ù tai", "KHAM_SOM", "Tai Mũi Họng",
                    List.of("dau tai", "u tai", "chay mu tai", "chay nuoc tai", "nghe kem", "ngua tai"),
                    List.of("Không ngoáy tai, không nhỏ thuốc hay dầu vào tai khi chưa được khám.",
                            "Giữ tai khô khi tắm; chườm ấm ngoài tai có thể giảm đau."),
                    List.of("Viêm tai giữa", "Viêm ống tai ngoài", "Nút ráy tai"),
                    List.of("Chảy mủ, máu ở tai", "Sốt cao, sưng đau sau tai", "Nghe kém đột ngột")),
            n("TIEU_HOA", "Đau bụng, tiêu chảy, buồn nôn", "THEO_DOI", "Tiêu hóa",
                    List.of("dau bung", "tieu chay", "di ngoai", "buon non", "non oi", "bi non", "non nhieu", "non mua", "dau da day", "dau thuong vi",
                            "o nong", "o chua", "day bung", "kho tieu", "tao bon", "ngo doc thuc pham"),
                    List.of("Tiêu chảy, nôn: uống oresol pha đúng hướng dẫn, uống từng ngụm nhỏ; ăn cháo, súp loãng.",
                            "Tránh đồ cay, dầu mỡ, rượu bia, cà phê, sữa trong vài ngày.",
                            "Ợ nóng, đau thượng vị: ăn đúng bữa, không nằm ngay sau ăn, kê cao đầu khi ngủ."),
                    List.of("Rối loạn tiêu hóa, ngộ độc thực phẩm nhẹ", "Viêm dạ dày", "Trào ngược dạ dày - thực quản", "Hội chứng ruột kích thích"),
                    List.of("Đau bụng dữ dội hoặc đau khu trú hố chậu phải (nghi ruột thừa)", "Nôn ra máu, phân đen hoặc có máu",
                            "Dấu hiệu mất nước: khát nhiều, môi khô, tiểu ít, lừ đừ", "Tiêu chảy trên 3 ngày, sốt cao")),
            n("DA", "Ngứa, nổi mẩn, phát ban", "THEO_DOI", "Da liễu",
                    List.of("ngua", "noi man", "man ngua", "me day", "noi me", "phat ban", "noi ban", "di ung", "noi mun",
                            "mun trung ca", "chan tay mieng", "bi ghe", "nam da", "eczema", "bi cham", "benh cham"),
                    List.of("Không gãi, không chà xát; tắm nước mát, mặc quần áo cotton rộng.",
                            "Tránh thứ nghi gây dị ứng (thức ăn lạ, thuốc mới dùng, mỹ phẩm, lông thú).",
                            "Không tự bôi thuốc chứa corticoid kéo dài, không đắp lá."),
                    List.of("Mày đay, dị ứng", "Viêm da cơ địa", "Viêm da tiếp xúc", "Nấm da", "Phát ban do virus"),
                    List.of("Kèm sưng môi, mặt, khó thở, chóng mặt (nghi phản vệ: gọi 115)", "Phát ban kèm sốt cao, bóng nước lan rộng", "Ban tím không mất khi ấn")),
            n("DAU_DAU", "Đau đầu", "THEO_DOI", "Nội",
                    List.of("dau dau", "nhuc dau", "dau nua dau", "dau dau migraine", "cang dau"),
                    List.of("Nghỉ ngơi nơi yên tĩnh, ít ánh sáng; uống đủ nước, ngủ đủ giấc.",
                            "Có thể dùng paracetamol đúng liều trên bao bì; đo huyết áp nếu có máy."),
                    List.of("Đau đầu do căng thẳng", "Đau nửa đầu (migraine)", "Tăng huyết áp", "Viêm xoang", "Thiếu ngủ"),
                    List.of("Đau đầu dữ dội đột ngột như búa bổ", "Kèm sốt, cứng cổ, nôn vọt", "Kèm yếu tay chân, nói khó, nhìn mờ",
                            "Đau đầu sau va đập")),
            n("CHONG_MAT", "Chóng mặt, hoa mắt, mệt", "THEO_DOI", "Nội",
                    List.of("chong mat", "hoa mat", "choang vang", "xay xam", "mat mo", "met moi", "uoi oai", "suy nhuoc", "ngat"),
                    List.of("Ngồi hoặc nằm xuống ngay để tránh ngã; đứng dậy từ từ.",
                            "Uống nước; người đái tháo đường thấy run, vã mồ hôi thì uống nước đường hoặc ăn kẹo.",
                            "Đo huyết áp, đường huyết nếu có máy."),
                    List.of("Hạ huyết áp tư thế", "Thiếu máu", "Hạ đường huyết", "Rối loạn tiền đình", "Tăng huyết áp"),
                    List.of("Ngất, kèm đau ngực, khó thở, tim đập nhanh", "Kèm yếu liệt, nói khó, méo miệng (gọi 115)")),
            n("HUYET_AP", "Huyết áp cao", "KHAM_SOM", "Nội",
                    List.of("huyet ap cao", "tang huyet ap", "cao huyet ap", "huyet ap 160", "huyet ap 170", "huyet ap 180"),
                    List.of("Ngồi nghỉ 5-10 phút rồi đo lại; ghi lại các lần đo.",
                            "Không tự ý uống thêm thuốc hạ áp hoặc ngậm thuốc dưới lưỡi; dùng thuốc đúng đơn đã kê.",
                            "Giảm muối, bỏ thuốc lá, hạn chế rượu bia, vận động đều."),
                    List.of("Tăng huyết áp"),
                    List.of("Huyết áp từ 180/120 mmHg kèm đau đầu dữ dội, đau ngực, khó thở, nhìn mờ, yếu liệt (gọi 115)")),
            n("TIET_NIEU", "Tiểu buốt, tiểu rắt", "KHAM_SOM", "Nội",
                    List.of("tieu buot", "tieu rat", "tieu nhieu lan", "tieu ra mau", "dau khi di tieu", "nuoc tieu duc"),
                    List.of("Uống nhiều nước (2-2,5 lít/ngày nếu không có bệnh tim, thận), không nhịn tiểu.",
                            "Vệ sinh vùng kín đúng cách; không tự mua kháng sinh."),
                    List.of("Viêm đường tiết niệu", "Sỏi tiết niệu"),
                    List.of("Sốt, rét run, đau hông lưng", "Tiểu ra máu", "Phụ nữ mang thai có triệu chứng")),
            n("DUONG_HUYET", "Khát nhiều, tiểu nhiều, sụt cân", "KHAM_SOM", "Nội",
                    List.of("khat nhieu", "tieu nhieu", "an nhieu sut can", "sut can", "duong huyet cao", "tieu duong",
                            "dai thao duong"),
                    List.of("Hạn chế đồ ngọt, nước ngọt, tinh bột trắng; ăn nhiều rau, chia nhỏ bữa.",
                            "Nên xét nghiệm đường huyết lúc đói và HbA1c."),
                    List.of("Đái tháo đường", "Rối loạn tuyến giáp"),
                    List.of("Lơ mơ, thở nhanh sâu, hơi thở mùi trái cây, nôn nhiều")),
            n("BONG_NHE", "Bỏng nhẹ", "TU_CHAM_SOC", "Da liễu",
                    List.of("bi bong", "bong nuoc soi", "bong dau", "phong rop", "bong nhe"),
                    List.of("Xả nước mát sạch lên vùng bỏng 15-20 phút ngay sau khi bị (không dùng đá lạnh).",
                            "Tháo nhẫn, đồng hồ trước khi sưng; không chọc vỡ bọng nước.",
                            "Che bằng gạc sạch; không bôi kem đánh răng, nước mắm, mỡ trăn."),
                    List.of("Bỏng độ I-II diện tích nhỏ"),
                    List.of("Bỏng rộng hơn lòng bàn tay, bỏng mặt, tay, bộ phận sinh dục", "Bọng nước lớn, da trắng bệch hoặc cháy đen", "Trẻ nhỏ, người già bị bỏng")),
            n("VET_THUONG", "Vết thương, trầy xước, chảy máu", "TU_CHAM_SOC", "Nội",
                    List.of("vet thuong", "bi dut tay", "dut tay", "bi cat", "tray xuoc", "chay mau", "bi dam", "dam dinh",
                            "cho can", "meo cao", "suc da"),
                    List.of("Ép trực tiếp bằng gạc/vải sạch tới khi cầm máu; rửa vết thương dưới vòi nước sạch, sát khuẩn.",
                            "Băng gạc sạch, thay hằng ngày; vết thương bẩn hoặc do đinh gỉ: cần tiêm phòng uốn ván.",
                            "Chó, mèo cắn: rửa vết thương bằng xà phòng dưới vòi nước chảy 15 phút và đi tiêm phòng dại sớm."),
                    List.of("Vết thương phần mềm"),
                    List.of("Máu không cầm sau 10 phút ép", "Vết cắt sâu, rộng, lộ mỡ cơ", "Sưng nóng, chảy mủ, sốt (nhiễm trùng)")),
            n("BONG_GAN", "Ngã, bong gân, va đập", "TU_CHAM_SOC", "Nội",
                    List.of("bong gan", "trat khop", "lat co chan", "bi nga", "nga xe", "te nga", "va dap", "sung dau khop", "dau lung", "dau khop"),
                    List.of("Nghỉ ngơi, chườm lạnh (đá bọc khăn) 15-20 phút mỗi 2-3 giờ trong 48 giờ đầu.",
                            "Băng ép vừa phải và kê cao chân/tay bị thương; không xoa bóp, đắp lá, bó thuốc."),
                    List.of("Bong gân, giãn dây chằng", "Đụng dập phần mềm", "Gãy xương (nếu biến dạng)"),
                    List.of("Biến dạng chi, không cử động hoặc không chịu lực được", "Tê bì, lạnh, tím đầu chi")),
            n("CON_TRUNG", "Côn trùng đốt", "TU_CHAM_SOC", "Da liễu",
                    List.of("ong dot", "kien dot", "muoi dot", "bo dot", "con trung can", "ret dot", "kien ba khoang"),
                    List.of("Rửa vùng bị đốt bằng xà phòng và nước sạch, chườm lạnh giảm sưng.",
                            "Ong đốt: gạt ngang để lấy ngòi, không bóp; kiến ba khoang: rửa ngay, không chà xát."),
                    List.of("Phản ứng tại chỗ do côn trùng"),
                    List.of("Bị nhiều nốt ong đốt, sưng môi mặt, khó thở, chóng mặt (gọi 115)")),
            n("NGU", "Mất ngủ, căng thẳng", "TU_CHAM_SOC", "Nội",
                    List.of("mat ngu", "kho ngu", "ngu khong ngon", "cang thang", "lo au", "stress", "buon chan"),
                    List.of("Đi ngủ và thức dậy giờ cố định; tránh cà phê, trà sau 14 giờ, tránh màn hình 1 giờ trước ngủ.",
                            "Vận động nhẹ, thư giãn, hít thở sâu; chia sẻ với người thân."),
                    List.of("Rối loạn giấc ngủ", "Rối loạn lo âu"),
                    List.of("Mất ngủ kéo dài trên 1 tháng ảnh hưởng sinh hoạt", "Buồn chán kéo dài, có ý nghĩ tiêu cực")));

    private TroLyLuat() {
    }

    /**
     * Nhóm triệu chứng nhận ra trong câu: dấu hiệu cấp cứu trước, nhóm thường gặp sau; mức độ là mức nặng nhất.
     * tuoi: tuổi của hồ sơ đang hỏi (null nếu không rõ) — dưới 16 tuổi gợi ý khám Nhi. Không nhận ra gì thì null.
     */
    public static KetLuan phanLoai(String vanBan, Integer tuoi) {
        String t = PhanTichCamXuc.boDau(vanBan);
        List<Nhom> thay = new ArrayList<>();
        for (Nhom nh : CAP_CUU) {
            if (khop(t, nh.tuKhoa())) {
                thay.add(nh);
            }
        }
        for (Nhom nh : THUONG_GAP) {
            if (khop(t, nh.tuKhoa()) && thay.stream().noneMatch(x -> x.ma().equals(nh.ma()))) {
                thay.add(nh);
            }
        }
        if (thay.isEmpty()) {
            return null;
        }
        // Nhóm khẩn hơn lên trước để phần "Có thể là", "Nên khám" ưu tiên đúng
        thay.sort(java.util.Comparator.comparingInt(nh -> MUC_DO.indexOf(nh.mucDo())));
        String mucDo = thay.stream().map(Nhom::mucDo).min((a, b) -> MUC_DO.indexOf(a) - MUC_DO.indexOf(b)).orElse("THEO_DOI");
        boolean tre = (tuoi != null && tuoi < 16) || khop(t, List.of("be nha toi", "con be", "be bi", "em be", "con toi", "con em", "tre em", "tre nho", "chau toi", "so sinh"));
        String ck = tre ? "Nhi" : chuyenKhoaChinh(thay, mucDo, t);
        return new KetLuan(mucDo, ck, thay);
    }

    /**
     * Chuyên khoa nên khám khi câu khớp nhiều nhóm: trong các nhóm khẩn nhất, chuyên khoa có nhiều nhóm khớp nhất (VD đau
     * đầu + chóng mặt + buồn nôn: 2 nhóm Nội, 1 nhóm Tiêu hóa → Nội); bằng nhau thì triệu chứng kể trước được ưu tiên.
     */
    private static String chuyenKhoaChinh(List<Nhom> thay, String mucDo, String daBoDau) {
        List<Nhom> khanNhat = thay.stream().filter(nh -> nh.mucDo().equals(mucDo)).toList();
        // Sốt là triệu chứng chung: kèm triệu chứng chỉ ra cơ quan (VD đau họng) thì khám theo cơ quan đó, mức khẩn giữ nguyên
        if (khanNhat.stream().allMatch(nh -> "SOT".equals(nh.ma()))) {
            List<Nhom> cuThe = thay.stream().filter(nh -> !"SOT".equals(nh.ma())).toList();
            if (!cuThe.isEmpty()) {
                khanNhat = cuThe.stream().filter(nh -> nh.mucDo().equals(cuThe.get(0).mucDo())).toList();
            }
        }
        java.util.Map<String, Integer> soNhom = new java.util.LinkedHashMap<>();
        java.util.Map<String, Integer> viTri = new java.util.HashMap<>();
        for (Nhom nh : khanNhat) {
            // Nhóm không gắn chuyên khoa (VD TU_HAI: chỉ hướng dẫn gọi 115) không tham gia chọn chuyên khoa
            if (nh.chuyenKhoa() == null) {
                continue;
            }
            soNhom.merge(nh.chuyenKhoa(), 1, Integer::sum);
            int vt = nh.tuKhoa().stream().mapToInt(k -> daBoDau.indexOf(" " + k + " ")).filter(i -> i >= 0).min()
                    .orElse(Integer.MAX_VALUE);
            viTri.merge(nh.chuyenKhoa(), vt, Math::min);
        }
        return soNhom.keySet().stream()
                .min(java.util.Comparator.<String>comparingInt(ck -> -soNhom.get(ck)).thenComparingInt(viTri::get))
                .orElse(thay.get(0).chuyenKhoa());
    }

    /** Chỉ nhận dấu hiệu cấp cứu (dùng để kiểm tra chéo câu trả lời của Claude). */
    public static boolean coDauHieuCapCuu(String vanBan) {
        String t = PhanTichCamXuc.boDau(vanBan);
        return CAP_CUU.stream().anyMatch(nh -> khop(t, nh.tuKhoa()));
    }

    private static final List<String> XIN_DOC_KET_QUA = List.of("doc ket qua", "giai thich ket qua", "xem ket qua",
            "duong huyet cua toi", "huyet ap cua toi");
    private static final List<String> CHU_DE_KET_QUA = List.of("ket qua", "xet nghiem", "chi so", "hba1c", "cong thuc mau",
            "tong phan tich", "bmi");
    private static final List<String> NOI_TOI_NGUOI = List.of("cua toi", "cua minh", "cua em", "cua con", "cua bo",
            "cua me", "cua ba", "cua vo", "cua chong", "toi vua", "minh vua", "lan kham");
    /** Dấu hiệu câu hỏi kiến thức chung ("HbA1c bao nhiêu là tiểu đường", "cần nhịn ăn bao lâu"). */
    private static final List<String> HOI_KIEN_THUC = List.of("bao nhieu la", "la bao nhieu", "bao lau", "la gi",
            "nhu the nao la", "y nghia", "can nhin");

    /**
     * Câu hỏi về kết quả xét nghiệm, chỉ số đã đo ở phòng khám: có ý xin đọc kết quả, hoặc nói tới chỉ số kèm người cụ thể,
     * hoặc nói tới chỉ số mà không phải câu hỏi kiến thức chung (câu kiến thức chung để mô hình trả lời từ kho kiến thức).
     */
    public static boolean hoiKetQua(String vanBan) {
        String t = PhanTichCamXuc.boDau(vanBan);
        if (khop(t, XIN_DOC_KET_QUA)) {
            return true;
        }
        return khop(t, CHU_DE_KET_QUA) && (khop(t, NOI_TOI_NGUOI) || !khop(t, HOI_KIEN_THUC));
    }

    // ================= Đọc số đo huyết áp =================

    /** Số đo huyết áp bệnh nhân tự gõ (VD "huyết áp 150/95") và phân độ tương ứng. */
    public record HuyetAp(int tamThu, int tamTruong, String phanDo, String mucDo, String loiKhuyen) {
    }

    private static final java.util.regex.Pattern SO_DO_HA = java.util.regex.Pattern.compile(" (\\d{2,3}) (\\d{2,3}) ");
    private static final List<String> TU_HUYET_AP = List.of("huyet ap", "ha", "mmhg", "tam thu", "tam truong");

    /**
     * Nhận số đo huyết áp trong câu (cần có chữ "huyết áp"/"HA"/"mmHg" và cặp số tâm thu/tâm trương hợp lý) rồi phân độ
     * theo khuyến cáo của Hội Tim mạch học Việt Nam (cùng ngưỡng với ESC/ESH 2018): tăng huyết áp khi từ 140/90 mmHg;
     * tâm thu và tâm trương rơi vào hai mức khác nhau thì lấy mức cao hơn. Không nhận ra thì null.
     * Trả lời bằng luật để con số luôn được xếp đúng mức, không phụ thuộc mô hình ngôn ngữ.
     */
    public static HuyetAp docHuyetAp(String vanBan) {
        String t = PhanTichCamXuc.boDau(vanBan);
        if (!khop(t, TU_HUYET_AP)) {
            return null;
        }
        java.util.regex.Matcher m = SO_DO_HA.matcher(t);
        if (!m.find()) {
            return null;
        }
        int tt = Integer.parseInt(m.group(1));
        int ttr = Integer.parseInt(m.group(2));
        if (tt < 60 || tt > 300 || ttr < 30 || ttr > 200 || tt <= ttr) {
            return null;
        }
        if (tt < 90 || ttr < 60) {
            return new HuyetAp(tt, ttr, "huyết áp thấp", "THEO_DOI", "Nếu kèm chóng mặt, mệt lả, choáng khi đứng dậy thì "
                    + "nằm nghỉ, uống đủ nước và nên đi khám. Ngất, lơ mơ, vã mồ hôi lạnh thì gọi 115.");
        }
        int muc = Math.max(mucTamThu(tt), mucTamTruong(ttr));
        return switch (muc) {
            case 0 -> new HuyetAp(tt, ttr, "tối ưu", "TU_CHAM_SOC", "Duy trì lối sống lành mạnh và đo lại định kỳ.");
            case 1 -> new HuyetAp(tt, ttr, "bình thường", "TU_CHAM_SOC", "Duy trì lối sống lành mạnh và đo lại định kỳ.");
            case 2 -> new HuyetAp(tt, ttr, "bình thường cao (chưa phải tăng huyết áp)", "THEO_DOI",
                    "Nên ăn nhạt (dưới 5 g muối mỗi ngày), vận động 30 phút mỗi ngày, hạn chế rượu bia và đo lại tại nhà.");
            case 3 -> new HuyetAp(tt, ttr, "tăng huyết áp độ 1", "KHAM_SOM", "Một lần đo chưa đủ để chẩn đoán: ngồi nghỉ 5 "
                    + "phút rồi đo lại, đo thêm vài ngày. Nếu nhiều lần vẫn từ 140/90 mmHg trở lên thì nên đi khám để bác sĩ "
                    + "đánh giá và quyết định điều trị; trong lúc chờ nên ăn nhạt, hạn chế rượu bia.");
            case 4 -> new HuyetAp(tt, ttr, "tăng huyết áp độ 2", "KHAM_SOM",
                    "Nên đi khám trong vài ngày tới để bác sĩ đánh giá và điều trị; không tự mua thuốc hạ áp.");
            default -> new HuyetAp(tt, ttr, "tăng huyết áp độ 3", "KHAM_SOM", "Ngồi nghỉ và đo lại sau vài phút; nếu vẫn từ "
                    + "180/110 mmHg trở lên thì nên đi khám ngay trong ngày. Kèm đau ngực, khó thở, đau đầu dữ dội, nhìn mờ, "
                    + "yếu liệt hay nói khó thì gọi 115 ngay.");
        };
    }

    /** 0 tối ưu, 1 bình thường, 2 bình thường cao, 3 độ 1, 4 độ 2, 5 độ 3. */
    private static int mucTamThu(int tt) {
        return tt < 120 ? 0 : tt < 130 ? 1 : tt < 140 ? 2 : tt < 160 ? 3 : tt < 180 ? 4 : 5;
    }

    private static int mucTamTruong(int ttr) {
        return ttr < 80 ? 0 : ttr < 85 ? 1 : ttr < 90 ? 2 : ttr < 100 ? 3 : ttr < 110 ? 4 : 5;
    }

    public static boolean khop(String daBoDau, List<String> tuKhoa) {
        return tuKhoa.stream().anyMatch(k -> daBoDau.contains(" " + k + " "));
    }

    // ================= Đọc chỉ số =================

    /** Hướng dẫn ngắn cho một chỉ số theo tên; huong: "CAO" | "THAP" | "BINH_THUONG". */
    public static String giaiThich(String tenChiSo, String huong) {
        String t = PhanTichCamXuc.boDau(tenChiSo);
        boolean cao = "CAO".equals(huong);
        if ("BINH_THUONG".equals(huong)) {
            return "trong giới hạn bình thường.";
        }
        if (khop(t, List.of("hba1c"))) {
            return cao ? "đường huyết trung bình 2-3 tháng gần đây cao: từ 6,5% gợi ý đái tháo đường, 5,7-6,4% là tiền đái tháo đường. "
                    + "Nên giảm đồ ngọt, tinh bột, tăng vận động và khám Nội để được tư vấn điều trị."
                    : "thấp hơn bình thường, ít gặp; nên hỏi bác sĩ khi tái khám.";
        }
        if (khop(t, List.of("glucose nieu"))) {
            return "có đường trong nước tiểu, thường gặp khi đường huyết cao; nên xét nghiệm đường huyết lúc đói và HbA1c.";
        }
        if (khop(t, List.of("glucose", "duong huyet"))) {
            return cao ? "đường huyết lúc đói cao: từ 7,0 mmol/L (hai lần) gợi ý đái tháo đường. Hạn chế đồ ngọt, nước ngọt, cơm trắng; "
                    + "nên làm thêm HbA1c và khám Nội."
                    : "đường huyết thấp: nếu run, vã mồ hôi, đói cồn cào thì ăn/uống đồ ngọt ngay; không bỏ bữa, hỏi bác sĩ về thuốc đang dùng.";
        }
        if (khop(t, List.of("wbc", "bach cau"))) {
            return cao ? "bạch cầu tăng, thường gặp khi cơ thể đang nhiễm khuẩn hoặc viêm; bác sĩ sẽ đối chiếu với triệu chứng."
                    : "bạch cầu giảm, có thể do nhiễm virus hoặc ảnh hưởng của thuốc; giữ vệ sinh, tránh nơi đông người và tái khám.";
        }
        if (khop(t, List.of("neu"))) {
            return cao ? "bạch cầu trung tính tăng, gợi ý nhiễm khuẩn." : "bạch cầu trung tính giảm, có thể gặp khi nhiễm virus.";
        }
        if (khop(t, List.of("hgb", "huyet sac to", "rbc", "hong cau"))) {
            return cao ? "tăng nhẹ có thể do mất nước, hút thuốc; uống đủ nước và kiểm tra lại."
                    : "gợi ý thiếu máu: ăn thịt đỏ, gan, trứng, rau xanh đậm; nên khám để tìm nguyên nhân (thiếu sắt, mất máu kéo dài...).";
        }
        if (khop(t, List.of("plt", "tieu cau"))) {
            return cao ? "tiểu cầu tăng, có thể gặp sau viêm nhiễm, thiếu sắt; nên kiểm tra lại."
                    : "tiểu cầu giảm làm dễ chảy máu: tránh va chạm, không tự dùng aspirin, ibuprofen; nếu đang sốt cần loại trừ sốt xuất huyết.";
        }
        if (khop(t, List.of("protein"))) {
            return "có protein trong nước tiểu, có thể do sốt, vận động nặng hoặc bệnh thận; nên xét nghiệm lại và khám Nội.";
        }
        if (khop(t, List.of("ty trong", "ph"))) {
            return cao ? "cao hơn bình thường, thường do uống ít nước; uống đủ nước và kiểm tra lại."
                    : "thấp hơn bình thường, thường do uống nhiều nước hoặc chế độ ăn; ít có ý nghĩa nếu không kèm triệu chứng.";
        }
        if (khop(t, List.of("cholesterol", "triglycerid", "ldl"))) {
            return cao ? "mỡ máu cao: giảm mỡ động vật, đồ chiên rán, tăng rau, cá, vận động 30 phút mỗi ngày; khám Nội để được tư vấn."
                    : "thấp hơn bình thường.";
        }
        if (khop(t, List.of("hdl"))) {
            return cao ? "HDL (mỡ tốt) cao là có lợi." : "HDL (mỡ tốt) thấp: tăng vận động, bỏ thuốc lá.";
        }
        if (khop(t, List.of("alt", "ast", "sgot", "sgpt", "men gan", "ggt"))) {
            return cao ? "men gan tăng: hạn chế rượu bia, không tự dùng thuốc, thực phẩm chức năng không rõ nguồn gốc; khám Tiêu hóa."
                    : "thấp hơn bình thường, thường không có ý nghĩa bệnh lý.";
        }
        if (khop(t, List.of("creatinin", "ure", "urea"))) {
            return cao ? "chỉ số chức năng thận tăng: uống đủ nước, hạn chế muối, đạm; không tự dùng thuốc giảm đau; khám Nội."
                    : "thấp hơn bình thường, thường gặp ở người gầy, ít cơ.";
        }
        if (khop(t, List.of("acid uric", "axit uric"))) {
            return cao ? "acid uric cao (nguy cơ gút): hạn chế nội tạng, hải sản, thịt đỏ, bia rượu; uống nhiều nước." : "thấp hơn bình thường.";
        }
        if (khop(t, List.of("huyet ap"))) {
            return cao ? "huyết áp cao hơn mức bình thường (từ 140/90 mmHg là tăng huyết áp): giảm muối, đo lại tại nhà nhiều lần và khám Nội."
                    : "huyết áp thấp: đứng dậy từ từ, uống đủ nước; khám nếu hay chóng mặt, ngất.";
        }
        if (khop(t, List.of("bmi"))) {
            return cao ? "thừa cân theo chuẩn người châu Á (từ 23): ăn giảm tinh bột, đồ ngọt, vận động 150 phút mỗi tuần."
                    : "thiếu cân (dưới 18,5): ăn đủ bữa, tăng đạm; khám nếu sụt cân không rõ lý do.";
        }
        if (khop(t, List.of("mach"))) {
            return cao ? "mạch nhanh: có thể do sốt, lo lắng, cà phê; khám nếu kèm hồi hộp, khó thở." : "mạch chậm: khám nếu kèm mệt, chóng mặt.";
        }
        if (khop(t, List.of("nhiet do"))) {
            return cao ? "lúc khám đang sốt." : "thân nhiệt thấp hơn bình thường.";
        }
        return (cao ? "cao" : "thấp") + " hơn khoảng tham chiếu; mang kết quả đến bác sĩ để được đánh giá cùng triệu chứng.";
    }

    /** Ghép danh sách thành các dòng gạch đầu dòng. */
    public static String dong(List<String> ds) {
        StringBuilder sb = new StringBuilder();
        ds.forEach(s -> sb.append("- ").append(s).append('\n'));
        return sb.toString();
    }
}
