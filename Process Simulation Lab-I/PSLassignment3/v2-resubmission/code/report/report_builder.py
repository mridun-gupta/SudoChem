"""report_builder.py - engineering design report in the CPS-60 / ENERGY-001 house format.

Pure python-docx (+ pandoc, optional, for native Word equations).
A4, Times New Roman 12 pt, navy 1F4E79 headings and table headers, banded rows,
coloured call-out boxes, numbered tables / figures / equations with bookmarks,
hyperlinked Contents, List of Figures and List of Tables with PAGEREF page numbers,
"Back to Contents" link under every chapter heading, running header with page number.

Inline markup in every text argument:
    **bold**   *italic*   x_{sub}   x^{sup}
Usage: see SKILL.md ("Report builder").
"""
import copy, re, shutil, subprocess, tempfile, os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY, GREY, LINK, BORDER, BAND = "1F4E79", "555F6B", "0563C1", "7F8C99", "EEF3F8"
BOX = {  # kind: (fill, border/label colour)
    "info": ("E8EEF4", "1F4E79"),     # DOCUMENT STATUS, WHAT WE ARE DOING, RECOMMENDATION, CALCULATION RULE
    "warn": ("FFF4E5", "B45F06"),     # KEY DATA GAPS, ENGINEERING NOTE, ASSUMED
    "result": ("E9F5EA", "2E7D32"),   # FINAL RESULT
    "fail": ("FDECEA", "B71C1C"),     # FAILED CHECK / UNVERIFIED
}
FONT = "Times New Roman"
_TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\})")


def _font(run, size=None, bold=None, italic=None, color=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), FONT)
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)
    return run


def rich(par, text, size=None, bold=False, italic=False, color=None):
    """Add text with inline markup to a paragraph."""
    for tok in _TOKEN.split(str(text)):
        if not tok:
            continue
        b, i, sub, sup, t = bold, italic, False, False, tok
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4: b, t = True, tok[2:-2]
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2: i, t = True, tok[1:-1]
        elif tok.startswith("_{"): sub, t = True, tok[2:-1]
        elif tok.startswith("^{"): sup, t = True, tok[2:-1]
        r = _font(par.add_run(t), size, b, i, color)
        if sub: r.font.subscript = True
        if sup: r.font.superscript = True
    return par


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _borders(tbl, spec):
    """spec: dict edge -> (val, size, colour)."""
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        val, sz, col = spec.get(edge, ("nil", 0, "auto"))
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), val)
        if val != "nil":
            e.set(qn("w:sz"), str(sz)); e.set(qn("w:color"), col)
        b.append(e)
    tblPr.append(b)


def _cell_margins(tbl, tb=50, lr=90):
    m = OxmlElement("w:tblCellMar")
    for edge, v in (("top", tb), ("left", lr), ("bottom", tb), ("right", lr)):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tbl._tbl.tblPr.append(m)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    for tag in ("w:cantSplit", "w:tblHeader"):
        trPr.append(OxmlElement(tag))


def _field(par, instr, cached="", size=None, color=None):
    def r(el):
        run = _font(par.add_run(), size, color=color); run._element.append(el); return run
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r(b)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; r(it)
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); r(s)
    _font(par.add_run(cached), size, color=color)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r(e)


def _hyperlink(par, anchor, text, size=11, bold=False):
    h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), anchor); h.set(qn("w:history"), "1")
    run = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), FONT)
    rpr.append(rf)
    if bold: rpr.append(OxmlElement("w:b"))
    c = OxmlElement("w:color"); c.set(qn("w:val"), LINK); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
    run.append(rpr); t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = text; run.append(t)
    h.append(run); par._p.append(h)


class Report:
    def __init__(self, project_id, title, header_status="Preliminary engineering design — not for construction"):
        self.pid, self.title = project_id, title
        self.doc = Document()
        self._bm = 1000
        self.chapter = ""          # "5" or "A" or "N"
        self.n = {"tab": 0, "fig": 0, "eq": 0}
        self.toc_entries, self.figs, self.tabs = [], [], []
        self._toc_anchor = None
        self.pandoc = shutil.which("pandoc")
        s = self.doc.sections[0]
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.3); s.top_margin, s.bottom_margin = Cm(2.6), Cm(2.2)
        st = self.doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
        for name, size in (("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12)):
            h = self.doc.styles[name]; h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True
            h.font.italic = False; h.font.color.rgb = RGBColor.from_string(NAVY)
            rpr = h.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), FONT)
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
            h.paragraph_format.space_before = Pt(12 if size > 12 else 8); h.paragraph_format.space_after = Pt(6)
        hdr = s.header
        p = hdr.paragraphs[0]; rich(p, f"{project_id} | {title.upper()}", 9.5, bold=True, color=NAVY)
        p2 = hdr.add_paragraph(); rich(p2, f"{header_status} | Page ", 9, color=GREY)
        _field(p2, "PAGE", "1", 9, GREY)
        pPr = p2._p.get_or_add_pPr(); bdr = OxmlElement("w:pBdr"); bot = OxmlElement("w:bottom")
        for k, v in (("val", "single"), ("sz", "6"), ("space", "4"), ("color", NAVY)): bot.set(qn(f"w:{k}"), v)
        bdr.append(bot); pPr.append(bdr)

    # ---------- primitives ----------
    def _bookmark(self, par, name):
        self._bm += 1
        s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(self._bm)); s.set(qn("w:name"), name)
        e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(self._bm))
        par._p.insert(1 if par._p.pPr is not None else 0, s); par._p.append(e)

    def para(self, text, align="justify", size=None, italic=False, color=None, after=6):
        p = self.doc.add_paragraph()
        p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                       "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
        p.paragraph_format.space_after = Pt(after)
        return rich(p, text, size, italic=italic, color=color)

    def bold_lead(self, lead, text):
        """Paragraph that starts with a bold lead-in, e.g. 'Boundary.' """
        p = self.para(""); rich(p, f"**{lead}** {text}"); return p

    def bullets(self, items):
        for it in items:
            p = self.doc.add_paragraph(style="List Bullet"); rich(p, it)

    def numbered(self, items):
        for it in items:
            p = self.doc.add_paragraph(style="List Number"); rich(p, it)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def h1(self, text, number=None, new_page=True, prefix=None):
        """Chapter heading. number: '5', 'A' (appendix) or None (front matter).
        Resets table/figure/equation counters; adds Contents entry + Back-to-Contents link."""
        brk = bool(new_page and self.doc.paragraphs)   # page_break_before on the heading: no blank page when the
        self.chapter = str(number) if number is not None else (prefix or "")
        self.n = {"tab": 0, "fig": 0, "eq": 0}
        label = f"{number}. {text}" if number is not None and not str(number).isalpha() else (
            f"Appendix {number}. {text}" if number is not None else text)
        p = self.doc.add_heading(level=1); rich(p, label, bold=True, color=NAVY)
        if brk:
            p.paragraph_format.page_break_before = True   # previous chapter ends exactly at the bottom of a page
        anchor = f"h_{len(self.toc_entries) + 1}"; self._bookmark(p, anchor)
        self.toc_entries.append((label, anchor))
        if self._toc_anchor is not None:
            b = self.doc.add_paragraph(); _hyperlink(b, "toc", "Back to Contents", 10)
        return p

    def h2(self, text):
        p = self.doc.add_heading(level=2); rich(p, text, bold=True, color=NAVY); return p

    def h3(self, text):
        p = self.doc.add_heading(level=3); rich(p, text, bold=True, color=NAVY); return p

    def _caption(self, kind, caption, source):
        if caption is None:                     # un-numbered (e.g. data tables inside the booklet)
            self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
            return None
        self.n[kind] += 1
        pre = self.chapter or "X"
        num = f"{pre}-{self.n[kind]}"
        word = "Table" if kind == "tab" else "Figure"
        anchor = f"{kind}_{pre}_{self.n[kind]}"
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(2)
        rich(p, f"{word} {num}. ", 11, bold=True, color=NAVY); rich(p, caption, 11, color=NAVY)
        self._bookmark(p, anchor)
        (self.tabs if kind == "tab" else self.figs).append((f"{word} {num}. {caption}", anchor))
        if source:
            s = self.doc.add_paragraph(); s.paragraph_format.space_after = Pt(10)
            rich(s, "Source / basis: ", 10, bold=True, italic=True, color=GREY); rich(s, source, 10, italic=True, color=GREY)
        return num

    def table(self, headers, rows, caption, source=None, widths=None, align=None, font=10.5):
        """headers: list[str]; rows: list[list]; widths in cm (sum <= 16.4); align: list of 'l','c','r'.
        caption=None gives an un-numbered table. Returns the number string, e.g. '8-1'."""
        ncol = len(headers)
        t = self.doc.add_table(rows=1 + len(rows), cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        _borders(t, {e: ("single", 4, BORDER) for e in ("top", "left", "bottom", "right", "insideH", "insideV")})
        _cell_margins(t)
        widths = widths or [16.4 / ncol] * ncol
        for j, wcm in enumerate(widths):
            t.columns[j].width = Cm(wcm)          # tblGrid: LibreOffice uses this, not the cell widths
        align = align or (["l"] + ["c"] * (ncol - 1))
        amap = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}
        for j, h in enumerate(headers):
            c = t.cell(0, j); c.width = Cm(widths[j]); _shade(c, NAVY)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            rich(p, h, 11, bold=True, color="FFFFFF")
        _repeat_header(t.rows[0])
        for i, row in enumerate(rows, start=1):
            for j, v in enumerate(row):
                c = t.cell(i, j); c.width = Cm(widths[j])
                if i % 2 == 0: _shade(c, BAND)
                p = c.paragraphs[0]; p.alignment = amap[align[j]]; p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                rich(p, "" if v is None else v, font)
        return self._caption("tab", caption, source)

    def kv_table(self, rows, caption, source=None, headers=("Item", "Value")):
        return self.table(list(headers), rows, caption, source, widths=[5.0, 11.4], align=["l", "l"])

    def figure(self, path, caption, source=None, width_cm=16.0):
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Cm(width_cm))
        return self._caption("fig", caption, source)

    def callout(self, label, text, kind="info"):
        """One-cell box: bold coloured LABEL then text. kind: info | warn | result | fail."""
        fill, col = BOX[kind]
        if self.doc.paragraphs and kind in ("warn", "info") and len(text) < 400:
            self.doc.paragraphs[-1].paragraph_format.keep_with_next = True   # a short note stays on the page of the text it explains
        t = self.doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _borders(t, {"top": ("single", 8, col), "left": ("single", 8, col),
                     "bottom": ("single", 2, col), "right": ("single", 2, col)})
        _cell_margins(t, 90, 140)
        c = t.cell(0, 0); c.width = Cm(16.4); t.columns[0].width = Cm(16.4); _shade(c, fill)
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
        rich(p, f"{label.upper()}  ", 11, bold=True, color=col); rich(p, text, 11)
        p.paragraph_format.keep_together = True
        trPr = t.rows[0]._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)  # box never splits over a page
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------- equations ----------
    def _omml(self, latex):
        if not self.pandoc:
            return None
        with tempfile.TemporaryDirectory() as d:
            md, out = os.path.join(d, "e.md"), os.path.join(d, "e.docx")
            open(md, "w").write(f"$${latex}$$\n")
            r = subprocess.run([self.pandoc, md, "-o", out], capture_output=True)
            if r.returncode != 0:
                return None
            body = Document(out).element.body
            m = body.find(".//" + qn("m:oMath"))
            return copy.deepcopy(m) if m is not None else None

    def equation(self, latex, label=None):
        """Display equation with number (chapter-n) at right. Returns the number, e.g. '6-3'.
        latex: one string, or a list of strings stacked as one numbered equation.
        Word/LibreOffice do NOT wrap equations: keep each line short (about 60 rendered characters)
        and give one relation per line. Falls back to italic plain text if pandoc is not available."""
        lines = [latex] if isinstance(latex, str) else list(latex)
        self.n["eq"] += 1
        num = label or f"{self.chapter or 'X'}-{self.n['eq']}"
        t = self.doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        _borders(t, {})
        c0, c1 = t.cell(0, 0), t.cell(0, 1); c0.width, c1.width = Cm(14.4), Cm(2.0)
        t.columns[0].width, t.columns[1].width = Cm(14.4), Cm(2.0)
        for k, ltx in enumerate(lines):
            p = c0.paragraphs[0] if k == 0 else c0.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(3)
            m = self._omml(ltx)
            if m is not None:
                p._p.append(m)
            else:
                rich(p, ltx, italic=True)
        for c in (c0, c1):
            c.vertical_alignment = 1  # centre
        q = c1.paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.RIGHT; rich(q, f"({num})")
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)  # keeps Word from merging adjacent tables
        return num

    def math_lines(self, latex_lines):
        """Un-numbered substitution lines (manual calculation booklet)."""
        for ltx in latex_lines:
            p = self.doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.space_after = Pt(3)
            m = self._omml(ltx)
            if m is not None: p._p.append(m)
            else: rich(p, ltx, italic=True)

    # ---------- front matter ----------
    def cover(self, kicker, title, subtitle, report_line, context_lines=(), status=None, gaps=None, note=None):
        for _ in range(3): self.doc.add_paragraph()
        self.para(f"**{kicker.upper()}**", "center", 14, color=GREY)
        self.para(f"**{title.upper()}**", "center", 26, color=NAVY, after=12)
        self.para(subtitle, "center", 15, after=14)
        self.para(f"**{report_line.upper()}**", "center", 13, color=NAVY, after=10)
        for line in context_lines: self.para(line, "center", 12)
        self.doc.add_paragraph()
        if status: self.callout("Document status", status, "info")
        if gaps: self.callout("Key data gaps", gaps, "warn")
        if note: self.para(note, "center", 11, italic=True, color=GREY)

    def doc_control(self, rows, source=None):
        self.page_break()
        p = self.doc.add_paragraph(); rich(p, "Document Control and Engineering Basis", 18, bold=True, color=NAVY)
        self.chapter = "DC"; self.n = {"tab": 0, "fig": 0, "eq": 0}
        self.table(["Control item", "Value"], [[f"**{a}**", b] for a, b in rows],
                   "Document control and scope status", source, widths=[5.0, 11.4], align=["l", "l"])

    def toc(self):
        """Call once where the Contents page should go (after the Executive Summary in the template)."""
        self.page_break()
        p = self.doc.add_paragraph(); rich(p, "Contents", 18, bold=True, color=NAVY); self._bookmark(p, "toc")
        n = self.doc.add_paragraph(); rich(n, "Select any blue entry to jump to the section. Every chapter starts with a "
                                           "\"Back to Contents\" link.", 10, italic=True, color=GREY)
        self._toc_anchor = self.doc.add_paragraph()   # filled at save()

    def _fill_toc(self):
        if self._toc_anchor is None:
            return
        anchor = self._toc_anchor._p

        def entry(text, bm, indent=0, bold=False, size=12):
            p = self.doc.add_paragraph()
            pPr = p._p.get_or_add_pPr(); tabs = OxmlElement("w:tabs"); tab = OxmlElement("w:tab")
            tab.set(qn("w:val"), "right"); tab.set(qn("w:leader"), "dot"); tab.set(qn("w:pos"), "9298")
            tabs.append(tab); pPr.append(tabs)
            p.paragraph_format.space_after = Pt(2); p.paragraph_format.left_indent = Cm(indent)
            _hyperlink(p, bm, text, size, bold); _font(p.add_run("\t"), size)
            _field(p, f"PAGEREF {bm} \\h", "", size)
            anchor.addprevious(p._p)

        def head(text):
            p = self.doc.add_paragraph(); p.paragraph_format.space_before = Pt(12)
            rich(p, text, 14, bold=True, color=NAVY); anchor.addprevious(p._p)

        for text, bm in self.toc_entries: entry(text, bm, bold=True)
        if self.figs:
            head("List of Figures")
            for text, bm in self.figs: entry(text, bm, 0.7, size=11)
        if self.tabs:
            head("List of Tables")
            for text, bm in self.tabs: entry(text, bm, 0.7, size=11)

    def save(self, path):
        self._fill_toc()
        # ask Word to refresh PAGEREF fields on open
        settings = self.doc.settings.element
        u = OxmlElement("w:updateFields"); u.set(qn("w:val"), "true"); settings.append(u)
        self.doc.save(str(path))
        return str(path)


def to_pdf(docx_path, outdir=None):
    """Convert with LibreOffice (headless); fields and page numbers are recomputed."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    outdir = outdir or os.path.dirname(os.path.abspath(docx_path))
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", outdir, str(docx_path)],
                   capture_output=True, timeout=300)
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")
    return pdf if os.path.exists(pdf) else None
