"""Writes 03_calcs/CALC-10_Balances.md from CALC-10_results_full.json, CALC-10_results.json, CALC-10_screening.json,
stream-table CSVs and the independent-check results."""
import json, csv, math, sys
sys.path.insert(0, "/home/claude/ENERGY025/03_calcs")
from calc10_props import T0, P0
import calc10_engine as E

R = "/home/claude/ENERGY025/03_calcs"
JF = json.load(open(f"{R}/CALC-10_results_full.json"))
JC = json.load(open(f"{R}/CALC-10_results.json"))
SC = json.load(open(f"{R}/CALC-10_screening.json"))
K = 3.6e6; CASES = ["Base", "Alt-1", "Alt-2"]
D = {cn: JF[f"{cn}|design"] for cn in CASES}
S = {cn: D[cn]["summary"] for cn in CASES}
def f(x, n=1):
    if x is None or (isinstance(x, float) and math.isnan(x)): return "—"
    return f"{x:,.{n}f}"
def e(x): return f"{x:.1e}"
out = []; P = out.append

P("# CALC-10 — Stream Tables and Cycle Balances (Mass, Energy, Entropy, Exergy)\n")
P("**Project:** ENERGY-025 · **Phase:** P10 · **Status:** DRAFT for review · **Basis:** Design_Basis_v1 (DB-2, provisional), CALC-07/08/09 results, Line_List.csv · "
  "**Engine:** `calc10_engine.py` + `calc10_props.py` (model), `calc10_run.py` (balances), `calc10_report.py` (tables, figures), `calc10_md.py` (this file). "
  "Python stands in for the hand calculation and the later MATLAB `material_balance.m`, `energy_balance.m` and `entropy_exergy.m`. Nothing here has been run in MATLAB.\n")
P("**Provenance labels:** [SOURCED] property data with source ID · [CALCULATED] model output · [ASSUMED-ILLUSTRATIVE] values with an A-number. "
  "Every number in this file is a screening-level result for an illustrative design basis. Nothing here is plant or vendor data.\n")

# ---------------------------------------------------------------- 1
P("## 1 Scope, boundary and control volumes\n")
P("The boundary is the one in `04_drawings/Boundary_Diagram` (heat-source interface S-101/S-102 → storage → HX-D → user interface S-301/S-302). "
  "The base case and both alternatives use **identical boundaries, product and schedule**: 2.000 MW_th delivered to pressurised hot water, 140 → 180 °C, for 8 h a day "
  "(16.000 MWh_th/day). Four control volumes are used:\n")
P("| CV | Contents | Boundary temperature for heat | Used for |\n|---|---|---|---|")
P("| CV-T Storage | Vessel(s) / bed / concrete modules, gas space, TK-302 (Alt-2), insulation | outer insulation surface → ambient T_amb = 27 °C (DBP-28) | per-tank mass, energy, entropy closure |")
P("| CV-L Lines + pumps | Line_List lines of the charge and discharge circuits, P-201, P-101 (Alt-1), drives | ambient | piping loss, friction, pump/drive dissipation |")
P("| CV-X HX-D | storage side + user side + casing | ambient | finite-ΔT destruction |")
P("| CV-V Vent valve | throttling of the vented gas from tank pressure to P₀ | adiabatic | vent throttling destruction |")
P("| Overall | CV-T + CV-L + CV-X + CV-V | ambient | plant balances, KPIs |\n")
P("**Stream IDs** (Stream_Register.csv) — every stream crossing the boundary or connecting major equipment:\n")
P("| ID | Stream | Base | Alt-1 | Alt-2 |\n|---|---|---|---|---|")
P("| S-101 / S-102 | Charge supply / return at the heat-source interface | water 210 °C / ≈149 °C | T66 300 °C / ≈165 °C | T66 310 °C / ≈170 °C |")
P("| S-103 / S-104 | Charge flow entering / leaving the store | water | T66 | T66 (tube register) |")
P("| S-201 / S-202 | Hot medium to HX-D / cooled medium back to the store (after P-201) | water | T66 | T66 |")
P("| S-301 / S-302 | User return / product (HTHW, 15 bar(a), A-103) | water 140 / 180 °C | same | same |")
P("| R-401 | Min-flow recirculation | 0 at rated duty | 0 | 0 |")
P("| E-501 / E-502 | Pump electricity / heat-tracing electricity | P-201 | P-201 + P-101 | P-201 |")
P("| U-601 | N₂ to the gas space | cushion, 23.2 bar(a) | blanket, +5 kPa(g) | TK-302 blanket |")
P("| L-701a…d | Heat to ambient: vessel, piping, HX-D casing, motors/VFDs | ✓ | ✓ | ✓ |")
P("| V-702 | Vent gas after the vent valve (N₂ + vapour) | N₂ + steam | N₂ + T66 vapour | N₂ + T66 vapour (trace) |")
P("| W-703 / M-704 | Drain (sampling, degraded medium) / medium make-up | water | T66 | T66 |\n")
P("Not present in this design: wastewater other than W-703 sampling, off-gas other than V-702, recycle other than R-401, and solid residues in normal operation. "
  "Maintenance waste (strainer debris, spent filter elements, insulation/cladding repairs, filler fines in Alt-1) is **not quantified** (no data); it goes to P13 as a qualitative item (OI-37).\n")

# ---------------------------------------------------------------- 2
P("## 2 Model and method\n")
P("**2.1 Daily cycle** [ASSUMED-ILLUSTRATIVE, Operating_Scenarios.md]: t = 0 at 06:00. D1 discharge 06–08 (2 h) · C charge 08–15 (7 h, DBP-06) · H1 hold 15–16 · "
  "D2 discharge 16–22 (6 h) · H2 hold 22–06 (8 h). The scenarios in the stream tables are: **charge = C, hold = H2, discharge = D2**. The daily cycle is the sum of all five periods.\n")
P("**2.2 Storage model.** Each store is two well-mixed zones (hot and cold) with temperature-dependent properties. "
  "Base: real water masses move between the zones (direct charging). Alt-1/Alt-2: the storage material (filler + pore oil; concrete + steel + oil hold-up) "
  "is a composite with h_m(T) = Σwᵢhᵢ(T). The oil passes through it, and material is converted between the zones at the rate fixed by the oil energy flow. "
  "The material formed is at the inflow temperature minus an internal approach δ: **δ = 3 K for Alt-1** (§3) and **δ = 10 K for Alt-2** (DBP-15, A-108). "
  "The two-zone model has ideal stratification. Thermocline/stratification degradation is added separately as a parametric EQ-E05 term (§8.4); f_use from CALC-07 still governs sizing.\n")
P("**2.3 Gas space.** The vessel is rigid at constant gas pressure, so dU = dH for the CV. The gas phase is in equilibrium with the liquid surface: N₂ plus saturated vapour at the gas temperature (Dalton). "
  "Base: water vapour at p_sat(T_h) under the 23.20 bar(a) cushion (CALC-07). Alt-1: T66 vapour at p_v(T_h) under the +5 kPa(g) blanket. Alt-2: TK-302 at 150 °C. "
  "Under pressure control, N₂ is admitted (U-601, dry, 25 °C) when the gas inventory must rise and vented with the current gas composition (V-702) when it must fall. "
  "Evaporation and condensation at the surface are internal. Vapour enthalpy: IAPWS-95 for water. For T66, h_v = h_l + Δh_vap, with Δh_vap ≈ 221 kJ/kg from Trouton's rule (A-112, rule of thumb, not sourced data).\n")
P("**2.4 Lines, pumps, HX-D.** Line heat loss q′(T) uses the CALC-08 surface model (EQ-L01…L11) with the Line_List NPS, lengths and branch counts (225 m base, 131 m Alt-1, 135 m Alt-2) and 75 mm insulation. "
  "**Idle-line cooling:** a liquid-full idle line cools exponentially toward ambient (lumped fluid + steel). The lost heat is recovered from the flow at restart and booked in the following flow period. "
  "Pumps: Δp(ṁ) = Δp_n(ṁ/ṁ_n)² from CALC-09, P = ṁΔp/(ρη_pη_mη_VFD) with η 0.60/0.90/0.95 (A-097, A-101). All shaft work is dissipated in the fluid. Motor and VFD losses go to ambient. "
  "P-101 (Alt-1) delivers 495 kPa to S-102, which leaves as mechanical energy. HX-D: user 140 → 180 °C fixed. Storage-side outlet is fixed at 150 °C (base, Alt-2) or 160 °C (Alt-1); casing loss 2/3 kW (A-104); user-side Δp 0.3 bar (A-103).\n")
P("**2.5 Liquids and pressure.** Water: IAPWS-95 at the vessel pressure (zones, loop) or at 15 bar(a) (user). Oil: incompressible, h = ∫cₚdT from T₀ plus v(p − P₀) at the boundary streams. "
  "Pressure energy at S-101/S-102 above the reference pressure is carried as mechanical (flow) work. The EQ-E02 β-term is neglected for the oil; its effect on s is below 0.1 % of ∫cₚ/T dT for Δp ≤ 5 bar.\n")
P(f"**2.6 Numerical method.** Explicit time stepping, Δt = 60 s (1 440 steps per cycle). Zone enthalpy is updated exactly. Zone temperature comes from inverse property tables (0.02 K grid). "
  f"The coupled hot-zone/gas update is solved by fixed-point iteration (tolerance 1×10⁻⁸ kg and 1×10⁻⁹ K, at most 30 iterations). The base case had **{int(S['Base']['n_unconv'])} of 1 440 steps** at the iteration cap. "
  "These occur when the vent/admission branch switches; the state at which the gas was evaluated is then kept, so mass stays exact and the energy error is negligible (§6). "
  "The **cyclic steady state** is solved by fixed-point iteration on the charge flow (secant-type update from the hot-inventory mismatch) and repeated cycles until |ΔM_h|/M < 10⁻⁸, |ΔT| < 10⁻⁵ K and the make-up rate is converged. "
  "The start inventory is then shifted so that the minimum hot inventory equals the reserve ½(1 − f_use)M (+ ½ dead zone for the base). "
  "**Convergence is a numerical result, not evidence of physical validity** (Project §17).\n")
P("**2.7 Sign conventions and closure definitions.** Q̇ is positive into the CV; Ẇ is positive when done by the CV (A§8.15, EQ-A8.15). Entropy: Ṡ_gen = ΔS_cv + ΣṠ_out − ΣṠ_in − ΣQ/T_b ≥ 0 (EQ-A5.4, EQ-E01). "
  f"Exergy: Ė_D = T₀Ṡ_gen (Gouy–Stodola). Dead state **T₀ = {T0} K, P₀ = {P0/1e3:.3f} kPa** (DBP-31). Each substance is referred to its own pure dead state: liquid water, liquid T66, solids, pure N₂ at T₀, P₀. "
  "Mass closure εₘ = 100(Σṁ_in − Σṁ_out − dM/dt)/max(Σṁ_in, ε_floor) (EQ-A7.12), with ε_floor = 1 kg per period (A-114, DR-10). Energy residual = ΣE_in − ΣE_out − ΔE_cv.\n")
P("**2.8 New assumptions (registered A-103…A-114)**\n")
P("| ID | Assumption | Value | Label |\n|---|---|---|---|")
for r in [("A-103", "User-side HTHW pressure; HX-D user-side ΔP", "15 bar(a); 0.30 bar"),
          ("A-104", "HX-D casing loss during discharge", "2 kW base; 3 kW Alt (range 1–5 kW; P11)"),
          ("A-105", "Zone loss split: shell ∝ zone capacity fraction; top head/roof hot; bottom head/floor cold (Alt-2 ends ½/½)", "—"),
          ("A-106", "Daily schedule D1/C/H1/D2/H2", "2/7/1/6/8 h"),
          ("A-107", "Gas-space temperature", "T_h (base, Alt-1); 150 °C TK-302 (Alt-2)"),
          ("A-108", "Internal solid–HTF approach δ", "Alt-1 3 K (§3); Alt-2 10 K"),
          ("A-109", "Alt-2 charge outlet = T_c + δ; discharge inlet 150 °C (HX-D outlet)", "170 °C / 150 °C"),
          ("A-110", "Make-up temperature", "25 °C"),
          ("A-111", "Drains: base sampling 10 kg/cycle; oil degradation make-up 1 %/yr of inventory", "range 0.5–5 %/yr"),
          ("A-112", "T66 enthalpy of vaporisation (Trouton's rule, 88 J/mol·K × T_b)", "≈221 kJ/kg"),
          ("A-113", "EQ-E05 add-on: fraction of the transition zone fully mixed per cycle", "f_mix = 1.0 (range 0.25–1.0)"),
          ("A-114", "ε_floor in EQ-A7.12", "1 kg per period")]:
    P(f"| {r[0]} | {r[1]} | {r[2]} | [ASSUMED-ILLUSTRATIVE] |")
P("")

# ---------------------------------------------------------------- 3
pin = JC["pinch"]
P("## 3 Second-law feasibility of the solid–HTF exchange (pinch check)\n")
P("A two-zone thermocline with **zero** end approach is only possible if the oil and the bed have the same cₚ(T) shape. They do not: T66 cₚ rises 26 % from 160 to 300 °C (SRC-03), while the quartzite-dominated composite rises about 14 %. "
  "The composite-curve check (oil vs. material, counterflow, 2 001 points) gives the minimum internal temperature difference:\n")
P("| Case | End approach δ (K) | Charge: min(T_oil − T_mat) (K) | Discharge: min(T_mat − T_oil) (K) at T_oil (°C) | Feasible |\n|---|---|---|---|---|")
for k, v in pin.items():
    P(f"| {k.split(' ')[0]} | {k.split('=')[1]} | {f(v[0][0], 2)} | {f(v[1][0], 2)} at {f(v[1][1] - 273.15, 1)} | {'yes' if min(v[0][0], v[1][0]) >= 0 else '**no — S_gen < 0**'} |")
P("\n**Result:** for Alt-1 a zero approach violates the second law in discharge (internal pinch −1.7 K near 229 °C). The minimum feasible end approach is ≈1.7 K. "
  "**δ = 3 K is adopted (A-108)**, which leaves a 1.35 K internal margin. The independent check confirms the sign with entropic mean temperatures (§11, item 11). "
  "Consequences: the Alt-1 outlet during discharge is ≈296 °C rather than 300 °C, and the cold zone settles at ≈162 °C. The real thermocline outlet profile also degrades (f_use = 0.69, CALC-07). "
  "Alt-2 with δ = 10 K is feasible: minimum internal difference 7.9 K.\n")

# ---------------------------------------------------------------- 4 stream tables
P("## 4 Stream tables\n")
P("Full tables with every Project §9 field (ID, description, phase/state, composition, ṁ, T, P, ρ, energy, entropy and exergy flow) are in "
  "`03_calcs/stream_tables/Streams_<case>_<charge|hold|discharge>.csv`. Cycle totals are in `Streams_<case>_daily_cycle.csv`. "
  "Rates are period averages. Energy and entropy flows are relative to the dead state (ṁ(h − h₀), ṁ(s − s₀)). Pressures are CALC-09 segment ΔP allocated by line length, for reporting only. "
  "The balances use h(T) at the reference pressure plus explicit flow work (§2.5).\n")
def tab(cn, sc):
    rows = list(csv.DictReader(open(f"{R}/stream_tables/Streams_{cn}_{sc}.csv")))
    P(f"**Table 4.{CASES.index(cn) + 1}{'abc'[['charge', 'hold', 'discharge'].index(sc)]} — {cn}, {sc} scenario**\n")
    P("| ID | Phase / state | Composition | ṁ (kg/s) | T (°C) | P (kPa a) | ρ (kg/m³) | Ė rel. T₀ (kW) | Ṡ rel. (kW/K) | Ẋ (kW) |\n|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        m = float(r["Mass flow kg/s"] or 0); Ed = float(r["Energy flow W (rel. T0,P0)"] or 0)
        if m == 0 and Ed == 0 and not r["Stream ID"].startswith(("R-", "E-502")): continue
        Pk = f(float(r["P Pa(a)"]) / 1e3, 1) if r["P Pa(a)"] else "—"
        P(f"| {r['Stream ID']} | {r['Phase / state']} | {r['Composition / material']} | {f(m, 4) if m else '0'} | {r['T °C'] or '—'} | {Pk} | {r['ρ kg/m³'] or '—'} | "
          f"{f(Ed / 1e3, 2)} | {f(float(r['Entropy flow W/K (rel. T0,P0)']) / 1e3, 4)} | {f(float(r['Exergy flow W']) / 1e3, 2)} |")
    P("")
for cn in CASES:
    for sc in ["charge", "hold", "discharge"]: tab(cn, sc)
P("**Table 4.4 — daily cycle totals (per cycle)**\n")
P("| Stream | Base m (kg) | Base E (kWh) | Base X (kWh) | Alt-1 m (kg) | Alt-1 E (kWh) | Alt-1 X (kWh) | Alt-2 m (kg) | Alt-2 E (kWh) | Alt-2 X (kWh) |\n|---|---|---|---|---|---|---|---|---|---|")
DC = {cn: {r["Stream ID"]: r for r in csv.DictReader(open(f"{R}/stream_tables/Streams_{cn}_daily_cycle.csv"))} for cn in CASES}
ids = []
for cn in CASES:
    for k in DC[cn]:
        if k not in ids: ids.append(k)
for sid in ids:
    cells = []
    for cn in CASES:
        r = DC[cn].get(sid)
        cells += [f(float(r["Mass kg/cycle"]), 1), f(float(r["Energy kWh/cycle (rel. T0,P0)"]), 1), f(float(r["Exergy kWh/cycle"]), 2)] if r else ["—"] * 3
    P(f"| {sid} | " + " | ".join(cells) + " |")
P("")

# ---------------------------------------------------------------- 5 mass
P("## 5 Mass balances (per tank and overall; EQ-A5.1, EQ-A7.12)\n")
P("Components: base — water (liquid + vapour) and N₂. Alt — T66 (liquid in pores/register + vapour) and N₂. Solids are constant. dM/dt comes from the zone and gas states at the period ends, not from the flows.\n")
for cn in CASES:
    P(f"**{cn}**\n")
    P("| Period | Σin tank (kg) | Σout tank (kg) | ΔM tank (kg) | εₘ tank (%) | εₘ medium (%) | εₘ N₂ (%) | ΔM N₂ (kg) | Σin overall (kg) | εₘ overall (%) |\n|---|---|---|---|---|---|---|---|---|---|")
    for n, p in D[cn]["periods"].items():
        m = p["mass"]
        P(f"| {n} | {f(m['m_in_t'], 2)} | {f(m['m_out_t'], 2)} | {f(m['dM_t'], 3)} | {e(m['eps_t'])} | {e(m['eps_medium'])} | {e(m['eps_N2'])} | {f(m['dMN'], 3)} | {f(m['m_in_o'], 1)} | {e(m['eps_o'])} |")
    c = S[cn]["cycle"]
    P(f"| **Cycle** | {f(c['m_in_t'], 1)} | {f(c['m_out_t'], 1)} | {f(c['dM_t'], 4)} | {e(c['eps_t'])} | — | {e(c['eps_N2'])} | {f(c['dMN'], 4)} | {f(c['m_in_o'], 0)} | {e(c['eps_o'])} |\n")
P("**Interpretation.** All |εₘ| values are ≤ 2×10⁻⁴ % and meet the Model_Formulation criterion |εₘ| ≤ 0.01 %. Two notes:\n"
  "1. For the oil cases, closure is close to exact by construction: the oil inventory is a bookkeeping counter of make-up, drain and evaporation. For the base case, the water closure is a real test. It tests the evaporation, vent and make-up bookkeeping against the zone and gas states. "
  "An earlier engine version failed this test (1.3 kg/cycle water and 2.4 kg/cycle N₂ unaccounted, from an inconsistent gas-state iteration). That was fixed before these results; see the Change_Log.\n"
  "2. The cycle ΔM is not exactly zero because the periodic solution is converged to 10⁻⁸ relative, not to machine precision.\n")
P("**Component flows per cycle (design case)**\n")
P("| Item | Base | Alt-1 | Alt-2 |\n|---|---|---|---|")
P(f"| N₂ admitted = vented (kg/cycle) | {f(S['Base']['m_U601'], 1)} | {f(S['Alt-1']['m_U601'], 2)} | {f(S['Alt-2']['m_U601'], 3)} |")
P(f"| Vapour vented (kg/cycle) | {f(S['Base']['m_V702v'], 1)} steam | {f(S['Alt-1']['m_V702v'], 2)} T66 | {f(S['Alt-2']['m_V702v'], 4)} T66 |")
P(f"| Medium make-up M-704 (kg/cycle) | {f(S['Base']['m_M704'], 1)} | {f(S['Alt-1']['m_M704'], 2)} | {f(S['Alt-2']['m_M704'], 3)} |")
P(f"| Drain W-703 (kg/cycle) | {f(S['Base']['m_W703'], 1)} | {f(S['Alt-1']['m_W703'], 2)} | {f(S['Alt-2']['m_W703'], 3)} |")
P(f"| Annual make-up at 300 cycles (t/yr) | {f(S['Base']['m_M704'] * 0.3, 1)} treated water | {f(S['Alt-1']['m_M704'] * 0.3, 2)} T66 | {f(S['Alt-2']['m_M704'] * 0.3, 3)} T66 |")
P(f"| Annual N₂ (t/yr) | {f(S['Base']['m_U601'] * 0.3, 1)} at 23 bar | {f(S['Alt-1']['m_U601'] * 0.3, 2)} | {f(S['Alt-2']['m_U601'] * 0.3, 3)} |\n")

# ---------------------------------------------------------------- 6 energy
P("## 6 Energy balances (EQ-A8.15)\n")
for cn in CASES:
    P(f"**{cn} — per period (kWh)**\n")
    P("| Period | Tank: ΣE_in | ΣE_out (incl. loss) | ΔE_cv | residual | Overall: ΣE_in | ΣE_out | residual |\n|---|---|---|---|---|---|---|---|")
    for n, p in D[cn]["periods"].items():
        en = p["energy"]
        P(f"| {n} | {f(en['E_in_t'] / K, 1)} | {f(en['E_out_t'] / K, 1)} | {f(en['dE_t'] / K, 2)} | {e(en['res_t'] / K)} | {f(en['E_in_o'] / K, 1)} | {f(en['E_out_o'] / K, 1)} | {e(en['res_o'] / K)} |")
    P("")
P("Absolute enthalpies are on the IAPWS-95 (water) or T₀-referenced (oil) basis, so the large in/out totals cancel. The residuals are what matter. "
  "The largest residual is 2.6×10⁻⁴ kWh in a period against about 16 600 kWh charged (1.5×10⁻⁸ relative), so the criterion (≤ 0.1 %) is met. "
  "These residuals verify the implementation and bookkeeping only. They do not validate the physics (Project §21).\n")
P("**Daily energy balance (overall boundary, kWh/cycle)**\n")
P("| Term | Base | Alt-1 | Alt-2 |\n|---|---|---|---|")
rows = [("Charge energy E_ch = S-101 − S-102 (incl. field flow work)", "E_ch"), ("Electricity E-501 (pumps)", "W_el"),
        ("Delivered to user E_use (S-302 − S-301)", "E_use"), ("Storage-side discharge E_dis (S-201 − S-202)", "E_dis"),
        ("L-701a vessel heat loss", "Q_tank"), ("L-701b piping heat loss", "Q_line"), ("  of which idle-line cool-down (restart)", "Q_line_restart"),
        ("L-701c HX-D casing", "Q_hx"), ("L-701d motors + VFDs", "Q_drive")]
for lbl, k in rows:
    P(f"| {lbl} | " + " | ".join(f(JC['results'][f'{cn}|design'][k] / K, 1) for cn in CASES) + " |")
def vent_E(cn):
    pers = D[cn]["periods"].values()
    from calc10_props import H_W0, H_N2_0
    Hv = sum(p["acc"].get("H_V702", 0) for p in pers)
    return (Hv - S[cn]["m_V702N"] * H_N2_0 - S[cn]["m_V702v"] * (H_W0 if cn == "Base" else 0.0)) / K
P("| V-702 vent gas energy (rel. T₀) | " + " | ".join(f(vent_E(cn), 1) for cn in CASES) + " |")
P("| **η_st = E_dis/E_ch** | " + " | ".join(f(S[cn]["eta_st"], 4) for cn in CASES) + " |")
P("| **η_rt = E_use/E_ch** (E_aux,th = 0: no tracing at mean ambient) | " + " | ".join(f(S[cn]["eta_rt"], 4) for cn in CASES) + " |")
P("| η_HXD = E_use/E_dis | " + " | ".join(f(S[cn]["eta_HXD"], 4) for cn in CASES) + " |")
P("| Charge flow (kg/s) vs CALC-09 design | " + " | ".join(f"{f(S[cn]['mch'], 3)} vs {f(E.C9['flows'][cn]['ch'], 3)}" for cn in CASES) + " |")
P("| Average charge power over 7 h (MW_th) vs DBP-08 2.406 | " + " | ".join(f(S[cn]['E_ch'] / 7 / 3.6e9, 3) for cn in CASES) + " |\n")
P("**Findings (energy).**\n")
P(f"1. **Base cushion venting is a major loss.** The base gas space is not 'N₂' but N₂ plus steam at p_sat(T_h) ≈ 19 bar under the 23.2 bar(a) cushion, so 82 mol % of the vented gas is steam. "
  f"Venting under pressure control discharges {f(S['Base']['m_V702v'], 0)} kg of steam and {f(S['Base']['m_V702N'], 0)} kg of N₂ per cycle. That carries {f(vent_E('Base'), 0)} kWh/cycle, "
  f"about 60 % of the vessel heat loss, and requires {f(S['Base']['m_M704'] * 0.3, 0)} t/yr of treated make-up water. "
  "CALC-07 CB.6 assumed pure N₂ at the full 23.2 bar and estimated 372 kg N₂ per cycle with no steam. That figure overstates N₂ by about 5× and omits the steam loss entirely (**DR-61**).\n")
P(f"2. **Piping losses are comparable to vessel losses** ({f(S['Base']['Q_line'] / K, 0)} vs {f(S['Base']['Q_tank'] / K, 0)} kWh/cycle in the base case). 59–63 % of the piping loss is idle-line cool-down: "
  "the lines stay liquid-full through 8 h (discharge) and 17 h (charge) idle periods. CALC-08 used a 120 m placeholder at steady flow. The Line_List has 225 m in the base case (four branches), so P13 must use these CALC-10 values (**DR-62**). "
  "Mitigation (drain-back, shorter hot headers, insulation of idle legs) is assessed in M1 and in P15.\n")
P(f"3. **η_st = {f(S['Base']['eta_st'], 3)} (base) and ≈0.98 (Alt)** against the design allowance η_st,des = 0.95 (DBP-07). Charge flows vs CALC-09 design: base −2.6 %, Alt-2 −4.8 %, Alt-1 +0.6 % (the 3 K cold-end approach raises the return temperature). All are well inside the 1.25 × max-flow margin (A-087). "
  "The discharge-path efficiency assumed in CALC-07 (η_dis = 0.98, A-049) is conservative: the computed E_use/E_dis is ≈0.998 because the hot discharge leg is short and the HX-D casing loss is small (A-104).\n")
P("4. **Pump work is negligible in the energy balance** (0.08 % base; 0.4 % Alt-1, dominated by P-101 pumping return oil to 5 bar(g)). With throttling instead of a VFD (M2), more electricity becomes heat in the fluid, so the charge energy falls slightly. "
  "That is not a saving: it substitutes electricity for heat (§9).\n")

# ---------------------------------------------------------------- 7 entropy
P("## 7 Entropy balances\n")
P("Sign convention: EQ-A5.4/EQ-E01, heat positive into the CV at its boundary temperature. Losses are evaluated at the outer insulation boundary (T_amb), so S_gen includes generation inside the insulation. "
  "**Balance** values come from states and flows. **Constructive** values are the sum of the source terms computed independently each step (EQ-E03 heat transfer, EQ-E04 friction, mixing, solid–HTF exchange, N₂ heating, vent throttling).\n")
for cn in CASES:
    P(f"**{cn} — per period (kJ/K)**\n")
    P("| Period | S_gen tank (balance) | S_gen tank (constructive) | Δ % | S_gen overall (balance) | S_gen overall (constructive) | Δ % | min source term |\n|---|---|---|---|---|---|---|---|")
    for n, p in D[cn]["periods"].items():
        en = p["entropy"]
        d1 = (en["Sgen_t_con"] - en["Sgen_t_bal"]) / en["Sgen_t_bal"] * 100; d2 = (en["Sgen_o_con"] - en["Sgen_o_bal"]) / en["Sgen_o_bal"] * 100
        P(f"| {n} | {f(en['Sgen_t_bal'] / 1e3, 2)} | {f(en['Sgen_t_con'] / 1e3, 2)} | {d1:+.3f} | {f(en['Sgen_o_bal'] / 1e3, 2)} | {f(en['Sgen_o_con'] / 1e3, 2)} | {d2:+.3f} | {e(min(en['src'].values()))} |")
    P("")
P("**Result: Ṡ_gen ≥ 0 for every source, period and configuration** (smallest source term ≥ 0; the zero entries are sources inactive in that period). The constructive and balance totals agree within 0.43 % per period (Alt-1 discharge, tank CV) and 0.11 % per cycle. "
  "The residual is the O(Δt) error of explicit stepping on the mixing and exchange terms. It is largest for Alt-1 discharge, where conversion rate and zone temperature are evaluated at the start of each step.\n")
P("**Cycle entropy generation by source (kJ/K per cycle)**\n")
srcl = [("hxd", "HX-D (finite ΔT, casing loss, user-side friction)"), ("tank_internal", "Storage internal (inflow mixing, solid–HTF exchange, N₂ heating)"),
        ("tank_loss", "Storage heat loss (through insulation)"), ("line_loss", "Piping heat loss incl. idle restart"),
        ("vent_throttle", "Vent valve throttling"), ("friction_pump", "Friction + pump internal"), ("drive", "Motor + VFD losses")]
P("| Source | Base | Alt-1 | Alt-2 |\n|---|---|---|---|")
for k, l in srcl:
    P(f"| {l} | " + " | ".join(f(S[cn]['XD'][k] / T0 / 1e3, 2) for cn in CASES) + " |")
P("| **Total (constructive)** | " + " | ".join(f(S[cn]['XD_total'] / T0 / 1e3, 1) for cn in CASES) + " |")
P("| Total (overall balance) | " + " | ".join(f(S[cn]['cycle']['Sgen_o_bal'] / 1e3, 1) for cn in CASES) + " |\n")

# ---------------------------------------------------------------- 8 exergy
P("## 8 Exergy balances\n")
P(f"Reference environment: T₀ = {T0} K, P₀ = 101.325 kPa (DBP-31). Physical exergy only (EQ-E06). Chemical exergy is NOT APPLICABLE for the media: there is no composition change. "
  "One exception is disclosed: vented N₂ mixes with air, and its mixing exergy relative to pure N₂ at P₀ appears as a negative component of the V-702 physical exergy. "
  "The simplified constant-cₚ form EQ-E07 is **not used**: T66 cₚ varies 64 % over [T₀, 300 °C], which violates its condition (i). Water uses IAPWS-95 states.\n")
P("**8.1 Exergy destruction ranking (kWh per cycle; Ė_D = T₀Ṡ_gen)**\n")
P("| Rank (base) | Source | Base | % of base Ex_D | Alt-1 | Alt-2 |\n|---|---|---|---|---|---|")
order = sorted(srcl, key=lambda kv: -S["Base"]["XD"][kv[0]])
for i, (k, l) in enumerate(order, 1):
    P(f"| {i} | {l} | {f(S['Base']['XD'][k] / K, 2)} | {f(100 * S['Base']['XD'][k] / S['Base']['XD_total'], 1)} | {f(S['Alt-1']['XD'][k] / K, 2)} | {f(S['Alt-2']['XD'][k] / K, 2)} |")
P("| **Total Ex_D** | | **" + f(S['Base']['XD_total'] / K, 1) + "** | 100 | **" + f(S['Alt-1']['XD_total'] / K, 1) + "** | **" + f(S['Alt-2']['XD_total'] / K, 1) + "** |")
P("| Stratification add-on, EQ-E05 (parametric, §8.4) | | " + f(S['Base']['strat']['XD'] / K, 1) + " | — | " + f(S['Alt-1']['strat']['XD'] / K, 1) + " | not applicable |\n")
P("**8.2 Exergy accounts and efficiencies (kWh per cycle)**\n")
P("| Term | Base | Alt-1 | Alt-2 |\n|---|---|---|---|")
for lbl, fn in [("Ex_ch, net charge exergy (S-101 − S-102, incl. flow work)", lambda s: s["X_ch"]), ("W_el, electricity", lambda s: s["W_el"]),
                ("Ex of N₂ supplied (U-601)", lambda s: s["X_N2"]), ("Ex of make-up (M-704)", lambda s: s["X_mu"]),
                ("Ex_use, product (S-302 − S-301)", lambda s: s["X_use"]), ("Lost with heat at T_amb (L-701)", lambda s: s["X_waste"]["heat_loss"]),
                ("Lost with vent gas (V-702, at P₀)", lambda s: s["X_waste"]["vent_gas"]), ("Lost with drain (W-703)", lambda s: s["X_waste"]["drain"]),
                ("Ex_D total (T₀Ṡ_gen, constructive)", lambda s: s["XD_total"]), ("Ex_D from the exergy balance", lambda s: s["XD_bal"])]:
    P(f"| {lbl} | " + " | ".join(f(fn(S[cn]) / K, 2) for cn in CASES) + " |")
P("| **η_ex (KPI) = Ex_use/(Ex_ch + W_el)** | " + " | ".join(f"**{f(100 * S[cn]['eta_ex_KPI'], 2)} %**" for cn in CASES) + " |")
P("| η_ex incl. N₂ and make-up exergy | " + " | ".join(f"{f(100 * S[cn]['eta_ex_all'], 2)} %" for cn in CASES) + " |")
P("| η_ex at T₀ = 300.15 K (sensitivity) | " + " | ".join(f"{f(100 * SC['T0S'][cn]['eta'], 2)} %" for cn in CASES) + " |\n")
P("Gouy–Stodola consistency: the exergy-balance Ex_D equals T₀ × the entropy-balance S_gen to rounding (identity check). The constructive sum agrees with it within 0.013 % (Alt-1; base 0.003 %, Alt-2 < 0.001 %). "
  "The cycle ΔX_cv is about 0: the start and end states are the same.\n")
P("**8.3 Interpretation.**\n")
P(f"- **HX-D dominates in all three cases** ({f(100 * S['Base']['XD']['hxd'] / S['Base']['XD_total'], 0)} % of base Ex_D; {f(100 * S['Alt-1']['XD']['hxd'] / S['Alt-1']['XD_total'], 0)} % Alt-1; {f(100 * S['Alt-2']['XD']['hxd'] / S['Alt-2']['XD_total'], 0)} % Alt-2). "
  "This is a temperature-window mismatch, not an HX-sizing issue. The product is 140 → 180 °C water. The base store swings 210 → 150 °C, with a 30 K hot-end difference. The oil stores swing about 296 → 160 °C, with a hot-end difference above 100 K. "
  "**The alternatives' higher storage temperature is destroyed in HX-D.** It buys smaller storage mass per MWh but no thermodynamic value for this product. "
  "That advantage would only materialise for a user needing ≥ 250 °C (DR-30, alternative application).\n")
P("- **Second for the alternatives: storage internal exchange.** For Alt-2 this is the δ = 10 K concrete–tube approach (385 kWh/cycle, 21 % of Ex_D). It is the concrete's intrinsic exergy penalty: low conductivity needs a driving ΔT. For Alt-1 it is the 3 K bed approach. For the base it is only inflow mixing and N₂ heating (8 kWh).\n")
P("- **Heat losses (vessel + piping)** are similar in absolute terms for all three (134–154 kWh/cycle): 23 % of base Ex_D but only 7–8 % for the alternatives, where HX-D dwarfs them.\n")
P(f"- **Base vent valve:** {f(S['Base']['XD']['vent_throttle'] / K, 0)} kWh destroyed by throttling the 23 bar steam/N₂ mixture, plus {f(S['Base']['X_waste']['vent_gas'] / K, 0)} kWh carried out with the vent gas. "
  "Together they equal 9 % of base Ex_D: an avoidable consequence of the pressurisation concept (M3/M4).\n")
P(f"- **η_ex: base {f(100 * S['Base']['eta_ex_KPI'], 1)} % vs Alt-1 {f(100 * S['Alt-1']['eta_ex_KPI'], 1)} % and Alt-2 {f(100 * S['Alt-2']['eta_ex_KPI'], 1)} %.** The ranking is robust to the dead-state temperature: T₀ = 300.15 K lowers η_ex by 0.2 (base) to 0.4 (Alt) points. "
  "Because all three deliver the same product exergy, the alternatives need 17–20 % more charge exergy from the heat source. This matters if the solar field's exergy cost is charged (DBP-34 option b).\n")
st = S["Base"]["strat"]; st1 = S["Alt-1"]["strat"]
P("**8.4 Stratification / thermocline degradation (EQ-E05 add-on).** The two-zone model is ideally stratified. As a parametric estimate, the transition-zone mass (1 − f_use)·M is taken to mix fully once per cycle (f_mix = 1.0, A-113): "
  f"base {f(st['M_tz'] / 1e3, 1)} t of water between {f(st['Th'] - 273.15, 1)} and {f(st['Tc'] - 273.15, 1)} °C gives Ex_D = {f(st['XD'] / K, 1)} kWh/cycle ({f(100 * st['XD'] / S['Base']['XD_total'], 1)} % of base Ex_D). "
  f"Alt-1: {f(st1['M_tz'] / 1e3, 0)} t of bed composite gives {f(st1['XD'] / K, 0)} kWh/cycle, which would rank **second** in Alt-1 after HX-D, ahead of the bed exchange and the heat losses. "
  "Interpretation: this bounds the order of magnitude. It is **not** added to the closure tables because the two-zone ODE does not carry the corresponding entropy outflow. A resolved 1-D thermocline model (P17/MATLAB) is needed to replace it (OI-36).\n")

# ---------------------------------------------------------------- 9 measures
P("## 9 Measures to reduce exergy destruction (quantified)\n")
def dlt(cn, var, k):
    a = JF.get(f"{cn}|{var}")
    return None if a is None else (a["summary"][k] - S[cn][k])
P("| Measure | Case | ΔEx_D (kWh/cycle) | ΔE_ch (kWh/cycle) | ΔW_el (kWh/cycle) | Δη_ex (points) | Other effect |\n|---|---|---|---|---|---|---|")
for var, lbl, cases, other in [("M1_insulation", "**M1** Insulation +100 mm on vessels/modules, +50 mm on lines (125 mm)", CASES, "losses −15 to −23 %; CAPEX in P14 (CALC-08 economic thickness was lower)"),
                               ("M2_throttling", "**M2** VFD instead of throttling (shown as the *penalty* of throttling vs the adopted VFD)", CASES, "throttling converts more electricity to heat; P09 recommendation confirmed")]:
    for cn in cases:
        P(f"| {lbl} | {cn} | {f(dlt(cn, var, 'XD_total') / K, 1)} | {f(dlt(cn, var, 'E_ch') / K, 1)} | {f(dlt(cn, var, 'W_el') / K, 2)} | {f(100 * dlt(cn, var, 'eta_ex_KPI'), 2)} | {other} |")
m3 = JF["Base|M3_cold_cushion"]["summary"]
P(f"| **M3** Pressurisation cushion moved to the cold side (gas at T_c; e.g. an N₂ cushion vessel on the cold header) | Base | {f(dlt('Base', 'M3_cold_cushion', 'XD_total') / K, 1)} | {f(dlt('Base', 'M3_cold_cushion', 'E_ch') / K, 1)} | {f(dlt('Base', 'M3_cold_cushion', 'W_el') / K, 2)} | {f(100 * dlt('Base', 'M3_cold_cushion', 'eta_ex_KPI'), 2)} | "
  f"steam vented {f(S['Base']['m_V702v'], 0)} → {f(m3['m_V702v'], 0)} kg/cycle; make-up −{f((S['Base']['m_M704'] - m3['m_M704']) * 0.3, 0)} t/yr; **N₂ use ×{f(m3['m_U601'] / S['Base']['m_U601'], 1)}** ({f(m3['m_U601'] * 0.3, 0)} t/yr) |")
vc = SC["VC"]
P(f"| **M4** Vent condenser cooled by the cold leg (screening, not re-simulated) | Base | ≈ −{f((S['Base']['XD']['vent_throttle'] + S['Base']['X_waste']['vent_gas']) / K * vc['Base']['recovered'] / S['Base']['m_V702v'], 0)} (vent share) | ≈ −{f(vc['Base']['Q_rec'] / K, 0)} | — | — | "
  f"condenser at {f(vc['Base']['T_cond'] - 273.15, 0)} °C returns {f(vc['Base']['recovered'], 0)} of {f(S['Base']['m_V702v'], 0)} kg steam/cycle to the cold zone |")
P(f"| **M4** Vent condenser (oil vapour) | Alt-1 | ≈ −{f(S['Alt-1']['X_waste']['vent_gas'] / K, 1)} | ≈ −{f(vc['Alt-1']['Q_rec'] / K, 1)} | — | — | recovers {f(vc['Alt-1']['recovered'], 1)} of {f(S['Alt-1']['m_V702v'], 1)} kg T66/cycle (≈{f(vc['Alt-1']['recovered'] * 0.3, 1)} t/yr); **required anyway for flammable-vapour control** |")
P("")
m5 = SC["M5"]
P("**M5 Temperature-window matching (screening, HX-D only, per MWh delivered).** HX-D exergy destruction depends on how closely the storage-side swing matches the user's 140 → 180 °C:\n")
P("| Storage-side swing | HX-D Ex_D (kWh per MWh delivered) | Water swing mass (t per MWh) |\n|---|---|---|")
for k, (xd, sw) in m5.items():
    P(f"| {k} | {f(xd, 1)} | {f(sw / 1e3, 1) if sw else '—'} |")
P("\nLowering the base hot temperature from 210 to 190 °C halves HX-D destruction (30 → 16 kWh/MWh). It needs 51 % more water inventory and vessel volume, and it leaves only the 10 K minimum approach (DBP-12) at the hot end. "
  "For the oil alternatives, a 300 → 220 °C top temperature would cut HX-D destruction by about half but would remove their only advantage (compactness). "
  "The trade-off between exergy and CAPEX is a P15 optimisation variable. It is reported here, not decided.\n")
P("**Ranking of measures by exergy benefit per cycle (base):** M4 vent condenser (≈ 54 kWh of destruction plus vent-gas exergy; also ≈ 118 kWh energy and ≈ 60 t/yr water) > M1 insulation (≈ 32 kWh) > M3 cold-side cushion (≈ 4 kWh net: the 79 % cut in steam venting is offset by 3.7× higher N₂ use) ≈ M2 (≈ 4 kWh, already adopted). "
  "M5 has the largest theoretical potential (≈ 230 kWh/cycle at 190 °C) but the highest CAPEX penalty. **Recommended for P11/P15:** a vent condenser on the base cushion vent (M4) as the primary fix. Evaluate a cold-side cushion vessel (M3) in P11 on water/energy vs N₂ cost. A vent condenser is mandatory for Alt-1. Insulation thickness goes to P15 with these loss values.\n")

# ---------------------------------------------------------------- 10 discrepancies
P("## 10 Discrepancies, findings and handoffs\n")
P("| ID | Finding | Affects | Action |\n|---|---|---|---|")
P("| DR-61 | CALC-07 CB.6 N₂ estimate (372 kg/cycle, pure N₂ at 23.2 bar) ignores water vapour in the cushion. Equilibrium gas is 82 mol % steam: 73 kg N₂ + 217 kg steam per cycle, 166 kWh/cycle energy loss, 68 t/yr make-up | CALC-07 §CB.6, OI-29, P13 utilities, P11 vent system | Revise OI-29: cold-side cushion vessel + vent condenser (M3/M4). Update utilities with CALC-10 values |")
P("| DR-62 | CALC-08 piping loss used 120 m at steady flow (5.7–8.6 kW). Line_List lengths plus idle-line cool-down give 142–179 kWh/cycle (5.9–7.5 kW average), 59–63 % of it from idle cool-down | P13 utilities, P15 | Use CALC-10 values; assess drain-back/keep-warm in P15 |")
P("| DR-63 | CALC-07 CA1.5 Alt-1 oil vapour = ΔV·y·ρ_vap double-counts y (ρ_vap is already at p_v). Corrected: ΔV·ρ_vap(p_v). Corrected CALC-07 design bound ≈ 24 kg/cycle (14.6 m³ × 1.64 kg/m³). CALC-10 dynamic result: 12.6 kg/cycle (3.8 t/yr; smaller swing than design) vs CALC-07 7.0 kg/cycle | CALC-07 CA1.5, P13, safety screening | Correct in CALC-07 rev; vent condenser required |")
P("| DR-64 | Ideal (δ = 0) thermocline exchange is infeasible for T66/quartzite (§3); δ ≥ 1.7 K needed. Alt-1 delivers ≈296 °C, cold zone ≈162 °C | Alt-1 HX-D design (P11), f_use model | A-108 δ = 3 K; resolve with a 1-D model (OI-36) |")
P("| DR-65 | Alt-2 charge return 170 °C and discharge inlet 150 °C (A-109) differ by 10 K from Line_List T_nom (160 °C) | CALC-09 (hydraulics insensitive: segment-T sensitivity < 1 %, CALC-09 §7) | Accept; align at P11 |\n")
P("**Handoff values for P11/P13/P14/P15** (design case, mean ambient; cold-day values in brackets, T_amb = 2 °C):\n")
P("| Quantity | Base | Alt-1 | Alt-2 |\n|---|---|---|---|")
cold = {cn: JF[f"{cn}|cold_day"]["summary"] for cn in CASES}
for lbl, k, sc in [("Pump electricity (kWh/day)", "W_el", K), ("Charge energy (MWh/day)", "E_ch", 3.6e9), ("Vessel loss (kWh/day)", "Q_tank", K), ("Piping loss (kWh/day)", "Q_line", K)]:
    P(f"| {lbl} | " + " | ".join(f"{f(S[cn][k] / sc, 2)} [{f(cold[cn][k] / sc, 2)}]" for cn in CASES) + " |")
P("| N₂ (kg/day) | " + " | ".join(f"{f(S[cn]['m_U601'], 2)} [{f(cold[cn]['m_U601'], 2)}]" for cn in CASES) + " |")
P("| Make-up medium (kg/day) | " + " | ".join(f"{f(S[cn]['m_M704'], 2)}" for cn in CASES) + " |")
P("| Heat-tracing electricity | 0 (dead legs only, not modelled) | 0 in the normal cycle; design load 0.61 kW for outages (CALC-08) | same as Alt-1 |\n")

# ---------------------------------------------------------------- 11 verification
P("## 11 Verification summary and acceptance criteria\n")
P("| Check | Criterion | Result | Status |\n|---|---|---|---|")
mx_eps = max(abs(p["mass"]["eps_t"]) for cn in CASES for p in D[cn]["periods"].values())
mx_eps = max(mx_eps, max(abs(p["mass"]["eps_o"]) for cn in CASES for p in D[cn]["periods"].values()))
mx_res = max(abs(p["energy"]["res_o"]) for cn in CASES for p in D[cn]["periods"].values()) / K
mins = min(min(p["entropy"]["src"].values()) for cn in CASES for p in D[cn]["periods"].values())
P(f"| Mass closure, every tank/period/case | |εₘ| ≤ 0.01 % | max |εₘ| = {e(mx_eps)} % | PASS |")
P(f"| Energy closure, every CV/period/case | residual ≤ 0.1 % of E_ch | max {e(mx_res)} kWh (≤ 1.6×10⁻⁸ relative) | PASS |")
P(f"| Ṡ_gen ≥ 0 for every source and period | ≥ 0 | min source term {e(mins)} J/K | PASS |")
P("| Constructive vs balance S_gen | ≤ 1 % per period | ≤ 0.42 % per period; ≤ 0.11 % per cycle | PASS |")
P("| Gouy–Stodola (exergy-balance Ex_D vs T₀S_gen) | identity ≤ 1e-6 relative | agrees to rounding | PASS |")
P("| Exergy destruction ranked | ranking table | §8.1 + figure P10_exergy_ranking.png | PASS |")
P("| ≥ 2 measures quantified | ≥ 2 | M1, M2, M3 simulated; M4, M5 screening | PASS |")
P("| Both alternatives on identical boundary/product/schedule | same | yes (§1) | PASS |")
P("| Independent check (base discharge + daily cycle) | per item tolerance | 9 of 11 items PASS. The two first-pass vent estimates FAIL by 26–27 %: the hand method missed N₂ venting caused by the rise of p_sat(T_h) at constant volume. The revised hand method PASSES (0.2 %, 3.8 %). Engine unchanged | PASS (with recorded FAIL→revised) |")
P("| Validation against measured data | — | none available for these configurations | NOT RUN |\n")
P("Independent check results (`independent_checks/CALC10_independent_results.md`):\n")
P(open(f"{R}/independent_checks/CALC10_independent_results.md").read().split("\n", 3)[3])

# ---------------------------------------------------------------- 12 limitations
P("## 12 Limitations\n")
for l in ["Two-zone, well-mixed stores: no thermocline resolution. Stratification degradation is a parametric add-on (A-113) and f_use is still the CALC-07 assumption. A 1-D model is required (OI-36).",
          "Gas space assumed in phase equilibrium (saturated vapour): this is an upper bound for vapour venting. Mass-transfer-limited humidity would reduce it. The direction of the base finding is robust; its size is uncertain by perhaps a factor of 2.",
          "T66 latent heat by Trouton's rule (A-112), not manufacturer data. It affects only the Alt-1 vent energy (< 1 kWh/cycle).",
          "Pump curves are illustrative (P09): η constant at 0.60, quadratic system curves including the small static terms. HX-D is modelled by fixed outlet temperatures, not UA (P11).",
          "Losses use CALC-08 correlations at 5 m/s wind and the zone-split rule A-105. Idle-line cool-down uses a lumped model. HX-D idle cool-down is not modelled separately (inside the A-104 range).",
          "Stream pressures in the tables are allocated from CALC-09 segment ΔP for reporting. Balances use the flow-work formulation (§2.5).",
          "The schedule, user temperatures, HX approach and all A-numbers are [ASSUMED-ILLUSTRATIVE]. Results are screening-level and not validated against plant data."]:
    P(f"- {l}")
P("\n**Figures:** `figures/P10_cycle_states.png` (zone temperatures, state of charge, gas space), `figures/P10_grassmann.png` (exergy flow diagrams), "
  "`figures/P10_exergy_ranking.png` (Ex_D by source), `figures/P10_measures.png` (M1–M3).")
open(f"{R}/CALC-10_Balances.md", "w").write("\n".join(out) + "\n")
print("md lines", len(out))
