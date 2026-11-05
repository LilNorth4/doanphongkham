package vn.vietbac.phongkham.dichvu;

import java.io.UnsupportedEncodingException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.Properties;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.MailException;
import org.springframework.mail.javamail.JavaMailSenderImpl;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;

import jakarta.mail.MessagingException;
import jakarta.mail.internet.InternetAddress;
import jakarta.mail.internet.MimeMessage;
import lombok.extern.slf4j.Slf4j;
import vn.vietbac.phongkham.chung.DongHo;
import vn.vietbac.phongkham.chung.TruyVan;

/**
 * Gửi email trong hàng chờ GuiThongBao (kênh EMAIL) qua SMTP: thông báo, mã OTP, mật khẩu tạm.
 * Mỗi lượt lấy tối đa {@value #SO_THU_MOI_LUOT} thư; một thư lỗi thì dừng lượt (thường do máy chủ SMTP), thử lại ở
 * lượt sau, quá {@value #SO_LAN_THU_TOI_DA} lần thì đánh THAT_BAI. Thư xếp hàng quá {@value #HAN_GUI_GIO} giờ (mã OTP đã
 * hết hạn) không gửi nữa, tránh dồn thư cũ khi mới bật SMTP. Thư chỉ gửi qua email (mã OTP, mật khẩu tạm) đi trước
 * thông báo đã có trong ứng dụng.
 * Chế độ thử: dữ liệu mẫu dùng địa chỉ email của người khác nên chỉ gửi khi đặt EMAIL_CHUYEN_HUONG, mọi thư về hộp đó.
 */
@Slf4j
@Service
public class GuiEmailService {

    private static final int SO_THU_MOI_LUOT = 50;
    private static final int SO_LAN_THU_TOI_DA = 3;
    private static final int HAN_GUI_GIO = 24;
    private static final int DO_DAI_LOI = 500;

    private final TruyVan tv;
    private final DongHo dongHo;
    private final TransactionTemplate tx;
    private final JavaMailSenderImpl mail;
    private final String guiTu;
    private final String chuyenHuong;
    /**
     * Chế độ thử chưa đặt EMAIL_CHUYEN_HUONG: chỉ gửi thư thật cho tài khoản đã liên kết Google (Google đã xác minh
     * email thuộc về người đang dùng), thư cho tài khoản mẫu, tài khoản kiểm thử vẫn chỉ nằm trong hộp thư giả lập.
     */
    private final boolean chiGuiTaiKhoanGoogle;

    public GuiEmailService(TruyVan tv, DongHo dongHo, TransactionTemplate tx,
                           @Value("${phongkham.email.smtp-host:}") String host,
                           @Value("${phongkham.email.smtp-port:587}") int port,
                           @Value("${phongkham.email.smtp-user:}") String user,
                           @Value("${phongkham.email.smtp-password:}") String password,
                           @Value("${phongkham.email.gui-tu:}") String guiTu,
                           @Value("${phongkham.email.chuyen-huong:}") String chuyenHuong,
                           @Value("${phongkham.che-do-thu}") String cheDoThu) {
        this.tv = tv;
        this.dongHo = dongHo;
        this.tx = tx;
        this.guiTu = guiTu.isBlank() ? user.strip() : guiTu.strip();
        this.chuyenHuong = chuyenHuong.strip();
        boolean thu = "1".equals(cheDoThu) || "true".equalsIgnoreCase(cheDoThu);
        this.chiGuiTaiKhoanGoogle = thu && this.chuyenHuong.isBlank();
        if (host.isBlank()) {
            this.mail = null;
            log.info("Gửi email: tắt (chưa đặt SMTP_HOST), email chỉ nằm trong hàng chờ");
        } else if (chiGuiTaiKhoanGoogle) {
            this.mail = taoMayGui(host.strip(), port, user.strip(), password);
            log.warn("Gửi email: chế độ thử, chỉ gửi thư thật cho tài khoản đăng ký/liên kết Google "
                    + "(đặt EMAIL_CHUYEN_HUONG để nhận mọi thư về một hộp thư)");
        } else {
            this.mail = taoMayGui(host.strip(), port, user.strip(), password);
            log.info("Gửi email: SMTP {}:{}{}", host.strip(), port,
                    this.chuyenHuong.isBlank() ? "" : ", chuyển hướng mọi thư về " + this.chuyenHuong);
        }
    }

    private static JavaMailSenderImpl taoMayGui(String host, int port, String user, String password) {
        JavaMailSenderImpl m = new JavaMailSenderImpl();
        m.setHost(host);
        m.setPort(port);
        m.setDefaultEncoding(StandardCharsets.UTF_8.name());
        Properties p = m.getJavaMailProperties();
        if (!user.isBlank()) {
            m.setUsername(user);
            m.setPassword(password);
            p.put("mail.smtp.auth", "true");
        }
        // 465: SSL ngay từ đầu; cổng khác (587) nâng lên TLS bằng STARTTLS
        p.put(port == 465 ? "mail.smtp.ssl.enable" : "mail.smtp.starttls.enable", "true");
        p.put("mail.smtp.connectiontimeout", "10000");
        p.put("mail.smtp.timeout", "10000");
        p.put("mail.smtp.writetimeout", "10000");
        return m;
    }

    @Scheduled(initialDelay = 15_000, fixedDelay = 30_000)
    public void guiHangCho() {
        if (mail == null) {
            return;
        }
        try {
            boQuaThuQuaHan();
            guiMotLuot();
        } catch (RuntimeException e) {
            log.error("Gửi email trong hàng chờ lỗi", e);
        }
    }

    private void boQuaThuQuaHan() {
        capNhat("""
                UPDATE GuiThongBao g JOIN ThongBao t ON t.MaTB = g.MaTB
                SET g.TrangThai = 'THAT_BAI', g.LoiCuoi = 'Quá hạn gửi'
                WHERE g.Kenh = 'EMAIL' AND g.TrangThai = 'CHO_GUI' AND t.ThoiGianTao < ?""",
                dongHo.bayGio().minusHours(HAN_GUI_GIO));
    }

    private void guiMotLuot() {
        List<Map<String, Object>> ds = tv.ds("""
                SELECT g.MaGui, g.SoLanThu, t.TieuDe, t.NoiDung, tk.Email FROM GuiThongBao g
                JOIN ThongBao t ON t.MaTB = g.MaTB
                LEFT JOIN TaiKhoan tk ON tk.MaTK = t.MaTKNhan
                WHERE g.Kenh = 'EMAIL' AND g.TrangThai = 'CHO_GUI' AND (? = FALSE OR tk.GoogleId IS NOT NULL)
                ORDER BY EXISTS (SELECT 1 FROM GuiThongBao p WHERE p.MaTB = g.MaTB AND p.Kenh = 'PUSH'), g.MaGui
                LIMIT ?""", chiGuiTaiKhoanGoogle, SO_THU_MOI_LUOT);
        if (ds.isEmpty()) {
            return;
        }
        String tenPhongKham = tv.giaTri("SELECT TenPhongKham FROM ThongTinPhongKham WHERE Id = 1");
        for (Map<String, Object> r : ds) {
            Long maGui = ((Number) r.get("MaGui")).longValue();
            String den = (String) r.get("Email");
            if (den == null || den.isBlank()) {
                capNhat("UPDATE GuiThongBao SET TrangThai = 'THAT_BAI', LoiCuoi = ? WHERE MaGui = ?",
                        "Tài khoản không có email", maGui);
                continue;
            }
            try {
                mail.send(taoThu(tenPhongKham, den.strip(), (String) r.get("TieuDe"), (String) r.get("NoiDung")));
                capNhat("""
                        UPDATE GuiThongBao SET TrangThai = 'DA_GUI', SoLanThu = SoLanThu + 1, LoiCuoi = NULL,
                        ThoiDiemGui = ? WHERE MaGui = ?""", dongHo.bayGio(), maGui);
            } catch (MailException | MessagingException e) {
                ghiLoi(maGui, ((Number) r.get("SoLanThu")).intValue() + 1, e);
                return;                                     // thường do máy chủ SMTP: để lượt sau thử tiếp
            }
        }
    }

    /** Mỗi lần ghi một transaction ngắn: không giữ transaction trong lúc chờ máy chủ SMTP. */
    private void capNhat(String sql, Object... thamSo) {
        tx.executeWithoutResult(s -> tv.capNhat(sql, thamSo));
    }

    private MimeMessage taoThu(String tenPhongKham, String den, String tieuDe, String noiDung)
            throws MessagingException {
        MimeMessage thu = mail.createMimeMessage();
        MimeMessageHelper h = new MimeMessageHelper(thu, StandardCharsets.UTF_8.name());
        try {
            h.setFrom(new InternetAddress(guiTu, tenPhongKham == null ? guiTu : tenPhongKham, StandardCharsets.UTF_8.name()));
        } catch (UnsupportedEncodingException e) {
            h.setFrom(guiTu);
        }
        if (chuyenHuong.isBlank() || chiGuiTaiKhoanGoogle) {
            h.setTo(den);
            h.setSubject(tieuDe);
        } else {
            h.setTo(chuyenHuong);
            h.setSubject("[gửi cho " + den + "] " + tieuDe);
        }
        h.setText(noiDung == null ? "" : noiDung);
        return thu;
    }

    private void ghiLoi(Long maGui, int soLanThu, Exception e) {
        String loi = String.valueOf(e.getMessage());
        log.warn("Gửi email {} lỗi (lần {}): {}", maGui, soLanThu, loi);
        capNhat("UPDATE GuiThongBao SET SoLanThu = ?, TrangThai = ?, LoiCuoi = ? WHERE MaGui = ?",
                soLanThu, soLanThu >= SO_LAN_THU_TOI_DA ? "THAT_BAI" : "CHO_GUI",
                loi.length() > DO_DAI_LOI ? loi.substring(0, DO_DAI_LOI) : loi, maGui);
    }
}
