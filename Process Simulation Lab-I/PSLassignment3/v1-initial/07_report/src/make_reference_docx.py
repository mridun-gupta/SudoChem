#!/usr/bin/env python3
"""Build 07_report/src/reference.docx (pandoc style template): A4, 2.2 cm margins, Calibri 11 pt body, numbered-free
headings (numbers are written in the text), compact 8.5 pt table text, bordered tables, footer with page number."""
import os, subprocess
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

S = os.path.dirname(os.path.abspath(__file__)); ref = os.path.join(S, "reference.docx")
subprocess.run(["pandoc", "-o", ref, "--print-default-data-file", "reference.docx"], check=True)
d = Document(ref)
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for a in ("left_margin", "right_margin"): setattr(sec, a, Cm(2.2))
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
st = d.styles
DARK = RGBColor(0x1F, 0x3A, 0x5F)


def font(style, size, bold=None, color=None, name="Calibri", italic=None):
    s = next(x for x in st if x.name == style); s.font.name = name; s.font.size = Pt(size)
    rpr = s.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(k), name)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
    if bold is not None: s.font.bold = bold
    if italic is not None: s.font.italic = italic
    if color is not None: s.font.color.rgb = color
    return s


for name in ("Normal", "Body Text", "First Paragraph"):
    s = font(name, 11); s.paragraph_format.space_after = Pt(6); s.paragraph_format.line_spacing = 1.12
for name, size, before in (("Heading 1", 16, 18), ("Heading 2", 13, 12), ("Heading 3", 11.5, 10), ("Heading 4", 11, 8)):
    s = font(name, size, bold=True, color=DARK); s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(6); s.paragraph_format.keep_with_next = True
s = font("Heading 1", 16, bold=True, color=DARK); s.paragraph_format.page_break_before = True
font("Title", 22, bold=True, color=DARK); font("Subtitle", 13, color=DARK)
for name in ("Compact",):
    s = font(name, 8.5); s.paragraph_format.space_after = Pt(1); s.paragraph_format.space_before = Pt(1); s.paragraph_format.line_spacing = 1.0
for name in ("Image Caption", "Table Caption", "Caption"):
    try:
        s = font(name, 9.5, italic=False, bold=False, color=DARK); s.paragraph_format.space_after = Pt(10)
    except (KeyError, StopIteration):
        pass
# bordered table style "Table"
tbl = next(x for x in st if x.name == "Table").element
tblPr = tbl.find(qn("w:tblPr"))
if tblPr is None: tblPr = OxmlElement("w:tblPr"); tbl.append(tblPr)
for old in tblPr.findall(qn("w:tblBorders")): tblPr.remove(old)
b = OxmlElement("w:tblBorders")
for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
    e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "9AA5B1"); b.append(e)
tblPr.append(b)
for old in tblPr.findall(qn("w:tblCellMar")): tblPr.remove(old)
cm = OxmlElement("w:tblCellMar")
for edge, v in (("left", "70"), ("right", "70")):
    e = OxmlElement(f"w:{edge}"); e.set(qn("w:w"), v); e.set(qn("w:type"), "dxa"); cm.append(e)
tblPr.append(cm)
# footer: "ENERGY-025 report — page N"
p = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
p.text = ""; r = p.add_run("ENERGY-025 — CSP thermal storage: storage vessel and pressure drop — preliminary academic design — page "); r.font.size = Pt(8)
r2 = p.add_run(); r2.font.size = Pt(8)
for t, txt in (("begin", None), (None, " PAGE "), ("end", None)):
    if t:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), t); r2._r.append(fc)
    else:
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r2._r.append(it)
d.save(ref)
print("reference.docx written")
