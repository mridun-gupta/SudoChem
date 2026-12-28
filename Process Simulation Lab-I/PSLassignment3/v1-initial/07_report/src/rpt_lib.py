"""ENERGY-025 report build library (P24 Rev B).

Every number written into the report goes through n(spec, fmt) or a generated table. Each use is logged in a ledger
(07_report/number_ledger.csv) with a machine-readable source spec, so that crosscheck_numbers.py can re-read the source
file independently, re-format the value and confirm it appears in the DOCX text.

Spec forms (all paths relative to the ENERGY025 root):
  ("reg", case, ID)                      engine value, column Model, of the P23b regression file for that case
  ("kpi", case, name)                    05_matlab/outputs/<P23b run>/tables/kpi.csv, column value
  ("csv", path, {col: val, ...}, col)    first data row matching all key columns (engine units rows are skipped)
  ("json", path, "a/b/c")                value at a JSON path
  ("re", path, regex)                    first capture group of a regex in a text file (logs, manifests, markdown)
  ("expr", "python expression", {name: spec})   derived value; names are bound to the resolved specs
"""
import csv, json, os, re

ROOT = os.path.abspath(os.path.dirname(__file__) + "/../..")
TESTRUN = "05_matlab/outputs/test_runs/20261125_122622"
RUN = {"A": "05_matlab/outputs/20261125_122622_A_379e86d7", "B": "05_matlab/outputs/20261125_122808_B_ac4a08d5",
       "C": "05_matlab/outputs/20261125_123630_C_19f65f83", "D": "05_matlab/outputs/20261125_124447_D_71d347d0"}
SENS = "05_matlab/outputs/20261125_054758_sensitivity"
_cache = {}


def _rows(path):
    if path not in _cache:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        # engine tables carry a units row directly under the header (first cell '-' or a unit string)
        if rows and path.startswith("05_matlab/outputs/") and "test_runs" not in path:
            rows = rows[1:]
        _cache[path] = rows
    return _cache[path]


def resolve(spec):
    kind = spec[0]
    if kind == "reg":
        _, case, rid = spec
        for r in _rows(f"{TESTRUN}/regression_p19_{case}.csv"):
            if r["ID"] == rid: return float(r["Model"])
        raise KeyError(spec)
    if kind == "kpi":
        _, case, name = spec
        for r in _rows(f"{RUN[case]}/tables/kpi.csv"):
            if r["kpi"] == name: return float(r["value"])
        raise KeyError(spec)
    if kind == "csv":
        _, path, keys, col = spec
        for r in _rows(path):
            if all(r.get(k, "").strip() == str(v) for k, v in keys.items()):
                v = r[col]
                try: return float(v)
                except ValueError: return v
        raise KeyError(spec)
    if kind == "json":
        _, path, jp = spec
        o = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
        for k in jp.split("/"):
            o = o[int(k)] if isinstance(o, list) else o[k]
        return float(o) if isinstance(o, (int, float)) else o
    if kind == "re":
        _, path, rx = spec
        m = re.search(rx, open(os.path.join(ROOT, path), encoding="utf-8").read(), re.S)
        if not m: raise KeyError(spec)
        v = m.group(1)
        try: return float(v)
        except ValueError: return v
    if kind == "count":                       # ("count", path, {col: val}) number of rows matching
        _, path, keys = spec
        return float(sum(1 for r in _rows(path) if all(r.get(k, "").strip() == str(v) for k, v in keys.items())))
    if kind == "expr":
        _, ex, names = spec
        env = {k: resolve(s) for k, s in names.items()}
        return float(eval(ex, {"abs": abs, "min": min, "max": max}, env))
    raise ValueError(spec)


def fmt_value(v, fmt):
    if isinstance(v, str): return v
    if fmt == "int": return f"{int(round(v)):d}"
    if fmt.startswith("pct"):         # fraction shown as percent: pct0 -> '28 %'
        return format(100 * v, "." + fmt[3:] + "f") + " %"
    s = format(v, fmt)
    return "−" + s[1:] if s.startswith("-") else s


LEDGER = []


def n(spec, fmt=".3g", where=""):
    v = resolve(spec); s = fmt_value(v, fmt)
    LEDGER.append({"string": s, "fmt": fmt, "spec": json.dumps(spec, ensure_ascii=False), "where": where})
    return s


# ------------------------------------------------------------------ markdown helpers
FIG = [0]; TAB = {}; EQN = {}


def eq(latex, num):
    """Display equation as OMML (via pandoc TeX math) with its number inside the math zone."""
    em = "\u2003"
    latex = latex.replace("\\qquad", "\\text{" + em * 3 + "}")   # LibreOffice drops OMML spaces; em spaces in a text run survive
    return f"\n\n$$ {latex} \\text{{{em * 5}}}({num}) $$\n\n"


def fig(path, caption, width="15.5cm", height=None):
    size = f"height={height}" if height else f"width={width}"
    return f"\n\n![{caption}]({path}){{{size}}}\n\n"


def table(header, rows, caption, widths=None):
    """Pipe table with caption. Widths: relative dash counts controlling column widths in DOCX."""
    widths = widths or [max(3, min(30, max(len(str(h)), *(len(str(r[i])) for r in rows)) if rows else len(str(h)))) for i, h in enumerate(header)]
    esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    out = ["", "| " + " | ".join(esc(h) for h in header) + " |",
           "|" + "|".join("-" * max(3, int(w)) for w in widths) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    out += ["", f"Table: {caption}", ""]
    # force relative widths: pandoc uses them only when a line exceeds --columns; build passes --columns=40
    return "\n".join(out)


def cell(spec, fmt, where="table"):
    return n(spec, fmt, where)
