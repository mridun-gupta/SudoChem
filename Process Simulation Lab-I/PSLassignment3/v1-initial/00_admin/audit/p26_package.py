"""P26 — build ENERGY025_Submission.zip with MANIFEST.txt and SHA256SUMS.txt, then verify it.

Usage:  python3 00_admin/audit/p26_package.py <output folder outside ENERGY025/>
Writes into the ENERGY025 root (and so into the archive): MANIFEST.txt, SHA256SUMS.txt.
Writes beside the archive: ENERGY025_Submission.zip, copies of MANIFEST.txt / SHA256SUMS.txt,
ENERGY025_Submission_verify.log (integrity result; it cannot be inside the archive it describes).
Verification: zipfile.testzip CRC check; re-extract into a fresh temporary folder; compare file set and
per-file SHA-256 with the manifest; `sha256sum -c` on the extracted tree; full listing written to the log.
"""
import hashlib, os, subprocess, sys, tempfile, zipfile, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(sys.argv[1]).resolve()
if ROOT in OUT.parents or OUT == ROOT:
    sys.exit("output folder must be outside ENERGY025/")
OUT.mkdir(parents=True, exist_ok=True)
ZIP = OUT / "ENERGY025_Submission.zip"
EXCL_DIRS = {"__pycache__"}
SELF = {"MANIFEST.txt", "SHA256SUMS.txt"}

GROUPS = [("00_admin/audit", "P26 audit evidence"), ("00_admin", "admin, handoffs, audit"), ("01_registers", "registers"),
          ("02_data", "input/property data"), ("03_calcs/Datasheets", "equipment datasheets"), ("03_calcs", "calculation trail"),
          ("04_drawings", "PFD, P&ID, flowcharts"), ("05_matlab/outputs", "example output cases / run evidence"),
          ("05_matlab/gui", "GUI prototype"), ("05_matlab", "MATLAB source, config, data, tests"),
          ("06_tests", "verification, validation, test cases"), ("07_report", "report (Word/PDF) and build"),
          ("08_presentation", "presentation"), ("09_python_migration", "Python migration")]
def group(rel):
    for pre, g in GROUPS:
        if rel.startswith(pre + "/"): return g
    return "root"

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
files = sorted(p for p in ROOT.rglob("*") if p.is_file() and not (set(p.relative_to(ROOT).parts) & EXCL_DIRS)
               and p.relative_to(ROOT).as_posix() not in SELF)
rows = [(p.relative_to(ROOT).as_posix(), p.stat().st_size, sha(p)) for p in files]
stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
man = ["ENERGY-025 submission manifest — built %s by 00_admin/audit/p26_package.py" % stamp,
       "Files: %d (MANIFEST.txt and SHA256SUMS.txt not listed in themselves); total %.1f MB" % (len(rows), sum(r[1] for r in rows) / 1e6),
       "Columns: SHA-256 | bytes | deliverable group | path (relative to ENERGY025/)", ""]
man += ["%s  %10d  %-38s  %s" % (h, n, group(r), r) for r, n, h in rows]
(ROOT / "MANIFEST.txt").write_text("\n".join(man) + "\n", encoding="utf-8")
(ROOT / "SHA256SUMS.txt").write_text("".join("%s  %s\n" % (h, r) for r, n, h in rows), encoding="utf-8")

if ZIP.exists(): ZIP.unlink()
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for r, n, h in rows:
        z.write(ROOT / r, "ENERGY025/" + r)
    for s in sorted(SELF):
        z.write(ROOT / s, "ENERGY025/" + s)
for s in SELF:
    (OUT / s).write_bytes((ROOT / s).read_bytes())

# ------------------------------------------------------------------ verify
L = ["ENERGY-025 submission archive verification — %s" % stamp, "Archive: %s (%.1f MB), SHA-256 %s" % (ZIP.name, ZIP.stat().st_size / 1e6, sha(ZIP)), ""]
ok = True
with zipfile.ZipFile(ZIP) as z:
    bad = z.testzip(); L.append("1. CRC test (zipfile.testzip): %s" % ("PASS" if bad is None else "FAIL at " + bad)); ok &= bad is None
    names = [n for n in z.namelist() if not n.endswith("/")]
    with tempfile.TemporaryDirectory(prefix="e025_verify_") as td:
        z.extractall(td)
        ext = Path(td) / "ENERGY025"
        got = sorted(p.relative_to(ext).as_posix() for p in ext.rglob("*") if p.is_file())
        exp = sorted([r for r, _, _ in rows] + sorted(SELF))
        L.append("2. Re-extracted to a fresh folder: %d files (expected %d): %s" % (len(got), len(exp), "PASS" if got == exp else "FAIL"))
        ok &= got == exp
        mism = [r for r, n, h in rows if sha(ext / r) != h or (ext / r).stat().st_size != n]
        L.append("3. Per-file SHA-256 and size vs manifest: %d mismatches: %s" % (len(mism), "PASS" if not mism else "FAIL " + ", ".join(mism[:10])))
        ok &= not mism
        c = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS.txt"], cwd=ext, capture_output=True, text=True)
        L.append("4. sha256sum -c SHA256SUMS.txt inside the extracted tree: exit %d %s" % (c.returncode, "PASS" if c.returncode == 0 else "FAIL " + c.stdout[:300]))
        ok &= c.returncode == 0
        man2 = (ext / "MANIFEST.txt").read_text(encoding="utf-8") == (ROOT / "MANIFEST.txt").read_text(encoding="utf-8")
        L.append("5. MANIFEST.txt inside the archive identical to the one beside it: %s" % ("PASS" if man2 else "FAIL")); ok &= man2
        # key deliverables open after extraction
        chk = []
        import docx, openpyxl
        from pptx import Presentation
        chk.append(("07_report/ENERGY025_Report.docx", len(docx.Document(str(ext / "07_report/ENERGY025_Report.docx")).paragraphs) > 0))
        chk.append(("08_presentation/ENERGY025_Presentation.pptx", len(Presentation(str(ext / "08_presentation/ENERGY025_Presentation.pptx")).slides) == 12))
        chk.append(("03_calcs/CALC-14_CAPEX_OPEX.xlsx", len(openpyxl.load_workbook(str(ext / "03_calcs/CALC-14_CAPEX_OPEX.xlsx")).sheetnames) > 0))
        pg = subprocess.run(["pdfinfo", str(ext / "07_report/ENERGY025_Report.pdf")], capture_output=True, text=True).stdout
        chk.append(("07_report/ENERGY025_Report.pdf", "Pages:" in pg))
        L.append("6. Key deliverables open from the extracted copy: " + "; ".join("%s %s" % (n, "OK" if v else "FAIL") for n, v in chk))
        ok &= all(v for _, v in chk)
L += ["", "RESULT: %s" % ("ARCHIVE VERIFIED — all checks PASS" if ok else "VERIFICATION FAILED"), "", "Listing (unzip order):"]
with zipfile.ZipFile(ZIP) as z:
    L += ["%10d  %s" % (i.file_size, i.filename) for i in z.infolist()]
(OUT / "ENERGY025_Submission_verify.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[:12]))
sys.exit(0 if ok else 1)
