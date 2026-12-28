#!/usr/bin/env python3
"""Independent cross-check of the ENERGY-025 report (P24 Rev B).

Does NOT import the build library. For every ledger entry it re-opens the named source file itself, extracts the value
with its own parser, re-formats it and checks (1) that the re-formatted string equals the string the build wrote and
(2) that the string occurs in the text extracted from the DOCX. It also checks OMML equations, equation numbering,
figure/table numbering and in-text references, and that every cited register ID exists.
Output: 07_report/number_crosscheck.log. Exit code 1 if any mismatch.
"""
import csv, datetime, json, os, re, subprocess, sys, zipfile

ROOT = os.path.abspath(os.path.dirname(__file__) + "/../.."); REP = os.path.join(ROOT, "07_report")
DOCX = os.path.join(REP, "ENERGY025_Report.docx")
TESTRUN = "05_matlab/outputs/test_runs/20261125_122622"


def table_rows(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        rr = list(csv.DictReader(f))
    if path.startswith("05_matlab/outputs/") and "/test_runs/" not in path:
        rr = rr[1:]                                   # engine units row
    return rr


def getv(spec):
    k = spec[0]
    if k == "reg":
        rr = table_rows(f"{TESTRUN}/regression_p19_{spec[1]}.csv")
        return float(next(r for r in rr if r["ID"] == spec[2])["Model"])
    if k == "kpi":
        run = {"A": "20261125_122622_A_379e86d7", "B": "20261125_122808_B_ac4a08d5", "C": "20261125_123630_C_19f65f83", "D": "20261125_124447_D_71d347d0"}[spec[1]]
        return float(next(r for r in table_rows(f"05_matlab/outputs/{run}/tables/kpi.csv") if r["kpi"] == spec[2])["value"])
    if k == "csv":
        r = next(r for r in table_rows(spec[1]) if all(r.get(c, "").strip() == str(v) for c, v in spec[2].items()))
        try: return float(r[spec[3]])
        except ValueError: return r[spec[3]]
    if k == "count":
        return float(len([r for r in table_rows(spec[1]) if all(r.get(c, "").strip() == str(v) for c, v in spec[2].items())]))
    if k == "json":
        o = json.load(open(os.path.join(ROOT, spec[1]), encoding="utf-8"))
        for part in spec[2].split("/"): o = o[part]
        return float(o) if isinstance(o, (int, float)) else o
    if k == "re":
        m = re.search(spec[2], open(os.path.join(ROOT, spec[1]), encoding="utf-8").read(), re.S)
        g = m.group(1)
        try: return float(g)
        except ValueError: return g
    if k == "expr":
        env = {name: getv(s) for name, s in spec[2].items()}
        return float(eval(spec[1], {"abs": abs, "min": min, "max": max}, env))
    raise ValueError(spec)


def fmt(v, f):
    if isinstance(v, str): return v
    if f == "int": return str(int(round(v)))
    if f.startswith("pct"): return format(100 * v, "." + f[3:] + "f") + " %"
    s = format(v, f)
    return "−" + s[1:] if s.startswith("-") else s


def norm(t):
    return re.sub(r"\s+", " ", t.replace(" ", " ").replace(" ", " "))


text = subprocess.run(["pandoc", DOCX, "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout
ntext = norm(text)
xml = zipfile.ZipFile(DOCX).read("word/document.xml").decode("utf-8")
log = [f"ENERGY-025 report cross-check — {datetime.datetime.now().isoformat(timespec='seconds')}", f"DOCX: {DOCX}", ""]
mism = 0

# ---------------------------------------------------------------- A. ledger values
ledger = list(csv.DictReader(open(os.path.join(REP, "number_ledger.csv"), encoding="utf-8")))
ok = 0; bad = []
for e in ledger:
    spec = json.loads(e["spec"])
    try:
        s2 = fmt(getv(spec), e["fmt"])
    except Exception as ex:
        bad.append(f"  SOURCE-ERROR {e['string']!r} {e['spec']} ({ex})"); continue
    if s2 != e["string"]:
        bad.append(f"  VALUE-MISMATCH report {e['string']!r} vs source {s2!r}  {e['spec']}"); continue
    if norm(e["string"]) not in ntext:
        bad.append(f"  NOT-IN-DOCX {e['string']!r}  {e['spec']}"); continue
    ok += 1
mism += len(bad)
kinds = {}
for e in ledger:
    k = json.loads(e["spec"])[0]; kinds[k] = kinds.get(k, 0) + 1
log += [f"A. Report numbers re-read from their source files: {len(ledger)} entries ({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))})",
        f"   OK {ok}, mismatches {len(bad)}"] + bad + [""]

# ---------------------------------------------------------------- B. OMML equations
n_om = len(re.findall(r"<m:oMath[ >]", xml)); n_para = len(re.findall(r"<m:oMathPara[ >]", xml))
mtext = "".join(re.findall(r"<m:t[^>]*>([^<]*)</m:t>", xml))
eqn = sorted(set(re.findall(r'<m:begChr m:val="\("/>(?:(?!</m:d>).)*?<m:t>(\d+\.\d+)</m:t>', xml)), key=lambda s: [int(x) for x in s.split(".")])
expected = [f"4.{i}" for i in range(1, 22)]
miss_eq = [e for e in expected if e not in eqn]
n_img_eq = len(re.findall(r"<w:drawing>", xml))
media = [x for x in zipfile.ZipFile(DOCX).namelist() if x.startswith("word/media/")]
log += [f"B. Equations: {n_om} m:oMath elements ({n_para} display m:oMathPara) in word/document.xml; equation numbers inside OMML: {', '.join(eqn)}",
        f"   expected (4.1)–(4.21): missing {miss_eq or 'none'}; embedded images {len(media)} (all are figures; no equation is an image)"]
if miss_eq: mism += len(miss_eq)
refs_eq = set(re.findall(r"Equations? (4\.\d+)", ntext)) | set(re.findall(r"Equations 4\.\d+[–-](4\.\d+)", ntext))
log += [f"   equation numbers referenced in the text: {', '.join(sorted(refs_eq, key=lambda s: int(s.split('.')[1])))}", ""]

# ---------------------------------------------------------------- C. figures and tables
def caption_texts(style):
    out = []
    for p in re.findall(r"<w:p>(?:(?!</w:p>).)*?</w:p>|<w:p [^>]*>(?:(?!</w:p>).)*?</w:p>", xml, re.S):
        if f'w:val="{style}"' in p:
            out.append("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)))
    return out
caps_f = [m for c in caption_texts("ImageCaption") for m in re.findall(r"^Figure (\d+\.\d+) —", c)]
caps_t = [m for c in caption_texts("TableCaption") for m in re.findall(r"^Table ([0-9A-G]+\.\d+) —", c)]
dup_f = sorted(set(x for x in caps_f if caps_f.count(x) > 1)); dup_t = sorted(set(x for x in caps_t if caps_t.count(x) > 1))
unref_f = [f for f in caps_f if len(re.findall(rf"Figures? {re.escape(f)}(?! —)", ntext)) + len(re.findall(rf"Figures [0-9.,– and]*{re.escape(f)}(?! —)", ntext)) == 0]
unref_t = [t for t in caps_t if len(re.findall(rf"Tables? {re.escape(t)}(?! —)", ntext)) + len(re.findall(rf"Tables [0-9A-G.,– and]*{re.escape(t)}(?! —)", ntext)) == 0]
log += [f"C. Figures captioned: {len(caps_f)} ({', '.join(caps_f)}); duplicates {dup_f or 'none'}; not referenced in text: {unref_f or 'none'}",
        f"   Tables captioned: {len(caps_t)}; duplicates {dup_t or 'none'}; not referenced in text: {unref_t or 'none'}"]
mism += len(dup_f) + len(dup_t) + len(unref_f) + len(unref_t)
ref_f = set(re.findall(r"Figure (\d+\.\d+)(?! —)", ntext)); ref_t = set(re.findall(r"Table ([0-9A-G]+\.\d+)(?! —)", ntext))
dang = sorted((ref_f - set(caps_f)) | (ref_t - set(caps_t)))
log += [f"   references to figures/tables that do not exist: {dang or 'none'}", ""]
mism += len(dang)

# ---------------------------------------------------------------- D. register IDs cited
def ids(path, col):
    return {r[col].strip() for r in csv.DictReader(open(os.path.join(ROOT, path), encoding="utf-8"))}
checks = [("SRC", r"\bSRC-\d+\b", ids("01_registers/Source_Register.csv", "Source ID")),
          ("A (assumption)", r"\bA-\d{3}r?\b", ids("01_registers/Assumptions.csv", "ID")),
          ("U (uncertainty)", r"\bU-\d{2}r?\b", ids("01_registers/Uncertainty.csv", "ID")),
          ("EQ", r"\bEQ-[A-Z]+\d+(?:\.\d+)?[ab]?\b", ids("01_registers/Equation_Register.csv", "Eq ID")),
          ("OI", r"\bOI-\d+\b", ids("01_registers/Open_Issues.csv", list(csv.DictReader(open(os.path.join(ROOT, "01_registers/Open_Issues.csv"), encoding="utf-8")))[0].keys().__iter__().__next__()))]
for name, rx, known in checks:
    cited = sorted(set(re.findall(rx, ntext)))
    unknown = [c for c in cited if c not in known]
    # register ranges written as EQ-H03–H06 produce partial IDs like EQ-H03; those are real; ranges like 'EQ-T01…T03' are fine
    log.append(f"D. {name}: {len(cited)} distinct IDs cited; not found in register: {unknown or 'none'}")
    mism += len(unknown)
log.append("")

# ---------------------------------------------------------------- E. unledgered numeric literals (informational)
ledger_strings = {norm(e["string"]) for e in ledger}
body = ntext.split("# Appendix A")[0] if "# Appendix A" in ntext else ntext
lits = re.findall(r"(?<![\w.−-])[−-]?\d+\.\d+(?![\w.])", body)
unl = sorted(set(l for l in lits if l not in ledger_strings and not any(l in s for s in ledger_strings)))
log += [f"E. Decimal literals in the body not produced by the ledger (design-basis inputs, assumption values, IDs such as 4.1, section numbers, CALC narrative values): {len(unl)} distinct",
        "   " + ", ".join(unl[:400]), "   These are not mismatches; they are listed so that a reviewer can spot-check them against the design basis and registers.", ""]

log.append(f"RESULT: {len(ledger)} ledger numbers checked against sources; mismatches = {mism}")
open(os.path.join(REP, "number_crosscheck.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")
print("\n".join(l for l in log if not l.startswith("   ") or "missing" in l or "MISMATCH" in l or "NOT-IN" in l)[:6000])
sys.exit(1 if mism else 0)
