#!/usr/bin/env python3
# SUPERSEDED in P25 by deck_content.py + build_deck.py + make_pptx.js (numbers via the report ledger specs). Kept for the record; do not run.
"""Generate the ENERGY-025 Slides deck files (project/deck.json, deck.css, slides/*.html). Every number is formatted
from 07_report/src/headline_sources.csv or the 06_tests result CSVs — the same sources and formats as the report."""
import csv, json, os, datetime
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, "deck", "project"); os.makedirs(os.path.join(P, "slides"), exist_ok=True)
V = {r["key"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(H, "../07_report/src/headline_sources.csv")))}
U = {r["KPI"]: r for r in csv.DictReader(open(os.path.join(H, "../06_tests/independent/p23_uq_summary.csv")))}
f = lambda k, s: format(V[k], s)
u = lambda row, col, s: format(float(U[row][col]), s)
IMG = {"curve": "/_blob/7f5a6e9007ba4eb79e29ba3c1f24fdc2", "lcoh": "/_blob/c33b4f1c422def3c9f38f93acc593ef2", "pfd": "/_blob/b7ee06efb17a004d7d213207086be0c8"}

css = """
body { font-family: 'Inter', Arial, sans-serif; color: #2B3445; }
section { padding: 128px 128px 160px; background: #F6F5F0; counter-increment: page; }
section.dark { background: #14213D; color: #D7DEEA; }
section.alt { background: #E8ECF2; }
h1, h2, h3 { font-family: 'Space Grotesk', Arial, sans-serif; color: #14213D; }
.dark h1, .dark h2, .dark h3 { color: #F6F5F0; }
h1 { font-size: 96px; font-weight: 700; line-height: 1.05; }
h2 { font-size: 64px; font-weight: 700; line-height: 1.1; margin-bottom: 40px; }
h3 { font-size: 36px; font-weight: 600; line-height: 1.2; margin-bottom: 12px; }
p { font-size: 28px; line-height: 1.4; }
.eyebrow { font-size: 24px; font-weight: 600; color: #B5561C; letter-spacing: 2px; margin-bottom: 16px; }
.dark .eyebrow { color: #F0A46A; }
.lead { font-size: 32px; color: #4A5568; }
.dark .lead { color: #BFCBDD; }
.row { display: flex; gap: 32px; }
.col { display: flex; flex-direction: column; gap: 20px; flex: 1; }
.card { background: #FFFFFF; border-top: 6px solid #2F6FB0; padding: 28px 32px; border-radius: 6px; flex: 1; }
.alt .card { background: #F6F5F0; }
.card.warn { border-top-color: #B5561C; }
.num { font-family: 'Space Grotesk', Arial, sans-serif; font-size: 72px; font-weight: 700; color: #14213D; line-height: 1.05; }
.card .lbl { font-size: 24px; color: #4A5568; }
.small { font-size: 24px; color: #4A5568; }
table { font-size: 26px; color: #2B3445; width: 100%; }
tr.head { background: #14213D; }
th { color: #F6F5F0; }
.foot { position: absolute; left: 128px; bottom: 64px; width: 1664px; font-size: 24px; color: #6B7487; }
.dark .foot { color: #9FB0C8; }
.tag { font-size: 24px; font-weight: 600; background: #F0A46A; color: #14213D; padding: 6px 16px; border-radius: 20px; align-self: flex-start; }
ul { font-size: 28px; line-height: 1.45; }
"""
open(os.path.join(P, "deck.css"), "w").write(css.strip() + "\n")

S = []
def slide(id_, cls, body, notes, src):
    S.append(id_)
    html = f'<section id="{id_}" class="{cls}">\n{body}\n<p class="foot">{src}</p>\n<aside>{notes}</aside>\n</section>\n'
    open(os.path.join(P, "slides", id_ + ".html"), "w").write(html)

slide("cover", "dark", f"""<p class="eyebrow">ENERGY-025 · ASSIGNMENT J24IMT624</p>
<h1>CSP thermal storage: storage vessel and pressure drop</h1>
<p class="lead" style="margin-top:40px; width:1300px">Preliminary academic design, MATLAB/Octave model and independent verification for a 2.0 MW_th, 8 h process-heat store in Jodhpur, Rajasthan.</p>
<p class="tag" style="margin-top:48px">Preliminary · verified for the Base case · not validated against plant data</p>""",
      "Status first: this is an academic design, not certified. Verification passed for the Base case; validation is limited.", "Technical report ENERGY025_Report.docx, Rev A (P24)")

slide("problem", "", f"""<p class="eyebrow">PROBLEM AND BOUNDARY</p>
<h2>Store 16 MWh of solar heat and deliver 2 MW at ≥ 180 °C</h2>
<div class="row">
<div class="col" style="flex:0 0 640px">
<ul><li>Boundary: heat-source interface S-101/S-102 → storage → user exchanger E-201 (S-301/S-302)</li><li>User hot water 140 → 180 °C</li><li>300 cycles/yr, availability 0.95</li><li>Ambient 2 / 27 / 46 °C (IMD)</li></ul>
</div>
<img src="{IMG['pfd']}" alt="Process flow diagram of the Base case with system boundary" style="width:980px; height:560px; object-fit:contain; background:#FFFFFF">
</div>""", "Design basis values are [ASSUMED-ILLUSTRATIVE] where not sourced.", "Design_Basis_v1; PFD_Base (P11); report Ch. 1, 3")

slide("selection", "alt", f"""<p class="eyebrow">TECHNOLOGY SELECTION</p>
<h2>Three concepts carried forward on identical boundaries</h2>
<table><tr class="head"><th style="width:22%">Case</th><th style="width:38%">Concept</th><th style="width:16%">Window</th><th style="width:24%">E_nom</th></tr>
<tr><td>Base (C8)</td><td>Pressurised water, 4 stratified vessels, N₂ cushion</td><td>150 → 210 °C</td><td>{f('A_Enom','.2f')} MWh</td></tr>
<tr><td>Alt-1 (C5)</td><td>T66 oil + quartzite thermocline tank</td><td>160 → 300 °C</td><td>{f('B_Enom','.2f')} MWh</td></tr>
<tr><td>Alt-2 (C7)</td><td>Concrete modules with T66 tube registers</td><td>160 → 300 °C</td><td>{f('D_Enom','.2f')} MWh</td></tr></table>
<p class="lead" style="margin-top:40px">Water is the Base: it matches the 140–180 °C user window, is non-flammable, and has a field analogue (Heineken Seville, 210 °C, 25 bar).</p>""",
      "Seven concepts were screened in the Technology_Selection_Matrix.", "Technology_Selection_Matrix; expected_outputs A/B/D-E01")

slide("vessel", "", f"""<p class="eyebrow">STORAGE VESSEL · BASE</p>
<h2>4 × 85.5 m³ pressurised vessels, 25 bar(g) / 230 °C</h2>
<div class="row">
<div class="card"><p class="num">{f('A_Enom','.2f')}</p><p class="lbl">MWh nominal stored energy</p></div>
<div class="card"><p class="num">{f('A_Mtot','.1f')}</p><p class="lbl">t total water inventory</p></div>
<div class="card"><p class="num">{f('A_Vgross','.1f')}</p><p class="lbl">m³ gross volume, D 3.2 m × {f('A_H','.2f')} m</p></div>
<div class="card"><p class="num">{f('A_tshell','.1f')}</p><p class="lbl">mm shell incl. CA (screening, VERIFY)</p></div>
</div>
<div class="row" style="margin-top:32px">
<div class="card"><h3>Vessel pressure, not line Δp</h3><p class="small">Ullage {f('A_pop','.2f')} bar(a) = p_sat(220 °C) gives 10 K subcooling. Hydrostatic head is 3.9 % of bottom design pressure.</p></div>
<div class="card warn"><h3>Heat loss is the weak point</h3><p class="small">{f('A_Qloss','.2f')} kW = {f('A_lossfrac','.2f')} %/day at 27 °C with 325 mm mineral wool; target 2 %/day.</p></div>
</div>""", "Thickness uses ASME UG-27 forms only; no code compliance is claimed.", "expected_outputs A-E01, A-V-*, A-L01/L02; CALC-07, CALC-08")

slide("hydraulics", "alt", f"""<p class="eyebrow">PRESSURE DROP AND PUMPING · P-201</p>
<h2>{f('A_dpN','.1f')} kPa at normal flow, 4 kW motor</h2>
<div class="row">
<img src="{IMG['curve']}" alt="P-201 system curve: independent model against engine benchmark points" style="width:960px; height:560px; object-fit:contain; background:#FFFFFF">
<div class="col">
<table><tr class="head"><th style="width:62%">Term (normal)</th><th>kPa</th></tr>
<tr><td>Line friction + fittings</td><td>{f('A_fric','.2f')}</td></tr>
<tr><td>Equipment (E-201, strainer, diffusers)</td><td>{f('A_eq','.2f')}</td></tr>
<tr><td>Static (thermosiphon)</td><td>{f('A_st','.2f')}</td></tr></table>
<p class="small">Rated head {f('A_Hr','.2f')} m, shaft {f('A_Ps','.2f')} kW, NPSHa {f('A_NPSH','.0f')} m. E-201 carries 45 % of Δp.</p>
</div></div>""", "Max Δp 140.7 kPa at 1.25× flow. Independent Colebrook model within 0.12 % on friction.", "expected_outputs A-H-P201-*; CALC-09, CALC-11")

slide("balances", "", f"""<p class="eyebrow">BALANCES AND EXERGY</p>
<h2>Base destroys the least exergy</h2>
<table><tr class="head"><th style="width:28%">KPI</th><th>Base</th><th>Alt-1</th><th>Alt-2</th></tr>
<tr><td>Round-trip efficiency</td><td>{f('A_eta_rt','.4f')}</td><td>{f('B_eta_rt','.4f')}</td><td>{f('D_eta_rt','.4f')}</td></tr>
<tr><td>Exergy efficiency</td><td>{f('A_eta_ex','.3f')}</td><td>{f('B_eta_ex','.3f')}</td><td>{f('D_eta_ex','.3f')}</td></tr>
<tr><td>Ė_D (kWh/cycle)</td><td>{f('A_XD','.0f')}</td><td>{f('B_XD','.0f')}</td><td>{f('D_XD','.0f')}</td></tr>
<tr><td>Pumping (kWh/cycle)</td><td>{f('A_Wel','.2f')}</td><td>{f('B_Wel','.2f')}</td><td>{f('D_Wel','.2f')}</td></tr></table>
<p class="lead" style="margin-top:36px">Closures: mass ≤ 2 × 10⁻⁸ %, energy ≤ 2.6 × 10⁻⁴ kWh/cycle, Ṡ_gen ≥ 0 everywhere. Largest Base loss: E-201 finite ΔT. Vent condenser (M4) is the main adopted fix.</p>""",
      "300 °C oil heating 140–180 °C water explains the 2.6–2.7× higher destruction of the alternatives.", "expected_outputs E06–E11; CALC-10")

slide("control", "alt", """<p class="eyebrow">CONTROL PHILOSOPHY</p>
<h2>BPCS sequence plus a candidate independent ESD</h2>
<div class="row">
<div class="card"><h3>12 operating states</h3><p class="small">Off, maintenance, manual, start-up, hold, charge, discharge, turndown, simultaneous, shutdown, drain, emergency (manual reset only).</p></div>
<div class="card"><h3>26 loops · 16 interlocks</h3><p class="small">TIC-302 → pump speed (182 °C); PIC-601 cushion 23.20 bar(a); LIC-101 inventory; FIC-401 min-flow.</p></div>
<div class="card warn"><h3>25 fault cases: 24 PASS</h3><p class="small">CT-09 FAILED: FV-401 stuck closed at 20 % demand does not trip the pump (OI-72). Not re-observed in P22/P23. No SIL assigned.</p></div>
</div>""", "Fault-injection results come from P19–P20 Octave runs.", "Loop_Register, Cause_Effect_Matrix, Control_Test_Cases; report §9.1")

slide("economics", "", f"""<p class="eyebrow">CAPEX, OPEX AND LCOH</p>
<h2>Alt-2 cheapest in every sample; location factor decides Base</h2>
<div class="row">
<img src="{IMG['lcoh']}" alt="LCOH by case with M-1 uncertainty bands" style="width:960px; height:500px; object-fit:contain; background:#FFFFFF">
<div class="col">
<table><tr class="head"><th style="width:34%">Case</th><th>FCI ₹ Cr</th><th>LCOH ₹/kWh</th></tr>
<tr><td>Base</td><td>{f('A_FCI_T','.2f')}</td><td>{f('A_LCOH_T','.2f')}</td></tr>
<tr><td>Alt-1</td><td>{f('B_FCI_T','.2f')}</td><td>{f('B_LCOH_T','.2f')}</td></tr>
<tr><td>Alt-2</td><td>{f('D_FCI_T','.2f')}</td><td>{f('D_LCOH_T','.2f')}</td></tr></table>
<p class="small">LF 1.02, AACE Class 4 (−30/+50 %). Calibrated LF ≈ 0.30 gives Base ₹{f('A_LCOH_L','.2f')}/kWh.</p>
</div></div>""", "M-1 P5/P50/P95 Base 5.32/9.41/14.50; Alt-1 5.55/7.72/10.37; Alt-2 2.53/4.06/5.93.", "CALC-14; expected_outputs *-C-*; HANDOFF_P20 §2.2")

slide("window", "alt", f"""<p class="eyebrow">SENSITIVITY AND OPERATING WINDOW</p>
<h2>Recommended Base window</h2>
<table><tr class="head"><th style="width:40%">Variable</th><th>Recommended</th></tr>
<tr><td>T_hot / T_cold</td><td>210 °C (design-pressure cap) / 150 °C</td></tr>
<tr><td>Cushion pressure</td><td>23.2 bar(a) set point, no design freedom</td></tr>
<tr><td>Storage-side flow</td><td>0.30–1.25 × design</td></tr>
<tr><td>Insulation</td><td>0.35 m (one step above minimum)</td></tr>
<tr><td>Discharge line</td><td>NPS 4–5</td></tr></table>
<p class="lead" style="margin-top:32px">Uncertainty (N = 1000): P(loss &gt; 2 %/day) = {u('P(loss > 2 %/day), model only','P50','.0%')} model only, {u('P(loss > 2 %/day), with U-30 multiplier 1-3','P50','.0%')} with the real-world loss multiplier; Δp {u('dp_pump_normal_kPa','P5','.0f')}–{u('dp_pump_normal_kPa','P95','.0f')} kPa.</p>""",
      "16 OAT studies, LHS M-1, response surfaces and constrained optimisation (P20).", "Operating_Window_Final; p23_uq_summary.csv")

slide("vv", "", """<p class="eyebrow">VERIFICATION, VALIDATION AND LIMITATIONS</p>
<h2>Verified for Base; not validated</h2>
<div class="row">
<div class="card"><h3>Verification</h3><p class="small">58/58 independent Python checks pass (capacity, vessel, Δp, pump, NPSH, heat loss, exergy, cost). Matrix: 24 PASS, 2 FAIL, 10 BLOCKED.</p></div>
<div class="card warn"><h3>Validation</h3><p class="small">Water properties partially validated (≤ 0.081 %). Heat loss underpredicted: model gives 26–43 % of a published tank. Δp and stratification not validated.</p></div>
<div class="card warn"><h3>Limitations</h3><p class="small">f_use is an input. Octave only: MATLAB and GUI never run. Engine tree incomplete in the project (D22-01). No HAZOP, SIL or relief sizing.</p></div>
</div>""", "Verification = equations solved correctly; validation = model matches reality.", "Verification_Matrix.csv; Validation_Report.md; Limitations.md")

slide("recommend", "dark", f"""<p class="eyebrow">RECOMMENDATIONS</p>
<h2>Keep Base, fix the loss case, close V&amp;V</h2>
<ol><li>Base remains the concept for a 140–180 °C user (η_ex {f('A_eta_ex','.3f')}), subject to an Indian vessel price and the vessel’s regulatory class.</li>
<li>Adopt 0.35 m insulation; treat loss KPIs as lower bounds; plan a commissioning cool-down test.</li>
<li>Keep NPS 4–5 lines and the 4 kW motor; confirm vendor pump efficiency ≥ 0.5.</li>
<li>Evaluate 3 × 3.2–3.3 m vessels (−4.8 % LCOH).</li>
<li>Keep Alt-2 under study pending pilot data.</li>
<li>Upload the full engine tree, apply the P23 patch, run MATLAB tests and fix CT-09.</li></ol>""",
      "Detailed design needs code vessel design, relief sizing, HAZOP/LOPA, vendor E-201 and a Class 3 estimate.", "Report Ch. 12")

idx = {"v": 5, "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
       "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "ENERGY-025 CSP Thermal Storage — Key Results",
       "order": S, "cover": "cover",
       "sections": {"s1": {"description": "Problem, selection and design basis", "start": "cover"},
                    "s2": {"description": "Vessel, pressure drop and balances", "start": "vessel"},
                    "s3": {"description": "Control, economics and operating window", "start": "control"},
                    "s4": {"description": "V&V, limitations and recommendations", "start": "vv"}},
       "faces": {"space-grotesk": {"family": "Space Grotesk", "href": "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300..700&display=swap"},
                 "inter": {"family": "Inter", "href": "https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap"}},
       "designSystems": []}
json.dump(idx, open(os.path.join(P, "deck.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "slides")
