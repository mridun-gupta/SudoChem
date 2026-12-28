#!/usr/bin/env python3
"""Check that the presentation's numbers match the report (P25).
A. Every deck ledger number is re-read from its source file (independent parser borrowed from the report cross-check,
   loaded without running it) and must equal the string on the slide.
B. The same string must appear in the P24b report text (DOCX).
C. Every other number on the slides (typed literals such as design-basis values) must also appear in the report text.
D. The .pptx text must contain every ledger string.
Output: 08_presentation/deck_crosscheck.log; exit 1 on any mismatch."""
import ast, csv, glob, html, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, ".."))
# load only the function definitions of the report's independent checker
src = open(os.path.join(ROOT, "07_report", "src", "crosscheck_numbers.py"), encoding="utf-8").read()
tree = ast.parse(src); ns = {"__file__": os.path.join(ROOT, "07_report", "src", "crosscheck_numbers.py")}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef)) or
                              (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("ROOT", "REP", "TESTRUN") for t in n.targets))], type_ignores=[]),
             "cc", "exec"), ns)
getv, fmt, norm = ns["getv"], ns["fmt"], ns["norm"]

report = norm(subprocess.run(["pandoc", os.path.join(ROOT, "07_report", "ENERGY025_Report.docx"), "-t", "plain", "--wrap=none"],
                             capture_output=True, text=True, check=True).stdout)
slides_txt = {}
for f in sorted(glob.glob(os.path.join(H, "deck", "project", "slides", "*.html"))):
    t = open(f, encoding="utf-8").read()
    t = re.sub(r"<aside>.*?</aside>", "", t, flags=re.S); t = re.sub(r"<[^>]+>", " ", t); slides_txt[os.path.basename(f)[:-5]] = norm(html.unescape(t))
alltxt = " ".join(slides_txt.values())
led = list(csv.DictReader(open(os.path.join(H, "deck_ledger.csv"), encoding="utf-8")))
log = ["ENERGY-025 presentation cross-check (P25)", ""]; bad = 0
a = b = 0
for e in led:
    s2 = fmt(getv(json.loads(e["spec"])), e["fmt"])
    if s2 != e["string"] or norm(e["string"]) not in alltxt:
        log.append(f"  A MISMATCH {e['string']!r} vs source {s2!r} {e['spec']}"); bad += 1; continue
    a += 1
    if norm(e["string"]) not in report:
        log.append(f"  B NOT IN REPORT {e['string']!r} {e['spec']}"); bad += 1; continue
    b += 1
log += [f"A. {len(led)} slide numbers re-read from source: {a} OK", f"B. found in the report text: {b} of {len(led)}", ""]
ledger_strings = {norm(e["string"]) for e in led}
lits = sorted(set(re.findall(r"(?<![\w.])\d+(?:[.,]\d+)?(?![\w])", alltxt)))
miss = [x for x in lits if x not in report and not any(x in s for s in ledger_strings)]
log += [f"C. numeric tokens on slides: {len(lits)}; not found in the report text: {miss or 'none'}"]
bad += len(miss)
px = os.path.join(H, "ENERGY025_Presentation.pptx")
if os.path.exists(px):
    from pptx import Presentation
    t = []
    for sl in Presentation(px).slides:
        for sh in sl.shapes:
            if sh.has_text_frame: t.append(sh.text_frame.text)
            if sh.has_table: t += [c.text for r in sh.table.rows for c in r.cells]
    pt = norm(" ".join(t))
    dm = [e["string"] for e in led if norm(e["string"]) not in pt]
    log.append(f"D. .pptx contains {len(led) - len(dm)} of {len(led)} ledger numbers; missing: {dm or 'none'}"); bad += len(dm)
else:
    log.append("D. .pptx not built yet"); bad += 1
log += ["", f"RESULT: mismatches = {bad}"]
open(os.path.join(H, "deck_crosscheck.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")
print("\n".join(log)); sys.exit(1 if bad else 0)
