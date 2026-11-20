package vn.azumedica.phongkham.chung;

/** Gửi yêu cầu dồn dập quá hạn mức (VD hỏi trợ lý AI liên tục) -> HTTP 429, thông báo hiển thị được cho người dùng. */
public class LoiQuaTanSuat extends RuntimeException {

    public LoiQuaTanSuat(String thongBao) {
        super(thongBao);
    }
}
