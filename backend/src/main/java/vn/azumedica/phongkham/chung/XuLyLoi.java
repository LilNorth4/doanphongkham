package vn.azumedica.phongkham.chung;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.hibernate.exception.ConstraintViolationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.multipart.MaxUploadSizeExceededException;
import org.springframework.web.multipart.support.MissingServletRequestPartException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

/**
 * Mọi lỗi trả về dạng {"detail": "...", "truong": "ten_truong"?} như giao diện đang đọc.
 * "truong" (nếu có) là tên trường nhập bị lỗi, để giao diện báo đỏ ngay dưới ô đó.
 * Lỗi do người dùng nhập (trùng, sai định dạng) luôn báo rõ cho người dùng; chỉ lỗi lập trình mới là "Lỗi hệ thống".
 */
@RestControllerAdvice
public class XuLyLoi {

    private static final Logger log = LoggerFactory.getLogger(XuLyLoi.class);

    /** Cột có ràng buộc duy nhất -> tên trường gửi lên và nhãn hiển thị. */
    private static final Map<String, String[]> COT_DUY_NHAT = Map.of(
            "CCCD", new String[] {"cccd", "Số CCCD"},
            "SDT", new String[] {"sdt", "Số điện thoại"},
            "Email", new String[] {"email", "Email"},
            "SoThe", new String[] {"so_the", "Số thẻ BHYT"},
            "MaSoPhong", new String[] {"ma_so_phong", "Mã số phòng"});

    /** Nhãn tiếng Việt của các trường hay gặp, dùng khi báo sai định dạng. */
    private static final Map<String, String> NHAN_TRUONG = Map.ofEntries(
            Map.entry("ngay_sinh", "Ngày sinh"), Map.entry("ngay", "Ngày"), Map.entry("ngay_kham", "Ngày khám"),
            Map.entry("ho_ten", "Họ tên"), Map.entry("sdt", "Số điện thoại"), Map.entry("cccd", "Số CCCD"),
            Map.entry("email", "Email"), Map.entry("gioi_tinh", "Giới tính"), Map.entry("so_tien", "Số tiền"),
            Map.entry("so_luong", "Số lượng"), Map.entry("tu_ngay", "Từ ngày"), Map.entry("den_ngay", "Đến ngày"));

    private static final Pattern KHOA_TRUNG = Pattern.compile("Duplicate entry '([^']*)' for key '(?:[\\w]+\\.)?(\\w+)'");
    private static final Pattern DUONG_TRUONG = Pattern.compile("\\[\"(\\w+)\"]");

    private static ResponseEntity<Map<String, String>> tra(HttpStatus ma, String thongBao) {
        return tra(ma, thongBao, null);
    }

    private static ResponseEntity<Map<String, String>> tra(HttpStatus ma, String thongBao, String truong) {
        Map<String, String> body = new LinkedHashMap<>();
        body.put("detail", thongBao);
        if (truong != null) {
            body.put("truong", truong);
        }
        return ResponseEntity.status(ma).body(body);
    }

    private static String nhan(String truong) {
        return NHAN_TRUONG.getOrDefault(truong, "Trường \"" + truong + "\"");
    }

    @ExceptionHandler(LoiNghiepVu.class)
    ResponseEntity<Map<String, String>> nghiepVu(LoiNghiepVu e) {
        return tra(HttpStatus.BAD_REQUEST, e.getMessage(), e.truong());
    }

    @ExceptionHandler(LoiXacThuc.class)
    ResponseEntity<Map<String, String>> xacThuc(LoiXacThuc e) {
        return tra(HttpStatus.UNAUTHORIZED, e.getMessage());
    }

    @ExceptionHandler(LoiQuyen.class)
    ResponseEntity<Map<String, String>> quyen(LoiQuyen e) {
        return tra(HttpStatus.FORBIDDEN, e.getMessage());
    }

    @ExceptionHandler(LoiQuaTanSuat.class)
    ResponseEntity<Map<String, String>> quaTanSuat(LoiQuaTanSuat e) {
        return tra(HttpStatus.TOO_MANY_REQUESTS, e.getMessage());
    }

    @ExceptionHandler(KhongTimThay.class)
    ResponseEntity<Map<String, String>> khongTimThay(KhongTimThay e) {
        return tra(HttpStatus.NOT_FOUND, e.getMessage());
    }

    @ExceptionHandler(NoResourceFoundException.class)
    ResponseEntity<Map<String, String>> khongCoDuongDan(NoResourceFoundException e) {
        return tra(HttpStatus.NOT_FOUND, "Not Found");
    }

    @ExceptionHandler(MaxUploadSizeExceededException.class)
    ResponseEntity<Map<String, String>> tepQuaLon(MaxUploadSizeExceededException e) {
        return tra(HttpStatus.BAD_REQUEST, "Tệp tải lên quá lớn (ảnh đại diện tối đa 2 MB, kết quả cận lâm sàng tối đa 20 MB)");
    }

    /** JSON sai kiểu, VD ngày sinh "30-04-2022" thay vì yyyy-MM-dd: báo đúng trường bị sai. */
    @ExceptionHandler(HttpMessageNotReadableException.class)
    ResponseEntity<Map<String, String>> jsonSai(HttpMessageNotReadableException e) {
        // Tên trường nằm trong "reference chain" của lỗi Jackson gốc, không phải ở lớp bọc ngoài của Spring
        String truong = null;
        for (Throwable t = e; t != null && truong == null; t = t.getCause() == t ? null : t.getCause()) {
            Matcher m = DUONG_TRUONG.matcher(String.valueOf(t.getMessage()));
            while (m.find()) {
                truong = m.group(1);
            }
        }
        if (truong == null) {
            log.warn("JSON không đọc được: {}", e.getMostSpecificCause().getMessage());
        }
        if (truong == null) {
            return tra(HttpStatus.BAD_REQUEST, "Dữ liệu gửi lên không đúng định dạng, vui lòng kiểm tra lại các ô đã nhập");
        }
        String goiY = truong.startsWith("ngay") || truong.endsWith("_ngay") ? " (ngày phải có dạng dd/mm/yyyy)" : "";
        return tra(HttpStatus.BAD_REQUEST, nhan(truong) + " không đúng định dạng" + goiY, truong);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ResponseEntity<Map<String, String>> kiemTraSai(MethodArgumentNotValidException e) {
        FieldError loi = e.getBindingResult().getFieldError();
        if (loi == null) {
            return tra(HttpStatus.BAD_REQUEST, "Dữ liệu gửi lên không hợp lệ");
        }
        return tra(HttpStatus.BAD_REQUEST, nhan(loi.getField()) + ": " + loi.getDefaultMessage(), loi.getField());
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    ResponseEntity<Map<String, String>> thamSoSaiKieu(MethodArgumentTypeMismatchException e) {
        return tra(HttpStatus.BAD_REQUEST, nhan(e.getName()) + " không đúng định dạng", e.getName());
    }

    @ExceptionHandler(MissingServletRequestParameterException.class)
    ResponseEntity<Map<String, String>> thieuThamSo(MissingServletRequestParameterException e) {
        return tra(HttpStatus.BAD_REQUEST, "Thiếu thông tin: " + nhan(e.getParameterName()), e.getParameterName());
    }

    @ExceptionHandler(MissingServletRequestPartException.class)
    ResponseEntity<Map<String, String>> thieuTep(MissingServletRequestPartException e) {
        return tra(HttpStatus.BAD_REQUEST, "Chưa chọn tệp tải lên");
    }

    /** Chốt chặn cuối: trùng giá trị duy nhất (CCCD, SĐT, email...) mà nghiệp vụ chưa kiểm tra trước. */
    @ExceptionHandler({DataIntegrityViolationException.class, ConstraintViolationException.class})
    ResponseEntity<Map<String, String>> trungDuLieu(Exception e) {
        log.warn("Vi phạm ràng buộc dữ liệu: {}", e.getMessage());
        Matcher m = KHOA_TRUNG.matcher(String.valueOf(e.getMessage()));
        if (m.find()) {
            String[] cot = COT_DUY_NHAT.get(m.group(2));
            if (cot != null) {
                return tra(HttpStatus.CONFLICT, cot[1] + " " + m.group(1)
                        + " đã được dùng cho một hồ sơ khác. Vui lòng kiểm tra lại hoặc liên hệ lễ tân.", cot[0]);
            }
        }
        return tra(HttpStatus.CONFLICT, "Thông tin vừa nhập bị trùng với dữ liệu đã có. Vui lòng kiểm tra lại.");
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<Map<String, String>> khac(Exception e) {
        log.error("Lỗi không xử lý được", e);
        return tra(HttpStatus.INTERNAL_SERVER_ERROR, "Lỗi hệ thống, vui lòng thử lại");
    }
}
