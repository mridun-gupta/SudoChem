"""Report-figure text check: draws every figure of gmeoh.reporting_plots at its report size (16 cm wide)
and lists text that overlaps other text or leaves the figure. Same rules as the GUI layout audit.

    python verification/figure_text_check.py        (exit code 0 only if there are no findings)"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from gmeoh import reporting_plots as F


def texts_of(fig, rend):
    out = []
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        abb = ax.get_window_extent(rend)
        cand = [ax.xaxis.label, ax.yaxis.label, ax.title] + list(ax.texts)
        if ax.axison:
            for t in (ax.get_xticklabels() if ax.xaxis.get_visible() else []):
                b = t.get_window_extent(rend)
                if t.get_visible() and t.get_text() and abb.x0 - 2 <= (b.x0 + b.x1) / 2 <= abb.x1 + 2:
                    cand.append(t)
            for t in (ax.get_yticklabels() if ax.yaxis.get_visible() else []):
                b = t.get_window_extent(rend)
                if t.get_visible() and t.get_text() and abb.y0 - 2 <= (b.y0 + b.y1) / 2 <= abb.y1 + 2:
                    cand.append(t)
        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            out.append((leg, leg.get_window_extent(rend)))
        out += [(t, t.get_window_extent(rend)) for t in cand if t.get_visible() and t.get_text().strip()]
    out += [(t, t.get_window_extent(rend)) for t in fig.texts if t.get_visible() and t.get_text().strip()]
    return out


def check(fig):
    c = FigureCanvasAgg(fig); c.draw(); rend = c.get_renderer(); fb = fig.bbox
    T = texts_of(fig, rend); issues = []
    nm = lambda t: (t.get_text()[:30] if hasattr(t, "get_text") else "legend").replace("\n", " ")
    for t, b in T:
        if b.x0 < fb.x0 - 1 or b.y0 < fb.y0 - 1 or b.x1 > fb.x1 + 1 or b.y1 > fb.y1 + 1:
            issues.append("outside: '%s'" % nm(t))
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            a, b = T[i][1], T[j][1]
            if a.overlaps(b):
                ov = (min(a.x1, b.x1) - max(a.x0, b.x0)) * (min(a.y1, b.y1) - max(a.y0, b.y0))
                if ov > 4:
                    issues.append("overlap: '%s' / '%s'" % (nm(T[i][0]), nm(T[j][0])))
    return issues


def figures(R):
    yield "pfd", F.fig_pfd(R); yield "pid", F.fig_pid(R)
    yield "flow_process", F.fig_flow_process(); yield "flow_solver", F.fig_flow_solver()
    yield "flow_automation", F.fig_flow_automation(R)
    for n in ("convergence", "equilibrium", "tq", "mccabe", "duties", "exergy", "scenarios", "costs", "tornado", "grid", "mc", "validation"):
        yield n, getattr(F, "fig_" + n)(R)
    yield "oat_process", F.fig_oat(R, "process"); yield "oat_price", F.fig_oat(R, "price")
    for k in R.get("dyn", {}):
        yield "dyn_" + k, F.fig_dyn(R, k)


def main():
    R = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
    n = 0
    for name, fig in figures(R):
        iss = check(fig); n += len(iss)
        print("%-20s %s" % (name, "OK" if not iss else "%d findings" % len(iss)))
        for i in iss[:12]:
            print("    " + i)
    print("figure text check: %d findings" % n)
    return 0 if n == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
