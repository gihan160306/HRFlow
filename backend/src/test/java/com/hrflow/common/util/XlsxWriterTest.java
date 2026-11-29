package com.hrflow.common.util;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

import org.junit.jupiter.api.Test;

class XlsxWriterTest {

    @Test
    void columnNames() {
        assertEquals("A", XlsxWriter.columnName(0));
        assertEquals("Z", XlsxWriter.columnName(25));
        assertEquals("AA", XlsxWriter.columnName(26));
        assertEquals("AM", XlsxWriter.columnName(38));
    }

    @Test
    void producesValidPackageWithEscapedVietnameseText() throws Exception {
        XlsxWriter wb = new XlsxWriter();
        XlsxWriter.Sheet s = wb.sheet("Bảng lương 10/2026");
        s.set(0, 0, "Nguyễn <Văn> & \"A\"", XlsxWriter.TEXT).set(0, 1, 1234567, XlsxWriter.MONEY)
                .formula(1, 1, "SUM(B1:B1)", 1234567, XlsxWriter.TOTAL_MONEY).merge(2, 0, 2, 3, XlsxWriter.TITLE).freeze(1, 1);
        byte[] bytes = wb.toBytes();
        assertEquals('P', bytes[0]);
        assertEquals('K', bytes[1]);
        boolean sheet = false;
        String sheetXml = "";
        try (ZipInputStream zin = new ZipInputStream(new ByteArrayInputStream(bytes), StandardCharsets.UTF_8)) {
            ZipEntry e;
            while ((e = zin.getNextEntry()) != null) {
                if (e.getName().equals("xl/worksheets/sheet1.xml")) {
                    sheet = true;
                    sheetXml = new String(zin.readAllBytes(), StandardCharsets.UTF_8);
                }
            }
        }
        assertTrue(sheet);
        assertTrue(sheetXml.contains("Nguyễn &lt;Văn&gt; &amp; &quot;A&quot;"));
        assertTrue(sheetXml.contains("<f>SUM(B1:B1)</f><v>1234567</v>"));
        assertTrue(sheetXml.contains("<mergeCell ref=\"A3:D3\"/>"));
    }
}
