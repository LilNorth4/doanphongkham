package vn.azumedica.phongkham.chung;

/**
 * Vi phạm quy tắc nghiệp vụ (BRxx), thông báo hiển thị được cho người dùng -> HTTP 400.
 * truong (tùy chọn): tên trường nhập gây lỗi (VD "cccd") để giao diện báo đỏ ngay dưới ô đó.
 */
public class LoiNghiepVu extends RuntimeException {
    private final String truong;

    public LoiNghiepVu(String thongBao) {
        this(null, thongBao);
    }

    public LoiNghiepVu(String truong, String thongBao) {
        super(thongBao);
        this.truong = truong;
    }

    public String truong() {
        return truong;
    }
}
