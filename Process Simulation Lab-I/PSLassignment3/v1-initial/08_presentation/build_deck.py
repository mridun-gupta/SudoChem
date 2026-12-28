#!/usr/bin/env python3
"""Build the ENERGY-025 presentation from deck_content.py:
  deck/project/deck.json, deck.css, slides/*.html   → Claude Slides artifact files
  pptx_content.json                                  → input for make_pptx.js (native .pptx)
  deck_ledger.csv                                    → every number with its source spec (checked by deck_crosscheck.py)
Run from ENERGY025/: python3 08_presentation/build_deck.py"""
import csv, html, json, os, sys, datetime
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import deck_content as DC
import rpt_lib as L

P = os.path.join(H, "deck", "project"); os.makedirs(os.path.join(P, "slides"), exist_ok=True)
IMG = {"pfd": ("/_blob/965927d409f01308a4f443b85bb75350", "07_report/figures/PFD_Base.png", 7645 / 2597, "Base-case PFD with the system boundary"),
       "curve": ("/_blob/fc953d1187e97dd366c8958a5b3c8173", "07_report/figures/fig_system_curve.png", 6.3 / 3.5, "P-201 system curve, Base"),
       "exergy": ("/_blob/8c42603d049e5d0baf187f62ddfdfb01", "07_report/figures/fig_exergy.png", 6.6 / 3.4, "Exergy destroyed per cycle by source, three cases"),
       "lcoh": ("/_blob/cb6b5befed6eea11cf34b9c031d4c73f", "07_report/figures/fig_lcoh.png", 6.3 / 3.1, "LCOH deterministic and M-1 bands by case"),
       "sandia": ("/_blob/f5112a632e46568179234804b26c894f", "07_report/figures/fig_sandia_validation.png", 6.3 / 3.0, "Sandia tank heat loss: measured, predicted and engine")}
slides = DC.slides()
e = lambda s: html.escape(str(s), quote=False)

CSS = """
body { font-family: 'Inter', Arial, sans-serif; color: #2B3445; }
section { padding: 112px 128px 160px; background: #F7F6F2; counter-increment: page; }
section.dark { background: #14213D; color: #D7DEEA; }
h1, h2, h3 { font-family: 'Space Grotesk', Arial, sans-serif; color: #14213D; }
section.dark h1, section.dark h2 { color: #F7F6F2; }
h1 { font-size: 88px; font-weight: 700; line-height: 1.05; margin-bottom: 40px; }
h2 { font-size: 60px; font-weight: 700; line-height: 1.1; margin-bottom: 20px; }
.eyebrow { font-size: 24px; font-weight: 600; color: #B5561C; letter-spacing: 2px; margin-bottom: 12px; }
section.dark .eyebrow { color: #F0A46A; }
.lead { font-size: 28px; line-height: 1.35; color: #4A5568; margin-bottom: 28px; }
section.dark .lead { color: #BFCBDD; }
.cards { display: flex; gap: 24px; margin-bottom: 28px; }
.card { flex: 1; background: #FFFFFF; border-radius: 8px; padding: 20px 24px; box-shadow: 0 2px 8px rgba(20,33,61,0.08); }
.card.warn { background: #FBEBDD; }
.card .num { font-family: 'Space Grotesk', Arial, sans-serif; font-size: 44px; font-weight: 700; color: #14213D; line-height: 1.1; margin-bottom: 6px; }
.card .lbl { font-size: 24px; line-height: 1.3; color: #4A5568; }
.body { display: flex; gap: 48px; align-items: flex-start; }
.col { display: flex; flex-direction: column; gap: 20px; flex: 1; }
table { font-size: 26px; color: #2B3445; width: 100%; }
tr.head { background: #14213D; }
th { color: #F7F6F2; }
ul.pts { font-size: 26px; line-height: 1.35; color: #2B3445; }
ul.pts li { margin-bottom: 8px; }
li.warn { color: #9A4515; }
.fig { border-radius: 6px; background: #FFFFFF; object-fit: contain; }
.foot { position: absolute; left: 128px; top: 960px; width: 1664px; font-size: 24px; color: #6B7487; }
section.dark .foot { color: #9FB0C8; }
.tag { font-size: 28px; font-weight: 600; background: #F0A46A; color: #14213D; padding: 8px 20px; border-radius: 24px; align-self: flex-start; }
.covercol { display: flex; flex-direction: column; gap: 28px; width: 1500px; }
section.dark ul.pts { color: #D7DEEA; }
"""


def img_tag(key, w):
    url, _, ar, alt = IMG[key]
    return f'<img class="fig" src="{url}" alt="{e(alt)}" style="width:{w}px; height:{int(w / ar)}px">'


def section_html(i, s):
    kind = s.get("kind", "content"); cls = "dark" if kind in ("cover", "closing") else "content"
    out = [f'<section id="{s["id"]}" class="{cls}">']
    if kind == "cover":
        out += ['<div class="covercol">', f'<p class="eyebrow">{e(s["eyebrow"])}</p>', f'<h1>{e(s["title"])}</h1>',
                f'<p class="lead">{e(s["lead"])}</p>', f'<p class="tag">{e(s["tag"])}</p>', '</div>']
    else:
        out += [f'<p class="eyebrow">{e(s["eyebrow"])}</p>', f'<h2>{e(s["title"])}</h2>']
        if s.get("lead"): out.append(f'<p class="lead">{e(s["lead"])}</p>')
        cards_first = s["id"] not in ("sensitivity",)
        cards = ""
        if s.get("cards"):
            cs = []
            for k, (num, lbl) in enumerate(s["cards"]):
                w = " warn" if s.get("warn") is not None and s.get("warn") == k and s["id"] == "vv" else ""
                cs.append(f'<div class="card{w}"><p class="num">{e(num)}</p><p class="lbl">{e(lbl)}</p></div>')
            cards = '<div class="cards">' + "".join(cs) + "</div>"
        if cards and cards_first: out.append(cards)
        left = []
        if s.get("table"):
            hdr, rows = s["table"]
            t = ['<table>', '<tr class="head">' + "".join(f"<th>{e(h)}</th>" for h in hdr) + "</tr>"]
            t += ["<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows]
            t.append("</table>"); left.append("".join(t))
        if s.get("bullets"):
            lis = []
            for k, b in enumerate(s["bullets"]):
                wc = ' class="warn"' if s.get("warn") == k and s["id"] in ("vessel", "control") else ""
                lis.append(f"<li{wc}>{e(b)}</li>")
            left.append('<ul class="pts">' + "".join(lis) + "</ul>")
        if s.get("image") and s["id"] == "boundary":
            out.append(img_tag("pfd", 1100))
        elif s.get("image"):
            out.append('<div class="body"><div class="col">' + "".join(left) + '</div>' + img_tag(s["image"], 740) + "</div>")
        elif left:
            out.append('<div class="body"><div class="col">' + "".join(left) + "</div></div>")
        if cards and not cards_first: out.append(cards)
    out.append(f'<p class="foot">ENERGY-025 · preliminary academic design, not certified · {i + 1}</p>')
    if s.get("notes"): out.append(f"<aside>{e(s['notes'])}</aside>")
    out.append("</section>")
    return "\n".join(out) + "\n"


for i, s in enumerate(slides):
    open(os.path.join(P, "slides", s["id"] + ".html"), "w", encoding="utf-8").write(section_html(i, s))
open(os.path.join(P, "deck.css"), "w", encoding="utf-8").write(CSS.strip() + "\n")
deck = {"v": 5, "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}, "lists": "css",
        "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "ENERGY-025 CSP thermal storage — results and recommendations",
        "order": [s["id"] for s in slides], "cover": "cover",
        "sections": {"s1": {"description": "Problem, options and design basis", "start": "cover"},
                     "s2": {"description": "Storage vessel, pressure drop and balances", "start": "vessel"},
                     "s3": {"description": "Control, cost, sensitivity and operating window", "start": "control"},
                     "s4": {"description": "Verification, limitations and recommendations", "start": "vv"}},
        "faces": {"space-grotesk": {"family": "Space Grotesk", "href": "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300..700&family=Inter:wght@400;600&display=swap"},
                  "inter": {"family": "Inter", "href": "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300..700&family=Inter:wght@400;600&display=swap"}},
        "designSystems": []}
open(os.path.join(P, "deck.json"), "w", encoding="utf-8").write(json.dumps(deck, ensure_ascii=False, indent=1))
# pptx content (images by local path)
pc = []
for s in slides:
    d = dict(s)
    if d.get("image"): d["image_path"] = os.path.join(L.ROOT, IMG[d["image"]][1]); d["image_ar"] = IMG[d["image"]][2]; d["image_alt"] = IMG[d["image"]][3]
    if d.get("table"): d["table"] = {"header": d["table"][0], "rows": d["table"][1]}
    pc.append(d)

# native chart data for the .pptx (same source files as the report figures)
def rows(path):
    r = list(csv.DictReader(open(os.path.join(L.ROOT, path), encoding="utf-8"))); return r[1:] if path.startswith("05_matlab/outputs/") else r
CH = {}
sc = rows(L.RUN["A"] + "/plotdata/fig_syscurve_P201.csv")
CH["curve"] = {"type": "line", "title": "P-201 system curve, Base (kPa vs kg/s)", "labels": [f"{float(x['mdot']):.1f}" for x in sc],
               "series": [{"name": "Total Δp", "values": [round(float(x["dp_system"]) / 1e3, 2) for x in sc]},
                          {"name": "Dynamic part", "values": [round(float(x["dp_dynamic"]) / 1e3, 2) for x in sc]}],
               "src": L.RUN["A"] + "/plotdata/fig_syscurve_P201.csv"}
lab = {"hxd": "E-201", "tank_internal": "Internal", "tank_loss": "Vessel loss", "line_loss": "Line loss", "friction_pump": "Friction", "vent_throttle": "Vent", "drive": "Drives"}
ex = {c: {x["source"]: float(x["X_destroyed"]) * 1e3 for x in rows(L.RUN[c] + "/tables/exergy_by_source.csv")} for c in ("A", "B", "D")}
CH["exergy"] = {"type": "bar", "title": "Exergy destroyed per cycle (kWh)", "labels": list(lab.values()),
                "series": [{"name": n_, "values": [round(ex[c][k], 1) for k in lab]} for n_, c in (("Base", "A"), ("Alt-1", "B"), ("Alt-2", "D"))],
                "src": "tables/exergy_by_source.csv (runs A, B, D)"}
kp = {c: {x["kpi"]: float(x["value"]) for x in rows(L.RUN[c] + "/tables/kpi.csv")} for c in ("A", "B", "D")}
m1s = {(x["case"], x["KPI"]): x for x in csv.DictReader(open(os.path.join(L.ROOT, "06_tests/validation/p23b_M1_summary.csv")))}
CH["lcoh"] = {"type": "bar", "title": "LCOH, storage cost adder (INR/kWh_th)", "labels": ["Base", "Alt-1", "Alt-2"],
              "series": [{"name": "LF 1.02", "values": [round(kp[c]["LCOH_towler"], 2) for c in ("A", "B", "D")]},
                         {"name": "LF 0.30", "values": [round(kp[c]["LCOH_LFcal"], 2) for c in ("A", "B", "D")]},
                         {"name": "M-1 P50", "values": [round(float(m1s[(c, "LCOH_T")]["P50"]), 2) for c in ("A", "B", "D")]}],
              "src": "kpi.csv; p23b_M1_summary.csv"}
sd = list(csv.DictReader(open(os.path.join(L.ROOT, "06_tests/validation/p23_sandia_engine.csv"))))
CH["sandia"] = {"type": "bar", "title": "Sandia tank heat loss (kW)", "labels": ["Measured", "Authors' prediction"] + [f"Engine k×{float(x['k_multiplier']):.2f}" for x in sd],
                "series": [{"name": "Heat loss", "values": [20.0, 12.0] + [round(float(x["Q_total_with_floor_W"]) / 1e3, 2) for x in sd]}],
                "src": "SRC-06; 06_tests/validation/p23_sandia_engine.csv"}
for d in pc:
    if d.get("image") in CH: d["chart"] = CH[d["image"]]
json.dump(pc, open(os.path.join(H, "pptx_content.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(H, "deck_ledger.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["string", "fmt", "spec", "where"]); w.writeheader(); w.writerows(L.LEDGER)
print(f"slides {len(slides)}; ledger {len(L.LEDGER)}")
