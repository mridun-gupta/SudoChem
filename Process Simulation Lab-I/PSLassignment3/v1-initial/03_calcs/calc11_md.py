"""Writes 03_calcs/CALC-11_Equipment_Design.md from CALC-11_results.json and the datasheet index."""
import json, math
R = "/home/claude/ENERGY025/03_calcs"
J = json.load(open(f"{R}/CALC-11_results.json")); IDX = json.load(open(f"{R}/Datasheets/index.json"))
C9 = json.load(open(f"{R}/CALC-09_results.json"))
f = lambda x, n=1: f"{x:,.{n}f}"
out = []; P = out.append
P("# CALC-11 — Equipment Selection, Discharge Heat Exchangers and Auxiliaries\n")
P("**Project:** ENERGY-025 · **Phase:** P11 · **Status:** DRAFT (preliminary, academic screening) · **Engine:** `calc11_engine.py` (design), `calc11_datasheets.py` (datasheets, register), `04_drawings/p11_drawings.py` (drawings, instrument index, tag check). Python stands in for hand calculation and the later MATLAB `equipment_sizing.m`. Nothing was run in MATLAB.\n")
P("Labels: [CALCULATED] model output; [ASSUMED-ILLUSTRATIVE] A-numbers; [SOURCED] SRC-numbers. No vendor model numbers (SR-8). No code compliance is claimed (SR-6).\n")
P("## 1 Equipment list and datasheets\n")
P(f"{len(IDX)} datasheets cover every major item of the three configurations (`03_calcs/Datasheets/DS_*.md`, also `Datasheets_P11.xlsx`, one sheet each). Each has the 25 fields formed by the union of assignment §11.28–42 and Project §10 (tag/service, type, sparing, phase, capacity and turndown, normal/min/max flow, normal/design T and P, MOC, dimensions, duty/area, ΔP and head, power, insulation basis, corrosion/fouling allowance, nozzles, instrumentation, utilities, relief/safeguards, footprint, maintenance access, standard to verify, assumptions/margins, equations and calc references, normal/upset checks). `01_registers/Equipment_Register.csv` links every tag to its datasheet, calc and drawing.\n")
P("| Case | Datasheets |\n|---|---|")
for c in ["Base", "Alt-1", "Alt-2"]:
    P(f"| {c} | " + "; ".join(f"{d['tag']} ({d['title']})" for d in IDX if d["case"] == c) + " |")
P("\n**Items assessed and not required.** *Drain/melt tank:* no freezing medium in any case (water, T66 with 11 °C pumpability), so no melt tank is needed. The oil cases need a drain/first-fill tank TK-703 (drain-back for outages, CALC-08 §5). *Ventilation (A§11.18):* all equipment is outdoors. Motors and VFDs dissipate ≈2–9 kWh/day (CALC-10 L-701d), so MCC-room ventilation is an electrical-design item (P13). *Waste treatment (A§11.19):* no continuous effluent. Base sampling (10 kg/day) and the inspection drains go via SC-701/X-703. Oil drains and degraded oil go to TK-703 and licensed disposal (P13).\n")
P("## 2 Discharge heat exchanger E-201 (all cases)\n")
P("**Objective.** Size HX-D for 2.0 MW to the user (HTHW 140 → 180 °C, 15 bar(a), A-103) plus the casing loss (A-104). Keep the storage-side ΔP within the 0.5 bar allowance already used for the pumps (A-088, OI-34) and the user side within 0.5 bar (A-119).\n")
P("**Method.**\n"
  "- **EQ-X01** ΔT_lm,cf = (ΔT₁ − ΔT₂)/ln(ΔT₁/ΔT₂).\n"
  "- **EQ-X03** ε-NTU for counterflow. **EQ-X05** ε for one 1-shell/2N-pass shell and for N such shells in series: ε₁ = 2{1 + C_r + √(1+C_r²)·(1+e^{−NTU₁√(1+C_r²)})/(1−e^{−NTU₁√(1+C_r²)})}⁻¹ and ε = [((1−ε₁C_r)/(1−ε₁))^N − 1]/[((1−ε₁C_r)/(1−ε₁))^N − C_r]. Source: Incropera et al., standard text, not opened in this phase.\n"
  "- F = NTU_cf/NTU_N, with the design rule F ≥ 0.80. A 1-1 single-pass shell is true counterflow, so F = 1.\n"
  "- **EQ-X06** tube side: Gnielinski Nu = (f/8)(Re − 1000)Pr/[1 + 12.7(f/8)^½(Pr^⅔ − 1)], with Petukhov f = (0.790 ln Re − 1.64)⁻² (valid 3×10³ ≤ Re ≤ 5×10⁶). ΔP = N_p[fL/d_i + 4]ρv²/2; the 4 velocity heads per pass for return losses are A-118.\n"
  "- **EQ-X07** shell side, Kern (1950): h = 0.36(k/D_e)Re^0.55 Pr^⅓; ΔP = f G_s² D_s(N_b + 1)/(2ρD_e), with f = exp(0.576 − 0.19 ln Re). D_e = 1.10/d_o·(p² − 0.907 d_o²) is derived here from the hydraulic diameter of the triangular unit cell; Kern's printed constant is 0.917, which changes D_e by < 1 %.\n"
  "- **EQ-X04** 1/U_o = 1/h_o + R_fo + d_o ln(d_o/d_i)/(2k_w) + (d_o/d_i)R_fi + d_o/(d_i h_i).\n\n"
  "Tube 19.05 × 1.65 mm, triangular pitch 1.25 d_o, bundle fill 0.90 of the circle, shell clearance 15 mm (A-117). Fouling 0.0002 m²K/W each side (A-116). Area margin 15 % (A-115). "
  "The search covered 1-2N shells (N with F ≥ 0.80, 2 or 4 tube passes) and 1-1 counterflow shells (1–4 in series), L ∈ {2.44, 3.66, 4.88, 6.10} m and baffle spacing 0.3–1.0 D_s. It selected the fewest shells, then the smallest area, that meet the ΔP budgets and validity ranges.\n")
P("| Item | Base (water/water) | Alt-1 (T66/water) | Alt-2 (T66/water) |\n|---|---|---|---|")
H = J["hx"]
rows = [("Storage-side T in → out (°C)", lambda h: f"{f(h['hot']['Tin'] - 273.15, 1)} → {f(h['hot']['Tout'] - 273.15, 0)}"), ("User side (°C)", lambda h: "140 → 180"),
        ("Storage / user flow (kg/s)", lambda h: f"{f(h['hot']['m'], 2)} / {f(h['cold']['m'], 2)}"), ("Duty Q (MW)", lambda h: f(h["Q"] / 1e6, 3)),
        ("ΔT₁ / ΔT₂ (K)", lambda h: f"{f(h['dT1'], 1)} / {f(h['dT2'], 1)}"), ("ΔT_lm,cf (K)", lambda h: f(h["LMTD"], 2)),
        ("C_r; ε", lambda h: f"{f(h['Cr'], 3)}; {f(h['eps'], 3)}"), ("NTU counterflow", lambda h: f(h["NTU_cf"], 2)),
        ("F for N 1-2N shells (N = 1…4)", lambda h: ", ".join(("infeasible" if not s["F"] else f(s["F"], 3)) for s in h["shells"][:4])),
        ("**Selected arrangement**", lambda h: f"**{h['N']} × {'1-1 counterflow' if h['type'] == '1-1' else '1-' + str(h['Np'])} shells**"),
        ("Tube side / shell side fluid", lambda h: f"{h['tube_stream']} / {h['shell_stream']}"), ("Tubes per shell; L (m)", lambda h: f"{h['Nt']}; {h['L']}"),
        ("Shell ID (mm); baffle spacing (mm)", lambda h: f"{f(h['Ds'] * 1e3, 0)}; {f(h['B'] * 1e3, 0)}"), ("Tube v (m/s); Re_t; h_i (W/m²K)", lambda h: f"{f(h['tube']['v'], 2)}; {f(h['tube']['Re'], 0)}; {f(h['tube']['h'], 0)}"),
        ("Shell Re_s; h_o (W/m²K)", lambda h: f"{f(h['shell']['Re'], 0)}; {f(h['shell']['h'], 0)}"), ("U clean / fouled (W/m²K)", lambda h: f"{f(h['U_clean'], 0)} / {f(h['U'], 0)}"),
        ("Sourced typical U range, SRC-54 (W/m²K)", lambda h: "800–1500 (water–water)" if h["tube_fluid"] == h["shell_fluid"] else "350–700 (light oils–water)"),
        ("A required / installed (m²)", lambda h: f"{f(h['A_req'], 1)} / {f(h['A_inst'], 1)} (+{f(100 * h['margin'], 0)} %)"),
        ("ΔP tube / shell, all shells (kPa)", lambda h: f"{f(h['dP_tube'] / 1e3, 1)} / {f(h['dP_shell'] / 1e3, 1)}")]
for l, fn in rows: P(f"| {l} | " + " | ".join(fn(H[c]) for c in ["Base", "Alt-1", "Alt-2"]) + " |")
P("\n**Substitution example (base).** ε = Q/[C_min(T_h,in − T_c,in)] with C_min = C_storage = 2.002 MW / " + f(H['Base']['hot']['Tin'] - 423.15, 1) + " K = " + f(H['Base']['Ch'] / 1e3, 1) + " kW/K, giving ε = " + f(H['Base']['eps'], 3) + ".\n\n"
  "- C_r = " + f(H['Base']['Ch'] / 1e3, 1) + "/" + f(H['Base']['Cc'] / 1e3, 1) + " = " + f(H['Base']['Cr'], 3) + ".\n"
  "- NTU_cf = ln[(1 − εC_r)/(1 − ε)]/(1 − C_r) = " + f(H['Base']['NTU_cf'], 3) + ".\n"
  "- A single 1-2 shell is limited to ε₁ ≤ 2/(1 + C_r + √(1 + C_r²)) = " + f(H['Base']['shells'][0]['eps1_max'], 3) + " < " + f(H['Base']['eps'], 3) + ". It cannot reach the duty at any area: this is a **temperature cross**.\n"
  "- Two shells give F = 0.45 and three give F = " + f(H['Base']['F'], 3) + ".\n"
  "- A_req = NTU·C_min/U = " + f(H['Base']['NTU'], 3) + " × " + f(H['Base']['Ch'], 0) + " / " + f(H['Base']['U'], 0) + " = " + f(H['Base']['A_req'], 1) + " m².\n\n"
  "Dimensional check: [–]·[W/K]/[W/m²K] = m² ✓.\n")
P("**Interpretation.**\n")
P("1. **The base HX-D needs three shells in series.** The 10 K cold-end approach (DBP-12) plus the 210/150 vs 180/140 °C windows create a temperature cross. A single TEMA E-shell cannot do the duty. A counterflow plate-type exchanger is the usual alternative, but its rating at 27 bar(g)/230 °C must be confirmed with vendors (VERIFY; no data assumed).\n")
P("2. **For Alt-1, two single-pass (true counterflow) shells beat 1-2 shells.** The oil-side ΔP is low and the user water needs only a few tubes.\n")
P("3. **All three designs meet the 0.5 bar storage-side budget**, which closes OI-34. The pump head actually falls: the computed storage-side ΔP (base 41 kPa; oil 26–28 kPa) is below the 50 kPa assumed in CALC-09.\n")
P("4. **U agrees with the sourced typical ranges.** Base 1 284 W/m²K is inside 800–1 500. Oil cases 558–584 W/m²K are inside 350–700.\n")
P("5. **Uncertainty.** Kern's method can be ±25 % or worse for baffled shells (U-37); Bell-Delaware or vendor rating is needed for detailed design.\n")
P("**Normal and upset rating checks (fixed installed area, U scaled with film-coefficient flow dependence):**\n")
P("| Case | Check | U (W/m²K) | Q (MW) | User out (°C) | Storage out (°C) |\n|---|---|---|---|---|---|")
for c in ["Base", "Alt-1", "Alt-2"]:
    for k, v in H[c]["checks"].items():
        P(f"| {c} | {k} | {f(v['U'], 0)} | {f(v['Q'] / 1e6, 3)} | {f(v['Tc_out'] - 273.15, 1)} | {f(v['Th_out'] - 273.15, 1)} |")
P("\nAt design flows every unit delivers ≥ 2.0 MW with margin. At 30 % turndown the outlet temperatures stay in band once TIC-302 trims storage flow. "
  "The 1.25 × flow margin (A-087) covers a 10 K drop in storage inlet temperature (base 1.99 MW, essentially the duty). "
  "**User return 10 K hotter (150 °C) at the same user flow:** the HX transfers 1.75 MW (base) to 1.94 MW (Alt-1) and the user outlet rises to 185–189 °C. The user then needs only ≈ 1.5 MW to reach 180 °C, so the duty is met and TIC-302 cuts storage flow. "
  "If instead the user raised its flow to keep 2.0 MW at a 150 °C return, the base would need about 1.25 × storage flow (1.995 MW at 1.25 × even with the design user flow — conservative check). That sits at the edge of the A-087 pump margin and is recorded as an operating-window constraint for P15.\n")
P("## 3 Pump head update (closes OI-34 for hydraulics)\n")
P("| Pump | HX-D ΔP assumed → computed (kPa) | Δp normal (kPa) CALC-09 → CALC-11 | Head (m) | Rated shaft (kW) | Motor (kW) | OK |\n|---|---|---|---|---|---|---|")
for c, u in J["pump_update"].items():
    P(f"| {c} P-201 | 50 → {f(u['dP_hx_kPa'], 1)} | {f(u['dp_old_kPa'], 1)} → {f(u['dp_new_kPa'], 1)} | {f(u['H_old_m'], 1)} → {f(u['H_new_m'], 1)} | {f(u['P_shaft_rated_old_kW'], 2)} → {f(u['P_shaft_rated_new_kW'], 2)} | {u['motor_kW']} | {'✓' if u['motor_ok'] else '✗'} |")
P("\nP09 pump ratings stay valid (slightly conservative). Rated shaft power = 1.25 Q × 1.25² Δp × 1.10/η_p (A-087/A-090).\n")
A = J["aux"]
P("## 4 Vent condensers E-701\n")
b, a = A["E-701 Base"], A["E-701 Alt-1"]
P(f"**Base (measure M4).** The duty is the CALC-10 screening heat recovery spread over the 7 h charge: {f(b['Q_avg'] / 1e3, 1)} kW average, {f(b['Q_des'] / 1e3, 1)} kW design (×1.5, A-121). "
  f"Coolant: 1 kg/s slip-stream of the cold charge return, {f(b['T_cin'] - 273.15, 1)} → {f(b['T_cout'] - 273.15, 1)} °C. Gas {f(b['T_vin'] - 273.15, 1)} → {f(b['T_vout'] - 273.15, 1)} °C. "
  f"LMTD = {f(b['LMTD'], 1)} K. U = 500 W/m²K, the lower bound of SRC-54's 'vapours with some non-condensibles – water' (500–700). A_req = {f(b['Q_des'], 0)}/(500 × {f(b['LMTD'], 2)}) = {f(b['A_req'], 2)} m², installed {f(b['A_inst'], 2)} m². "
  f"It condenses ≈ {f(b['cond'], 0)} kg steam per cycle; ≈ {f(b['vent_after'], 1)} kg is still vented.\n")
P(f"**Alt-1.** Vapour {f(a['T_vin'] - 273.15, 0)} → {f(a['T_vout'] - 273.15, 0)} °C. Average duty {f(a['Q_avg'], 0)} W (sensible + latent with Trouton Δh_vap, A-112); design 1 kW. "
  f"The gas is ≈ 73 mol % N₂, so the film is gas-controlled: U = 20 W/m²K, from SRC-54 'gases (p = atm) – water' coolers 5–35. LMTD {f(a['LMTD'], 1)} K → A_req {f(a['A_req'], 2)} m², installed {f(a['A_inst'], 2)} m². "
  "A KO pot V-701 and a flame arrester FA-701 follow (R-22).\n")
P("## 5 Utility packages (base)\n")
n2, mu = A["PK-601"], A["PK-704"]
P(f"**PK-601 N₂.** Period-average admission rates from CALC-10 (kg/h): " + ", ".join(f"{k} {f(v, 2)}" for k, v in n2["rates_kg_h"].items()) +
  f". Peak {f(n2['peak'], 1)} kg/h; design max(15, 1.5 × peak) = {f(n2['design_kg_h'], 1)} kg/h. "
  f"Booster work, isothermal 7 → 26 bar(a): W = ṅRT ln(p₂/p₁) = {f(n2['W_iso_W'], 0)} W, so ≈ {f(n2['W_est_kW'], 1)} kW at 50 % isothermal efficiency (estimate). PSA power is vendor data and was NOT AVAILABLE.\n")
P(f"**PK-704 make-up.** {f(mu['without_M4'], 0)} kg/day without E-701 → {f(mu['with_M4'], 1)} kg/day with E-701 (residual vent steam + 10 kg sampling). A 1.0 m³ tank lasts ≈ {f(mu['days'], 0)} days.\n")
P("## 6 Control-valve Kv (preliminary)\n")
P("Kv = Q√(SG/ΔP), with Q in m³/h and ΔP in bar (IEC 60534 incompressible, non-choked). Min-flow valve FV-401 at 30 % of normal flow against 1.25 × rated head (≈ shut-off, illustrative curve):\n")
P("| Case | Q (m³/h) | ΔP (bar) | Kv | Kv selected (+25 %) |\n|---|---|---|---|---|")
for k, lab in [("FV-401", "Base"), ("FV-401 Alt-1", "Alt-1"), ("FV-401 Alt-2", "Alt-2")]:
    v = A[k]; P(f"| {lab} | {f(v['Q_m3h'], 2)} | {f(v['dp_bar'], 2)} | {f(v['Kv'], 2)} | {f(v['Kv_sel'], 2)} |")
P("\nCavitation check (base): downstream pressure ≈ 23 bar(a) ≫ p_v(150 °C) = 4.8 bar ✓. The N₂ valves PV-601A/B (≤ 15.6 kg/h) are sized by the vendor.\n")
P("## 7 Drawings and tag consistency\n")
P("Editable sources, with SVG and PDF exports in `04_drawings/`:\n"
  "- `PFD_Base.dot`, `PFD_Alt1.dot`, `PFD_Alt2.dot` (Graphviz): boundary shown dashed, stream IDs from Stream_Register.csv, stream summary box.\n"
  "- `PID_Sketch_Base.dot`: critical loop TK-101A (typical of A–D) + P-201A/B + E-201 + gas cushion, with ISA-style tags, maintenance isolation boundaries MIB-1/MIB-2, vents, drains, relief, sample points, bypass HV-201 and heat tracing.\n"
  "- `Process_Flowchart.mmd` (Mermaid, §19): inputs, calculations, decisions, closure/convergence checks, alarms/interlocks, exception handling, outputs.\n\n"
  "`04_drawings/Tag_Consistency_Check.txt` is an automatic check. Every tag on every drawing exists in Equipment_Register or Instrument_Index, every stream ID exists in Stream_Register, and every instrument tag in every datasheet exists in Instrument_Index. **Result: OVERALL PASS.**\n")
P("## 8 New assumptions and sources\n")
for a_ in ["A-115 HX area margin 15 %", "A-116 fouling 0.0002 m²K/W (water, T66) — TEMA tables not opened", "A-117 tube 19.05 × 1.65 mm CS, pitch 1.25 d_o triangular, bundle fill 0.90, shell clearance 15 mm",
           "A-118 tube-side return loss 4 velocity heads per pass", "A-119 HX ΔP budgets: storage 50 kPa (= A-088), user 50 kPa", "A-120 user-side design 16 bar(g)/230 °C",
           "A-121 E-701 design ×1.5 duty, ×1.25 area, coolant slip-stream 1 kg/s", "A-122 strainer aperture 0.5–1 mm", "A-123 N₂ purity ≥ 99.5 %, booster 2 × 100 %, receiver ≤ 0.9 m³",
           "A-124 drain via portable cooler/temporary route (no permanent drain cooler)", "A-125 tracing: base dead legs ≈ 40 m maintain 5 °C; oil lines 4 circuits", "A-126 TK-703 10 m³"]:
    P(f"- {a_} [ASSUMED-ILLUSTRATIVE]")
P("- SRC-54: 'Typical overall heat transfer coefficients (U-values)' table, energiazero.org PDF (https://www.energiazero.org/cartelle/macchine/Typical-Heat-Transfer-Coefficients-1.pdf), accessed 2026-11-21. The document is unattributed; secondary sites attribute the same values to Coulson & Richardson Vol. 6, Table 12.1, which was **not opened**. Quality: secondary, screening only.\n")
P("## 9 Limitations\n")
P("Shell-side Kern method, no Bell-Delaware leakage/bypass corrections, no vibration or thermal-stress checks. Mechanical design of the exchangers, PSV sizing, line-class/flange ratings and foundation design are NOT RUN (P14 or detailed design). "
  "The drawings are Graphviz sketches, not CAD P&IDs. The Alt-case P&ID is not drawn: the base critical loop is the deliverable, and the Alt instruments are listed in the Instrument_Index.\n")
open(f"{R}/CALC-11_Equipment_Design.md", "w").write("\n".join(out) + "\n")
print("ok", len(out))
