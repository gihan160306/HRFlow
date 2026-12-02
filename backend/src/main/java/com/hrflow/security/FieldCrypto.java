package com.hrflow.security;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Base64;

import javax.crypto.Cipher;
import javax.crypto.Mac;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Mã hóa dữ liệu nhạy cảm của nhân viên (CCCD, số tài khoản ngân hàng) khi lưu CSDL: AES-256-GCM.
 * IV được sinh xác định từ HMAC-SHA256(plaintext) (kiểu SIV): cùng một giá trị luôn ra cùng một bản mã nên ràng buộc UNIQUE
 * (không trùng CCCD) vẫn hoạt động; đổi lại ai có CSDL có thể biết hai bản ghi trùng giá trị (không đọc được giá trị).
 * Định dạng lưu: {@code enc:v1:<base64(iv || ciphertext || tag)>}. Giá trị cũ chưa mã hóa vẫn đọc được (tương thích) và được
 * mã hóa lại khi khởi động ({@code FieldEncryptionMigrator}).
 * Khóa: APP_DATA_KEY (Base64 của ≥ 32 byte ngẫu nhiên); nếu chưa đặt thì suy ra từ khóa JWT (nên đặt khóa riêng khi triển khai thật).
 */
@Component
public class FieldCrypto {

    public static final String PREFIX = "enc:v1:";
    private static final int IV_LEN = 12;
    private static final int TAG_BITS = 128;

    private final SecretKeySpec aesKey;
    private final SecretKeySpec macKey;

    public FieldCrypto(@Value("${app.data-key:}") String dataKey, @Value("${app.jwt.secret}") String jwtSecret) {
        byte[] master;
        if (dataKey != null && !dataKey.isBlank()) {
            master = Base64.getDecoder().decode(dataKey.trim());
            if (master.length < 32) {
                throw new IllegalStateException("APP_DATA_KEY phải là Base64 của ít nhất 32 byte");
            }
        } else {
            master = sha256(("hrflow-data-key|" + jwtSecret).getBytes(StandardCharsets.UTF_8));
        }
        this.aesKey = new SecretKeySpec(sha256(concat("aes".getBytes(StandardCharsets.UTF_8), master)), "AES");
        this.macKey = new SecretKeySpec(sha256(concat("mac".getBytes(StandardCharsets.UTF_8), master)), "HmacSHA256");
    }

    public boolean isEncrypted(String v) {
        return v != null && v.startsWith(PREFIX);
    }

    /** Mã hóa; null/rỗng giữ nguyên; đã mã hóa thì không mã hóa lại. */
    public String encrypt(String plain) {
        if (plain == null || plain.isEmpty() || isEncrypted(plain)) {
            return plain;
        }
        try {
            byte[] data = plain.getBytes(StandardCharsets.UTF_8);
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(macKey);
            byte[] iv = Arrays.copyOf(mac.doFinal(data), IV_LEN);
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.ENCRYPT_MODE, aesKey, new GCMParameterSpec(TAG_BITS, iv));
            byte[] ct = c.doFinal(data);
            return PREFIX + Base64.getEncoder().withoutPadding().encodeToString(concat(iv, ct));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("Không mã hóa được dữ liệu", ex);
        }
    }

    /** Giải mã; giá trị chưa mã hóa (dữ liệu cũ) được trả nguyên. */
    public String decrypt(String stored) {
        if (!isEncrypted(stored)) {
            return stored;
        }
        try {
            byte[] all = Base64.getDecoder().decode(stored.substring(PREFIX.length()));
            byte[] iv = Arrays.copyOfRange(all, 0, IV_LEN);
            byte[] ct = Arrays.copyOfRange(all, IV_LEN, all.length);
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.DECRYPT_MODE, aesKey, new GCMParameterSpec(TAG_BITS, iv));
            return new String(c.doFinal(ct), StandardCharsets.UTF_8);
        } catch (GeneralSecurityException | IllegalArgumentException ex) {
            throw new IllegalStateException("Không giải mã được dữ liệu (sai khóa APP_DATA_KEY hoặc dữ liệu hỏng)", ex);
        }
    }

    private static byte[] sha256(byte[] in) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(in);
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static byte[] concat(byte[] a, byte[] b) {
        byte[] out = Arrays.copyOf(a, a.length + b.length);
        System.arraycopy(b, 0, out, a.length, b.length);
        return out;
    }
}
