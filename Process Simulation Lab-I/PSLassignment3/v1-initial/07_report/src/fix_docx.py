#!/usr/bin/env python3
"""Repair schema-order quirks in a pandoc-written DOCX so it validates against OOXML XSD (Word tolerance is not relied on)."""
import re, sys, zipfile, shutil, os
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
w = lambda t: f"{{{W}}}{t}"; m = lambda t: f"{{{M}}}{t}"

ORDER = {
    w("tblPr"): ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc",
                 "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"],
    w("tcPr"): ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection", "tcFitText",
                "vAlign", "hideMark"],
    w("pPr"): ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr", "suppressLineNumbers", "pBdr",
               "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN",
               "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
               "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"],
    w("style"): ["name", "aliases", "basedOn", "next", "link", "autoRedefine", "hidden", "uiPriority", "semiHidden", "unhideWhenUsed",
                 "qFormat", "locked", "personal", "personalCompose", "personalReply", "rsid", "pPr", "rPr", "tblPr", "trPr", "tcPr", "tblStylePr"],
    w("settings"): ["writeProtection", "view", "zoom", "removePersonalInformation", "removeDateAndTime", "doNotDisplayPageBoundaries",
                    "displayBackgroundShape", "printPostScriptOverText", "printFractionalCharacterWidth", "printFormsData",
                    "embedTrueTypeFonts", "embedSystemFonts", "saveSubsetFonts", "saveFormsData", "mirrorMargins", "alignBordersAndEdges",
                    "bordersDoNotSurroundHeader", "bordersDoNotSurroundFooter", "gutterAtTop", "hideSpellingErrors", "hideGrammaticalErrors",
                    "activeWritingStyle", "proofState", "formsDesign", "attachedTemplate", "linkStyles", "stylePaneFormatFilter",
                    "stylePaneSortMethod", "documentType", "mailMerge", "revisionView", "trackRevisions", "doNotTrackMoves",
                    "doNotTrackFormatting", "documentProtection", "autoFormatOverride", "styleLockTheme", "styleLockQFSet", "defaultTabStop", "autoHyphenation", "consecutiveHyphenLimit", "hyphenationZone",
                    "doNotHyphenateCaps", "showEnvelope", "summaryLength", "clickAndTypeStyle", "defaultTableStyle", "evenAndOddHeaders",
                    "bookFoldRevPrinting", "bookFoldPrinting", "bookFoldPrintingSheets", "drawingGridHorizontalSpacing",
                    "drawingGridVerticalSpacing", "displayHorizontalDrawingGridEvery", "displayVerticalDrawingGridEvery",
                    "doNotUseMarginsForDrawingGridOrigin", "drawingGridHorizontalOrigin", "drawingGridVerticalOrigin", "doNotShadeFormData",
                    "noPunctuationKerning", "characterSpacingControl", "printTwoOnOne", "strictFirstAndLastChars", "noLineBreaksAfter",
                    "noLineBreaksBefore", "savePreviewPicture", "doNotValidateAgainstSchema", "saveInvalidXml", "ignoreMixedContent",
                    "alwaysShowPlaceholderText", "doNotDemarcateInvalidXml", "saveXmlDataOnly", "useXSLTWhenSaving", "saveThroughXslt",
                    "showXMLTags", "alwaysMergeEmptyNamespace", "updateFields", "hdrShapeDefaults", "footnotePr", "endnotePr", "compat",
                    "docVars", "rsids", "mathPr", "attachedSchema", "themeFontLang", "clrSchemeMapping", "doNotIncludeSubdocsInStats",
                    "doNotAutoCompressPictures", "forceUpgrade", "captions", "readModeInkLockDown", "smartTagType", "schemaLibrary",
                    "shapeDefaults", "doNotEmbedSmartTags", "decimalSymbol", "listSeparator"],
    m("rPr"): ["lit", "nor", "scr", "sty", "brk", "aln"],
    m("dPr"): ["begChr", "sepChr", "endChr", "grow", "shp", "ctrlPr"],
}

def reorder(root):
    for tag, order in ORDER.items():
        ns = M if tag.startswith("{" + M) else W
        for el in root.iter(tag):
            kids = list(el)
            key = lambda c: order.index(etree.QName(c).localname) if ((etree.QName(c).namespace == ns or tag == w("settings")) and etree.QName(c).localname in order) else len(order)
            for c in kids: el.remove(c)
            for c in sorted(kids, key=key): el.append(c)

def fix(path):
    tmp = path + ".tmp"; zin = zipfile.ZipFile(path); zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        if item.filename.endswith("/"): continue
        data = zin.read(item.filename)
        if item.filename == "[Content_Types].xml":
            s = data.decode()
            if 'Extension="png"' not in s:
                s = s.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
            data = s.encode()
        elif item.filename in ("word/document.xml", "word/styles.xml", "word/numbering.xml", "word/settings.xml"):
            root = etree.fromstring(data)
            reorder(root)
            for el in root.iter(w("rPr")):                    # stray text inside element-only rPr
                el.text = None
                for c in el: c.tail = None
            for el in root.iter(m("rPr")):                    # m:nor and m:sty are alternatives
                if el.find(m("nor")) is not None:
                    for x in el.findall(m("sty")): el.remove(x)
            for el in root.iter(w("nsid")):
                v = el.get(w("val")); el.set(w("val"), v.rjust(8, "0")[-8:])
            for el in root.iter(w("pgMar")):
                for a in ("header", "footer", "gutter"):
                    if el.get(w(a)) is None: el.set(w(a), "708" if a != "gutter" else "0")
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        zout.writestr(item, data)
    zout.close(); zin.close(); shutil.move(tmp, path)

if __name__ == "__main__":
    fix(sys.argv[1])
