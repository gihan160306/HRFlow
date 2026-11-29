package com.hrflow.common.util;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * Bộ ghi file Excel (.xlsx, OOXML) tối giản, không phụ thuộc thư viện ngoài: một hoặc nhiều sheet, ô gộp, độ rộng cột,
 * cố định dòng/cột tiêu đề, định dạng số/viền/màu và công thức có giá trị hiển thị sẵn.
 * Chuỗi ghi dạng inline nên mở được bằng Excel, LibreOffice, Google Sheets.
 */
public final class XlsxWriter {

    /** Kiểu ô dựng sẵn (chỉ số trong styles.xml). */
    public static final int DEFAULT = 0, TITLE = 1, SUBTITLE = 2, HEADER = 3, TEXT = 4, MONEY = 5, TOTAL_LABEL = 6,
            TOTAL_MONEY = 7, CENTER = 8, DECIMAL = 9, NOTE = 10, SIGN = 11, COMPANY = 12, GROUP_HEADER = 13,
            TEXT_WRAP = 14, SIGN_NOTE = 15;

    private record Cell(Object value, int style, boolean formula, Object cached) {
    }

    public static final class Sheet {
        private final String name;
        private final TreeMap<Integer, TreeMap<Integer, Cell>> rows = new TreeMap<>();
        private final List<int[]> merges = new ArrayList<>();
        private final TreeMap<Integer, Double> widths = new TreeMap<>();
        private final TreeMap<Integer, Double> heights = new TreeMap<>();
        private int freezeRows;
        private int freezeCols;
        private boolean landscape = true;

        private Sheet(String name) {
            this.name = name;
        }

        /** Ghi giá trị (String, Number, null) tại dòng/cột (bắt đầu từ 0). */
        public Sheet set(int row, int col, Object value, int style) {
            rows.computeIfAbsent(row, r -> new TreeMap<>()).put(col, new Cell(value, style, false, null));
            return this;
        }

        /** Công thức Excel (không có dấu "="), kèm giá trị tính sẵn để các trình xem không tính lại vẫn hiển thị đúng. */
        public Sheet formula(int row, int col, String formula, Object cachedValue, int style) {
            rows.computeIfAbsent(row, r -> new TreeMap<>()).put(col, new Cell(formula, style, true, cachedValue));
            return this;
        }

        /** Gộp ô; các ô còn lại trong vùng gộp được tô cùng kiểu để viền hiển thị đủ. */
        public Sheet merge(int r1, int c1, int r2, int c2, int style) {
            merges.add(new int[] {r1, c1, r2, c2});
            for (int r = r1; r <= r2; r++) {
                for (int c = c1; c <= c2; c++) {
                    if (r != r1 || c != c1) {
                        rows.computeIfAbsent(r, x -> new TreeMap<>()).putIfAbsent(c, new Cell(null, style, false, null));
                    }
                }
            }
            return this;
        }

        public Sheet width(int col, double chars) {
            widths.put(col, chars);
            return this;
        }

        public Sheet height(int row, double points) {
            heights.put(row, points);
            return this;
        }

        public Sheet freeze(int rows, int cols) {
            this.freezeRows = rows;
            this.freezeCols = cols;
            return this;
        }

        public Sheet portrait() {
            this.landscape = false;
            return this;
        }
    }

    private final List<Sheet> sheets = new ArrayList<>();

    public Sheet sheet(String name) {
        Sheet s = new Sheet(name.replaceAll("[\\\\/?*\\[\\]:]", " ").trim());
        sheets.add(s);
        return s;
    }

    public static String columnName(int col) {
        StringBuilder sb = new StringBuilder();
        int n = col + 1;
        while (n > 0) {
            int rem = (n - 1) % 26;
            sb.insert(0, (char) ('A' + rem));
            n = (n - 1) / 26;
        }
        return sb.toString();
    }

    private static String esc(String s) {
        StringBuilder sb = new StringBuilder(s.length() + 8);
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '&' -> sb.append("&amp;");
                case '<' -> sb.append("&lt;");
                case '>' -> sb.append("&gt;");
                case '"' -> sb.append("&quot;");
                default -> {
                    if (c >= 0x20 || c == '\t' || c == '\n' || c == '\r') {
                        sb.append(c);
                    }
                }
            }
        }
        return sb.toString();
    }

    private static String num(Object v) {
        return v instanceof BigDecimal b ? b.toPlainString() : String.valueOf(v);
    }

    public byte[] toBytes() {
        try (ByteArrayOutputStream bos = new ByteArrayOutputStream(); ZipOutputStream zip = new ZipOutputStream(bos, StandardCharsets.UTF_8)) {
            put(zip, "[Content_Types].xml", contentTypes());
            put(zip, "_rels/.rels", """
                    <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
                    <Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
                    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
                    </Relationships>""");
            put(zip, "xl/workbook.xml", workbook());
            put(zip, "xl/_rels/workbook.xml.rels", workbookRels());
            put(zip, "xl/styles.xml", styles());
            for (int i = 0; i < sheets.size(); i++) {
                put(zip, "xl/worksheets/sheet" + (i + 1) + ".xml", sheetXml(sheets.get(i)));
            }
            zip.finish();
            return bos.toByteArray();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static void put(ZipOutputStream zip, String name, String content) throws IOException {
        zip.putNextEntry(new ZipEntry(name));
        zip.write(content.getBytes(StandardCharsets.UTF_8));
        zip.closeEntry();
    }

    private String contentTypes() {
        StringBuilder sb = new StringBuilder("""
                <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
                <Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
                <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
                <Default Extension="xml" ContentType="application/xml"/>
                <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
                <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
                """);
        for (int i = 1; i <= sheets.size(); i++) {
            sb.append("<Override PartName=\"/xl/worksheets/sheet").append(i)
                    .append(".xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/>\n");
        }
        return sb.append("</Types>").toString();
    }

    private String workbook() {
        StringBuilder sb = new StringBuilder("""
                <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
                <workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
                <bookViews><workbookView/></bookViews><sheets>
                """);
        for (int i = 0; i < sheets.size(); i++) {
            sb.append("<sheet name=\"").append(esc(sheets.get(i).name)).append("\" sheetId=\"").append(i + 1)
                    .append("\" r:id=\"rId").append(i + 1).append("\"/>\n");
        }
        return sb.append("</sheets><calcPr fullCalcOnLoad=\"1\"/></workbook>").toString();
    }

    private String workbookRels() {
        StringBuilder sb = new StringBuilder("""
                <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
                <Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
                """);
        for (int i = 1; i <= sheets.size(); i++) {
            sb.append("<Relationship Id=\"rId").append(i)
                    .append("\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet")
                    .append(i).append(".xml\"/>\n");
        }
        sb.append("<Relationship Id=\"rId").append(sheets.size() + 1)
                .append("\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/>\n");
        return sb.append("</Relationships>").toString();
    }

    /**
     * Phông: 0 thường, 1 đậm, 2 đậm cỡ 16, 3 nghiêng, 4 đậm cỡ 12 (tên công ty).
     * Nền: 0 none, 1 gray125 (bắt buộc), 2 xám tiêu đề, 3 vàng nhạt tổng, 4 xanh nhạt nhóm cột.
     * Viền: 0 không, 1 mảnh bốn cạnh.
     * Định dạng số: 164 = #,##0 ; 165 = #,##0.00.
     */
    private static String styles() {
        return """
                <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
                <styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
                <numFmts count="2"><numFmt numFmtId="164" formatCode="#,##0;[Red]\\-#,##0;&quot;-&quot;"/><numFmt numFmtId="165" formatCode="#,##0.00"/></numFmts>
                <fonts count="5">
                <font><sz val="11"/><name val="Calibri"/></font>
                <font><b/><sz val="11"/><name val="Calibri"/></font>
                <font><b/><sz val="16"/><color rgb="FF1F3864"/><name val="Calibri"/></font>
                <font><i/><sz val="11"/><color rgb="FF404040"/><name val="Calibri"/></font>
                <font><b/><sz val="12"/><name val="Calibri"/></font>
                </fonts>
                <fills count="5">
                <fill><patternFill patternType="none"/></fill>
                <fill><patternFill patternType="gray125"/></fill>
                <fill><patternFill patternType="solid"><fgColor rgb="FFD9D9D9"/><bgColor indexed="64"/></patternFill></fill>
                <fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/><bgColor indexed="64"/></patternFill></fill>
                <fill><patternFill patternType="solid"><fgColor rgb="FFDDEBF7"/><bgColor indexed="64"/></patternFill></fill>
                </fills>
                <borders count="2">
                <border><left/><right/><top/><bottom/><diagonal/></border>
                <border><left style="thin"><color rgb="FF808080"/></left><right style="thin"><color rgb="FF808080"/></right><top style="thin"><color rgb="FF808080"/></top><bottom style="thin"><color rgb="FF808080"/></bottom><diagonal/></border>
                </borders>
                <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
                <cellXfs count="16">
                <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
                <xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
                <xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
                <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
                <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
                <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
                <xf numFmtId="0" fontId="1" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
                <xf numFmtId="164" fontId="1" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
                <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
                <xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="center"/></xf>
                <xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="left" vertical="top" wrapText="0"/></xf>
                <xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
                <xf numFmtId="0" fontId="4" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="left" vertical="center"/></xf>
                <xf numFmtId="0" fontId="1" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
                <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
                <xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
                </cellXfs>
                <cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
                </styleSheet>""";
    }

    private static String sheetXml(Sheet s) {
        StringBuilder sb = new StringBuilder(64 * 1024);
        sb.append("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>\n")
                .append("<worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">");
        sb.append("<sheetPr><pageSetUpPr fitToPage=\"1\"/></sheetPr>");
        sb.append("<sheetViews><sheetView workbookViewId=\"0\" showGridLines=\"0\"");
        sb.append(">");
        if (s.freezeRows > 0 || s.freezeCols > 0) {
            sb.append("<pane");
            if (s.freezeCols > 0) {
                sb.append(" xSplit=\"").append(s.freezeCols).append('"');
            }
            if (s.freezeRows > 0) {
                sb.append(" ySplit=\"").append(s.freezeRows).append('"');
            }
            sb.append(" topLeftCell=\"").append(columnName(s.freezeCols)).append(s.freezeRows + 1).append("\" activePane=\"")
                    .append(s.freezeRows > 0 && s.freezeCols > 0 ? "bottomRight" : s.freezeRows > 0 ? "bottomLeft" : "topRight")
                    .append("\" state=\"frozen\"/>");
        }
        sb.append("</sheetView></sheetViews><sheetFormatPr defaultRowHeight=\"18\"/>");
        if (!s.widths.isEmpty()) {
            sb.append("<cols>");
            for (Map.Entry<Integer, Double> e : s.widths.entrySet()) {
                sb.append("<col min=\"").append(e.getKey() + 1).append("\" max=\"").append(e.getKey() + 1).append("\" width=\"")
                        .append(e.getValue()).append("\" customWidth=\"1\"/>");
            }
            sb.append("</cols>");
        }
        sb.append("<sheetData>");
        for (Map.Entry<Integer, TreeMap<Integer, Cell>> row : s.rows.entrySet()) {
            int r = row.getKey();
            sb.append("<row r=\"").append(r + 1).append('"');
            Double h = s.heights.get(r);
            if (h != null) {
                sb.append(" ht=\"").append(h).append("\" customHeight=\"1\"");
            }
            sb.append('>');
            for (Map.Entry<Integer, Cell> ce : row.getValue().entrySet()) {
                Cell c = ce.getValue();
                String ref = columnName(ce.getKey()) + (r + 1);
                sb.append("<c r=\"").append(ref).append("\" s=\"").append(c.style()).append('"');
                if (c.formula()) {
                    sb.append("><f>").append(esc(String.valueOf(c.value()))).append("</f>");
                    if (c.cached() != null) {
                        sb.append("<v>").append(num(c.cached())).append("</v>");
                    }
                    sb.append("</c>");
                } else if (c.value() == null) {
                    sb.append("/>");
                } else if (c.value() instanceof Number) {
                    sb.append("><v>").append(num(c.value())).append("</v></c>");
                } else {
                    sb.append(" t=\"inlineStr\"><is><t xml:space=\"preserve\">").append(esc(String.valueOf(c.value()))).append("</t></is></c>");
                }
            }
            sb.append("</row>");
        }
        sb.append("</sheetData>");
        if (!s.merges.isEmpty()) {
            sb.append("<mergeCells count=\"").append(s.merges.size()).append("\">");
            for (int[] m : s.merges) {
                sb.append("<mergeCell ref=\"").append(columnName(m[1])).append(m[0] + 1).append(':').append(columnName(m[3])).append(m[2] + 1)
                        .append("\"/>");
            }
            sb.append("</mergeCells>");
        }
        sb.append("<pageMargins left=\"0.4\" right=\"0.4\" top=\"0.5\" bottom=\"0.5\" header=\"0.3\" footer=\"0.3\"/>");
        sb.append("<pageSetup paperSize=\"9\" orientation=\"").append(s.landscape ? "landscape" : "portrait")
                .append("\" fitToWidth=\"1\" fitToHeight=\"0\"/>");
        return sb.append("</worksheet>").toString();
    }
}
