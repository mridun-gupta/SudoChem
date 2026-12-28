"""Formatting helpers for build_report.py (number formats, inline markup, LaTeX clean-up for Word and LibreOffice)."""
import re
import report_builder as _rb

def _mathrm_to_text(body):
    out, i, buf = "", 0, ""
    while i < len(body):
        if body[i] in "^_" and body[i + 1:i + 2] == "{":
            j = body.index("}", i)
            if buf: out += r"\text{%s}" % buf.replace(r"\,", " ").replace(r"\ ", " "); buf = ""
            out += body[i:j + 1]; i = j + 1
        else:
            buf += body[i]; i += 1
    if buf: out += r"\text{%s}" % buf.replace(r"\,", " ").replace(r"\ ", " ")
    return out


def fix_tex(t):
    """Upright units and multi-letter subscripts that survive both Word and LibreOffice."""
    while r"\mathrm{" in t:
        a = t.index(r"\mathrm{"); depth, k = 1, a + 8
        for k in range(a + 8, len(t)):
            depth += {"{": 1, "}": -1}.get(t[k], 0)
            if depth == 0: break
        t = t[:a] + _mathrm_to_text(t[a + 8:k]) + t[k + 1:]
    t = re.sub(r"_\{([A-Za-z]{2,}(?:,[A-Za-z]+)*)\}", lambda m: r"_{\text{%s}}" % m.group(1), t)
    t = re.sub(r"(?<!\\text\{)(?<![\\A-Za-z])(LMTD|NTU|LHV|SEC|CRF|Re|Pr|Nu|Pe|Gz|Bi|GCI|Le|Sc|Sh)(?![A-Za-z])", r"\\text{\1}", t)
    return t


_orig_omml = _rb.Report._omml
_rb.Report._omml = lambda self, latex: _orig_omml(self, fix_tex(latex))

def sci(m, e):
    return f"{m} × 10^{{{int(e)}}}".replace("-", "−")


def g(x, n=6):
    if x is None: return "–"
    if float(x) == 0: return "0"
    t = f"{float(x):.{n}g}"
    if "e" in t:
        m, e = t.split("e"); t = sci(m, e)
        if t.startswith("1 × "): t = t[4:]
    return t.replace("-", "−") if t.startswith("-") else t


def fx(x, n=2):
    if x is None: return "–"
    s = f"{float(x):,.{n}f}".replace(",", " ")
    return s.replace("-", "−")


def pct(x, n=2):
    return fx(100 * float(x), n)


_SUBRE = re.compile(r"(?<![\\{A-Za-z])([A-Za-zηγτφρεμΔṁ])_([0-9]+[a-z]?|[A-Za-z]{1,6}(?:,[A-Za-z]+)?)\b")


def mk(t):
    s = str(t).replace("\\times", "×").replace("\\,", " ").replace("\\ ", " ")
    s = _SUBRE.sub(lambda m: f"{m.group(1)}_{{{m.group(2)}}}", s)
    s = s.replace("m³", "m^{3}").replace("m²", "m^{2}").replace("⁻¹", "^{−1}")
    return re.sub(r"(?<![\w.])-(?=\d)", "−", s)


def split_long(lines, limit=62):
    def rlen(l):
        t = re.sub(r"\\(mathrm|text|frac|left|right|quad|;|,|\\ |Rightarrow|ln|sum|phi|gamma|eta|pi|dot|tau|times|circ|Delta|varepsilon|epsilon|mu|rho|partial|nabla|cdot|exp|omega|sigma|beta|alpha|kappa|nu)", "X", l)
        return len(re.sub(r"[{}_^\\]", "", t))
    out = []
    for l in lines:
        if rlen(l) <= limit:
            out.append(l); continue
        if r", \quad" in l:
            out += [p.strip() for p in l.split(r", \quad")]
        elif " = " in l:
            k = l.rfind(" = "); out += [l[:k], r"\qquad = " + l[k + 3:]]
        else:
            out.append(l)
    return out

