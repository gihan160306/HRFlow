package com.hrflow.common.mail;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.Test;

class MailboxControllerTest {

    private static Map<String, Object> to(String... addresses) {
        return Map.of("To", java.util.Arrays.stream(addresses).map(a -> Map.of("Name", "", "Address", a)).toList());
    }

    @Test
    void matchesExactRecipientIgnoringCase() {
        assertTrue(MailboxController.sentTo(to("NV004@hnqmedia.com"), "nv004@hnqmedia.com"));
    }

    @Test
    void rejectsAddressThatOnlyContainsMine() {
        // Mailpit tìm "to:" theo chuỗi con: thư của nv0040 / anv004 không được lọt vào hộp thư của nv004.
        assertFalse(MailboxController.sentTo(to("nv0040@hnqmedia.com", "anv004@hnqmedia.com"), "nv004@hnqmedia.com"));
    }

    @Test
    void handlesMissingRecipients() {
        assertFalse(MailboxController.sentTo(Map.of(), "nv004@hnqmedia.com"));
        assertFalse(MailboxController.sentTo(Map.of("To", List.of("x")), "nv004@hnqmedia.com"));
        assertEquals("", MailboxController.address(null));
    }
}
