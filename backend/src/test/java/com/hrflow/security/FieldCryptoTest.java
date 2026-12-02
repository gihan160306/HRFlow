package com.hrflow.security;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class FieldCryptoTest {

    private static final String JWT = "c2VjdXJlX2hyZmxvd19qd3Rfc2VjcmV0X2tleV8yMDI2X2FudGlncmF2aXR5X2RlbW9faHI=";
    private final FieldCrypto crypto = new FieldCrypto("", JWT);

    @Test
    void roundTripAndNotPlaintext() {
        String enc = crypto.encrypt("079198001234");
        assertTrue(enc.startsWith(FieldCrypto.PREFIX));
        assertFalse(enc.contains("079198001234"));
        assertEquals("079198001234", crypto.decrypt(enc));
    }

    @Test
    void deterministicSoUniqueConstraintStillWorks() {
        assertEquals(crypto.encrypt("0123456789"), crypto.encrypt("0123456789"));
        assertNotEquals(crypto.encrypt("0123456789"), crypto.encrypt("0123456780"));
    }

    @Test
    void nullEmptyAndAlreadyEncryptedAreStable() {
        assertNull(crypto.encrypt(null));
        assertEquals("", crypto.encrypt(""));
        String enc = crypto.encrypt("12345678");
        assertEquals(enc, crypto.encrypt(enc));
    }

    @Test
    void legacyPlaintextIsReturnedAsIs() {
        assertEquals("079198001234", crypto.decrypt("079198001234"));
        assertNull(crypto.decrypt(null));
    }

    @Test
    void tamperedOrWrongKeyFails() {
        String enc = crypto.encrypt("079198001234");
        String tampered = enc.substring(0, enc.length() - 2) + (enc.endsWith("AA") ? "BB" : "AA");
        assertThrows(IllegalStateException.class, () -> crypto.decrypt(tampered));
        FieldCrypto other = new FieldCrypto("", JWT + "x");
        assertThrows(IllegalStateException.class, () -> other.decrypt(enc));
    }

    @Test
    void explicitDataKeyIsUsedAndMustBeLongEnough() {
        String key = java.util.Base64.getEncoder().encodeToString(new byte[32]);
        FieldCrypto a = new FieldCrypto(key, JWT);
        assertNotEquals(crypto.encrypt("1"), a.encrypt("1"));
        assertThrows(IllegalStateException.class, () -> new FieldCrypto(java.util.Base64.getEncoder().encodeToString(new byte[8]), JWT));
    }
}
