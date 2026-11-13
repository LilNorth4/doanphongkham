/**
 * Bài giới thiệu từng chuyên khoa, hiện ở bước chọn bác sĩ khi đặt lịch.
 * Tra theo tên chuyên khoa (bỏ dấu, chữ thường) để không phụ thuộc mã tự tăng trong CSDL.
 * Nội dung mang tính tham khảo cho bệnh nhân, không thay cho chẩn đoán của bác sĩ.
 */
export interface BaiGioiThieuCk {
  /** Đoạn mở đầu: chuyên khoa khám gì */
  tongQuan: string
  /** Các bệnh, vấn đề thường gặp được khám tại chuyên khoa */
  benhThuongGap: string[]
  /** Dấu hiệu nên đi khám */
  khiNaoNenKham: string[]
  /** Dịch vụ, cận lâm sàng thường làm */
  dichVu: string[]
  /** Chuẩn bị trước khi đến khám */
  chuanBi: string[]
}

const BAI: Record<string, BaiGioiThieuCk> = {
  'noi tong quat': {
    tongQuan: 'Chuyên khoa Nội tổng quát là nơi khám đầu tiên cho người lớn khi có triệu chứng chưa rõ nguyên nhân '
      + 'hoặc cần kiểm tra sức khỏe định kỳ. Bác sĩ nội khoa đánh giá toàn diện tim mạch, hô hấp, nội tiết, thận – tiết niệu, '
      + 'theo dõi bệnh mạn tính lâu dài và chuyển chuyên khoa sâu khi cần.',
    benhThuongGap: [
      'Tăng huyết áp, rối loạn nhịp tim, đau ngực',
      'Đái tháo đường, rối loạn mỡ máu, bệnh tuyến giáp',
      'Viêm phế quản, ho kéo dài, hen phế quản, COPD',
      'Sốt, mệt mỏi, sụt cân chưa rõ nguyên nhân',
      'Gout, tăng acid uric, bệnh thận mạn',
    ],
    khiNaoNenKham: [
      'Đau đầu, chóng mặt, huyết áp đo tại nhà thường trên 140/90 mmHg',
      'Khát nhiều, tiểu nhiều, sụt cân nhanh',
      'Ho trên 2 tuần, khó thở khi gắng sức',
      'Cần khám sức khỏe tổng quát định kỳ 6–12 tháng/lần',
    ],
    dichVu: [
      'Khám nội tổng quát, tư vấn lối sống và dinh dưỡng',
      'Xét nghiệm máu: công thức máu, đường huyết, HbA1c, mỡ máu, chức năng gan thận',
      'Điện tim (ECG), X-quang ngực, siêu âm ổ bụng',
      'Theo dõi và điều chỉnh thuốc cho bệnh mạn tính',
    ],
    chuanBi: [
      'Nhịn ăn 8 giờ nếu dự kiến xét nghiệm đường huyết, mỡ máu',
      'Mang theo đơn thuốc, sổ theo dõi huyết áp / đường huyết đang dùng',
      'Mang kết quả khám, xét nghiệm cũ (nếu có)',
    ],
  },
  'nhi': {
    tongQuan: 'Chuyên khoa Nhi khám và điều trị cho trẻ dưới 16 tuổi, từ trẻ sơ sinh đến tuổi dậy thì. Bác sĩ nhi theo dõi '
      + 'tăng trưởng, dinh dưỡng, tiêm chủng và xử trí các bệnh lý cấp tính thường gặp ở trẻ, với cách thăm khám nhẹ nhàng '
      + 'để trẻ bớt sợ.',
    benhThuongGap: [
      'Sốt, ho, sổ mũi, viêm họng, viêm phế quản',
      'Tiêu chảy, nôn, táo bón, đau bụng',
      'Sốt phát ban, tay chân miệng, thủy đậu',
      'Biếng ăn, chậm tăng cân, suy dinh dưỡng, thừa cân',
      'Hen, viêm mũi dị ứng, chàm sữa',
    ],
    khiNaoNenKham: [
      'Trẻ sốt trên 38,5°C kéo dài quá 2 ngày hoặc sốt kèm phát ban',
      'Trẻ bỏ bú, bỏ ăn, nôn nhiều, đi ngoài nhiều lần',
      'Thở nhanh, khò khè, rút lõm lồng ngực (cần đến cấp cứu ngay)',
      'Kiểm tra tăng trưởng, tư vấn dinh dưỡng và lịch tiêm chủng',
    ],
    dichVu: [
      'Khám nhi tổng quát, đánh giá phát triển thể chất',
      'Tư vấn dinh dưỡng, ăn dặm, lịch tiêm chủng',
      'Xét nghiệm máu, nước tiểu; test nhanh cúm, sốt xuất huyết',
      'Khí dung (xông mũi họng) theo chỉ định',
    ],
    chuanBi: [
      'Mang sổ tiêm chủng, sổ khám bệnh của trẻ',
      'Ghi lại nhiệt độ, số lần nôn / đi ngoài, thuốc đã cho trẻ uống',
      'Mang thẻ BHYT của trẻ (nếu có) và giấy khai sinh với trẻ chưa có CCCD',
    ],
  },
  'tai mui hong': {
    tongQuan: 'Chuyên khoa Tai Mũi Họng khám và điều trị các bệnh lý vùng tai, mũi xoang, họng – thanh quản ở cả trẻ em và '
      + 'người lớn. Phòng khám có nội soi tai mũi họng giúp bác sĩ quan sát trực tiếp tổn thương và giải thích rõ cho người bệnh.',
    benhThuongGap: [
      'Viêm mũi dị ứng, viêm xoang cấp và mạn tính',
      'Viêm họng, viêm amidan, viêm thanh quản, khàn tiếng',
      'Viêm tai giữa, ráy tai, ù tai, nghe kém',
      'Chảy máu mũi, nghẹt mũi kéo dài, ngáy',
      'Trào ngược họng – thanh quản',
    ],
    khiNaoNenKham: [
      'Nghẹt mũi, chảy mũi, đau nhức vùng mặt trên 10 ngày',
      'Đau họng, nuốt vướng, khàn tiếng kéo dài trên 2 tuần',
      'Đau tai, chảy dịch tai, ù tai hoặc nghe kém đột ngột',
      'Chảy máu mũi tái phát nhiều lần',
    ],
    dichVu: [
      'Khám và nội soi tai mũi họng',
      'Lấy ráy tai, rửa mũi xoang, hút dịch mũi',
      'Khí dung mũi họng',
      'Đo thính lực cơ bản, X-quang xoang theo chỉ định',
    ],
    chuanBi: [
      'Không tự nhỏ thuốc tai, xịt mũi ngay trước khi khám để bác sĩ quan sát đúng tình trạng',
      'Ghi lại thời gian xuất hiện triệu chứng và thuốc đã dùng',
      'Trẻ nhỏ nên có người lớn đi kèm để giữ trẻ khi nội soi',
    ],
  },
  'da lieu': {
    tongQuan: 'Chuyên khoa Da liễu khám và điều trị bệnh lý da, tóc, móng và niêm mạc. Bác sĩ chẩn đoán dựa trên thăm khám '
      + 'trực tiếp, soi da và xét nghiệm khi cần, đồng thời hướng dẫn chăm sóc da phù hợp với từng loại da và tình trạng bệnh.',
    benhThuongGap: [
      'Mụn trứng cá, viêm da dầu, sẹo mụn',
      'Viêm da cơ địa (chàm), viêm da tiếp xúc, mày đay',
      'Nấm da, nấm móng, lang ben, ghẻ',
      'Vảy nến, zona thần kinh, thủy đậu ở người lớn',
      'Rụng tóc, nám, tàn nhang, các nốt ruồi thay đổi',
    ],
    khiNaoNenKham: [
      'Ngứa, nổi mẩn, phát ban kéo dài hoặc lan rộng',
      'Mụn viêm nhiều, đau, để lại sẹo',
      'Nốt ruồi to nhanh, đổi màu, chảy máu',
      'Rụng tóc nhiều bất thường, móng đổi màu, dày, mủn',
    ],
    dichVu: [
      'Khám da liễu, soi da',
      'Soi tươi tìm nấm, xét nghiệm dị ứng theo chỉ định',
      'Điều trị mụn, lấy nhân mụn y khoa',
      'Tư vấn chăm sóc da, lựa chọn mỹ phẩm an toàn',
    ],
    chuanBi: [
      'Không trang điểm, không bôi kem lên vùng da cần khám',
      'Ngưng bôi thuốc kháng nấm 1–2 tuần trước nếu cần soi nấm (hỏi bác sĩ nếu đang điều trị)',
      'Mang theo các loại thuốc, mỹ phẩm đang dùng',
    ],
  },
  'tieu hoa': {
    tongQuan: 'Chuyên khoa Tiêu hóa khám và điều trị bệnh lý thực quản, dạ dày, ruột, gan, mật, tụy. Bác sĩ kết hợp thăm khám, '
      + 'xét nghiệm và chẩn đoán hình ảnh để tìm nguyên nhân các triệu chứng đường tiêu hóa và theo dõi bệnh gan mạn tính.',
    benhThuongGap: [
      'Viêm dạ dày, loét dạ dày – tá tràng, nhiễm Helicobacter pylori',
      'Trào ngược dạ dày – thực quản, ợ nóng, ợ chua',
      'Hội chứng ruột kích thích, táo bón, tiêu chảy kéo dài',
      'Gan nhiễm mỡ, viêm gan B, viêm gan C, men gan tăng',
      'Sỏi mật, polyp túi mật',
    ],
    khiNaoNenKham: [
      'Đau thượng vị, đầy bụng, khó tiêu tái đi tái lại',
      'Ợ nóng, ợ chua nhiều lần trong tuần',
      'Thay đổi thói quen đi ngoài, đi ngoài phân đen hoặc có máu',
      'Vàng da, vàng mắt, sụt cân không rõ nguyên nhân',
    ],
    dichVu: [
      'Khám tiêu hóa – gan mật',
      'Siêu âm ổ bụng, đo độ đàn hồi gan theo chỉ định',
      'Test thở tìm H. pylori',
      'Xét nghiệm chức năng gan, viêm gan B, C',
    ],
    chuanBi: [
      'Nhịn ăn ít nhất 6 giờ nếu dự kiến siêu âm ổ bụng hoặc xét nghiệm',
      'Ngưng thuốc ức chế bơm proton (omeprazol, esomeprazol…) 2 tuần trước test thở H. pylori nếu bác sĩ dặn',
      'Mang kết quả nội soi, xét nghiệm cũ (nếu có)',
    ],
  },
}

/** Bỏ dấu tiếng Việt, đổi đ -> d, chữ thường, gộp khoảng trắng. */
function chuanHoa(ten: string): string {
  return ten.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/gi, 'd')
    .toLowerCase().replace(/\s+/g, ' ').trim()
}

/** Bài giới thiệu của chuyên khoa theo tên; chuyên khoa mới chưa có bài thì trả null. */
export function baiGioiThieuCk(tenCk: string): BaiGioiThieuCk | null {
  return BAI[chuanHoa(tenCk)] ?? null
}
