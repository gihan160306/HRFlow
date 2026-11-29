package com.hrflow.payroll;

import java.math.BigDecimal;
import java.sql.Date;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import com.hrflow.common.audit.AuditService;
import com.hrflow.common.exception.ResourceNotFoundException;
import com.hrflow.common.util.XlsxWriter;
import com.hrflow.common.util.XlsxWriter.Sheet;
import com.hrflow.security.PayrollAccess;

/**
 * Xuất bảng lương kỳ ra file Excel (.xlsx) đầy đủ các mục như bảng lương kế toán: thông tin nhân viên, công, thu nhập
 * (lương, từng loại phụ cấp, OT, hoa hồng/KPI, thưởng, điều chỉnh), bảo hiểm NLĐ, thuế TNCN (thu nhập chịu thuế, giảm trừ,
 * thu nhập tính thuế), khấu trừ, thực nhận, thực chi; dòng tổng cộng bằng công thức, sheet tổng hợp theo phòng ban và khối ký tên.
 */
@Service
public class PayrollExcelExporter {

    private static final DateTimeFormatter DMY = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final Map<String, String> PERIOD_STATUS = Map.of("DRAFT", "Đang chuẩn bị", "CALCULATED", "Đã tính lương",
            "APPROVED", "Đã duyệt", "LOCKED", "Đã khóa");

    private record Col(String group, String title, double width, Function<Map<String, Object>, Object> value, int style, boolean sum) {
    }

    private final JdbcTemplate jdbc;
    private final PayrollAccess access;
    private final AuditService audit;

    public PayrollExcelExporter(JdbcTemplate jdbc, PayrollAccess access, AuditService audit) {
        this.jdbc = jdbc;
        this.access = access;
        this.audit = audit;
    }

    public record Export(String fileName, byte[] content) {
    }

    private static BigDecimal n(Map<String, Object> r, String key) {
        Object v = r.get(key);
        return v == null ? BigDecimal.ZERO : new BigDecimal(String.valueOf(v));
    }

    private static Col money(String group, String title, String key) {
        return new Col(group, title, 15, r -> n(r, key), XlsxWriter.MONEY, true);
    }

    public Export export(long periodId) {
        access.require("VIEW", periodId);
        List<Map<String, Object>> periods = jdbc.queryForList("SELECT * FROM payroll_period WHERE id = ?", periodId);
        if (periods.isEmpty()) {
            throw new ResourceNotFoundException("Không tìm thấy kỳ lương");
        }
        Map<String, Object> p = periods.get(0);
        int year = ((Number) p.get("period_year")).intValue();
        int month = ((Number) p.get("period_month")).intValue();
        String status = String.valueOf(p.get("status"));

        List<Map<String, Object>> lines = jdbc.queryForList("""
                SELECT * FROM payroll_line WHERE period_id = ? ORDER BY department_name NULLS LAST, employee_code
                """, periodId);

        // Phụ cấp tách theo từng loại (theo thứ tự danh mục loại phụ cấp)
        Map<Long, Map<String, BigDecimal>> allowanceByLine = new LinkedHashMap<>();
        for (Map<String, Object> it : jdbc.queryForList("""
                SELECT li.line_id, li.code, li.amount FROM payroll_line_item li JOIN payroll_line l ON l.id = li.line_id
                WHERE l.period_id = ? AND li.category = 'ALLOWANCE'
                """, periodId)) {
            allowanceByLine.computeIfAbsent(((Number) it.get("line_id")).longValue(), k -> new LinkedHashMap<>())
                    .merge(String.valueOf(it.get("code")), n(it, "amount"), BigDecimal::add);
        }
        List<Map<String, Object>> allowanceTypes = jdbc.queryForList("""
                SELECT t.code, t.name FROM allowance_type t
                WHERE t.code IN (SELECT DISTINCT li.code FROM payroll_line_item li JOIN payroll_line l ON l.id = li.line_id
                                 WHERE l.period_id = ? AND li.category = 'ALLOWANCE') ORDER BY t.id
                """, periodId);

        List<Col> cols = new ArrayList<>();
        cols.add(new Col(null, "STT", 6, null, XlsxWriter.CENTER, false));
        cols.add(new Col(null, "Mã NV", 10, r -> r.get("employee_code"), XlsxWriter.CENTER, false));
        cols.add(new Col(null, "Họ và tên", 26, r -> r.get("employee_name"), XlsxWriter.TEXT, false));
        cols.add(new Col(null, "Phòng ban", 20, r -> r.get("department_name"), XlsxWriter.TEXT, false));
        cols.add(new Col(null, "Chức danh", 22, r -> r.get("job_title_name"), XlsxWriter.TEXT, false));
        cols.add(new Col("Công", "Giờ công chuẩn", 11, r -> n(r, "h_std"), XlsxWriter.DECIMAL, false));
        cols.add(new Col("Công", "Giờ hưởng lương", 11, r -> n(r, "h_paid"), XlsxWriter.DECIMAL, false));
        cols.add(money("Lương", "Lương cơ bản (HĐ)", "base_salary"));
        cols.add(money("Lương", "Lương theo công", "salary_attendance"));
        if (allowanceTypes.isEmpty()) {
            cols.add(money("Phụ cấp", "Tổng phụ cấp", "allowances"));
        } else {
            for (Map<String, Object> t : allowanceTypes) {
                String code = String.valueOf(t.get("code"));
                cols.add(new Col("Phụ cấp", String.valueOf(t.get("name")), 14,
                        r -> allowanceByLine.getOrDefault(((Number) r.get("id")).longValue(), Map.of()).getOrDefault(code, BigDecimal.ZERO),
                        XlsxWriter.MONEY, true));
            }
            cols.add(money("Phụ cấp", "Cộng phụ cấp", "allowances"));
        }
        cols.add(money("Thu nhập khác", "Làm thêm giờ (OT)", "ot_pay"));
        cols.add(money("Thu nhập khác", "Hoa hồng", "commission"));
        cols.add(money("Thu nhập khác", "Thưởng KPI", "kpi_bonus"));
        cols.add(money("Thu nhập khác", "Thưởng", "bonuses"));
        cols.add(money("Thu nhập khác", "Khoản bổ sung khác", "other_additions"));
        cols.add(money("Thu nhập khác", "Điều chỉnh tăng/giảm (Gross)", "gross_adjustment"));
        cols.add(money(null, "TỔNG THU NHẬP (GROSS)", "gross"));
        cols.add(money("Bảo hiểm NLĐ đóng", "BHXH (8%)", "bhxh"));
        cols.add(money("Bảo hiểm NLĐ đóng", "BHYT (1,5%)", "bhyt"));
        cols.add(money("Bảo hiểm NLĐ đóng", "BHTN (1%)", "bhtn"));
        cols.add(money("Bảo hiểm NLĐ đóng", "Cộng bảo hiểm", "insurance_total"));
        cols.add(money("Thuế TNCN", "Thu nhập chịu thuế", "taxable_income"));
        cols.add(new Col("Thuế TNCN", "Thu nhập miễn/không chịu thuế", 16,
                r -> n(r, "non_taxable_income").add(n(r, "exempt_income")), XlsxWriter.MONEY, true));
        cols.add(money("Thuế TNCN", "Giảm trừ gia cảnh", "family_relief"));
        cols.add(money("Thuế TNCN", "Thu nhập tính thuế", "assessable_income"));
        cols.add(money("Thuế TNCN", "Thuế TNCN phải nộp", "pit"));
        cols.add(money("Sau thuế", "Khấu trừ khác", "legal_deductions"));
        cols.add(money("Sau thuế", "Điều chỉnh sau thuế", "net_adjustment"));
        cols.add(money(null, "THỰC NHẬN (NET)", "net_entitlement"));
        cols.add(money("Chi trả", "Thu hồi tạm ứng", "advance_recovery"));
        cols.add(money("Chi trả", "Hoàn chi", "reimbursements"));
        cols.add(money(null, "THỰC CHI", "payable"));
        cols.add(new Col(null, "Trạng thái dòng", 14, r -> "OK".equals(r.get("status")) ? "Hợp lệ" : "Cần rà soát", XlsxWriter.CENTER, false));

        int last = cols.size() - 1;
        XlsxWriter wb = new XlsxWriter();
        Sheet s = wb.sheet("Bảng lương " + String.format("%02d-%d", month, year));

        s.set(0, 0, "CÔNG TY HNQ MEDIA", XlsxWriter.COMPANY);
        s.set(1, 0, "BẢNG LƯƠNG THÁNG " + String.format("%02d/%d", month, year), XlsxWriter.TITLE).merge(1, 0, 1, last, XlsxWriter.TITLE);
        s.height(1, 28);
        String payStatus = "PAID".equals(p.get("payment_status")) ? "Đã chi trả" : "Chưa chi trả";
        s.set(2, 0, "Kỳ công: " + ((Date) p.get("start_date")).toLocalDate().format(DMY) + " – "
                + ((Date) p.get("end_date")).toLocalDate().format(DMY) + "   •   Ngày chi trả dự kiến: "
                + ((Date) p.get("pay_date")).toLocalDate().format(DMY) + "   •   Trạng thái kỳ: "
                + PERIOD_STATUS.getOrDefault(status, status) + " / " + payStatus
                + (p.get("payment_ref") == null ? "" : "   •   Chứng từ: " + p.get("payment_ref")), XlsxWriter.SUBTITLE)
                .merge(2, 0, 2, last, XlsxWriter.SUBTITLE);
        boolean finalPeriod = "LOCKED".equals(status);
        s.set(3, 0, finalPeriod ? "Đơn vị tính: VNĐ   •   Số liệu đã khóa, dùng để chi trả và lưu trữ"
                : "BẢN THAM KHẢO – kỳ lương chưa được khóa, số liệu có thể thay đổi. Đơn vị tính: VNĐ", XlsxWriter.SUBTITLE)
                .merge(3, 0, 3, last, XlsxWriter.SUBTITLE);

        int h1 = 5;
        int h2 = 6;
        int first = 7;
        // Tiêu đề hai tầng: cột đơn gộp dọc, nhóm cột gộp ngang
        for (int c = 0; c < cols.size(); c++) {
            s.width(c, cols.get(c).width());
        }
        int c = 0;
        while (c < cols.size()) {
            Col col = cols.get(c);
            if (col.group() == null) {
                s.set(h1, c, col.title(), XlsxWriter.HEADER).merge(h1, c, h2, c, XlsxWriter.HEADER);
                c++;
            } else {
                int end = c;
                while (end + 1 < cols.size() && col.group().equals(cols.get(end + 1).group())) {
                    end++;
                }
                s.set(h1, c, col.group(), XlsxWriter.GROUP_HEADER);
                if (end > c) {
                    s.merge(h1, c, h1, end, XlsxWriter.GROUP_HEADER);
                }
                for (int k = c; k <= end; k++) {
                    s.set(h2, k, cols.get(k).title(), XlsxWriter.HEADER);
                }
                c = end + 1;
            }
        }
        s.height(h1, 24);
        s.height(h2, 48);

        BigDecimal[] totals = new BigDecimal[cols.size()];
        java.util.Arrays.fill(totals, BigDecimal.ZERO);
        int row = first;
        int stt = 1;
        for (Map<String, Object> line : lines) {
            for (int k = 0; k < cols.size(); k++) {
                Col col = cols.get(k);
                Object v = col.value() == null ? Integer.valueOf(stt) : col.value().apply(line);
                int style = col.style();
                if (v instanceof BigDecimal b && col.sum()) {
                    totals[k] = totals[k].add(b);
                }
                s.set(row, k, v, style);
            }
            row++;
            stt++;
        }
        int lastData = row - 1;
        // Dòng tổng cộng bằng công thức SUM (kèm giá trị tính sẵn)
        s.set(row, 0, "TỔNG CỘNG (" + lines.size() + " nhân viên)", XlsxWriter.TOTAL_LABEL).merge(row, 0, row, 4, XlsxWriter.TOTAL_LABEL);
        for (int k = 5; k < cols.size(); k++) {
            Col col = cols.get(k);
            if (col.sum() && !lines.isEmpty()) {
                String colName = XlsxWriter.columnName(k);
                s.formula(row, k, "SUM(" + colName + (first + 1) + ":" + colName + (lastData + 1) + ")", totals[k], XlsxWriter.TOTAL_MONEY);
            } else {
                s.set(row, k, null, XlsxWriter.TOTAL_LABEL);
            }
        }
        int totalRow = row;

        row += 2;
        s.set(row++, 0, "Ghi chú:", XlsxWriter.NOTE);
        s.set(row++, 0, "• Gross = lương theo công + phụ cấp + OT + hoa hồng/KPI + thưởng + khoản bổ sung + điều chỉnh. "
                + "Thu nhập tính thuế = Thu nhập chịu thuế − Bảo hiểm NLĐ − Giảm trừ gia cảnh.", XlsxWriter.NOTE);
        s.set(row++, 0, "• Thực nhận (Net) = Gross − Bảo hiểm NLĐ − Thuế TNCN − Khấu trừ khác ± Điều chỉnh sau thuế; "
                + "Thực chi = Thực nhận − Thu hồi tạm ứng + Hoàn chi.", XlsxWriter.NOTE);
        s.set(row++, 0, "• Phần bảo hiểm do doanh nghiệp đóng (BHXH, BHYT, BHTN, kinh phí công đoàn) không trừ vào lương nên không thể hiện trong bảng này.",
                XlsxWriter.NOTE);

        row += 1;
        int[][] signCols = {{1, Math.min(4, last)}, {Math.max(8, last / 2 - 2), Math.max(8, last / 2 - 2) + 4},
                {Math.max(last - 8, last / 2 + 4), Math.max(last - 4, last / 2 + 8)}};
        String[] who = {"NGƯỜI LẬP BẢNG", "KẾ TOÁN / ĐỐI SOÁT", "GIÁM ĐỐC DUYỆT"};
        for (int i = 0; i < 3; i++) {
            int a = signCols[i][0];
            int b = Math.min(signCols[i][1], last);
            s.set(row, a, who[i], XlsxWriter.SIGN).merge(row, a, row, b, XlsxWriter.SIGN);
            s.set(row + 1, a, "(Ký, ghi rõ họ tên)", XlsxWriter.SIGN_NOTE).merge(row + 1, a, row + 1, b, XlsxWriter.SIGN_NOTE);
        }
        s.freeze(first, 3);

        // ---- Sheet tổng hợp theo phòng ban ----
        Sheet d = wb.sheet("Tổng hợp phòng ban");
        d.set(0, 0, "TỔNG HỢP LƯƠNG THEO PHÒNG BAN – THÁNG " + String.format("%02d/%d", month, year), XlsxWriter.TITLE)
                .merge(0, 0, 0, 7, XlsxWriter.TITLE);
        d.height(0, 28);
        String[] heads = {"STT", "Phòng ban", "Số nhân viên", "Tổng Gross", "Bảo hiểm NLĐ", "Thuế TNCN", "Thực nhận (Net)", "Thực chi"};
        double[] widths = {6, 28, 13, 18, 18, 16, 18, 18};
        for (int i = 0; i < heads.length; i++) {
            d.set(2, i, heads[i], XlsxWriter.HEADER).width(i, widths[i]);
        }
        d.height(2, 30);
        List<Map<String, Object>> byDept = jdbc.queryForList("""
                SELECT COALESCE(department_name, '(Chưa có phòng ban)') AS dept, COUNT(*) AS cnt, SUM(gross) AS gross,
                       SUM(insurance_total) AS ins, SUM(pit) AS pit, SUM(net_entitlement) AS net, SUM(payable) AS pay
                FROM payroll_line WHERE period_id = ? GROUP BY 1 ORDER BY 1
                """, periodId);
        int dr = 3;
        int i = 1;
        BigDecimal[] dt = new BigDecimal[5];
        java.util.Arrays.fill(dt, BigDecimal.ZERO);
        long cnt = 0;
        for (Map<String, Object> r : byDept) {
            d.set(dr, 0, i++, XlsxWriter.CENTER).set(dr, 1, r.get("dept"), XlsxWriter.TEXT).set(dr, 2, r.get("cnt"), XlsxWriter.CENTER);
            String[] keys = {"gross", "ins", "pit", "net", "pay"};
            for (int k = 0; k < keys.length; k++) {
                BigDecimal v = n(r, keys[k]);
                dt[k] = dt[k].add(v);
                d.set(dr, 3 + k, v, XlsxWriter.MONEY);
            }
            cnt += ((Number) r.get("cnt")).longValue();
            dr++;
        }
        d.set(dr, 0, "TỔNG CỘNG", XlsxWriter.TOTAL_LABEL).merge(dr, 0, dr, 1, XlsxWriter.TOTAL_LABEL);
        if (!byDept.isEmpty()) {
            d.formula(dr, 2, "SUM(C4:C" + dr + ")", cnt, XlsxWriter.TOTAL_LABEL);
            for (int k = 0; k < 5; k++) {
                String cn = XlsxWriter.columnName(3 + k);
                d.formula(dr, 3 + k, "SUM(" + cn + "4:" + cn + dr + ")", dt[k], XlsxWriter.TOTAL_MONEY);
            }
        }
        d.freeze(3, 0);

        audit.success("EXPORT_PAYROLL", "payroll_period", periodId, null, null, Map.of("rows", lines.size(), "format", "xlsx"));
        String name = String.format("bang-luong-%d-%02d.xlsx", year, month);
        return new Export(name, wb.toBytes());
    }
}
