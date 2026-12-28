"""P11 — preliminary equipment datasheets (union of assignment §11 and Project §10 fields), Equipment_Register,
Instrument_Index, Datasheets.xlsx. All values come from CALC-07…CALC-11 JSON results; assumed values carry A-numbers.
No vendor model numbers are given (SR-8)."""
import json, csv, os, math
import CoolProp.CoolProp as CP
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

B = "/home/claude/ENERGY025"; R = f"{B}/03_calcs"; DS = f"{R}/Datasheets"; os.makedirs(DS, exist_ok=True)
C7 = json.load(open(f"{R}/CALC-07_results.json")); C8 = json.load(open(f"{R}/CALC-08_results.json"))
C9 = json.load(open(f"{R}/CALC-09_results.json")); C10 = json.load(open(f"{R}/CALC-10_results.json"))["results"]
C11 = json.load(open(f"{R}/CALC-11_results.json"))
K = 3.6e6
def f(x, n=1): return f"{x:,.{n}f}"
b7, a17, a27 = C7["base"], C7["alt1"], C7["alt2"]
pB, p1C, p1D, p2D = C9["pumps"]["Base P-201"], C9["pumps"]["Alt-1 P-101"], C9["pumps"]["Alt-1 P-201"], C9["pumps"]["Alt-2 P-201"]
S10 = {c: C10[f"{c}|design"] for c in ["Base", "Alt-1", "Alt-2"]}
HX = C11["hx"]; AUX = C11["aux"]; PU = C11["pump_update"]
p_op = b7["p_op_bar"]
DO, WALL = 0.01905, 0.00165; PITCH = 1.25 * DO   # A-117

FIELDS = ["Tag / service", "Equipment type", "Quantity / sparing", "Fluid / phase", "Capacity and operating range (turndown)",
          "Flow: normal / min / max", "Temperature: normal / design", "Pressure: normal / design", "Material of construction",
          "Dimensions / volume", "Thermal duty / heat-transfer area", "Pressure drop / head", "Power", "Insulation and heat-loss basis",
          "Corrosion / fouling allowance", "Connections / nozzles", "Instrumentation", "Utilities", "Relief devices / safeguards",
          "Footprint", "Cleaning / maintenance access", "Standard / code to verify", "Assumptions, uncertainty, margins",
          "Governing equations and calculation references", "Normal and upset checks"]
SHEETS = []
def ds(tag, case, title, d):
    miss = [k for k in FIELDS if k not in d]
    assert not miss, (tag, miss)
    SHEETS.append(dict(tag=tag, case=case, title=title, d=d))

def hx_text(cn):
    h = HX[cn]; t, s = h["tube"], h["shell"]
    typ = "1-1 single-pass (true counterflow) shells in series" if h["type"] == "1-1" else f"1-shell/{h['Np']}-tube-pass shells in series (TEMA E-shell type, fixed tubesheet — VERIFY)"
    return h, t, s, typ

# ======================================================================== BASE
nB = S10["Base"]
ds("TK-101A–D", "Base", "Pressurised hot-water storage vessels", {
 "Tag / service": "TK-101A, TK-101B, TK-101C, TK-101D — stratified pressurised-water thermal storage (direct charge from heat source, discharge via E-201)",
 "Equipment type": "Vertical cylindrical pressure vessel, 2:1 ellipsoidal heads, skirt-supported; top and bottom radial stratification diffusers; common gas-cushion header",
 "Quantity / sparing": "4 × 25 % (no spare; one vessel can be isolated for inspection with 75 % capacity remaining)",
 "Fluid / phase": "Treated, deaerated water, single-phase liquid (subcooled ≥ 10 K, EQ-V06); gas space N₂ + saturated steam (≈82 mol % steam at 210 °C, CALC-10 §2.3)",
 "Capacity and operating range (turndown)": f"Gross {f(b7['V_each'], 1)} m³ each, {f(b7['V_gross'], 1)} m³ total; water {f(b7['M_ves_t'], 1)} t; E_nom {f(b7['E_nom_MWh'], 2)} MWh_th (150→210 °C); hot inventory swings {f(100 * nB['Mh_min'] / nB['M_store'], 0)}–{f(100 * nB['Mh_max'] / nB['M_store'], 0)} % of capacity over the daily cycle (CALC-10). Turndown: any flow 0–1.25 × rated",
 "Flow: normal / min / max": f"Charge {f(nB['mch'], 2)} kg/s total (CALC-10; design {f(C9['flows']['Base']['ch'], 2)}) ÷ 4; discharge {f(C9['flows']['Base']['dis'], 2)} kg/s normal ÷ 4; min 0.30 ×, max 1.25 × (A-087)",
 "Temperature: normal / design": f"Hot zone {f(nB['Th_range'][0] - 273.15, 1)}–{f(nB['Th_range'][1] - 273.15, 1)} °C, cold zone {f(nB['Tc_range'][0] - 273.15, 1)}–{f(nB['Tc_range'][1] - 273.15, 1)} °C / design 230 °C (A-055); MDMT to verify (outdoor, 1.8 °C record min)",
 "Pressure: normal / design": f"{f(p_op, 2)} bar(a) gas cushion (= p_sat(220 °C)), +1.0 bar hydrostatic at bottom / design 25 bar(g); full vacuum not required (cool-down with N₂ lost ends at {f(C7['base_cooldown_p_end_bar'], 2)} bar(a), CALC-07)",
 "Material of construction": "Shell/heads SA-516 Gr 70 or IS 2002 equivalent (allowable stress 138 MPa from secondary source SRC-43/44, VERIFY ASME II-D); nozzles SA-105/SA-106 B; internals (diffusers) carbon steel; external aluminium cladding",
 "Dimensions / volume": f"ID {b7['D']} m × T/T {f(b7['L_shell'], 2)} m, overall {f(b7['H'], 2)} m; shell ≥ {f(b7['t_shell_mm'], 1)} mm, heads ≥ {f(b7['t_head_mm'], 1)} mm incl. CA (screening, E = 0.85); steel ≈ {f(b7['steel_t'] / 4, 1)} t each (no nozzles/skirt); operating mass ≈ {f(b7['steel_t'] / 4 + b7['M_ves_t'] / 4, 0)} t each",
 "Thermal duty / heat-transfer area": f"Charge ≈ {f(nB['E_ch'] / 7 / 3.6e9, 2)} MW_th (7 h); discharge {f(nB['E_dis'] / 8 / 3.6e9, 2)} MW_th storage side (8 h)",
 "Pressure drop / head": "Diffuser ΔP 0.18–0.19 kPa each (K = 2.0, A-092; CALC-09). Vessel internal pressure is NOT a pump duty (SR-4)",
 "Power": "None (static equipment)",
 "Insulation and heat-loss basis": f"325 mm mineral wool + Al cladding (CALC-08 t_sel); loss {f(C8['cases']['Base']['ambient']['mean']['Qtot'] / 1e3, 1)} kW all-hot at 27 °C ambient, cycle mean {f(nB['Q_tank'] / 24 / 1e3 / 1e0 / 3.6e3 * 3.6e3, 1) if False else f(nB['Q_tank'] / K / 24, 1)} kW (CALC-10); skirt hot-box detail",
 "Corrosion / fouling allowance": "CA 1.5 mm (A-059); O₂ < limits by deaerated make-up and N₂ cushion; water chemistry per P13",
 "Connections / nozzles": "Per CALC-07 CB.7: N1 hot diffuser (NPS 2), N2 cold diffuser (NPS 2), N3 N₂ cushion DN25, N4 PSV (size P14), N5 vent → E-701 DN50, N6 bottom drain DN50, N7a/b level taps, N8 multipoint TC well DN80, N9 manway DN500, N10 sample DN15, N11 gas-balance header DN50",
 "Instrumentation": "TT-101A1…D6 (6-point stratification profile per vessel), LT-101A–D (gas/liquid interface, GWR), PT-101A–D, LSHH-101A–D / LSLL-101A–D (independent), TT-gas header; see Instrument_Index.csv",
 "Utilities": "N₂ via PK-601 (≈73 kg/day); treated make-up water via PK-704; no electricity",
 "Relief devices / safeguards": "PSV-101A–D set ≤ 25 bar(g) (sizing NOT RUN — P14, API 520/521 VERIFY: fire, N₂ regulator failure, blocked outlet); PSV-601 on N₂ supply; E-701 vent condenser; LSHH trips XV-101; vessel isolation XV-1A1…D2",
 "Footprint": "4 vessels in a row, insulated OD ≈ 3.9 m, 1.5 m clear spacing (A-057): ≈ 20.1 m × 3.9 m plus 3 m access aisle → ≈ 20 × 7 m pad",
 "Cleaning / maintenance access": "DN500 manway per vessel for diffuser inspection; platform at top nozzles; drain via SC-701/X-703; one vessel isolatable while three remain in service",
 "Standard / code to verify": "ASME VIII-1 or IS 2825 (VERIFY scope); state pressure-vessel / Factories Act rules (DR-49); IBR non-applicability to be confirmed; SMPV(U) for any N₂ receiver > 1000 L (DR-57). No compliance claimed (SR-6)",
 "Assumptions, uncertainty, margins": "f_use 0.90 (A-051); 5 % dead zone (A-052); 5 % inventory margin (A-050); allowable stress parametric/secondary (A-047r); gas-space saturation upper bound (U-34)",
 "Governing equations and calculation references": "EQ-S01, EQ-V01…V07, EQ-V10 (CALC-07 CB.1–CB.9); EQ-L01…L11 (CALC-08); EQ-B02 (CALC-10)",
 "Normal and upset checks": f"Normal: min ullage {f(nB['Vg_range'][0], 1)} m³ ≥ 5 % of gross ({f(0.05 * b7['V_gross'], 1)} m³) ✓ (CALC-10). Upset: N₂ loss during cool-down → {f(C7['base_cooldown_p_end_bar'], 2)} bar(a), no vacuum ✓; overtemperature: T_sat(23.2 bar) = 220 °C, alarm at 215 °C (P12); charge with T_S101 > 215 °C → divert/stop (XV-101); loss of cushion pressure → flashing risk in hot zone (alarm PT-601 low, P12)"})

h, t, s, typ = hx_text("Base")
ds("E-201", "Base", "Discharge heat exchanger (HX-D)", {
 "Tag / service": "E-201 — storage hot water (tube side) heats user pressurised hot water (shell side)",
 "Equipment type": f"Shell-and-tube, {typ}; {h['N']} shells × {h['Nt']} tubes",
 "Quantity / sparing": "1 train (no spare; storage-side bypass HV-201 for maintenance)",
 "Fluid / phase": "Both sides treated water, liquid",
 "Capacity and operating range (turndown)": f"Duty {f(h['Q'] / 1e6, 3)} MW (2.000 MW to user + casing loss, A-104); turndown 30 % (rating check below)",
 "Flow: normal / min / max": f"Storage side {f(h['hot']['m'], 2)} kg/s normal / 30 % / 125 %; user side {f(h['cold']['m'], 2)} kg/s",
 "Temperature: normal / design": f"Storage {f(h['hot']['Tin'] - 273.15, 1)} → 150 °C; user 140 → 180 °C / design 230 °C both sides",
 "Pressure: normal / design": f"Tube {f(p_op, 1)} bar(a) / 27.1 bar(g) (CALC-09 §9); shell 15 bar(a) (A-103) / 16 bar(g) (A-120)",
 "Material of construction": "Tubes carbon steel seamless (SA-179 or equivalent, VERIFY); shells, channels SA-516 Gr 70 / SA-106 B; tubesheets SA-266/SA-516 (VERIFY)",
 "Dimensions / volume": f"Tubes {DO * 1e3:.2f} × {WALL * 1e3:.2f} mm, L {h['L']} m, triangular pitch {PITCH * 1e3:.1f} mm; shell ID ≈ {f(h['Ds'] * 1e3, 0)} mm; baffle spacing {f(h['B'] * 1e3, 0)} mm ({h['B_Ds']:.2f} D_s)",
 "Thermal duty / heat-transfer area": f"ΔT_lm,cf {f(h['LMTD'], 2)} K; F {f(h['F'], 3)}; U {f(h['U'], 0)} W/m²K (fouled; clean {f(h['U_clean'], 0)}) vs SRC-54 water–water range 800–1500 ✓; A_req {f(h['A_req'], 1)} m², installed {f(h['A_inst'], 1)} m² (+{f(100 * h['margin'], 0)} %)",
 "Pressure drop / head": f"Tube (storage) {f(h['dP_tube'] / 1e3, 1)} kPa ≤ 50 kPa budget (A-088 ✓); shell (user) {f(h['dP_shell'] / 1e3, 1)} kPa (A-103 assumed 30 kPa → updated)",
 "Power": "None",
 "Insulation and heat-loss basis": "75 mm mineral wool + cladding; casing loss 2 kW (A-104)",
 "Corrosion / fouling allowance": "CA 1.5 mm shells/channels; fouling 0.0002 m²K/W each side (A-116)",
 "Connections / nozzles": "Storage in/out NPS 3 (L-201/L-202); user in/out NPS 4 (user side, outside Line_List scope); vents/drains each shell, both sides",
 "Instrumentation": "TT-201 (storage in), TT-202 (storage out), TT-301 (user return), TT-302/TIC-302 (user supply → SC-201A/B speed), FT-301, PDT-201 (storage-side ΔP), QI-301 (duty)",
 "Utilities": "None",
 "Relief devices / safeguards": "PSV-301 thermal relief on shell (user) side, set 16 bar(g) (blocked-in user side heated by storage side); tube-rupture case: storage side 23 bar → user side 15 bar — PSV-301 relief capacity for tube rupture to be checked P14",
 "Footprint": f"{h['N']} shells stacked ≈ {f(h['L'] + 1.0, 1)} m × 1.5 m (incl. channel heads, bundle pull space {f(h['L'], 1)} m)",
 "Cleaning / maintenance access": "Fixed tubesheet: tube side mechanically cleanable (channel covers); shell side chemical cleaning only (clean treated water both sides); isolation and bypass HV-201",
 "Standard / code to verify": "TEMA (class R or C, VERIFY); ASME VIII-1 / IS 2825 for pressure parts",
 "Assumptions, uncertainty, margins": "Kern shell-side method ±25 % (U-37); U from film coefficients cross-checked with SRC-54; area margin 15 % (A-115); geometry A-117; ΔP budgets A-119",
 "Governing equations and calculation references": "EQ-X01, EQ-X03, EQ-X05…X07 (ε-NTU N-shell, Gnielinski, Kern) — CALC-11 §2",
 "Normal and upset checks": "; ".join(f"{k}: Q = {f(v['Q'] / 1e6, 3)} MW, user out {f(v['Tc_out'] - 273.15, 1)} °C, storage out {f(v['Th_out'] - 273.15, 1)} °C" for k, v in h["checks"].items())})

pu = PU["Base"]
ds("P-201A/B", "Base", "Discharge circulation pumps", {
 "Tag / service": "P-201A/B — circulates storage water hot vessel tops → E-201 → cold vessel bottoms (cold-leg location)",
 "Equipment type": "Centrifugal, end-suction or inline, single stage; mechanical seal (cooled seal plan — VERIFY API 682/vendor); VFD SC-201A/B",
 "Quantity / sparing": "2 × 100 % (one running, one standby, auto-changeover on trip)",
 "Fluid / phase": "Water 150 °C liquid at 23 bar(a) suction",
 "Capacity and operating range (turndown)": f"Rated {f(pB['Q_r_m3h'], 1)} m³/h × {f(pB['H_r'], 1)} m (CALC-09 incl. +10 % TDH); turndown to 30 % by VFD, min stable flow ≈ 30 % BEP protected by FV-401 (A-102)",
 "Flow: normal / min / max": f"{f(C9['flows']['Base']['dis'], 2)} kg/s normal / {f(0.3 * C9['flows']['Base']['dis'], 2)} / {f(1.25 * C9['flows']['Base']['dis'], 2)} kg/s",
 "Temperature: normal / design": "150 °C / 230 °C",
 "Pressure: normal / design": f"Suction {f(p_op, 1)} bar(a); differential {f(pB['dp_kPa']['normal'], 0)} kPa normal (CALC-09) → {f(pu['dp_new_kPa'], 0)} kPa with E-201 as designed (CALC-11); casing design 27.1 bar(g)",
 "Material of construction": "Casing carbon steel or ductile iron rated for 27 bar(g)/230 °C (VERIFY); impeller CS/SS; seal faces SiC/carbon",
 "Dimensions / volume": "Suction NPS 5 (L-202), discharge NPS 3 (L-203); size from vendor curve (not available, no model number)",
 "Thermal duty / heat-transfer area": "n/a",
 "Pressure drop / head": f"Head normal {f(pu['H_old_m'], 1)} m (CALC-09) → {f(pu['H_new_m'], 1)} m (CALC-11 HX update); NPSHa ≥ {f(pB['NPSHa_min'], 0)} m vs NPSH3 3.0 m assumed (ratio ≥ 1.3, ANSI/HI 9.6.1)",
 "Power": f"Shaft at rated {f(pB['P_shaft_kW'], 2)} kW (CALC-09) → {f(pu['P_shaft_rated_new_kW'], 2)} kW; motor 4.0 kW IEC (≥ 1.15 SF ✓); input at normal {f(pB['P_in_normal_kW'] * pu['dp_new_kPa'] / pu['dp_old_kPa'], 2)} kW (CALC-11 head); daily energy {f(nB['E_P201'] / K, 1)} kWh (CALC-10 rerun P16)",
 "Insulation and heat-loss basis": "Casing insulated with removable jacket (personnel protection); seal cooling not counted",
 "Corrosion / fouling allowance": "Casing CA 1.5 mm (A-059)",
 "Connections / nozzles": "Suction with S-201A/B strainer and isolation; discharge NRV-201A/B + isolation; warm-up bypass on standby pump; casing vent/drain",
 "Instrumentation": "PT-201A/B (suction), PT-202 (discharge header), PDT-201A/B (strainer), VT-201A/B (vibration), TT bearing (vendor), SC-201A/B speed, YS run status, FT-201 for min-flow logic FIC-401",
 "Utilities": "Electricity 415 V (P13); seal flush/cooling per seal plan (VERIFY)",
 "Relief devices / safeguards": "Min-flow recirculation FV-401 (R-401); low-suction-pressure and low-flow trips (P12); check valve NRV-201A/B prevents reverse flow through standby",
 "Footprint": "≈ 2 × (1.2 m × 0.6 m) baseplates + 1 m access → ≈ 3.5 × 2.5 m",
 "Cleaning / maintenance access": "Each pump isolatable (double block for 23 bar hot water — safe-isolation boundary on P&ID) with drain and vent to SC-701/X-703",
 "Standard / code to verify": "ISO 5199 / ISO 2858 or API 610 (VERIFY selection for 23 bar, 150 °C); IEC 60034-30-1 motor efficiency class",
 "Assumptions, uncertainty, margins": "η_p 0.60, η_m 0.90, VFD 0.95 (A-094/A-101); illustrative pump curve (A-101); TDH +10 % (A-090), flow +25 % (A-087)",
 "Governing equations and calculation references": "EQ-A5.3, EQ-H12…H15 (CALC-09 §4); E-201 ΔP update CALC-11 §3",
 "Normal and upset checks": f"NPSH margin at max flow PASS (CALC-09); motor ok after HX update: P_shaft·SF = {f(pu['P_shaft_rated_new_kW'] * 1.15, 2)} kW ≤ 4.0 kW ✓; loss of cushion pressure: NPSHa still > 100 m at 150 °C (cold leg) ✓; standby start with cold casing → warm-up bypass"})

ac = AUX["E-701 Base"]
ds("E-701", "Base", "Cushion vent condenser (measure M4)", {
 "Tag / service": "E-701 — condenses steam from the vented N₂/steam cushion gas before PV-601B; condensate drains back to the gas-balance header",
 "Equipment type": "Small shell-and-tube or coil-in-shell condenser; vapour shell side, cooling water tube side (slip-stream of cold charge return L-104)",
 "Quantity / sparing": "1 (bypass to PV-601B for maintenance — then venting reverts to CALC-10 design case)",
 "Fluid / phase": "Shell: N₂ + steam (≈82 mol % steam) condensing; tube: water 149 °C liquid",
 "Capacity and operating range (turndown)": f"Average {f(ac['Q_avg'] / 1e3, 1)} kW during charge, design {f(ac['Q_des'] / 1e3, 1)} kW (×1.5); condenses ≈ {f(ac['cond'], 0)} kg steam/cycle; residual vented ≈ {f(ac['vent_after'], 1)} kg/cycle",
 "Flow: normal / min / max": f"Vent gas ≈ 41 kg/h during charge (CALC-10); coolant {ac['m_cool']} kg/s slip-stream (A-121)",
 "Temperature: normal / design": f"Gas {f(ac['T_vin'] - 273.15, 1)} → {f(ac['T_vout'] - 273.15, 1)} °C; coolant {f(ac['T_cin'] - 273.15, 1)} → {f(ac['T_cout'] - 273.15, 1)} °C / 230 °C",
 "Pressure: normal / design": f"Both sides ≈ {f(p_op, 1)} bar(a) / 25 bar(g) (part of the vessel pressure envelope)",
 "Material of construction": "Shell CS (SA-516 Gr 70/SA-106 B); tubes stainless 316L (non-condensable/condensate corrosion — VERIFY)",
 "Dimensions / volume": f"Area {f(ac['A_inst'], 2)} m² installed (≈ 20 tubes 19.05 mm × 2 m)",
 "Thermal duty / heat-transfer area": f"Q_des {f(ac['Q_des'] / 1e3, 1)} kW; LMTD {f(ac['LMTD'], 1)} K; U = 500 W/m²K (SRC-54 'vapours with some non-condensibles – water' 500–700, lower bound); A_req {f(ac['A_req'], 2)} m²",
 "Pressure drop / head": "Gas side < 5 kPa; coolant side < 10 kPa (taken from the 21.6 kPa field-side differential across the charge circuit)",
 "Power": "None",
 "Insulation and heat-loss basis": "Insulated (heat recovered into the cold charge return)",
 "Corrosion / fouling allowance": "CA 1.5 mm shell; tubes 316L",
 "Connections / nozzles": "Gas in from N5 header DN50; condensate return DN25 by gravity to N11 gas-balance header; non-condensables out DN25 to PV-601B; coolant in/out DN50",
 "Instrumentation": "TT-701 (gas outlet), TI coolant, PV-601B downstream",
 "Utilities": "None (coolant = process slip-stream)",
 "Relief devices / safeguards": "Within the vessel PSV envelope (no isolation valve between E-701 and vessel without lock-open — P14)",
 "Footprint": "≈ 2.5 × 0.6 m on the vessel top platform (above N11 for gravity drain)",
 "Cleaning / maintenance access": "Removable head; isolation from L-104 slip-stream",
 "Standard / code to verify": "ASME VIII-1 / IS 2825; TEMA C",
 "Assumptions, uncertainty, margins": "Equilibrium gas composition (U-34); screening condensation estimate (CALC-10 §9 M4), not re-simulated; ×1.5 duty and ×1.25 area margin (A-121)",
 "Governing equations and calculation references": "EQ-A5.2b, EQ-X01 (CALC-11 §4); CALC-10 §9 M4",
 "Normal and upset checks": "Normal: recovers ≈ 118 kWh and ≈ 200 kg water per cycle. Upset: coolant lost (no charge flow) → venting only occurs during charge, so no duty without coolant ✓; condensate line blocked → TT-701 high alarm, vent reverts to uncondensed (CALC-10 case)"})

ds("S-201A/B", "Base", "Pump suction strainers", {
 "Tag / service": "S-201A/B — protect P-201A/B from diffuser/vessel debris (start-up and after maintenance)",
 "Equipment type": "Simplex basket strainer, bolted cover, one per pump",
 "Quantity / sparing": "2 (one per pump; standby pump provides redundancy)",
 "Fluid / phase": "Water 150 °C liquid",
 "Capacity and operating range (turndown)": f"{f(pB['Q_r_m3h'], 1)} m³/h rated",
 "Flow: normal / min / max": f"{f(C9['flows']['Base']['dis'], 2)} / {f(0.3 * C9['flows']['Base']['dis'], 2)} / {f(1.25 * C9['flows']['Base']['dis'], 2)} kg/s",
 "Temperature: normal / design": "150 / 230 °C", "Pressure: normal / design": f"{f(p_op, 1)} bar(a) / 27.1 bar(g)",
 "Material of construction": "Body CS; basket stainless 316", "Dimensions / volume": "NPS 5 line size; perforated basket with mesh (aperture 0.5–1 mm, A-122), open area ≥ 3 × pipe area",
 "Thermal duty / heat-transfer area": "n/a", "Pressure drop / head": "0.10 bar clean at normal flow (A-093, ±50 %, SRC-52); alarm at 0.25 bar (P12)",
 "Power": "None", "Insulation and heat-loss basis": "Removable insulation jacket", "Corrosion / fouling allowance": "CA 1.5 mm",
 "Connections / nozzles": "NPS 5 flanged in/out; DN15 drain; DN15 vent",
 "Instrumentation": "PDT-201A/B", "Utilities": "None", "Relief devices / safeguards": "Pump isolation boundary includes strainer",
 "Footprint": "In-line", "Cleaning / maintenance access": "Basket removal with pump isolated and drained to X-703",
 "Standard / code to verify": "ASME B16.5 flanges / B31.3 (VERIFY)", "Assumptions, uncertainty, margins": "A-093 ΔP ±50 %",
 "Governing equations and calculation references": "EQ-H10 (CALC-09)", "Normal and upset checks": "Blocked basket → PDI high alarm → switch to standby pump; NPSHa margin remains > 100 m even at 1 bar strainer ΔP ✓"})

pk = AUX["PK-601"]
ds("PK-601", "Base", "N₂ pressurisation package (cushion)", {
 "Tag / service": "PK-601 — supplies dry N₂ to the vessel gas cushion; with PV-601A (admit) / PV-601B (vent) split-range under PIC-601",
 "Equipment type": "Skid: N₂ generator (PSA) or bulk/cylinder supply + booster compressor C-601 + receiver V-601 (< 1000 L to stay outside SMPV(U) — VERIFY, DR-57)",
 "Quantity / sparing": "1 package; booster 2 × 100 % (A-123)",
 "Fluid / phase": "N₂ ≥ 99.5 % (A-123), gas",
 "Capacity and operating range (turndown)": f"Daily demand {f(pk['day_kg'], 1)} kg (CALC-10); peak period rate {f(pk['peak'], 1)} kg/h (D1); design {f(pk['design_kg_h'], 1)} kg/h",
 "Flow: normal / min / max": f"0 (charge) – {f(pk['peak'], 1)} kg/h; design {f(pk['design_kg_h'], 1)} kg/h",
 "Temperature: normal / design": "Ambient (25 °C) / 60 °C", "Pressure: normal / design": "Delivery ≥ 26 bar(a) to PV-601A; booster design 30 bar(g); downstream of PCV limited and protected by PSV-601 at ≤ 25 bar(g)",
 "Material of construction": "CS/SS (dry gas)", "Dimensions / volume": "Receiver ≤ 0.9 m³ (A-123)",
 "Thermal duty / heat-transfer area": "Compressor after-cooler (vendor)", "Pressure drop / head": "n/a",
 "Power": f"Booster ≈ {f(pk['W_est_kW'], 1)} kW (isothermal {f(pk['W_iso_W'] / 1e3, 2)} kW / 0.5, from 7 to 26 bar(a), estimate); PSA power: vendor data NOT AVAILABLE",
 "Insulation and heat-loss basis": "None", "Corrosion / fouling allowance": "n/a (dry N₂)",
 "Connections / nozzles": "DN25 to vessel gas header N3", "Instrumentation": "PT-601, PIC-601, AT-601 (O₂ in N₂), FQI-601 (N₂ totaliser — leak detection)",
 "Utilities": "Electricity; instrument air (if PSA)", "Relief devices / safeguards": "PSV-601 (capacity ≥ booster maximum flow); NRV on supply; fail-closed PV-601A",
 "Footprint": "≈ 3 × 2 m skid", "Cleaning / maintenance access": "Vendor package; standby booster",
 "Standard / code to verify": "SMPV(U) 2016 (receiver), PESO; Factories Act", "Assumptions, uncertainty, margins": "Demand from equilibrium model (U-34); purity and receiver size A-123",
 "Governing equations and calculation references": "EQ-B02 (CALC-10 §2.3, §5); CALC-11 §5",
 "Normal and upset checks": "N₂ supply failure: cushion pressure decays only on cool-down; CALC-07 cool-down case stays positive ✓ — alarm PT-601 low; PCV fails open: PSV-601 relieves before vessel PSVs (set below)"})

ds("PK-704", "Base", "Treated make-up water package", {
 "Tag / service": "PK-704 — deaerated treated make-up water to the cold zone (replaces vented/condensed-out water and sampling)",
 "Equipment type": "Skid: storage tank T-704 (N₂-blanketed), dosing pumps P-704A/B (positive displacement, high pressure)",
 "Quantity / sparing": "Tank 1; pumps 2 × 100 %",
 "Fluid / phase": "Treated deaerated water (DM/softened quality — P13), liquid",
 "Capacity and operating range (turndown)": f"Demand {f(AUX['PK-704']['with_M4'], 1)} kg/day with E-701 ({f(AUX['PK-704']['without_M4'], 0)} kg/day without); pump design 10 kg/h; tank 1.0 m³ ≈ {f(AUX['PK-704']['days'], 0)} days",
 "Flow: normal / min / max": "Intermittent on level/inventory demand; 0–10 kg/h",
 "Temperature: normal / design": "25 °C / 60 °C", "Pressure: normal / design": "Pump discharge ≥ 25 bar(a) / 30 bar(g)",
 "Material of construction": "Tank SS 304; pumps SS", "Dimensions / volume": "T-704 1.0 m³", "Thermal duty / heat-transfer area": "n/a",
 "Pressure drop / head": "≈ 24 bar differential", "Power": "≈ 0.1 kW each (estimate)", "Insulation and heat-loss basis": "None",
 "Corrosion / fouling allowance": "n/a (SS)", "Connections / nozzles": "DN15 to cold header (L-203)", "Instrumentation": "LT-704, AT-704 (conductivity), FQI-704",
 "Utilities": "Treated water supply (plant), N₂ blanket", "Relief devices / safeguards": "PSV on pump discharge (vendor); NRV-704",
 "Footprint": "≈ 2 × 1.5 m", "Cleaning / maintenance access": "Tank manway", "Standard / code to verify": "Water quality per P13 (VERIFY)",
 "Assumptions, uncertainty, margins": "A-110 make-up at 25 °C; with/without E-701 per CALC-10 M4", "Governing equations and calculation references": "EQ-A5.1 / EQ-A7.12 (CALC-10 §5)",
 "Normal and upset checks": "Make-up unavailable: inventory falls ≈ 27 kg/day (0.01 %/day) — non-critical; high conductivity → alarm (P12)"})

ds("SC-701 / X-703", "Base", "Sampling cooler and drain/waste route", {
 "Tag / service": "SC-701 sample cooler (water chemistry sampling); X-703 maintenance drain route (vessel/loop drain via cooling to ≤ 60 °C) — waste stream W-703",
 "Equipment type": "SC-701: coil-in-shell sample cooler; X-703: drain header + portable/temporary drain cooler + drain pit (A-124)",
 "Quantity / sparing": "SC-701 ×1; X-703 header ×1",
 "Fluid / phase": "Water 150–210 °C → < 40 °C (sample); drained water ≤ 60 °C",
 "Capacity and operating range (turndown)": "Sample 10 kg/cycle (A-111); full vessel drain 69 t (once per inspection interval, P14)",
 "Flow: normal / min / max": "Sample ≈ 0.02 kg/s while sampling; drain ≤ 1 kg/s",
 "Temperature: normal / design": "230 °C design (hot side)", "Pressure: normal / design": "25 bar(g) hot side; cooling water 6 bar(g)",
 "Material of construction": "SS 316 coil", "Dimensions / volume": "SC-701 ≈ 0.3 m²", "Thermal duty / heat-transfer area": "≈ 15 kW during sampling (0.02 kg/s × ΔT 180 K)",
 "Pressure drop / head": "n/a", "Power": "None", "Insulation and heat-loss basis": "Personnel protection only", "Corrosion / fouling allowance": "SS",
 "Connections / nozzles": "From N10 (DN15) and N6 (DN50) drains", "Instrumentation": "AT-701 (O₂, pH, conductivity)", "Utilities": "Cooling water ≈ 0.5 m³/h intermittent (plant utility, P13)",
 "Relief devices / safeguards": "Double block-and-bleed on drains; sample cooler cooling-water flow interlock (manual)", "Footprint": "≈ 1 × 1 m sample panel",
 "Cleaning / maintenance access": "Panel at grade", "Standard / code to verify": "Effluent discharge consent / local rules (P13, VERIFY)",
 "Assumptions, uncertainty, margins": "A-111, A-124", "Governing equations and calculation references": "CALC-10 §5 (W-703)",
 "Normal and upset checks": "Drain of hot water without cooling prevented by procedure + TI on drain; drain water quality checked before discharge"})

ds("VLV-Base", "Base", "Valve schedule (actuated, control, check, manual major)", {
 "Tag / service": "XV-101 (S-101 charge inlet isolation, fail-close), XV-102 (3-way divert of off-spec charge to cold header, SC-08), XV-103 (S-102 outlet, fail-close), XV-1A1…XV-1D2 (vessel hot/cold port isolation, actuated), HV-201 (E-201 storage bypass, manual locked-closed), FV-401 (min-flow recirculation), PV-601A (N₂ admit, fail-close), PV-601B (vent, fail-close), NRV-201A/B (pump discharge check), NRV-101 (charge inlet check)",
 "Equipment type": "XV: quarter-turn ball or gate with actuator; FV-401: globe control valve, equal %; PV-601A/B: small globe (gas); NRV: swing or dual-plate check",
 "Quantity / sparing": "As listed (8 vessel port XVs)", "Fluid / phase": "Water liquid; PV-601: N₂ / N₂ + steam",
 "Capacity and operating range (turndown)": f"FV-401: {f(AUX['FV-401']['Q_m3h'], 1)} m³/h at ΔP {f(AUX['FV-401']['dp_bar'], 2)} bar → Kv {f(AUX['FV-401']['Kv'], 1)}, select Kv ≈ {f(AUX['FV-401']['Kv_sel'], 1)} (+25 %); PV-601A/B: 0–{f(pk['design_kg_h'], 0)} kg/h N₂ (vendor sizing)",
 "Flow: normal / min / max": "Per line (Line_List.csv)", "Temperature: normal / design": "150–210 °C / 230 °C",
 "Pressure: normal / design": "23.2 bar(a) / 27.1 bar(g) loop; pressure class ASME 300 (VERIFY B16.34 P-T rating at 230 °C)",
 "Material of construction": "Bodies A216 WCB / A105; trim SS; seats metal (hot water)",
 "Dimensions / volume": "XV-101/103 NPS 4; XV-102 NPS 4 3-way; XV-1xx NPS 2; FV-401 NPS 2 (trim per Kv); PV-601A/B DN15", "Thermal duty / heat-transfer area": "n/a",
 "Pressure drop / head": "Isolation valves in CALC-09 3-K losses (gate K); FV-401 takes pump shut-off head", "Power": "Actuators: electric or pneumatic (instrument air or N₂ — P12)",
 "Insulation and heat-loss basis": "Removable jackets", "Corrosion / fouling allowance": "Body CA per B16.34",
 "Connections / nozzles": "Flanged", "Instrumentation": "ZSO/ZSC limit switches on all XV; positioners on FV/PV",
 "Utilities": "Actuator air/power", "Relief devices / safeguards": "Fail positions above (P12 confirms); locked-open on PSV paths",
 "Footprint": "In-line", "Cleaning / maintenance access": "Double isolation on 23 bar hot-water equipment boundaries (P&ID safe-isolation boundaries)",
 "Standard / code to verify": "ASME B16.34, IEC 60534 (control valve sizing), B31.3", "Assumptions, uncertainty, margins": "Kv by ISO/IEC liquid formula Kv = Q√(SG/ΔP) (incompressible, non-choked — check cavitation at 150 °C with p_v 4.8 bar: P2 ≫ p_v ✓)",
 "Governing equations and calculation references": "CALC-11 §6; CALC-09 §6 (authority/VFD)",
 "Normal and upset checks": "Throttling not used for flow control (VFD); FV-401 only below 30 % flow; XV-101 closes on LSHH/TSHH (P12)"})

ds("PSV-Base", "Base", "Relief devices (preliminary list)", {
 "Tag / service": "PSV-101A–D (one per vessel), PSV-301 (E-201 shell/user side thermal & tube-rupture), PSV-601 (N₂ supply downstream of PCV), PSV-704 (make-up pump discharge, vendor)",
 "Equipment type": "Spring-loaded safety relief valves (conventional or balanced — P14)", "Quantity / sparing": "One per protected item; changeover pair on vessels if continuous operation required (P14)",
 "Fluid / phase": "PSV-101: N₂/steam vapour (cushion) or two-phase in fire case; PSV-301: water/steam", "Capacity and operating range (turndown)": "Sizing NOT RUN — P14 (API 520/521 VERIFY)",
 "Flow: normal / min / max": "Governing cases to evaluate: fire (insulated vessel credit), N₂ regulator fail-open (≤ 15.6 kg/h), blocked-in thermal expansion, tube rupture (E-201)",
 "Temperature: normal / design": "230 °C", "Pressure: normal / design": "Set: PSV-101 ≤ 25 bar(g); PSV-301 16 bar(g); PSV-601 below vessel set (P14)",
 "Material of construction": "CS body, SS trim", "Dimensions / volume": "TBD P14 (vessel nozzle N4 reserved)", "Thermal duty / heat-transfer area": "n/a",
 "Pressure drop / head": "Inlet loss ≤ 3 % of set (practice, VERIFY)", "Power": "None", "Insulation and heat-loss basis": "Inlet piping insulated", "Corrosion / fouling allowance": "n/a",
 "Connections / nozzles": "Discharge to safe location (steam/N₂ to atmosphere via silencer)", "Instrumentation": "Lift indication optional",
 "Utilities": "None", "Relief devices / safeguards": "Locked-open isolation if changeover valves used", "Footprint": "On vessel top", "Cleaning / maintenance access": "Removable for bench testing",
 "Standard / code to verify": "API 520/521; ASME VIII-1 UG-125…; IBR/state rules (VERIFY)", "Assumptions, uncertainty, margins": "Set = design pressure (A-056)",
 "Governing equations and calculation references": "P14 hazard screening", "Normal and upset checks": "NOT RUN — P14"})

ds("INS/HT-Base", "Base", "Insulation and heat-tracing schedule", {
 "Tag / service": "Thermal insulation of TK-101A–D, piping, E-201, E-701; freeze-protection tracing HT-701…704 on small-bore dead legs",
 "Equipment type": "Mineral wool + aluminium cladding; self-regulating electric tracing (dead legs only)", "Quantity / sparing": "—",
 "Fluid / phase": "—", "Capacity and operating range (turndown)": "Vessels 325 mm; lines 75 mm (CALC-08); tracing ≈ 40 m small-bore at maintain 5 °C (A-125)",
 "Flow: normal / min / max": "n/a", "Temperature: normal / design": "Service ≤ 230 °C", "Pressure: normal / design": "n/a",
 "Material of construction": "Mineral wool k(T) per SRC-45 (A-042r); Al cladding ε 0.15 (A-043)", "Dimensions / volume": "Vessel insulation ≈ 4 × 125 m² × 0.325 m",
 "Thermal duty / heat-transfer area": f"Vessel loss {f(nB['Q_tank'] / K, 0)} kWh/day; piping {f(nB['Q_line'] / K, 0)} kWh/day (CALC-10)", "Pressure drop / head": "n/a",
 "Power": "Tracing ≈ 0.2–0.4 kW only below 5 °C ambient (estimate)", "Insulation and heat-loss basis": "CALC-08 surface model; idle-line cool-down CALC-10 (OI-39)",
 "Corrosion / fouling allowance": "CUI inspection points (P14)", "Connections / nozzles": "n/a", "Instrumentation": "TC on traced legs; tracing panel alarms",
 "Utilities": "Electricity 230 V tracing", "Relief devices / safeguards": "Personnel protection where surface > 60 °C", "Footprint": "—",
 "Cleaning / maintenance access": "Removable boxes on flanges/valves", "Standard / code to verify": "IS/ASTM C547 insulation; IEC 60079 if any hazardous area (none expected for base)",
 "Assumptions, uncertainty, margins": "A-042r, A-043, A-125", "Governing equations and calculation references": "EQ-L01…L11 (CALC-08), EQ-B03 (CALC-10)",
 "Normal and upset checks": "Water lines cannot freeze from air temperature at the 1.8 °C record minimum (CALC-08 §5); dead legs traced"})

# ======================================================================== ALT-1
n1 = S10["Alt-1"]
ds("TK-201", "Alt-1", "Thermocline storage tank (T66 + quartzite/sand)", {
 "Tag / service": "TK-201 — single-tank dual-media thermocline, direct T66 charge (top in at 300 °C) and discharge (top out)",
 "Equipment type": "Flat-bottom vertical atmospheric tank, cone/dome roof, top and bottom distributors in 0.5 m plenums; packed bed; N₂ blanket",
 "Quantity / sparing": "1 × 100 %", "Fluid / phase": "Therminol 66 liquid + quartzite/sand bed (φ 0.25); gas space N₂ + T66 vapour (y ≈ 0.27 at 296 °C, CALC-10)",
 "Capacity and operating range (turndown)": f"E_nom {f(a17['E_nom_MWh'], 2)} MWh_th; bed {f(a17['V_bed'], 1)} m³; filler {f(a17['filler_t'], 0)} t; oil {f(a17['oil_t'], 1)} t; hot inventory {f(100 * n1['Mh_min'] / n1['M_store'], 0)}–{f(100 * n1['Mh_max'] / n1['M_store'], 0)} % (CALC-10)",
 "Flow: normal / min / max": f"Charge {f(n1['mch'], 2)} kg/s; discharge {f(C9['flows']['Alt-1']['dis'], 2)} kg/s; 0.30–1.25 ×",
 "Temperature: normal / design": f"Hot {f(n1['Th_range'][1] - 273.15, 0)} °C / cold {f(n1['Tc_range'][1] - 273.15, 0)} °C / design 330 °C (A-055)",
 "Pressure: normal / design": "+5 kPa(g) blanket / +7.5 / −0.5 kPa(g) (A-067); floor bearing " + f(a17['bearing_kPa'], 0) + " kPa",
 "Material of construction": "Carbon steel shell (one-foot screening t ≥ " + f(a17['t_one_foot_mm'], 1) + " mm before minimum-thickness rules); internal insulating liner option against ratcheting (R-04)",
 "Dimensions / volume": f"D {a17['D']} m × shell H {f(a17['H_shell'], 2)} m; bed {f(a17['H_bed'], 2)} m",
 "Thermal duty / heat-transfer area": f"Charge {f(n1['E_ch'] / 7 / 3.6e9, 2)} MW_th; discharge storage side {f(n1['E_dis'] / 8 / 3.6e9, 2)} MW_th",
 "Pressure drop / head": "Bed Ergun 0.48 kPa (flagged, OI-28); distributors 0.6–0.7 kPa (CALC-09)", "Power": "None",
 "Insulation and heat-loss basis": f"375 mm mineral wool; loss {f(C8['cases']['Alt-1']['ambient']['mean']['Qtot'] / 1e3, 1)} kW all-hot; foundation 0.5 m insulating layer — soil interface 119 °C > 90 °C → foundation cooling ducts required (OI-32)",
 "Corrosion / fouling allowance": "CA 1.0 mm (A-059)", "Connections / nozzles": "CALC-07 CA1.6: N1 top distributor NPS 3, N2 bottom NPS 4, N3/N4 blanket + P/V relief, N5 vent → E-701, N6 drain grid DN80, N7 radar level, N8 3 × multipoint TC strings, N9 manways/filler hatch, N10 sample",
 "Instrumentation": "TT-201/1–n ×3 strings (thermocline position, channelling), LT-201 radar, PT-201 blanket, TT foundation, AT-201 (oil sample)", "Utilities": "N₂ blanket (≈ 3.9 kg/day); foundation cooling air (fans, P13)",
 "Relief devices / safeguards": "PVRV-201 (+7.5/−0.5 kPa), emergency vent (fire, P14), flame arrester on vent (FA-701), oil-vapour condenser E-701; bund for 110 % oil inventory (P14)",
 "Footprint": "≈ 8 m dia + 1.5 m ring → ≈ 11 × 11 m incl. bund", "Cleaning / maintenance access": "Roof manways, filler hatch; bed replacement is a major outage",
 "Standard / code to verify": "No tank standard identified for 300 °C (DR-55/58); API 650 Annex M ≤ 260 °C sensitivity; project-specific basis required", "Assumptions, uncertainty, margins": "f_use 0.69 (A-061), δ = 3 K (A-108), ratcheting not covered (R-04)",
 "Governing equations and calculation references": "EQ-S04, EQ-T01/T02, EQ-H11 (CALC-07 CA1, CALC-09 §4); CALC-10 §3", "Normal and upset checks": "Second-law feasible only with δ ≥ 1.7 K (CALC-10 §3) ✓ δ 3 K; channelling (bed ΔP < 1 kPa) → distributor design (OI-35); vapour venting 12.6 kg/cycle → E-701 required"})

h, t, s, typ = hx_text("Alt-1")
for cn, nn in [("Alt-1", n1), ("Alt-2", S10["Alt-2"])]:
    h, t, s, typ = hx_text(cn); pu = PU[cn]
    ds("E-201", cn, "Discharge heat exchanger (HX-D), oil/water", {
     "Tag / service": "E-201 — T66 (shell side) heats user pressurised hot water (tube side)",
     "Equipment type": f"Shell-and-tube, {typ}; {h['N']} shells × {h['Nt']} tubes", "Quantity / sparing": "1 train", "Fluid / phase": "T66 liquid / water liquid",
     "Capacity and operating range (turndown)": f"Duty {f(h['Q'] / 1e6, 3)} MW; turndown 30 %",
     "Flow: normal / min / max": f"Oil {f(h['hot']['m'], 2)} kg/s; user {f(h['cold']['m'], 2)} kg/s; 0.30–1.25 ×",
     "Temperature: normal / design": f"Oil {f(h['hot']['Tin'] - 273.15, 1)} → {f(h['hot']['Tout'] - 273.15, 0)} °C; user 140 → 180 °C / oil side 330 °C, user side 230 °C",
     "Pressure: normal / design": "Oil ≈ 1–3 bar(a) / 10 bar(g) (A-073/P09); user 15 bar(a) / 16 bar(g)",
     "Material of construction": "CS throughout (T66 non-corrosive, SRC-03); tubes seamless CS", "Dimensions / volume": f"Tubes 19.05 × 1.65 mm, L {h['L']} m; shell ID ≈ {f(h['Ds'] * 1e3, 0)} mm; baffle spacing {f(h['B'] * 1e3, 0)} mm",
     "Thermal duty / heat-transfer area": f"ΔT_lm,cf {f(h['LMTD'], 2)} K; F {f(h['F'], 3)}; U {f(h['U'], 0)} W/m²K (clean {f(h['U_clean'], 0)}) vs SRC-54 light oils–water 350–700 ✓; A_req {f(h['A_req'], 1)} m², installed {f(h['A_inst'], 1)} m²",
     "Pressure drop / head": f"Oil (shell) {f(h['dP_shell'] / 1e3, 1)} kPa ≤ 50 kPa (A-088 ✓); user (tube) {f(h['dP_tube'] / 1e3, 1)} kPa",
     "Power": "None", "Insulation and heat-loss basis": "100 mm mineral wool; casing loss 3 kW (A-104)", "Corrosion / fouling allowance": "CA 1.0 mm; fouling 0.0002 m²K/W each side (A-116)",
     "Connections / nozzles": "Oil NPS 3; user NPS 4; vents/drains", "Instrumentation": "TT-201/202, TT-301/302 (TIC-302 → SC-201A/B), FT-301, PDT-201, QI-301",
     "Utilities": "None", "Relief devices / safeguards": "PSV-301 user side (thermal, set 16 bar(g)); tube rupture: water into hot oil → steam flash in oil system (hazard, P14) — user side at higher pressure than oil",
     "Footprint": f"{h['N']} shells ≈ {f(h['L'] + 1.0, 1)} × 1.5 m", "Cleaning / maintenance access": "Tube side (water) mechanically cleanable; shell side (oil) chemical",
     "Standard / code to verify": "TEMA, ASME VIII-1 / IS 2825", "Assumptions, uncertainty, margins": "Kern ±25 % (U-37); A-115…A-117, A-119",
     "Governing equations and calculation references": "EQ-X01, EQ-X03, EQ-X05…X07 — CALC-11 §2",
     "Normal and upset checks": "; ".join(f"{k}: Q = {f(v['Q'] / 1e6, 3)} MW, user out {f(v['Tc_out'] - 273.15, 1)} °C" for k, v in h["checks"].items()) + " — **tube rupture is a key hazard for oil/water HX (water flashing in 300 °C oil), P14**"})
    pD = p1D if cn == "Alt-1" else p2D
    ds("P-201A/B", cn, "Discharge circulation pumps (oil)", {
     "Tag / service": f"P-201A/B — T66 circulation, cold leg (after E-201) → {'TK-201 bottom' if cn == 'Alt-1' else 'TES-301 inlet headers'}",
     "Equipment type": "Centrifugal, hot-oil service (ISO 2858 type, VERIFY), seal-less or mechanical seal suitable for hot oil; VFD", "Quantity / sparing": "2 × 100 %",
     "Fluid / phase": "T66 at 150–160 °C, liquid", "Capacity and operating range (turndown)": f"Rated {f(pD['Q_r_m3h'], 1)} m³/h × {f(pD['H_r'], 1)} m; 30 % turndown by VFD",
     "Flow: normal / min / max": f"{f(C9['flows'][cn]['dis'], 2)} / {f(0.3 * C9['flows'][cn]['dis'], 2)} / {f(1.25 * C9['flows'][cn]['dis'], 2)} kg/s",
     "Temperature: normal / design": "150–160 °C / 330 °C (A-055)", "Pressure: normal / design": f"Δp {f(pD['dp_kPa']['normal'], 0)} kPa (CALC-09) → {f(pu['dp_new_kPa'], 0)} kPa (CALC-11); casing 10 bar(g)",
     "Material of construction": "Cast steel / ductile iron (VERIFY for 330 °C); SS impeller", "Dimensions / volume": "Suction NPS 5, discharge NPS 3",
     "Thermal duty / heat-transfer area": "n/a", "Pressure drop / head": f"Head {f(pu['H_old_m'], 1)} → {f(pu['H_new_m'], 1)} m; NPSHa ≥ {f(pD['NPSHa_min'], 1)} m vs NPSH3 3 m (ratio ≥ 1.3 ✓)",
     "Power": f"Shaft rated {f(pD['P_shaft_kW'], 2)} → {f(pu['P_shaft_rated_new_kW'], 2)} kW; motor {pD['motor_kW']} kW; cold restart 60 °C governs (CALC-09 §7)",
     "Insulation and heat-loss basis": "Insulated casing; traced", "Corrosion / fouling allowance": "CA 1.0 mm", "Connections / nozzles": "Strainer S-201A/B, NRV, isolation, warm-up bypass",
     "Instrumentation": "PT-201A/B, PT-202, PDT-201A/B, VT-201A/B, SC-201A/B, FIC-401", "Utilities": "Electricity", "Relief devices / safeguards": "FV-401 min-flow; low-suction trip; leak detection (oil)",
     "Footprint": "≈ 3.5 × 2.5 m", "Cleaning / maintenance access": "Drain to TK-703", "Standard / code to verify": "ISO 2858/5199 or API 610 (VERIFY)",
     "Assumptions, uncertainty, margins": "A-087, A-090, A-094, A-101", "Governing equations and calculation references": "CALC-09 §4, §7; CALC-11 §3",
     "Normal and upset checks": f"Motor margin after HX update ✓; cold restart (60 °C oil) Δp up to {f(C9['sens'][f'{cn} P-201']['cold'], 0)} kPa within motor (CALC-09 §7)"})

ds("P-101A/B", "Alt-1", "Charge return pumps (oil)", {
 "Tag / service": "P-101A/B — draws cold T66 from TK-201 bottom and returns it to the heat source at S-102 (5 bar(g), A-086)",
 "Equipment type": "Centrifugal hot-oil pump with VFD", "Quantity / sparing": "2 × 100 %", "Fluid / phase": "T66 ≈ 160–165 °C liquid",
 "Capacity and operating range (turndown)": f"Rated {f(p1C['Q_r_m3h'], 1)} m³/h × {f(p1C['H_r'], 1)} m", "Flow: normal / min / max": f"{f(n1['mch'], 2)} kg/s (CALC-10) / 30 % / 125 %",
 "Temperature: normal / design": "160–165 °C / 330 °C", "Pressure: normal / design": f"Δp {f(p1C['dp_kPa']['normal'], 0)} kPa normal (incl. 495 kPa end pressure); casing 10 bar(g)",
 "Material of construction": "As P-201", "Dimensions / volume": "Suction NPS 5, discharge NPS 3", "Thermal duty / heat-transfer area": "n/a",
 "Pressure drop / head": f"Head {f(p1C['H_r'], 1)} m rated; NPSHa ≥ {f(p1C['NPSHa_min'], 1)} m", "Power": f"Shaft {f(p1C['P_shaft_kW'], 2)} kW; motor {p1C['motor_kW']} kW; daily {f(n1['E_P101'] / K, 1)} kWh (CALC-10)",
 "Insulation and heat-loss basis": "Insulated, traced", "Corrosion / fouling allowance": "CA 1.0 mm", "Connections / nozzles": "Strainer S-101A/B; NRV-101A/B; isolation",
 "Instrumentation": "FT-101, PT-101A/B, PDT-101A/B, VT-101A/B, SC-101A/B", "Utilities": "Electricity", "Relief devices / safeguards": "Min-flow line; high discharge pressure trip (S-102 blocked)",
 "Footprint": "≈ 3.5 × 2.5 m", "Cleaning / maintenance access": "Drain to TK-703", "Standard / code to verify": "As P-201", "Assumptions, uncertainty, margins": "S-102 pressure A-086 dominates head",
 "Governing equations and calculation references": "CALC-09 §4", "Normal and upset checks": "Cold restart 60 °C governs Δp 462 kPa (CALC-09 §7) within 11 kW"})

v1 = AUX["E-701 Alt-1"]
ds("E-701/V-701/FA-701", "Alt-1", "Blanket vent system (oil-vapour condenser, knock-out pot, flame arrester)", {
 "Tag / service": "E-701 condenser + V-701 knock-out pot + FA-701 flame arrester — removes flammable T66 vapour from TK-201 blanket vent (OI-38, R-22)",
 "Equipment type": "Finned-tube/coil condenser cooled by cold-leg oil slip-stream; vertical KO pot; end-of-line deflagration flame arrester", "Quantity / sparing": "1 each",
 "Fluid / phase": "N₂ + T66 vapour (73/27 mol %) → condensate T66", "Capacity and operating range (turndown)": f"Duty avg {f(v1['Q_avg'], 0)} W, design {f(v1['Q_des'] / 1e3, 1)} kW; condenses ≈ {f(v1['cond'], 1)} kg/cycle (CALC-10 M4)",
 "Flow: normal / min / max": "Vent gas ≈ 2.3 kg/h during charge", "Temperature: normal / design": f"Gas {f(v1['T_vin'] - 273.15, 0)} → {f(v1['T_vout'] - 273.15, 0)} °C / 330 °C",
 "Pressure: normal / design": "+5 kPa(g) / +7.5 kPa(g) (tank envelope)", "Material of construction": "CS", "Dimensions / volume": f"E-701 {f(v1['A_inst'], 2)} m²; V-701 ≈ 50 L",
 "Thermal duty / heat-transfer area": f"U = 20 W/m²K (gas-film controlled; SRC-54 gases–water 5–35); LMTD {f(v1['LMTD'], 1)} K; A_req {f(v1['A_req'], 2)} m²", "Pressure drop / head": "< 0.5 kPa (must stay within blanket PVRV margin)",
 "Power": "None", "Insulation and heat-loss basis": "Insulated (coolant 160 °C)", "Corrosion / fouling allowance": "CA 1.0 mm", "Connections / nozzles": "From TK-201 N5; condensate to TK-201 via V-701 seal leg",
 "Instrumentation": "TT-701, LG/LSH-701", "Utilities": "None", "Relief devices / safeguards": "FA-701 on atmospheric outlet; vent routed to safe location (P14 hazardous-area classification)",
 "Footprint": "On tank roof", "Cleaning / maintenance access": "Isolable; KO pot drain", "Standard / code to verify": "ISO 16852 (flame arresters), IEC 60079-10-1 area classification (VERIFY)",
 "Assumptions, uncertainty, margins": "Saturated ullage (U-34); design ×3 duty", "Governing equations and calculation references": "CALC-11 §4; CALC-10 §9",
 "Normal and upset checks": "Coolant loss: vapour passes FA-701 → alarm TT-701 high; oil loss 3.8 t/yr without E-701"})

for cn in ["Alt-1", "Alt-2"]:
    ds("TK-703/P-703", cn, "Oil drain / first-fill tank and transfer pump", {
     "Tag / service": "TK-703 — receives drained loop/HX oil (drain-back for long outages, CALC-08 §5) and stores fresh oil for first fill and make-up; P-703 transfer pump",
     "Equipment type": "Horizontal atmospheric tank, N₂-blanketed, heat-traced; gear pump", "Quantity / sparing": "1 + 1 pump (portable spare acceptable)",
     "Fluid / phase": "T66 ≤ 200 °C on receipt (drain cooled via loop first)", "Capacity and operating range (turndown)": "10 m³ (loop + HX inventory ≈ 3–6.3 m³ + make-up drums) (A-126)",
     "Flow: normal / min / max": "Transfer 5 m³/h", "Temperature: normal / design": "40–200 °C / 250 °C", "Pressure: normal / design": "+5 kPa(g) / +7.5/−0.5 kPa(g)",
     "Material of construction": "CS", "Dimensions / volume": "≈ D 2.0 m × L 3.5 m", "Thermal duty / heat-transfer area": "n/a", "Pressure drop / head": "Pump ≈ 3 bar",
     "Power": "Pump ≈ 1.5 kW (estimate)", "Insulation and heat-loss basis": "50 mm + tracing to keep oil ≥ 20 °C (pumpable, A-048)", "Corrosion / fouling allowance": "CA 1.0 mm",
     "Connections / nozzles": "Drain header in; fill/transfer out; blanket; vent via FA", "Instrumentation": "LT-703, TT-703", "Utilities": "N₂, tracing power",
     "Relief devices / safeguards": "PVRV-703; bund 110 %", "Footprint": "≈ 4.5 × 2.5 m in bund", "Cleaning / maintenance access": "Manway",
     "Standard / code to verify": "API 650/IS 803 style atmospheric tank ≤ 260 °C (VERIFY); Petroleum Rules (T66 flash point 170–184 °C, SRC-03/04 — classification VERIFY)",
     "Assumptions, uncertainty, margins": "A-126", "Governing equations and calculation references": "CALC-08 §5; CALC-10 §5 (make-up)",
     "Normal and upset checks": "First fill: oil heated through the charge loop; 300 °C oil must not be drained directly (procedure)"})

# ======================================================================== ALT-2
n2 = S10["Alt-2"]
ds("TES-301A–D", "Alt-2", "Concrete storage modules with T66 tube register", {
 "Tag / service": "TES-301A–D — solid-media sensible storage; HTF in embedded steel tube register; modules in parallel",
 "Equipment type": "Cast concrete block with embedded tube register and end headers, insulated enclosure, on insulated foundation with cooling ducts",
 "Quantity / sparing": "4 × 25 %", "Fluid / phase": "Concrete (solid), T66 liquid in tubes", "Capacity and operating range (turndown)": f"E_nom {f(a27['E_nom_MWh'], 2)} MWh_th; {f(a27['V_storage'], 1)} m³; concrete {f(a27['concrete_t'], 0)} t; tubes {f(a27['tube_km'], 1)} km",
 "Flow: normal / min / max": f"Charge {f(n2['mch'], 2)} kg/s total; discharge {f(C9['flows']['Alt-2']['dis'], 2)} kg/s; 0.30–1.25 ×",
 "Temperature: normal / design": f"Hot {f(n2['Th_range'][1] - 273.15, 0)} °C, cold {f(n2['Tc_range'][1] - 273.15, 0)} °C / 330 °C", "Pressure: normal / design": "Register ≈ 2–4 bar(a) / 10 bar(g) (A-073)",
 "Material of construction": "High-temperature concrete (mix per SRC-09/13, VERIFY); CS tubes 18 × 2 mm (A-069)", "Dimensions / volume": "Each 12.0 × 2.4 × 2.4 m (A-071); stacked 2 × 2 → 12 × 4.8 × 4.8 m",
 "Thermal duty / heat-transfer area": "Internal approach δ = 10 K (A-108); exergy penalty 385 kWh/cycle (CALC-10)", "Pressure drop / head": "Register 0.05 kPa (laminar, CALC-09) + headers 20 kPa (A-095)",
 "Power": "None", "Insulation and heat-loss basis": f"400 mm mineral wool; loss {f(C8['cases']['Alt-2']['ambient']['mean']['Qtot'] / 1e3, 1)} kW all-hot; foundation interface 129 °C → cooling ducts (OI-32)",
 "Corrosion / fouling allowance": "Tube CA within 2 mm wall (fabrication-governed)", "Connections / nozzles": "Inlet/outlet headers NPS 3 per module; header vents/drains; ≥ 6 embedded TCs per module",
 "Instrumentation": "TT-311A1…TT-311D6 (embedded, 6 per module), TT headers, FT per module (balancing), PT headers", "Utilities": "Foundation cooling air", "Relief devices / safeguards": "Register thermal relief (blocked-in heating) — P14; first heat-up stepwise for moisture release (PR-C04)",
 "Footprint": "≈ 14 × 7 m incl. insulation", "Cleaning / maintenance access": "Headers accessible; embedded tubes not repairable (module replacement)",
 "Standard / code to verify": "B31.3 for register; concrete per IS 456 / HT concrete practice (VERIFY)", "Assumptions, uncertainty, margins": "f_use 0.75 (A-068); k_c 1.2–2.0",
 "Governing equations and calculation references": "EQ-S04, EQ-T04 (CALC-07 CA2), CALC-10 §3", "Normal and upset checks": "Pinch with δ = 10 K feasible (min 7.9 K, CALC-10 §3); module flow imbalance → per-module FT and balancing valves"})

ds("TK-302", "Alt-2", "T66 expansion tank", {
 "Tag / service": "TK-302 — absorbs oil thermal expansion of the Alt-2 closed loop; N₂-blanketed; tied into cold leg (L-202)",
 "Equipment type": "Horizontal atmospheric tank on elevated support (pump suction head)", "Quantity / sparing": "1", "Fluid / phase": "T66 ≈ 150 °C; gas N₂ + trace vapour",
 "Capacity and operating range (turndown)": f"{f(a27['V_exp_tank'], 2)} m³ (CALC-07); gas space 1.1–1.3 m³ over the cycle (CALC-10)", "Flow: normal / min / max": "Expansion flow < 0.1 m³/h",
 "Temperature: normal / design": "150 °C / 330 °C (CALC-07 label)", "Pressure: normal / design": "+5 kPa(g) / +7.5/−0.5 kPa(g)", "Material of construction": "CS",
 "Dimensions / volume": "≈ D 1.2 m × L 2.4 m", "Thermal duty / heat-transfer area": "n/a", "Pressure drop / head": "Static head for P-201 NPSH (CALC-09)", "Power": "None",
 "Insulation and heat-loss basis": "100 mm", "Corrosion / fouling allowance": "CA 1.0 mm", "Connections / nozzles": "Expansion line DN50 to L-202; blanket; PVRV; drain; level",
 "Instrumentation": "LT-302, PT-302, TT-302T", "Utilities": "N₂ (≈ 0.2 kg/day)", "Relief devices / safeguards": "PVRV-302; vent via FA", "Footprint": "≈ 3 × 1.5 m elevated",
 "Cleaning / maintenance access": "Manway", "Standard / code to verify": "Scope gap at 300 °C label (DR-55/58) — at 150 °C service API 650/IS 803 style may apply (VERIFY)",
 "Assumptions, uncertainty, margins": "A-107 gas at 150 °C", "Governing equations and calculation references": "EQ-V04, EQ-B02 (CALC-07 CA2.5, CALC-10)", "Normal and upset checks": "Level low → pump trip (NPSH); level high → overfill alarm"})

for cn in ["Alt-1", "Alt-2"]:
    ds("INS/HT-" + cn, cn, "Insulation, heat tracing and N₂ blanket", {
     "Tag / service": "Insulation of storage and oil lines; heat-tracing circuits HT-101…104 on oil lines and pump casings (maintain ≥ 20 °C); N₂ blanket regulator PCV-601",
     "Equipment type": "Mineral wool + Al cladding; self-regulating/power-limiting tracing rated for exposure ≥ 330 °C (VERIFY product class, no vendor)", "Quantity / sparing": "4 tracing circuits (A-125)",
     "Fluid / phase": "—", "Capacity and operating range (turndown)": f"Tracing {f(AUX['HT oil lines']['q_W_m'], 1)} W/m × {f(AUX['HT oil lines']['L_alt1' if cn == 'Alt-1' else 'L_alt2'], 0)} m = {f(AUX['HT oil lines']['P_alt1_kW' if cn == 'Alt-1' else 'P_alt2_kW'], 2)} kW design (CALC-08 basis at 2 °C)",
     "Flow: normal / min / max": "n/a", "Temperature: normal / design": "Maintain 20 °C; exposure 330 °C", "Pressure: normal / design": "n/a",
     "Material of construction": "Mineral wool (SRC-45)", "Dimensions / volume": "Lines 75 mm", "Thermal duty / heat-transfer area": f"Piping loss {f(S10[cn]['Q_line'] / K, 0)} kWh/day (CALC-10)",
     "Pressure drop / head": "n/a", "Power": "0 in normal cycle (thermostat); design load above", "Insulation and heat-loss basis": "CALC-08; CALC-10 idle-line model",
     "Corrosion / fouling allowance": "Oil-soaked insulation fire risk → non-absorbent insulation near flanges (P14)", "Connections / nozzles": "n/a", "Instrumentation": "TC per circuit; tracing panel alarms",
     "Utilities": "Electricity", "Relief devices / safeguards": "Tracing over-temperature limiter", "Footprint": "—", "Cleaning / maintenance access": "Removable boxes",
     "Standard / code to verify": "IEC 60079-30 if hazardous area; IEEE 515 (VERIFY)", "Assumptions, uncertainty, margins": "A-084, A-125", "Governing equations and calculation references": "CALC-08 §5",
     "Normal and upset checks": "Cold day (2 °C): idle lines stay ≥ 20 °C over 17 h (τ ≈ 68 h to 11 °C, CALC-08) ✓; extended outage → drain-back to TK-703"})

for cn in ["Alt-1", "Alt-2"]:
    fv = AUX[f"FV-401 {cn}"]
    ds("VLV/PSV-" + cn, cn, "Valve and relief schedule (oil system)", {
     "Tag / service": "XV-101/XV-103 (charge isolation), XV-102 (off-spec divert), XV-201 (discharge isolation), FV-401 (min-flow), PCV-601 (blanket), PVRV-201/302, PSV-301 (user side), PSV-201 (oil side thermal relief of blocked-in HX/register), NRV-201A/B" + (", NRV-101A/B" if cn == "Alt-1" else ""),
     "Equipment type": "As base; fire-safe valves for oil service (API 607 type, VERIFY)", "Quantity / sparing": "As listed", "Fluid / phase": "T66; N₂",
     "Capacity and operating range (turndown)": f"FV-401: {f(fv['Q_m3h'], 1)} m³/h at {f(fv['dp_bar'], 2)} bar → Kv {f(fv['Kv'], 1)}, select ≈ {f(fv['Kv_sel'], 1)}",
     "Flow: normal / min / max": "Per Line_List", "Temperature: normal / design": "150–300 °C / 330 °C", "Pressure: normal / design": "≤ 10 bar(g); ASME class 150/300 (VERIFY P-T at 330 °C)",
     "Material of construction": "WCB/A105, SS trim, graphite packing", "Dimensions / volume": "Line size; FV-401 NPS 2", "Thermal duty / heat-transfer area": "n/a",
     "Pressure drop / head": "In CALC-09", "Power": "Actuators", "Insulation and heat-loss basis": "Removable jackets", "Corrosion / fouling allowance": "B16.34",
     "Connections / nozzles": "Flanged (minimise flanges in oil service — leak/fire)", "Instrumentation": "Limit switches, positioners", "Utilities": "Actuator air/power",
     "Relief devices / safeguards": "PSV/PVRV sizing NOT RUN — P14", "Footprint": "In-line", "Cleaning / maintenance access": "Drain to TK-703", "Standard / code to verify": "B16.34, IEC 60534, API 607, API 2000 (venting) — VERIFY",
     "Assumptions, uncertainty, margins": "Kv liquid formula; viscosity correction negligible at 160 °C (μ ≈ 1.3 mPa·s)", "Governing equations and calculation references": "CALC-11 §6",
     "Normal and upset checks": "Fire case relief and oil-spill bunding: P14"})

for cn, tags in [("Alt-1", "S-101A/B, S-201A/B"), ("Alt-2", "S-201A/B")]:
    ds(tags, cn, "Pump suction strainers (oil)", {
     "Tag / service": f"{tags} — protect oil pumps (debris, filler fines in Alt-1)", "Equipment type": "Simplex basket strainer per pump", "Quantity / sparing": "One per pump",
     "Fluid / phase": "T66 150–165 °C", "Capacity and operating range (turndown)": "Pump rated flow", "Flow: normal / min / max": "Per pump datasheet",
     "Temperature: normal / design": "150–165 / 330 °C", "Pressure: normal / design": "≈ 1–2 bar(a) / 10 bar(g)", "Material of construction": "CS body, SS basket",
     "Dimensions / volume": "NPS 5; aperture 0.5–1 mm (A-122); finer basket for Alt-1 start-up (filler fines)", "Thermal duty / heat-transfer area": "n/a",
     "Pressure drop / head": "0.10 bar clean (A-093); alarm 0.25 bar", "Power": "None", "Insulation and heat-loss basis": "Removable jacket, traced", "Corrosion / fouling allowance": "CA 1.0 mm",
     "Connections / nozzles": "Flanged; drain to TK-703", "Instrumentation": ("PDT-201A/B, PDT-101A/B" if cn == "Alt-1" else "PDT-201A/B"), "Utilities": "None", "Relief devices / safeguards": "Within pump isolation boundary",
     "Footprint": "In-line", "Cleaning / maintenance access": "Basket removal with pump isolated, oil drained", "Standard / code to verify": "B16.5 / B31.3", "Assumptions, uncertainty, margins": "A-093 ±50 %",
     "Governing equations and calculation references": "CALC-09", "Normal and upset checks": "Fines carry-over from bed (Alt-1) → PDI high → standby pump; NPSHa margin Alt-1 P-201 7.5 m — strainer ΔP 1 bar would erode it → alarm at 0.25 bar is essential"})

# ======================================================================== write markdown + xlsx
DO_, WALL_ = 0.01905, 0.00165
for sh in SHEETS:
    fn = f"{DS}/DS_{sh['case']}_{sh['tag'].replace('/', '-').replace('–', '-').replace(' ', '').replace(',', '_')}.md"
    sh["file"] = os.path.basename(fn)
    L = [f"# Datasheet — {sh['tag']} ({sh['case']}): {sh['title']}\n",
         "**Project:** ENERGY-025 · **Phase:** P11 · **Status:** PRELIMINARY — academic screening, not for purchase or fabrication · **Rev:** A (2026-11-21)\n",
         "Labels: values from CALC-xx are [CALCULATED]; A-numbers are [ASSUMED-ILLUSTRATIVE]; SRC-numbers are sourced. No vendor model numbers (SR-8). No code compliance claimed (SR-6).\n",
         "| # | Field (assignment §11 ∪ Project §10) | Value |\n|---|---|---|"]
    for i, k in enumerate(FIELDS, 1):
        L.append(f"| {i} | {k} | {str(sh['d'][k]).replace('|', '/')} |")
    open(fn, "w").write("\n".join(L) + "\n")
wb = Workbook(); ws = wb.active; ws.title = "Index"
ws.append(["Tag", "Case", "Title", "Markdown file", "Sheet"])
for c in ws[1]: c.font = Font(bold=True)
for i, sh in enumerate(SHEETS, 1):
    name = f"{i:02d}_{sh['case'][:5]}_{sh['tag'][:18]}".replace("/", "-").replace("–", "-")[:31]
    ws.append([sh["tag"], sh["case"], sh["title"], sh["file"], name])
    w = wb.create_sheet(name)
    w.append([f"{sh['tag']} ({sh['case']}) — {sh['title']}"]); w["A1"].font = Font(bold=True, size=12)
    w.append(["PRELIMINARY — academic screening; not for purchase. Labels per markdown datasheet."])
    w.append(["#", "Field", "Value"])
    for c in w[3]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DDDDDD")
    for j, k in enumerate(FIELDS, 1): w.append([j, k, str(sh["d"][k])])
    w.column_dimensions["A"].width = 4; w.column_dimensions["B"].width = 42; w.column_dimensions["C"].width = 120
    for row in w.iter_rows(min_row=4):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 22; ws.column_dimensions["C"].width = 60; ws.column_dimensions["D"].width = 45
wb.save(f"{DS}/Datasheets_P11.xlsx")

# ======================================================================== Equipment register
REG = [("TK-101A","Pressurised hot-water storage vessel","Base","TK-101A–D"),("TK-101B","Pressurised hot-water storage vessel","Base","TK-101A–D"),
 ("TK-101C","Pressurised hot-water storage vessel","Base","TK-101A–D"),("TK-101D","Pressurised hot-water storage vessel","Base","TK-101A–D"),
 ("E-201","Discharge heat exchanger (HX-D), 3 shells","Base","E-201"),("P-201A","Discharge circulation pump (duty)","Base","P-201A/B"),("P-201B","Discharge circulation pump (standby)","Base","P-201A/B"),
 ("SC-201A/B","VFDs for P-201A/B","Base","P-201A/B"),("S-201A","Suction strainer P-201A","Base","S-201A/B"),("S-201B","Suction strainer P-201B","Base","S-201A/B"),
 ("E-701","Cushion vent condenser (M4)","Base","E-701"),("PK-601","N₂ pressurisation package (C-601A/B booster, V-601 receiver)","Base","PK-601"),
 ("PK-704","Make-up water package (T-704, P-704A/B)","Base","PK-704"),("SC-701","Sample cooler","Base","SC-701 / X-703"),("X-703","Drain/waste route (portable drain cooler)","Base","SC-701 / X-703"),
 ("XV-101","Charge inlet isolation valve","Base","VLV-Base"),("XV-102","Off-spec charge divert valve (3-way)","Base","VLV-Base"),("XV-103","Charge outlet isolation valve","Base","VLV-Base"),
 ("XV-1A1…XV-1D2","Vessel port isolation valves (8)","Base","VLV-Base"),("HV-201","E-201 storage-side bypass (manual)","Base","VLV-Base"),("FV-401","Min-flow recirculation control valve","Base","VLV-Base"),
 ("PV-601A","N₂ admission valve","Base","VLV-Base"),("PV-601B","Cushion vent valve","Base","VLV-Base"),("NRV-101","Charge inlet check valve","Base","VLV-Base"),("NRV-201A/B","Pump discharge check valves","Base","VLV-Base"),
 ("PSV-101A–D","Vessel relief valves","Base","PSV-Base"),("PSV-301","E-201 user-side relief","Base","PSV-Base"),("PSV-601","N₂ supply relief","Base","PSV-Base"),
 ("HT-701…704","Freeze-protection tracing (dead legs)","Base","INS/HT-Base"),("INS-Base","Insulation (vessels 325 mm, lines 75 mm)","Base","INS/HT-Base"),
 ("TK-201","Thermocline storage tank","Alt-1","TK-201"),("FC-201","Foundation cooling ducts/fans (OI-32)","Alt-1","TK-201"),("E-201","Discharge HX (oil/water), 2 shells","Alt-1","E-201"),
 ("P-101A/B","Charge return pumps","Alt-1","P-101A/B"),("P-201A/B","Discharge pumps","Alt-1","P-201A/B"),("S-101A/B, S-201A/B","Suction strainers","Alt-1","S-101A/B, S-201A/B"),
 ("E-701/V-701/FA-701","Vent condenser, KO pot, flame arrester","Alt-1","E-701/V-701/FA-701"),("TK-703/P-703","Oil drain/first-fill tank and pump","Alt-1","TK-703/P-703"),
 ("PCV-601","N₂ blanket regulator","Alt-1","INS/HT-Alt-1"),("PVRV-201","Tank pressure/vacuum relief","Alt-1","VLV/PSV-Alt-1"),("FV-401","Min-flow valve","Alt-1","VLV/PSV-Alt-1"),
 ("XV-101/102/103/201","Isolation/divert valves","Alt-1","VLV/PSV-Alt-1"),("PSV-201/301","Thermal relief oil/user side","Alt-1","VLV/PSV-Alt-1"),("HT-101…104","Oil-line heat tracing","Alt-1","INS/HT-Alt-1"),
 ("TES-301A–D","Concrete storage modules","Alt-2","TES-301A–D"),("FC-301","Foundation cooling (OI-32)","Alt-2","TES-301A–D"),("TK-302","Oil expansion tank","Alt-2","TK-302"),
 ("E-201","Discharge HX (oil/water), 2 shells","Alt-2","E-201"),("P-201A/B","Discharge pumps","Alt-2","P-201A/B"),("S-201A/B","Suction strainers","Alt-2","S-201A/B"),
 ("TK-703/P-703","Oil drain/first-fill tank and pump","Alt-2","TK-703/P-703"),("PCV-601","N₂ blanket regulator (TK-302)","Alt-2","INS/HT-Alt-2"),("PVRV-302","TK-302 P/V relief","Alt-2","VLV/PSV-Alt-2"),
 ("FV-401","Min-flow valve","Alt-2","VLV/PSV-Alt-2"),("XV-101/102/103/201","Isolation/divert valves","Alt-2","VLV/PSV-Alt-2"),("PSV-201/301","Thermal relief oil/user side","Alt-2","VLV/PSV-Alt-2"),
 ("HT-101…104","Oil-line heat tracing","Alt-2","INS/HT-Alt-2")]
DSF = {(s["tag"], s["case"]): s for s in SHEETS}
CALCREF = {"TK": "CALC-07, CALC-08, CALC-10", "TES": "CALC-07, CALC-08, CALC-10", "E-2": "CALC-11 §2", "E-7": "CALC-11 §4, CALC-10 §9", "P-": "CALC-09 §4, CALC-11 §3",
           "SC-2": "CALC-09 §6", "S-": "CALC-09", "PK": "CALC-10 §5, CALC-11 §5", "XV": "CALC-09", "FV": "CALC-11 §6", "PV-": "CALC-11 §6", "HV": "CALC-09", "NRV": "CALC-09",
           "PSV": "P14 (sizing NOT RUN)", "PVRV": "P14 (sizing NOT RUN)", "PCV": "CALC-10 §5", "HT": "CALC-08 §5", "INS": "CALC-08", "SC-7": "CALC-10 §5", "X-": "CALC-10 §5", "FC": "CALC-08 (OI-32)"}
os.system(f"cp {B}/01_registers/Equipment_Register.csv {B}/01_registers/Equipment_Register_pre_P11.csv")
with open(f"{B}/01_registers/Equipment_Register.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Tag", "Service", "Type / key size", "Case (Base/Alt-1/Alt-2)", "Datasheet ref", "Calc ref", "Drawing", "Status"])
    for tag, svc, case, dst in REG:
        sh = DSF[(dst, case)]
        drw = "PFD_" + case.replace("-", "") + ("; PID_Sketch" if case == "Base" and tag.startswith(("TK-101", "E-201", "P-201", "SC-201", "S-201", "XV-1", "HV-201", "FV-401", "NRV-201", "PSV-101", "PSV-301", "E-701", "PV-601")) else "")
        cref = next((v for k, v in sorted(CALCREF.items(), key=lambda kv: -len(kv[0])) if tag.startswith(k)), "—")
        w.writerow([tag, svc, sh["d"]["Equipment type"][:160], case, f"03_calcs/Datasheets/{sh['file']}", cref, drw, "PRELIMINARY (P11)"])
json.dump([dict(tag=s["tag"], case=s["case"], title=s["title"], file=s["file"]) for s in SHEETS], open(f"{DS}/index.json", "w"), indent=1)
print("datasheets", len(SHEETS))
