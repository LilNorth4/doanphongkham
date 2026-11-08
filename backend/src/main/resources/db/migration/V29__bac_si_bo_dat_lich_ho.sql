-- Bác sĩ không còn chức năng "Đặt lịch hộ bệnh nhân" (menu, trang /le-tan/dat-lich, API đặt hộ): bỏ quyền khỏi vai trò.
-- Lễ tân, quản trị viên giữ nguyên. Quản trị viên vẫn cấp lại được ở trang Phân quyền nếu cần.
DELETE vq FROM VaiTroQuyen vq
JOIN VaiTro v ON v.MaVaiTro = vq.MaVaiTro
JOIN Quyen q ON q.MaQuyen = vq.MaQuyen
WHERE v.MaCode = 'BAC_SI' AND q.MaCode = 'LICH_HEN.DAT_HO';
