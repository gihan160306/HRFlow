package com.hrflow.common.util;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.math.BigDecimal;

import org.junit.jupiter.api.Test;

import com.hrflow.common.exception.BusinessException;

class ValidateTest {

    @Test
    void nationalId() {
        assertDoesNotThrow(() -> Validate.nationalId("079198001234"));
        assertDoesNotThrow(() -> Validate.nationalId("123456789"));
        assertDoesNotThrow(() -> Validate.nationalId(null));
        assertThrows(BusinessException.class, () -> Validate.nationalId("abc"));
        assertThrows(BusinessException.class, () -> Validate.nationalId("12345"));
    }

    @Test
    void phone() {
        assertDoesNotThrow(() -> Validate.phone("0901234567"));
        assertDoesNotThrow(() -> Validate.phone("+84901234567"));
        assertDoesNotThrow(() -> Validate.phone("090 123 4567"));
        assertThrows(BusinessException.class, () -> Validate.phone("<script>"));
        assertThrows(BusinessException.class, () -> Validate.phone("abc-xyz"));
    }

    @Test
    void taxCode() {
        assertDoesNotThrow(() -> Validate.taxCode("8123456789"));
        assertDoesNotThrow(() -> Validate.taxCode("0101234567-001"));
        assertDoesNotThrow(() -> Validate.taxCode("0101234567001"));
        assertThrows(BusinessException.class, () -> Validate.taxCode("abc"));
        assertThrows(BusinessException.class, () -> Validate.taxCode("01012345670"));
        assertThrows(BusinessException.class, () -> Validate.taxCode("0101234567-01"));
    }

    @Test
    void periodAndAmount() {
        assertThrows(BusinessException.class, () -> Validate.month(13));
        assertThrows(BusinessException.class, () -> Validate.year(1900));
        assertDoesNotThrow(() -> Validate.amount(new BigDecimal("50000000"), "x"));
        assertThrows(BusinessException.class, () -> Validate.amount(new BigDecimal("1E15"), "x"));
    }
}
