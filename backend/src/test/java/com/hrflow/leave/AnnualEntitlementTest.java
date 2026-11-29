package com.hrflow.leave;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.math.BigDecimal;
import java.time.LocalDate;

import org.junit.jupiter.api.Test;

/** Phép năm theo BLLĐ Điều 113, 114: 12 ngày, +1 ngày mỗi 5 năm thâm niên, vào làm trong năm tính theo tháng. */
class AnnualEntitlementTest {

    private static int days(String hire, int year) {
        BigDecimal v = LeaveService.annualEntitlement(LocalDate.parse(hire), year);
        return v.intValueExact();
    }

    @Test
    void fullYearUnderFiveYearsSeniority() {
        assertEquals(12, days("2023-03-01", 2026));
    }

    @Test
    void addsOneDayPerFiveYears() {
        assertEquals(13, days("2021-01-01", 2026));
        assertEquals(14, days("2015-06-01", 2026));
    }

    @Test
    void proratesByMonthsWhenHiredInYear() {
        assertEquals(2, days("2026-11-02", 2026));   // tháng 11 (vào trước ngày 16) + tháng 12
        assertEquals(1, days("2026-11-20", 2026));   // chỉ tháng 12
        assertEquals(12, days("2026-01-05", 2026));
    }

    @Test
    void noEntitlementBeforeHireYear() {
        assertEquals(0, days("2027-02-01", 2026));
    }
}
