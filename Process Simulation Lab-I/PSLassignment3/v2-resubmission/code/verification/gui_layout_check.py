"""GUI layout check: does any text or control overlap, clip or hide at the screen sizes and Windows display
scales people actually use? Runs the GUI offscreen (no window appears), opens every page and tab, saves a
screenshot of each and checks every widget and every plot. Takes about one minute.

    python verification/gui_layout_check.py            (writes docs/gui_audit/latest_run/ and gui_layout_report_latest_run.csv)
    python verification/gui_layout_check.py --quick    (100 % and 150 % only)

Checks per page/tab: widget smaller than its text needs (squeezed), widgets overlapping, child outside its
parent, table/tree text cut off ('...'), table columns hidden behind a sideways scroll, combo text cut off,
sidebar scroll bar, window larger than the screen, and in every plot: text overlapping text, legend over
data, text outside the figure. Exit code 0 only if there are no findings."""
import csv, glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "gui_audit", "latest_run")
AUDIT = os.path.join(ROOT, "verification", "gui_layout_audit.py")
# (scale, physical screen sizes, text-size DPI) - the combinations Windows offers, plus user-resized small windows
CASES = [(1.0, ["960x600", "1280x720", "1366x768", "1920x1080", "2560x1440"], None),
         (1.25, ["1366x768", "1920x1080", "2560x1440"], None),
         (1.5, ["1920x1080", "2560x1440", "3840x2160"], None),
         (1.75, ["1920x1080", "2560x1440"], None),
         (2.0, ["3840x2160"], None),
         (1.0, ["1366x768", "1920x1080"], "120"),     # Windows Accessibility > Text size 125 %
         (1.0, ["1366x768", "1920x1080"], "144"),     # Text size 150 %
         (1.0, ["2560x1440", "1920x1080", "1366x768", "960x600"], "shrink")]   # same window made smaller step by step


def main():
    quick = "--quick" in sys.argv
    cases = [c for c in CASES if c[0] in (1.0, 1.5) and c[2] is None] if quick else CASES
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, "*")):
        os.remove(f)
    procs = []
    for scale, sizes, fdpi in cases:
        env = dict(os.environ)
        if fdpi == "shrink":
            env["AUDIT_SUFFIX"] = "_shrinking"
        elif fdpi:
            env["AUDIT_FONT_DPI"] = fdpi
        procs.append(subprocess.Popen([sys.executable, AUDIT, ROOT, OUT, str(scale)] + sizes, env=env,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    for p in procs:
        out, _ = p.communicate()
        print("  " + "\n  ".join(l for l in out.splitlines() if "cases" in l or "Error" in l or "Traceback" in l))
    rows = []
    for f in sorted(glob.glob(os.path.join(OUT, "audit*.json"))):
        for c in json.load(open(f, encoding="utf-8"))["cases"]:
            rows.append([c["screen"], c.get("logical", ""), "%d %%" % round(c["scale"] * 100), os.path.basename(f)[5:-5],
                         c["page"], c["tab"] or "", len(c["issues"]), "; ".join("%s: %s %s" % tuple(i) for i in c["issues"])[:500], c["png"]])
    rep = os.path.join(ROOT, "docs", "gui_audit", "gui_layout_report_latest_run.csv")
    with open(rep, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["screen", "logical window", "display scale", "run", "page", "tab", "findings", "details", "screenshot"])
        w.writerows(rows)
    n = sum(r[6] for r in rows)
    print("GUI layout check: %d page/tab views checked, %d findings -> %s" % (len(rows), n, rep))
    return 0 if n == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
