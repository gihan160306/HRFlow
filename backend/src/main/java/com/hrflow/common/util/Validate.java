package com.hrflow.common.util;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.regex.Pattern;

import com.hrflow.common.exception.BusinessException;

/** Kiểm tra định dạng dữ liệu đầu vào dùng chung (CCCD, SĐT, MST, kỳ tháng/năm, số tiền). */
public final class Validate {

    private static final Pattern NATIONAL_ID = Pattern.compile("^(\\d{9}|\\d{12})$");
    private static final Pattern PHONE = Pattern.compile("^(0|\\+84)\\d{9,10}$");
    /** MST 10 số, hoặc 13 số (viết liền hay dạng 10-3) — trùng quy tắc với frontend EmployeeRecordsPanel. */
    private static final Pattern TAX_CODE = Pattern.compile("^(\\d{10}|\\d{13}|\\d{10}-\\d{3})$");
    private static final Pattern BANK_ACCOUNT = Pattern.compile("^\\d{6,20}$");
    /** Giới hạn số tiền một khoản (100 tỷ VND) để tránh tràn cột numeric và nhập nhầm số. */
    public static final BigDecimal MAX_AMOUNT = new BigDecimal("100000000000");

    private Validate() {
    }

    private static boolean blank(String s) {
        return s == null || s.isBlank();
    }

    private static String compact(String s) {
        return s.replaceAll("[\\s.]", "");
    }

    public static void nationalId(String v) {
        if (!blank(v) && !NATIONAL_ID.matcher(v.trim()).matches()) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Số CCCD/CMND phải gồm 12 (hoặc 9) chữ số");
        }
    }

    public static void phone(String v) {
        if (!blank(v) && !PHONE.matcher(compact(v)).matches()) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Số điện thoại không hợp lệ (ví dụ 0901234567)");
        }
    }

    public static void taxCode(String v) {
        if (!blank(v) && !TAX_CODE.matcher(v.trim()).matches()) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Mã số thuế phải gồm 10 hoặc 13 chữ số");
        }
    }

    public static void bankAccount(String v) {
        if (!blank(v) && !BANK_ACCOUNT.matcher(compact(v)).matches()) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Số tài khoản ngân hàng chỉ gồm 6–20 chữ số");
        }
    }

    public static String normalizePhone(String v) {
        return blank(v) ? v : compact(v);
    }

    public static void month(int month) {
        if (month < 1 || month > 12) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Tháng phải từ 1 đến 12");
        }
    }

    /** Năm nghiệp vụ hợp lệ: từ 2000 đến năm hiện tại + 1. */
    public static void year(int year) {
        int now = Vn.today().getYear();
        if (year < 2000 || year > now + 1) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", "Năm phải từ 2000 đến " + (now + 1));
        }
    }

    public static void period(int year, int month) {
        year(year);
        month(month);
    }

    public static void amount(BigDecimal v, String label) {
        if (v != null && v.abs().compareTo(MAX_AMOUNT) > 0) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", label + " vượt quá giới hạn cho phép (100 tỷ VND)");
        }
    }

    public static void notAfterToday(LocalDate d, String label) {
        if (d != null && d.isAfter(Vn.today())) {
            throw BusinessException.unprocessable("VALIDATION_ERROR", label + " không được ở tương lai");
        }
    }
}
