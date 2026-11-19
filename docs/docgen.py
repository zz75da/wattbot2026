"""Shared Word-generation helpers (python-docx) for the WattBot documents."""
from __future__ import annotations

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Calibri"
MONO = "Consolas"


class Doc:
    def __init__(self, accent=(0x1F, 0x4E, 0x79), footer: str = ""):
        self.accent = RGBColor(*accent)
        self.accent_hex = "%02X%02X%02X" % accent
        self.zebra = "EAF1F8"
        self.d = Document()
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2)
        sec.top_margin = sec.bottom_margin = Cm(2)
        st = self.d.styles
        st["Normal"].font.name = FONT
        st["Normal"].font.size = Pt(10.5)
        st["Normal"].paragraph_format.space_after = Pt(6)
        for name, size in (("Title", 26), ("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
            s = st[name]
            s.font.name = FONT
            s.font.size = Pt(size)
            s.font.color.rgb = self.accent
            s.font.bold = True
            s.paragraph_format.keep_with_next = True
            s.paragraph_format.space_before = Pt(0 if name == "Title" else 14)
            s.paragraph_format.space_after = Pt(6)
        if footer:
            self._footer(footer)

    # ---- low level -------------------------------------------------------------------
    @staticmethod
    def shade(cell, fill):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    @staticmethod
    def _grid(t, widths):
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
            for row in t.rows:
                row.cells[i].width = Cm(w)
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        t._tbl.tblPr.append(layout)

    def _footer(self, text):
        p = self.d.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(f"{text}   |   Page ")
        r.font.size = Pt(8)
        for code in ("begin", None, "end"):
            run = p.add_run()
            run.font.size = Pt(8)
            if code is None:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = "PAGE"
            else:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), code)
            run._r.append(el)

    # ---- content ----------------------------------------------------------------------
    def title(self, text, subtitle=""):
        self.d.add_paragraph(text, style="Title")
        if subtitle:
            r = self.d.add_paragraph().add_run(subtitle)
            r.font.size = Pt(14)
            r.font.color.rgb = self.accent

    def h1(self, t):
        self.d.add_heading(t, level=1)

    def h2(self, t):
        self.d.add_heading(t, level=2)

    def h3(self, t):
        self.d.add_heading(t, level=3)

    def p(self, text, bold_lead: str = "", italic=False, size=None):
        para = self.d.add_paragraph()
        if bold_lead:
            para.add_run(bold_lead).bold = True
        r = para.add_run(text)
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        return para

    def bullets(self, items, style="List Bullet"):
        for it in items:
            para = self.d.add_paragraph(style=style)
            if isinstance(it, tuple):
                para.add_run(it[0]).bold = True
                para.add_run(it[1])
            else:
                para.add_run(it)

    def numbered(self, items):
        self.bullets(items, style="List Number")

    def table(self, headers, rows, widths, font=9, empty_rows=0):
        t = self.d.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        hdr = t.rows[0]
        trPr = hdr._tr.get_or_add_trPr()
        h = OxmlElement("w:tblHeader")
        h.set(qn("w:val"), "true")
        trPr.append(h)
        for i, txt in enumerate(headers):
            c = hdr.cells[i]
            c.text = ""
            r = c.paragraphs[0].add_run(txt)
            r.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            self.shade(c, self.accent_hex)
        data = list(rows) + [("",) * len(headers)] * empty_rows
        for n, row in enumerate(data):
            cells = t.add_row().cells
            for i, val in enumerate(row):
                cells[i].text = str(val)
                if n % 2 == 1:
                    self.shade(cells[i], self.zebra)
        self._grid(t, widths)
        for row in t.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.space_after = Pt(2)
                    for r in para.runs:
                        r.font.size = Pt(font)
        self.d.add_paragraph()

    def kv(self, pairs, widths=(5, 12)):
        t = self.d.add_table(rows=0, cols=2)
        t.style = "Table Grid"
        t.autofit = False
        for k, v in pairs:
            cells = t.add_row().cells
            cells[0].text, cells[1].text = k, v
            cells[0].paragraphs[0].runs[0].bold = True
            self.shade(cells[0], self.zebra)
        self._grid(t, widths)
        self.d.add_paragraph()

    def code(self, text, font=8.5):
        """Monospace block on a light grey background (one-cell table keeps it together)."""
        t = self.d.add_table(rows=1, cols=1)
        t.autofit = False
        cell = t.rows[0].cells[0]
        self.shade(cell, "F3F3F3")
        cell.text = ""
        lines = text.strip("\n").split("\n")
        para = cell.paragraphs[0]
        for i, line in enumerate(lines):
            r = para.add_run(line)
            r.font.name = MONO
            r._element.rPr.rFonts.set(qn("w:eastAsia"), MONO)
            r.font.size = Pt(font)
            if i < len(lines) - 1:
                r.add_break()
        para.paragraph_format.space_after = Pt(0)
        self._grid(t, (17,))
        self.d.add_paragraph()

    def callout(self, title, text, fill="FFF4CE"):
        t = self.d.add_table(rows=1, cols=1)
        t.autofit = False
        cell = t.rows[0].cells[0]
        self.shade(cell, fill)
        cell.text = ""
        para = cell.paragraphs[0]
        para.add_run(title + "  ").bold = True
        para.add_run(text)
        self._grid(t, (17,))
        self.d.add_paragraph()

    def toc(self):
        para = self.d.add_paragraph()
        r = para.add_run()
        for kind, text in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'),
                           ("separate", None), ("end", None)):
            if kind:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), kind)
                r._r.append(el)
                if kind == "separate":
                    t = OxmlElement("w:t")
                    t.text = "Right-click → Update Field to build the table of contents."
                    r._r.append(t)
            else:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = text
                r._r.append(el)
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        self.d.settings.element.append(upd)

    def page_break(self):
        self.d.add_page_break()

    def save(self, path):
        self.d.save(path)
        print("Saved", path)
