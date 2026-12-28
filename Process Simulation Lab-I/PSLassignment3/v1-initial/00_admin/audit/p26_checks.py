"""P26 — deliverables open-check, consistency audit and claims scan (logs in 00_admin/audit/).

1. deliverables_check.log : the 22 package items (assignment §26 ∪ Project Instructions §25); each file is
   opened with a format-specific reader (docx/xlsx/pptx via their libraries, pdf via pdfinfo/pdftotext,
   csv/json parsed, svg as XML, .m/.py/.md/.mmd/.dot read as UTF-8 text).
2. consistency_check.log  : tags, stream IDs, register counts, units and key numbers across report,
   engine outputs, datasheets, drawings, registers and the presentation.
3. claims_scan.log        : every hit for compliance/certification/endorsement/SIL/HAZOP/validated wording in
   the deliverable text, with the sentence, for review.
"""
import csv, json, re, subprocess, sys, zipfile, datetime as dt
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "00_admin" / "audit"
RUN = {"A": "05_matlab/outputs/20261125_122622_A_379e86d7", "B": "05_matlab/outputs/20261125_122808_B_ac4a08d5",
       "C": "05_matlab/outputs/20261125_123630_C_19f65f83", "D": "05_matlab/outputs/20261125_124447_D_71d347d0"}
REPORT_MD = (ROOT / "07_report/ENERGY025_Report.md").read_text(encoding="utf-8")


def open_file(p: Path):
    """Return (ok, detail). Opens the file with a reader for its format."""
    s = p.suffix.lower()
    try:
        if p.is_dir():
            n = sum(1 for _ in p.rglob("*") if _.is_file()); return n > 0, "%d files" % n
        if s == ".docx":
            import docx; d = docx.Document(str(p)); return True, "%d paragraphs, %d tables" % (len(d.paragraphs), len(d.tables))
        if s == ".xlsx":
            import openpyxl; wb = openpyxl.load_workbook(str(p)); return True, "%d sheets" % len(wb.sheetnames)
        if s == ".pptx":
            from pptx import Presentation; pr = Presentation(str(p)); return True, "%d slides" % len(pr.slides)
        if s == ".pdf":
            info = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True, timeout=60).stdout
            pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
            txt = subprocess.run(["pdftotext", "-l", "2", str(p), "-"], capture_output=True, text=True, timeout=60).stdout
            return pages > 0, "%d pages, text layer %s" % (pages, "yes" if txt.strip() else "NO (vector/graphics only)")
        if s == ".csv":
            rows = list(csv.reader(open(p, newline="", encoding="utf-8"))); return len(rows) >= 1, "%d rows%s" % (len(rows) - 1, " (header only)" if len(rows) == 1 else "")
        if s == ".json":
            json.load(open(p, encoding="utf-8")); return True, "valid JSON"
        if s == ".svg":
            ET.parse(str(p)); return True, "valid SVG/XML"
        if s in (".png", ".jpg"):
            from PIL import Image; im = Image.open(p); im.verify(); return True, "image %dx%d" % Image.open(p).size
        if s == ".zip":
            return zipfile.ZipFile(p).testzip() is None, "zip CRC ok"
        t = p.read_text(encoding="utf-8"); return len(t) > 0, "%d lines" % (t.count("\n") + 1)
    except Exception as e:  # noqa: BLE001
        return False, "ERROR %s: %s" % (type(e).__name__, str(e)[:120])


# (item no., deliverable, [paths], consistency-with-report note)
ITEMS = [
 (1, "Editable Word report and PDF", ["07_report/ENERGY025_Report.docx", "07_report/ENERGY025_Report.pdf"], "is the report; number_crosscheck.log 1283/0 mismatches"),
 (2, "MATLAB source code and project folder", ["05_matlab/START_HERE.m", "05_matlab/src", "05_matlab/tests", "05_matlab/config", "05_matlab/energy025_project.json"], "13 modules present (checked below); P23b suite 164/165 PASS"),
 (3, "Input data and property data", ["05_matlab/config", "05_matlab/data/tables", "05_matlab/data/manifest.csv", "02_data/processed", "02_data/raw", "02_data/Provenance_Manifest.md"], "tables SHA-256 in data/manifest.csv (checked below)"),
 (4, "README and reproducible run instructions", ["05_matlab/README.md", "06_tests/logs/P25_readme_check_20261125_140614.log"], "instructions re-executed in P25"),
 (5, "MATLAB GUI prototype", ["05_matlab/gui/energy025_app.m", "05_matlab/gui/+guictl", "05_matlab/gui/+ui", "05_matlab/gui/GUI_Manual_Test_Checklist.md"], "source only; never rendered (OI-84)"),
 (6, "Example input and output cases", ["06_tests/Benchmark_Cases/Case_A_inputs.json", "06_tests/Benchmark_Cases/expected_outputs.csv", "05_matlab/config/case_A.json", RUN["A"], RUN["B"], RUN["C"], RUN["D"]], "the report quotes these four runs"),
 (7, "Results tables and plots", [RUN["A"] + "/tables/kpi.csv", "07_report/figures", "07_report/figures/figure_sources.csv", "03_calcs/figures"], "every report figure has a source row in figure_sources.csv"),
 (8, "PFD", ["04_drawings/PFD_Base.svg", "04_drawings/PFD_Base.pdf", "04_drawings/PFD_Alt1.svg", "04_drawings/PFD_Alt2.svg", "04_drawings/PFD_Base.dot"], "stream IDs checked below"),
 (9, "P&ID-level sketch", ["04_drawings/PID_Sketch_Base.svg", "04_drawings/PID_Sketch_Base.pdf", "04_drawings/PID_Sketch_Base.dot"], "instrument tags checked below"),
 (10, "Equipment datasheets", ["03_calcs/Datasheets/Datasheets_P11_all.md", "03_calcs/Datasheets/Datasheets_P11.xlsx", "03_calcs/Datasheets/DS_Base_TK-101A-D.md", RUN["A"] + "/datasheets/TK-101A-D.md"], "CA-01 fixed in P26; key Base values checked below"),
 (11, "Control-loop register", ["01_registers/Loop_Register.csv"], "26 loops = report Table 9.1"),
 (12, "Alarm and interlock matrix", ["01_registers/Alarm_Interlock_Register.csv", "01_registers/Cause_Effect_Matrix.csv"], "50 alarms, 16 interlocks = report §9.4–9.5"),
 (13, "Automation sequence diagram", ["04_drawings/Automation_State_Diagram.svg", "04_drawings/Automation_State_Diagram.mmd", "00_admin/State_Table.csv"], "report Fig. 9.1"),
 (14, "Material and energy balance tables", [RUN["A"] + "/tables/stream_table.csv", RUN["A"] + "/tables/energy_balance.csv", "03_calcs/CALC-10_Balances.md"], "report Ch. 8 from the engine tables"),
 (15, "Entropy and exergy results", [RUN["A"] + "/tables/exergy_by_source.csv", "03_calcs/CALC-10_Balances.md"], "report §8.4–8.5"),
 (16, "Utility summary", ["03_calcs/CALC-13_Utilities_Environment.md", "03_calcs/CALC-13_results.json"], "report §10.1"),
 (17, "CAPEX and OPEX model", ["03_calcs/CALC-14_CAPEX_OPEX.xlsx", "03_calcs/CALC-14_CAPEX_OPEX.md", "05_matlab/config/cost_model.json", RUN["A"] + "/tables/capex.csv", RUN["A"] + "/tables/opex.csv"], "report Ch. 11 uses the engine values"),
 (18, "Sensitivity and optimisation results", ["05_matlab/outputs/20261125_054758_sensitivity", "06_tests/validation/p23b_M1_summary.csv", "00_admin/Operating_Window_Final.md"], "report §11.4–11.6"),
 (19, "Verification matrix and test cases", ["06_tests/Verification_Matrix.csv", "06_tests/Verification_Report.md", "06_tests/Validation_Report.md", "06_tests/Control_Test_Cases.csv", "06_tests/Benchmark_Cases", "06_tests/Defect_List.csv", "06_tests/independent"], "report Ch. 12"),
 (20, "Limitations statement", ["00_admin/Limitations.md"], "report Ch. 13"),
 (21, "Python migration note", ["09_python_migration/Migration_Note.md", "09_python_migration/energy025_port/hydraulics.py", "09_python_migration/energy025_port/test_hydraulics_port.py"], "port 12/12 vs engine"),
 (22, "Short presentation", ["08_presentation/ENERGY025_Presentation.pptx", "08_presentation/deck/project/deck.json", "08_presentation/deck_crosscheck.log"], "deck_crosscheck: 0 mismatches; Claude Slides artifact [chat link removed]"),
]

L = ["ENERGY-025 P26 deliverables check — %s" % dt.datetime.now().isoformat(timespec="seconds"), ""]
fails = 0
for no, name, paths, note in ITEMS:
    L.append("[%02d] %s" % (no, name))
    for rel in paths:
        p = ROOT / rel
        if not p.exists():
            L.append("     MISSING  %s" % rel); fails += 1; continue
        ok, det = open_file(p)
        if not ok: fails += 1
        L.append("     %-7s %-70s %s" % ("OPENS" if ok else "FAIL", rel, det))
    L.append("     consistency: %s" % note)
# every file in the main deliverable folders opens
bad = []
n = 0
for sub in ("00_admin", "01_registers", "02_data", "03_calcs", "04_drawings", "06_tests", "07_report", "08_presentation", "09_python_migration", "05_matlab/src", "05_matlab/gui", "05_matlab/config", "05_matlab/data", "05_matlab/docs", "05_matlab/tests"):
    for p in (ROOT / sub).rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts:
            n += 1
            ok, det = open_file(p)
            if not ok: bad.append("%s: %s" % (p.relative_to(ROOT), det))
L += ["", "All files under the deliverable folders (excluding 05_matlab/outputs, checked per item above): %d opened, %d failed" % (n, len(bad))] + ["   " + b for b in bad]
# 13 modules and their header fields
mods = ["input_validation", "property_models", "material_balance", "energy_balance", "entropy_exergy", "equipment_sizing", "utilities_model", "control_logic", "economics", "sensitivity_optimisation", "validation_checks", "reporting_plots", "main"]
L.append("")
for m in mods:
    t = (ROOT / "05_matlab/src" / (m + ".m")).read_text(encoding="utf-8")
    hdr = t[:6000].upper()
    miss = [k for k in ("PURPOSE", "INPUT", "OUTPUT", "UNITS", "ASSUMPTION", "DEPENDENC", "ERROR", "TEST") if k not in hdr]
    L.append("module %-26s header fields missing: %s" % (m + ".m", ", ".join(miss) or "none"))
    if miss: fails += 1
# data manifest hashes
import hashlib
man = list(csv.DictReader(open(ROOT / "05_matlab/data/manifest.csv", encoding="utf-8")))
hk = [k for k in man[0] if "sha" in k.lower()][0]; fk = [k for k in man[0] if k.lower() in ("file", "filename", "name", "path")][0]
bad_h = []
for r in man:
    f = next((ROOT / "05_matlab/data").rglob(Path(r[fk]).name), None)
    if f is None or hashlib.sha256(f.read_bytes()).hexdigest() != r[hk].strip():
        bad_h.append(r[fk])
L.append("data/manifest.csv: %d tables, SHA-256 mismatches: %s" % (len(man), ", ".join(bad_h) or "none"))
fails += len(bad_h)
L += ["", "RESULT: %d problems" % (fails + len(bad))]
(OUT / "deliverables_check.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[-3:]))

# ------------------------------------------------------------------ consistency
C = ["ENERGY-025 P26 consistency audit — %s" % dt.datetime.now().isoformat(timespec="seconds"), ""]
issues = []
def chk(label, ok, detail=""):
    C.append("%-6s %s %s" % ("OK" if ok else "ISSUE", label, ("— " + detail) if detail else ""))
    if not ok: issues.append(label)

reg = lambda f, col=0: [r[col].strip() for r in list(csv.reader(open(ROOT / f, encoding="utf-8")))[1:] if r and r[col].strip()]
loops = reg("01_registers/Loop_Register.csv"); alarms = reg("01_registers/Alarm_Interlock_Register.csv"); ils = reg("01_registers/Cause_Effect_Matrix.csv")
chk("Loop register count = report 'the 26 loops'", len(loops) == 26 and "26 loops" in REPORT_MD, "%d rows" % len(loops))
chk("Alarm register count = report 'holds 50 alarms'", len(alarms) == 50 and "50 alarms" in REPORT_MD, "%d rows" % len(alarms))
il_rep = sorted(set(re.findall(r"\bIL-\d\d\b", REPORT_MD)))
chk("Interlock IDs in report = Cause_Effect_Matrix", set(il_rep) == set(ils), "%d IDs; IL-06 never assigned (numbering gap since P12, CA-02)" % len(ils))
for t in loops:
    if t not in REPORT_MD: chk("loop %s in report" % t, False)
C.append("OK     every loop ID appears in the report" if all(t in REPORT_MD for t in loops) else "")
# stream IDs
sreg = set(reg("01_registers/Stream_Register.csv"))
pfd = (ROOT / "04_drawings/PFD_Base.dot").read_text(encoding="utf-8")
s_pfd = set(re.findall(r"\b[SULVMWE]-\d{3}[a-z]?\b", pfd)) | set(re.findall(r"\bL-7\d\d[ab]?\b", pfd))
s_rep = set(re.findall(r"\bS-\d{3}\b", REPORT_MD))
eq_tags = set(reg("01_registers/Equipment_Register.csv"))
eq_text = (ROOT / "01_registers/Equipment_Register.csv").read_text(encoding="utf-8")
lines = set(reg("03_calcs/Line_List.csv", 1))
s_lines = {s for s in s_pfd if s.startswith("L-") and not s.startswith("L-7")}  # L-7xx = heat-loss energy streams (Stream_Register)
chk("PFD_Base line tags exist in Line_List", s_lines <= lines, "%d line tags" % len(s_lines))
s_pfd_streams = {s for s in s_pfd if not (s.startswith("L-") and not s.startswith("L-7")) and s not in eq_text and not s.startswith(("E-2", "E-7"))}
chk("PFD_Base stream IDs exist in Stream_Register", s_pfd_streams <= sreg, "not in register: %s" % sorted(s_pfd_streams - sreg) if not s_pfd_streams <= sreg else "%d IDs" % len(s_pfd_streams))
chk("Report S-xxx stream IDs exist in Stream_Register", s_rep <= sreg, "not in register: %s" % sorted(s_rep - sreg) if not s_rep <= sreg else "%d IDs" % len(s_rep))
st = list(csv.reader(open(ROOT / RUN["A"] / "tables/stream_table.csv", encoding="utf-8")))[2:]
chk("Engine stream table IDs exist in Stream_Register", {r[0] for r in st} <= sreg, "%d IDs" % len(st))
# instrument tags on the P&ID
inst = set(reg("01_registers/Instrument_Index.csv"))
pid = (ROOT / "04_drawings/PID_Sketch_Base.dot").read_text(encoding="utf-8")
pid_tags = sorted(set(re.findall(r"\b[A-Z]{1,5}-\d{3}[A-D]?(?:/[A-D])?\b", pid)))
alltext = "".join((ROOT / f).read_text(encoding="utf-8") for f in ("01_registers/Instrument_Index.csv", "01_registers/Equipment_Register.csv", "01_registers/Loop_Register.csv", "01_registers/Alarm_Interlock_Register.csv", "01_registers/Stream_Register.csv", "03_calcs/Line_List.csv"))
bt = lambda t: re.sub(r"([A-D](/[A-D])?)$", "", t)
pid_miss = [t for t in pid_tags if t not in alltext and bt(t) not in alltext]
chk("Every tag on the P&ID sketch exists in a register", not pid_miss, "%d tags%s" % (len(pid_tags), ("; missing " + str(pid_miss)) if pid_miss else ""))
chk("Tag consistency check from P11", "PASS" in (ROOT / "04_drawings/Tag_Consistency_Check.txt").read_text(encoding="utf-8"))
# equipment tags in report exist in the equipment register
rep_eq = set(re.findall(r"\b(?:TK|P|E|S|PK|SC|TES)-\d{3}(?:[A-D](?:/[A-D])?|A–D)?\b", REPORT_MD))
base = lambda t: re.sub(r"(A–D|[A-D](/[A-D])?)$", "", t)
reg_base = {base(t.split()[0]) for t in eq_tags} | {base(x) for t in eq_tags for x in re.findall(r"[A-Z]+-\d{3}", t)}
unk = sorted({t for t in rep_eq if base(t) not in reg_base and base(t) not in eq_text and not t.startswith(("S-1", "S-2", "S-3", "S-4", "S-5", "E-5"))})
chk("Equipment tags in the report exist in Equipment_Register", not unk, "unknown: %s" % unk if unk else "")
# numbers: datasheets / engine / report / deck
kpi = {r[0]: r[1] for r in list(csv.reader(open(ROOT / RUN["A"] / "tables/kpi.csv", encoding="utf-8")))[2:]}
pumps = list(csv.DictReader(open(ROOT / RUN["A"] / "tables/pumps.csv", encoding="utf-8")))[1]
ds_p = (ROOT / "03_calcs/Datasheets/DS_Base_P-201A-B.md").read_text(encoding="utf-8")
chk("P-201 rated head: P11 datasheet = engine (CA-01 fix)", "17.19 m" in ds_p and abs(float(pumps["H_rated"]) - 17.19) < 0.005 and "17.19" in REPORT_MD, "engine %.4f m" % float(pumps["H_rated"]))
ds_t = (ROOT / "03_calcs/Datasheets/DS_Base_TK-101A-D.md").read_text(encoding="utf-8")
chk("TK-101 gross volume: datasheet = report", "342.1 m³" in ds_t and "342.1" in REPORT_MD)
chk("TK-101 vacuum finding 0.62 bar(a): datasheet = report", "0.62 bar(a)" in ds_t and "0.62 bar(a)" in REPORT_MD)
ds_e = (ROOT / "03_calcs/Datasheets/DS_Base_E-201.md").read_text(encoding="utf-8")
chk("E-201 installed area 120.9 m²: datasheet = report", "120.9" in ds_e and "120.9" in REPORT_MD)
chk("Report numbers vs result files (07_report/number_crosscheck.log)", "mismatches = 0" in (ROOT / "07_report/number_crosscheck.log").read_text(encoding="utf-8"))
chk("Deck numbers vs report (08_presentation/deck_crosscheck.log)", "mismatches = 0" in (ROOT / "08_presentation/deck_crosscheck.log").read_text(encoding="utf-8"))
# P25 README run reproduces the reference KPIs
k2 = {r[0]: r[1] for r in list(csv.reader(open(ROOT / "05_matlab/outputs/20261125_140614_A_379e86d7/tables/kpi.csv", encoding="utf-8")))[2:]}
chk("Fresh Case A run (P25) KPIs = reference run", k2 == kpi, "%d KPIs" % len(kpi))
# units: SR-4 separation and declared units
chk("Report keeps vessel pressure (bar(a)) and pump Δp (kPa) separate (§6.8 present)", "6.8 Separation of vessel pressure, equipment loss and line pressure drop" in REPORT_MD)
body = REPORT_MD.split("\n# References")[0]
bad_units = re.findall(r"\b\d+(?:\.\d+)?\s?(?:psi|°F|BTU|gpm|ft)\b", body)
chk("No non-SI units in the report body (References excluded: SRC-47 title quotes 140 °F)", not bad_units, ", ".join(bad_units[:5]))
# drawing exports up to date with their sources
for stem in ("Solver_Flowchart", "Process_Flowchart", "Automation_State_Diagram", "PFD_Base", "PID_Sketch_Base", "PFD_Alt1", "PFD_Alt2"):
    src = next((ROOT / "04_drawings").glob(stem + ".[md][mo][dt]"), None)
    svg = ROOT / "04_drawings" / (stem + ".svg")
    chk("%s.svg not older than its source" % stem, svg.stat().st_mtime >= src.stat().st_mtime - 1, "")
C += ["", "RESULT: %d issues: %s" % (len(issues), "; ".join(issues) or "none")]
(OUT / "consistency_check.log").write_text("\n".join(x for x in C if x != "") + "\n", encoding="utf-8")
print(C[-1])

# ------------------------------------------------------------------ claims scan
PAT = re.compile(r"complian|certif|endors|\bSIL\b|HAZOP|\bQRA\b|approved|approval|\bvalidated\b|guarantee|code-compliant|designed to|meets? (?:the )?(?:code|standard)", re.I)
NEG = re.compile(r"\bnot\b|\bno\b|\bnever\b|n't|without|VERIFY|candidate|screening|preliminary|unverified|pending|awaits?|until|before|requires?|would|must|need|to be|cannot|neither|nor|only if|do not|does not|outside|gap|limitation|SR-6|SR-8|NOT", re.I)
targets = ["07_report/ENERGY025_Report.md", "08_presentation/deck/project/slides", "05_matlab/README.md", "00_admin/Limitations.md",
           "09_python_migration/Migration_Note.md", "03_calcs/Datasheets/Datasheets_P11_all.md", "00_admin/Control_Philosophy.md",
           "00_admin/Hazard_Screening.md", "00_admin/Regulatory_Checklist.md", "06_tests/Validation_Report.md", "00_admin/HMI_Spec.md"]
S = ["ENERGY-025 P26 claims scan — %s" % dt.datetime.now().isoformat(timespec="seconds"),
     "Pattern: %s" % PAT.pattern, "Each hit is printed with its sentence; 'qualified' = the sentence carries a negation/VERIFY/screening qualifier.", ""]
unq = []; nh = 0
pptx_text = ""
from pptx import Presentation
for s in Presentation(str(ROOT / "08_presentation/ENERGY025_Presentation.pptx")).slides:
    for sh in s.shapes:
        if sh.has_text_frame: pptx_text += sh.text_frame.text + "\n"
    if s.has_notes_slide: pptx_text += s.notes_slide.notes_text_frame.text + "\n"
sources = []
for t in targets:
    p = ROOT / t
    files = sorted(p.rglob("*.html")) if p.is_dir() else [p]
    for f in files: sources.append((str(f.relative_to(ROOT)), re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf-8"))))
sources.append(("08_presentation/ENERGY025_Presentation.pptx (text + notes)", pptx_text))
for name, text in sources:
    for sent in re.split(r"(?<=[.!?|])\s+|\n", text):
        if PAT.search(sent):
            nh += 1; q = bool(NEG.search(sent))
            S.append("%s %-55s %s" % ("qualified  " if q else "REVIEW     ", name[:55], " ".join(sent.split())[:230]))
            if not q: unq.append((name, " ".join(sent.split())[:230]))
S += ["", "Hits: %d; without a qualifier (reviewed manually below): %d" % (nh, len(unq))]
(OUT / "claims_scan.log").write_text("\n".join(S) + "\n", encoding="utf-8")
print(S[-1])
for u in unq: print("REVIEW:", u)
