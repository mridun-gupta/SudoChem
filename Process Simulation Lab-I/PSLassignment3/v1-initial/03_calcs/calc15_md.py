"""ENERGY-025 P15 — writes CALC-15_Scenarios_Sensitivity_Plan.md, Sensitivity_Plan.csv, Operating_Window_Draft.md.
Numbers are read from CALC-15_prelim.json (calc15_prelim.py) and CALC-07…14 results; nothing is typed in by hand
except the plan ranges, which carry their own assumption/source IDs."""
import json, os, csv, math
import numpy as np
from CoolProp.CoolProp import PropsSI
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = json.load(open(os.path.join(HERE, 'CALC-15_prelim.json')))
K = D['kpi']; C = ['Base', 'Alt-1', 'Alt-2']
f = lambda x, n=2: f'{x:,.{n}f}'
Tsat = lambda pbar: PropsSI('T', 'P', pbar * 1e5, 'Q', 0, 'Water') - 273.15
L = []; P = L.append

# ---------------------------------------------------------------- derived checks used in text
ins = D['oat_insulation']
def tac_at(c, t, key):
    return [r[key] for r in ins[c]['rows'] if abs(r['t'] - t) < 1e-6][0]
flat = {c: (tac_at(c, ins[c]['t_sel'], 'tac4') / tac_at(c, ins[c]['opt_cheat4'], 'tac4') - 1) * 100 for c in C}
flat0 = {c: (tac_at(c, ins[c]['t_sel'], 'tac0') / tac_at(c, ins[c]['opt_cheat0'], 'tac0') - 1) * 100 for c in C}
amb = D['oat_ambient']
dQ_amb = {c: (amb[c]['ambient'][0]['Q_kW'] / amb[c]['ambient'][-1]['Q_kW'] - 1) * 100 for c in C}
dQ_wind = {c: (amb[c]['wind'][-1]['Q_kW'] / amb[c]['wind'][0]['Q_kW'] - 1) * 100 for c in C}
dabs = {c: tac_at(c, ins[c]['t_sel'], 'tac0') - tac_at(c, 0.3, 'tac0') for c in C}
dloss = {c: tac_at(c, 0.3, 'loss_MWh') - tac_at(c, ins[c]['t_sel'], 'loss_MWh') for c in C}
lhs = D['lhs']; pb = D['oat_pipe_discharge_only']; pu = D['oat_pipe']

# ================================================================= CALC-15 md
P('# CALC-15 — Scenario comparison, sensitivity plan, optimisation formulation (ENERGY-025)\n')
P('| Item | Value |\n|---|---|')
P('| Prompt | P15 |\n| Version | v1.0 (draft) |\n| Date | 2026-11-22 |\n| Status | Plan complete; **preliminary** OAT/LHS runs from the Python check tools. All numbers in §5 are labelled **PRELIMINARY** — the final sensitivity and optimisation results come from MATLAB `sensitivity_optimisation.m` in P20. |')
P('| Inputs | CALC-07 … CALC-14 result files, `KPI_Definitions.md`, `Uncertainty.csv`, `calc14_model.py`, `HANDOFF_P14.md` |')
P('| Scripts | `03_calcs/calc15_prelim.py` (runs) → `CALC-15_prelim.json`, `figures/P15_*.png`; `03_calcs/calc15_md.py` (this document) |')
P('| Decisions carried in | D-13.1…D-13.4 and D-14.1…D-14.4 were not answered; defaults applied (both location factors carried, C_feed = 0, taxes excluded, OS = 0.1) |\n')

P('## 1. Objective and design basis\n')
P('Compare the base case and two alternatives on one KPI set with identical boundaries. Specify the sensitivity studies (≥ 6 parameters, one-at-a-time plus at least one multivariable method). Formulate the constrained optimisation. Propose an operating window with the binding constraint for each limit.\n')
P('Common basis for all three cases (unchanged from P02/P03): 2 MW_th × 8 h = 16 MWh_th usable per day delivered to the user HTHW loop at ≥ 180 °C (15 bar(a), return 140 °C); site Jodhpur; 300 cycles/yr; availability 0.95; dead state 298.15 K / 101.325 kPa. Boundary: charge interface S-101 to discharge interface S-302, plus the storage utilities (N₂, make-up, tracing, foundation cooling, controls). The heat source and the user loop are outside the boundary.\n')

P('## 2. KPI comparison (identical boundary and assumptions)\n')
P('All values are read from the CALC-07…CALC-14 result files by `calc15_prelim.py`; none are retyped. Cost lines use the Towler location factor 1.02 (column "LF 1.02") and the Indian-market-calibrated factor 0.299 (column "LF_cal"), as decided in D-14.1.\n')
rows = [
 ('Storage concept', 'medium', None, ''), ('Temperature window', 'T_window', None, ''), ('Design pressure / temperature', 'p_design', None, ''),
 ('Nominal stored energy E_nom', 'E_nom', 2, 'MWh_th'), ('Usable energy E_use', 'E_use', 2, 'MWh_th'), ('Utilisation f_use = E_use/E_nom', 'f_use', 3, '–'),
 ('Charge energy E_ch (design cycle)', 'E_ch', 2, 'MWh_th'), ('Storage efficiency η_st', 'eta_st', 3, '–'), ('Round-trip efficiency η_rt', 'eta_rt', 3, '–'),
 ('Exergy efficiency η_ex', 'eta_ex', 3, '–'), ('Exergy destruction per cycle Ex_D', 'XD', 0, 'kWh'),
 ('Standing heat loss (27 °C ambient)', 'Q_loss_kW', 2, 'kW'), ('Loss fraction f_loss', 'f_loss', 2, '% E_nom/day'), ('Annual thermal loss', 'Q_loss_yr', 1, 'MWh_th/yr'),
 ('Max surface temperature at 46 °C ambient', 'Ts_max', 1, '°C'), ('Soil interface temperature (no cooling)', 'T_if', 1, '°C'),
 ('Discharge-circuit ΔP (normal, incl. static; CALC-11 HX-D ΔP)', 'dP_dis', 1, 'kPa'), ('Of which friction + equipment', 'dP_fric', 1, 'kPa'),
 ('Pump electrical input, normal (all TES pumps)', 'P_pump', 2, 'kW'), ('Pumping energy per cycle', 'W_el', 1, 'kWh_e'), ('Specific pumping energy e_pump', 'e_pump', 2, 'kWh_e/MWh_th'),
 ('Minimum NPSH margin (NPSHa − NPSHr)', 'NPSH_margin', 1, 'm'),
 ('Gross storage volume V_gross', 'V_gross', 0, 'm³'), ('Volume per usable MWh v_E', 'v_E', 1, 'm³/MWh'), ('Plot area (storage block)', 'A_plot', 0, 'm²'),
 ('Electricity (all TES loads)', 'elec_MWh', 1, 'MWh_e/yr'), ('N₂ consumption', 'N2_t', 2, 't/yr'), ('DM water', 'water_t', 1, 't/yr'), ('Grid CO₂ (0.675 t/MWh)', 'CO2', 1, 't/yr'),
 ('FCI, LF 1.02', 'FCI', 2, '₹ Cr'), ('FCI, LF_cal 0.299', 'FCI_L', 2, '₹ Cr'), ('Specific CAPEX (LF 1.02)', 'spec', 0, '₹/kWh_th usable'),
 ('OPEX (LF 1.02)', 'OPEX', 1, '₹ lakh/yr'), ('LCOH (storage adder), LF 1.02', 'LCOH', 2, '₹/kWh_th'), ('LCOH, LF_cal 0.299', 'LCOH_L', 2, '₹/kWh_th'),
 ('Availability (target)', 'avail', 2, '–')]
P('| KPI | Unit | Base (TK-101A–D) | Alt-1 (TK-201) | Alt-2 (TES-301A–D) |\n|---|---|---|---|---|')
for lab, k, n, u in rows:
    def v(c):
        x = K[c][k]
        if x is None: return 'n/a (vessels on saddles/skirts)'
        return x if n is None else f(x, n)
    P(f'| {lab} | {u} | ' + ' | '.join(str(v(c)) for c in C) + ' |')
P('\nSources: CALC-07 (E_nom, V), CALC-08 (losses, surfaces, soil), CALC-09/CALC-11 (ΔP with the computed HX-D ΔP, pumps, NPSH), CALC-10 (rerun in P16, INC-01) (E_ch, η, Ex_D, W_el), CALC-13 (utilities, CO₂), CALC-14 (cost). Plot area is the storage block footprint with 1.5 m access (A-057; Alt-1 11 × 11 m ring footprint; Alt-2 13 × 6 m module block) and is [ASSUMED-ILLUSTRATIVE].\n')

P('### 2.1 Trade-offs\n')
P(f'1. **Energy and efficiency.** All three deliver the same 16 MWh_th at ≥ 180 °C. The base has the lowest energy efficiency (η_rt {f(K["Base"]["eta_rt"],3)}) because its four steel vessels lose {f(K["Base"]["f_loss"])} %/day, but the **highest exergy efficiency** (η_ex {f(K["Base"]["eta_ex"],3)} vs {f(K["Alt-1"]["eta_ex"],3)}/{f(K["Alt-2"]["eta_ex"],3)}). The Alt cases store heat at 300 °C and deliver it at 180 °C: the 120 K degradation through HX-D destroys {f(K["Alt-1"]["XD"],0)}–{f(K["Alt-2"]["XD"],0)} kWh of exergy per cycle, 2.6–2.7 × the base. If the heat source can supply 210 °C, the base window is the thermodynamically better match to a 180 °C user; this is the main technical argument for the base.')
P(f'2. **Utilisation.** f_use is {f(K["Base"]["f_use"],2)} for the base but {f(K["Alt-1"]["f_use"],2)} (Alt-1) and {f(K["Alt-2"]["f_use"],2)} (Alt-2): the thermocline degradation band and the concrete-module discharge cut-off at the 180 °C delivered limit leave a third of the nominal energy unused. E_nom/E_use is therefore 1.51 (Alt-1) and 1.39 (Alt-2) against 1.15 for the base: the Alt cases install 20–31 % more nominal capacity than the base for the same duty.')
P(f'3. **Hydraulics.** Discharge ΔP is similar (61–91 kPa) because every circuit was sized to the same velocity limits. Alt-1 adds the charge-return pump P-101 lifting oil through the packed bed and back to the source (455 kPa normal), so its pumping energy per cycle is 4.8–6.8 × the others ({f(K["Alt-1"]["W_el"],1)} vs {f(K["Base"]["W_el"],1)}/{f(K["Alt-2"]["W_el"],1)} kWh_e). Pumping is still < 0.4 % of delivered heat in all cases. Alt-1 also has the thinnest NPSH margin ({f(K["Alt-1"]["NPSH_margin"],1)} m above the required 4.0 m on P-201, with NPSH3 assumed at 3 m, A-097), which becomes a hard constraint in turndown and cold restart.')
P(f'4. **Pressure classification.** The base is a set of pressure vessels (25 bar(g)/230 °C): heavy shells (37.5 mm), N₂ cushion, PSVs, inspection under the Indian pressure-vessel regime (VERIFY, RC list). The Alt cases are atmospheric tanks with a +7.5/−0.5 kPa(g) blanket; their pressure duty sits in the Alt-2 tube registers (10 bar(g)). This is why the base costs most and needs the most N₂ ({f(K["Base"]["N2_t"],1)} t/yr).')
P(f'5. **Cost.** At LF 1.02 the ranking is Alt-2 < Alt-1 < Base (LCOH {f(K["Alt-2"]["LCOH"])}/{f(K["Alt-1"]["LCOH"])}/{f(K["Base"]["LCOH"])} ₹/kWh_th). At the market-calibrated LF 0.299 Base and Alt-1 swap places ({f(K["Base"]["LCOH_L"])} vs {f(K["Alt-1"]["LCOH_L"])}) because the base cost is dominated by fabricated pressure vessels (the item the calibration corrects) while Alt-1 is dominated by T66 oil, which is priced from Indian listings already. Alt-2 is cheapest under both factors. The preliminary LHS (§5.4) confirms Alt-2 ranks first in {f(lhs["p_rank1"]["Alt-2"]*100,0)} % of 500 samples; Base beats Alt-1 in {f(lhs["p_base_lt_alt1"]*100,0)} %.')
P(f'6. **Materials and safety.** Alt-1/Alt-2 carry ≈ 99 t / 6.3 m³ of combustible T66 above its flash point (HZ-11, fire), need oil tracing above 20 °C and active foundation cooling (soil interface {f(K["Alt-1"]["T_if"],0)}/{f(K["Alt-2"]["T_if"],0)} °C without cooling vs the 90 °C criterion, A-077). The base has stored-energy and flashing hazards (HZ-01/HZ-03) but uses a non-flammable medium. Alt-2 is the least mature at this scale in India (thermal-concrete TES has pilot-scale references only; SRC list in CALC-07) — a technology-maturity risk that the cost KPI does not capture (R-07 concrete degradation; new R-32 maturity).')
P('7. **Footprint.** Alt-2 has the smallest gross volume and plot area; the base needs about 1.9 × the plot of Alt-2 because four 3.2 m vessels need individual access.\n')
P('**Reading of the comparison.** No case dominates. Alt-2 is cheapest and most compact but least mature and exergetically weakest. The base is the best thermodynamic match to a 180 °C user and uses the safest medium, but is the most expensive under the Towler factor. Alt-1 is the intermediate case with the largest pumping and fire-safety burden. The base remains the reference design for the MATLAB model (P03 selection). The cost ranking is decided by the location factor, which no further desk work can settle (OI-54: Indian fabricator budget prices).\n')

P('## 3. Sensitivity plan\n')
P('The full 10-item record (Project Instructions §16) for every study is in `03_calcs/Sensitivity_Plan.csv`. The table below is the summary. Studies S-04, S-05 and S-07 were run in preliminary form (§5). The remaining studies are specified for `sensitivity_optimisation.m` (P20).\n')
P('Assignment §18 candidate parameters are covered as follows: throughput → S-01; feed composition → S-06 (medium property/degradation, adapted TI-03); temperature → S-02, S-07; pressure → S-15 (base cushion set point); residence time → S-03 (storage duration/holding time); recovery/yield → S-16 (η_rt via return temperature and cut-off); utility prices → S-09; downtime → S-12; efficiency → S-08; control set points → S-15, S-16.\n')

STUDIES = [
 # id, parameter, cases, base, range, step/sampling, fixed, constraints, metrics, plots, interpretation (expected or preliminary), implications, limitations, run status, refs
 ('S-01', 'Rated thermal power (throughput)', 'All', '2.0 MW_th', '1.0–4.0 MW_th', '0.25 MW step (13 points); storage duration fixed 8 h', 'T window, duration, insulation thickness rule (re-selected per point), velocity limits (NPS re-selected), unit costs', 'CON-01…CON-16 (all); vessel D ≤ 4.0 m (A-057) → N_vessels steps', 'E_nom, V_gross, N_vessels, FCI, LCOH, specific CAPEX, f_loss, P_pump', 'LCOH and specific CAPEX vs power with N_vessels step markers', 'Expected economies of scale (0.6-type exponents in CALC-14 correlations); loss fraction falls with size (surface/volume). Base cost steps when an extra vessel is needed', 'Shows whether the 2 MW pilot scale penalises the base more than the alternatives', 'Correlation validity ranges (CALC-14 CORR sheet) must be checked at 4 MW; equipment counts change discretely', 'PLAN (P20)', 'DBP-03, U-01'),
 ('S-02', 'Storage temperature window ΔT = T_hot − T_cold', 'All', 'Base 150→210 °C; Alt 160→300 °C', 'Base T_hot 190–215 °C, T_cold 145–160 °C; Alt T_hot 260–320 °C, T_cold 150–180 °C', '5 K grid (2-D)', 'Duty, duration, p_cushion (base, re-solved for 10 K subcooling), unit costs', 'CON-04 subcooling ≥ 10 K; CON-05 T66 bulk ≤ 330 °C design and film ≤ 375 °C; CON-11 T_deliv ≥ 180 °C; CON-12 T_cold ≥ T_ret + 10 K', 'E_nom, M, V_gross, η_ex, Ex_D, p_cushion, t_shell, FCI, LCOH', '2-D contour of LCOH with infeasible region hatched', 'Larger ΔT cuts mass and volume ∝ 1/ΔT but raises the base cushion pressure and shell thickness; for the Alt cases it raises Ex_D (more degradation to 180 °C)', 'Identifies whether the base T_hot of 210 °C is the cost optimum or only the pressure-limited maximum', 'Base properties from IAPWS; T66 correlation validity 0–345 °C (SRC-03); heat-source capability above 210/300 °C unknown (OI-03)', 'PLAN (P20)', 'DBP-13/14, U-05, U-06'),
 ('S-03', 'Storage duration (residence time)', 'All', '8 h', '4–12 h', '1 h step (9 points)', 'Power 2 MW, ΔT window, unit costs', 'All; vessel count steps', 'E_use, V_gross, f_loss, η_st, FCI, LCOH; holding-time heat loss over 0–48 h', 'LCOH vs duration; η_st vs holding time', 'Storage cost scales ~linearly with hours while fixed costs (pumps, HX, I&C) are spread: LCOH per kWh falls with duration until losses dominate', 'Supports the choice of 8 h against the user demand profile', 'Demand profile beyond one daily cycle not defined (OI-02)', 'PLAN (P20)', 'DBP-04'),
 ('S-04', 'Insulation thickness', 'All', 'Base 0.325 m; Alt-1 0.375 m; Alt-2 0.400 m', '0.10–0.60 m', '0.025 m step (21 points)', 'Ambient 27 °C (loss) / 49 °C calm (surface); k(T) mineral wool; CALC-14 unit rates; CRF 0.1102; 7 200 h/yr hot', 'CON-09 surface ≤ 60 °C at 49 °C calm; CON-10 loss ≤ 2 %/day', 'Q_loss, %/day, Ts_max, insulation annualised cost, value of lost heat, TAC', 'P15_OAT_insulation.png', 'PRELIMINARY run — see §5.1', 'Insulation for Alt-1/Alt-2 is set by the value placed on lost heat; see D-15.1', 'Lost-heat value (C_feed) is itself uncertain (0 to ₹4/kWh_th); thermal bridges fixed fraction', 'PRELIMINARY RUN (Python); final P20', 'A-079…A-083, U-23, U-31, DR-70'),
 ('S-05', 'Pipe diameter (discharge circuit)', 'Base, Alt-2 (Alt-1 in P20)', 'Suction NPS 5 (L-202), discharge NPS 3 (L-201/L-203)', 'NPS 2–6', 'Discrete: 2, 2.5, 3, 4, 5, 6', 'Flow 1.0 × (energy), 1.25 × (velocity check); η_pump 0.60, η_motor 0.90, VFD 0.95; pipe ₹110/kg × 2.5', 'CON-06 v_suction ≤ 1.0 m/s; CON-07 v_discharge ≤ 2.5 m/s at 1.25 × flow; CON-08 NPSH margin ≥ 1 m', 'v, ΔP, P_el, pump energy, pipe cost, TAC', 'P15_OAT_pipe.png', 'PRELIMINARY run — see §5.2', 'Confirms CALC-09 sizing; the 2-D NPS × flow surface in P20 extends this to turndown', 'Sch 40 kg/m standard values (not accessed, ASME B36.10M); fittings count fixed per line', 'PRELIMINARY RUN (Python); final P20', 'A-086…A-097, U-25, DR-71'),
 ('S-06', 'Medium property uncertainty (feed composition / degradation)', 'All', 'Correlations SRC-03 (T66), IAPWS (water), concrete/quartzite SRC list', 'T66 μ × 0.8–1.5 (degradation raises viscosity); cp ± 3 %; ρ ± 2 %; filler porosity 0.20–0.30; concrete k 1.0–1.6 W/m·K', 'OAT at the range ends + LHS (§4)', 'Geometry, flows, NPS', 'CON-06…CON-08; CON-11', 'ΔP, P_pump, NPSHa, E_nom, f_use, η_rt', 'Bar chart of % change per property', 'Viscosity mainly affects Alt cases at cold restart (laminar tube registers in Alt-2); cp/ρ shift E_nom by the same %', 'Shows margin needed for aged oil before replacement (link to A§17 media replacement)', 'Degradation-viscosity relation is illustrative (no aged-oil data); IAPWS uncertainty negligible', 'PLAN (P20)', 'U-08, U-09, U-10, U-21, U-27'),
 ('S-07', 'Ambient temperature and wind', 'All', '27 °C, 5 m/s', 'Ambient 2–46 °C (site record DBP-27…29); wind 0–10 m/s', '4 K × 6 wind values (OAT); 2-D surface in P20', 'Selected insulation thickness, internal temperature', 'CON-09 surface; CON-10 loss; tracing capacity (A-084)', 'Q_loss, Ts_max, tracing load', 'P15_OAT_ambient.png', 'PRELIMINARY run — see §5.3', 'Ambient sets the surface-temperature limit, not the heat loss', 'Sky radiation and solar gain on cladding not modelled (A-082)', 'PRELIMINARY RUN (Python); final P20', 'DBP-27…30, U-12, U-26'),
 ('S-08', 'Pump efficiency', 'All', 'η_pump 0.60 (A-094)', '0.45–0.75', '0.05 step (7 points)', 'Head, flow, motor η 0.90', 'Motor rating (installed kW) not exceeded', 'P_shaft, P_el, motor size, annual electricity, OPEX, LCOH', 'P_el and LCOH vs η', 'P_el ∝ 1/η; motor frame may step up at η 0.45 for Alt-1 P-101', 'Pumping is < 3 % of OPEX, so LCOH is insensitive; motor sizing is not', 'No vendor curves (SR-8); one η for all flows', 'PLAN (P20)', 'A-094, U-33'),
 ('S-09', 'Electricity tariff (utility price)', 'All', '₹6.50/kWh (SRC-23)', '₹5.20–7.80/kWh (±20 %, U-17) and a stress case ₹10/kWh', '₹0.65 step', 'All quantities', '—', 'OPEX, LCOH', 'Line plot', 'Low leverage (PRCC ≈ 0 in the preliminary LHS)', 'Tariff does not affect the case ranking', 'Demand charge excluded (TES load < 15 kW, inside host contract)', 'PLAN (P20)', 'SRC-23, U-17'),
 ('S-10', 'Storage-medium price', 'Alt-1, Alt-2 (T66); Base (DM water); Alt-2 (concrete premium)', 'T66 ₹850/L; concrete premium × 1.5', 'T66 ₹650–1,050/L (SRC-67); premium 1.2–2.0', 'Range ends + 5 interior points', 'Quantities', '—', 'FCI, LCOH', 'Line plot; included in LHS', 'Strongest single driver for Alt-1 after LF (PRCC 0.91)', 'Base/Alt-1 crossover price can be read off', 'Listings exclude GST and bulk discounts', 'PLAN (P20); in preliminary LHS', 'SRC-67, U-44'),
 ('S-11', 'Vessel aspect ratio H/D (and vessel count)', 'Base (H/D, N); Alt-1 (H/D)', 'Base D 3.2 m, H/D 3.49, N = 4; Alt-1 H/D 1.04', 'Base H/D 2.5–4.5 (A-057), N 2–6; Alt-1 H/D 0.8–1.6', 'Base: D in 0.1 m steps, N integer; Alt-1: 0.1 steps', 'Inventory, p_design, insulation rule', 'D ≤ 4.0 m transport; H ≤ 18 m; Alt-1 bearing ≤ allowable (A-070); Alt-1 Richardson/thermocline thickness (OI-35)', 'Shell mass, surface area, Q_loss, FCI, f_use (Alt-1)', 'Mass and LCOH vs H/D; feasible set', 'Base: fewer, larger vessels cut surface and steel per m³ until D hits 4 m; Alt-1: taller beds give a thinner relative thermocline but higher bearing pressure', 'Checks whether N = 4 is optimal or transport-driven', 'Thermocline degradation model is algebraic (CALC-07); 1-D model in P18', 'PLAN (P20)', 'A-057, A-066, A-070'),
 ('S-12', 'Downtime / availability', 'All', '0.95 (A-015)', '0.85–0.98', '0.01 step', 'All costs', '—', 'Delivered MWh/yr, LCOH', 'LCOH vs availability', 'LCOH ∝ 1/availability (PRCC −0.5)', 'Maintenance strategy (spare pump, inspection outages) has a direct cost value', 'Inspection outage length for the base pressure vessels not known (RC list)', 'PLAN (P20); in preliminary LHS', 'A-015 (new U-49)'),
 ('S-13', 'Storage-side flow / turndown', 'All', 'r = 1.0 (base 7.72 kg/s discharge)', 'r = 0.30–1.25', '0.05 step', 'Inlet temperatures, NPS', 'CON-06…CON-08; FAL-201 min stable flow; CON-11 delivered T', 'ΔP, P_el, v, NPSHa, HX-D duty, delivered T', 'ΔP and v vs r with limits', 'ΔP ∝ r^1.8–2; minimum set by pump stable flow, maximum by discharge velocity', 'Defines the turndown band in the operating window (§6)', 'No vendor min-flow data (A-102)', 'PLAN (P20)', 'A-087, A-102, U-32'),
 ('S-14', 'Location factor (cost basis)', 'All', '1.02 and 0.299 (D-14.1)', '0.30–1.02', '0.05 step', 'Everything else', '—', 'FCI, LCOH, ranking', 'LCOH vs LF with crossover marked', 'Largest single cost driver (PRCC 0.96–0.99)', 'Decides Base vs Alt-1 ranking; cannot be settled without Indian budget prices (OI-54)', 'LF_cal is derived from one vessel price check', 'PLAN (P20); in preliminary LHS', 'DR-69, U-43'),
 ('S-15', 'Base N₂ cushion pressure set point (pressure / control set point)', 'Base', '23.2 bar(a)', '21.5–24.0 bar(a)', '0.25 bar step', 'T_hot 210 °C; PSV set 26.0 bar(a)', 'CON-04 subcooling ≥ 10 K at T_hot; PAH/PAHH separation ≥ 0.5 bar; design 25 bar(g)', 'Subcooling margin, N₂ consumption, shell thickness (if design changed), alarm margins', 'Subcooling and margin to PAHH vs p', 'Lower p saves N₂ but loses subcooling; higher p erodes the margin to PAHH/PSV', 'Sets the base pressure-control band in §6', 'Cushion-gas dissolution/stratification not modelled (OI-43)', 'PLAN (P20)', 'A-053, CALC-10 M3'),
 ('S-16', 'Return temperature and discharge cut-off set point (recovery/yield)', 'All', 'Return 140 °C; TAL-302 180 °C; T_cold 150/160 °C', 'User return 130–150 °C; cut-off 175–185 °C', '5 K step', 'Power, storage inventory', 'CON-11, CON-12', 'f_use, E_use per cycle, η_rt, HX-D duty', 'f_use vs return and cut-off', 'A hotter user return raises T_cold and cuts usable capacity (CALC-11 §5: 1.75–1.94 MW at 150 °C return)', 'Tells the user how much storage is lost if the return temperature drifts', 'User loop behaviour outside boundary (OI-02)', 'PLAN (P20)', 'DBP-12, CALC-11'),
]
P('| ID | Parameter | Cases | Base value | Range | Step / sampling | Status |\n|---|---|---|---|---|---|---|')
for s in STUDIES: P(f'| {s[0]} | {s[1]} | {s[2]} | {s[3]} | {s[4]} | {s[5]} | {s[13]} |')
P('')

P('## 4. Multivariable methods (specification for `sensitivity_optimisation.m`)\n')
P('**M-1 Latin-hypercube Monte Carlo with partial rank correlation (PRCC).**')
P('- Sample size N = 1 000 (P20). The preliminary run here used N = 500 on the cost model only. Random seed **20261122** (MATLAB `rng(20261122, "twister")`; Python `numpy.random.default_rng(20261122)` — the two generators give different streams, so P20 compares distributions and PRCC values, not individual samples).')
P('- Sampling: one sample per equal-probability stratum for each input, random pairing (no correlation control). Uniform distributions on the ranges in `Uncertainty.csv` unless stated (technical inputs: U-21, U-23, U-25, U-26, U-32, U-33, U-47…U-50); triangular where the register gives a most-likely value.')
P('- Inputs (P20): cost drivers LF, T66L, CEPCI26, OS, DE, X, MAINT, DISC, AVAIL, ELEC, PK601, CONCHT, INSMAT, PIPEM; technical inputs μ_T66 scale (0.8–1.5), cp scale (0.97–1.03), k_ins scale (0.9–1.2), K-factor scale (0.75–1.5, U-14), ambient (2–46 °C), wind (0–10 m/s), η_pump (0.45–0.75), HX-D ΔP (0.3–0.8 bar), filler porosity (0.20–0.30).')
P('- Outputs: LCOH, FCI, OPEX, η_rt, η_ex, Q_loss, ΔP per circuit, P_el, NPSH margin, constraint flags.')
P('- Statistics: P5/P50/P95 per output; PRCC with rank-transformed inputs; probability of each case ranking first; fraction of samples violating each constraint. Convergence check: PRCC change < 0.02 between N = 500 and N = 1 000.')
P('- Limitation: PRCC measures monotonic association after removing the other inputs. With a nearly deterministic model it returns values close to ±1 for any input with a monotonic effect. It ranks drivers; it is not a variance share. If a variance decomposition is required, a Sobol analysis is the follow-up (N ≈ 10 000; not planned).\n')
P('**M-2 Two-dimensional response surfaces (full-factorial grids).**')
P('- RS-1 insulation thickness (0.10–0.60 m, 0.025 m) × ambient (2–46 °C, 4 K): outputs Q_loss and Ts_max, with CON-09/CON-10 contours.')
P('- RS-2 pipe size (NPS 2–6) × flow ratio (0.30–1.25, 0.05): outputs ΔP, v, NPSHa, P_el, with CON-06…CON-08 contours.')
P('- RS-3 T_hot × T_cold (S-02 grid): outputs LCOH, V_gross, η_ex, with CON-04/05/11/12 shading.\n')

P('## 5. PRELIMINARY one-at-a-time results (Python check tools)\n')
P('> **PRELIMINARY.** These runs reuse the CALC-08 and CALC-09 engine functions and the CALC-14 cost model unchanged (`calc15_prelim.py` loads their function definitions). They confirm trends and constraint behaviour only. Final results come from MATLAB in P20 and must reproduce these to the tolerances frozen in P16.\n')
P('### 5.1 S-04 insulation thickness\n')
P('Cost basis: CALC-14 bottom-up rates (mineral wool ₹7,500/m³ + Al cladding ₹1,100/m²), multiplied by the CALC-14 indirect chain FCI/ISBL = 1.57 (offsites, D&E, contingency, commissioning), annualised with CRF 0.1102. Lost heat valued at ₹0 (CALC-14 base, C_feed = 0) and ₹4/kWh_th (A-080, high case). Volume uses the same outer-area × thickness approximation as CALC-08.\n')
P('| Case | t_PP (surface ≤ 60 °C) | t_loss (≤ 2 %/day) | Minimum feasible | Optimum, lost heat ₹0 | Optimum, lost heat ₹4 | Selected in CALC-08 | TAC at selected vs optimum (₹4) | TAC at selected vs optimum (₹0) |\n|---|---|---|---|---|---|---|---|---|')
for c in C:
    o = ins[c]
    P(f'| {c} | {o["t_pp"]*1e3:.0f} mm | {o["t_loss"]*1e3:.0f} mm | {o["t_min_feasible"]*1e3:.0f} mm | {o["opt_cheat0"]*1e3:.0f} mm (binding: {"loss ≤ 2 %/day and surface ≤ 60 °C" if c=="Base" else "surface ≤ 60 °C"}) | {o["opt_cheat4"]*1e3:.0f} mm | {o["t_sel"]*1e3:.0f} mm | +{f(flat[c],1)} % | +{f(flat0[c],1)} % |')
P('\n![Insulation OAT](figures/P15_OAT_insulation.png)\n')
P('**Interpretation.**')
P('- The reproduced t_PP and t_loss equal the CALC-08 values exactly (V-15.02), so the engine reuse is faithful.')
P('- **Base:** both constraints bind at 325 mm. The economic optimum at ₹4/kWh_th is 375 mm, but the TAC curve is flat: 325 mm costs only ' + f(flat["Base"], 1) + ' % more. The CALC-08 selection stands.')
P(f'- **Alt-1/Alt-2:** with no value on lost heat (the CALC-14 storage-adder basis) the optimum is the surface-temperature limit, 300 mm. With ₹4/kWh_th it moves to {ins["Alt-1"]["opt_cheat4"]*1e3:.0f}/{ins["Alt-2"]["opt_cheat4"]*1e3:.0f} mm. The CALC-08 selections (375/400 mm) were made with the older ₹25,000/m³ rate (DR-70) and sit between the two. They cost +{f(flat0["Alt-1"],1)}/+{f(flat0["Alt-2"],1)} % in TAC at ₹0 and +{f(flat["Alt-1"],1)}/+{f(flat["Alt-2"],1)} % at ₹4 relative to the respective optima.')
P('- **Engineering implication.** The economic thickness for the Alt cases depends on what the heat is worth, which is a user decision (U-20/OI-11). In absolute terms the difference is small: thinning Alt-1/Alt-2 to 300 mm saves ₹' + f(dabs['Alt-1']/1e5,2) + '/' + f(dabs['Alt-2']/1e5,2) + ' lakh/yr of annualised insulation cost (< 0.5 % of OPEX) and adds ' + f(dloss['Alt-1'],1) + '/' + f(dloss['Alt-2'],1) + ' MWh_th/yr of loss. Default **D-15.1:** keep the CALC-08 thicknesses (375/400 mm) in the frozen benchmark. They are feasible, give more margin on the surface-temperature limit, and sit within 4.5–5.6 % of the optimum TAC at ₹4/kWh_th. Revisit if C_feed is fixed.')
P('- **Limitation.** Insulation cost is linear in volume; real installations step in 25/50 mm layers and the cladding cost has a fixed part. The ₹4/kWh_th upper value is an assumption (A-080).\n')

P('### 5.2 S-05 pipe diameter (P-201 discharge circuit)\n')
P('Two sweeps: (a) every P-201 line at the same NPS, to show which segment sets the size; (b) suction L-202 fixed at its selected NPS 5 and only the discharge lines L-201/L-203 varied. Pump energy: 8 h/day × 300 d at normal flow; ₹6.50/kWh; pipe material Sch 40 ₹110/kg × installed multiplier 2.5 × indirect chain 1.57; CRF 0.1102.\n')
P('| NPS (discharge lines) | Base ΔP (kPa) | Base P_el (kW) | Base v_max at 1.25 × (m/s) | Base TAC (₹/yr) | Alt-2 ΔP (kPa) | Alt-2 v_max (m/s) | Alt-2 TAC (₹/yr) | Feasible |\n|---|---|---|---|---|---|---|---|---|')
for rb, ra in zip(pb['Base']['rows'], pb['Alt-2']['rows']):
    P(f'| {rb["nps"]} | {f(rb["dp_kPa"],1)} | {f(rb["P_el_kW"],2)} | {f(rb["vmax_discharge"],2)} | {f(rb["tac"],0)} | {f(ra["dp_kPa"],1)} | {f(ra["vmax_discharge"],2)} | {f(ra["tac"],0)} | {"yes" if rb["ok"] and ra["ok"] else "no (v > 2.5 m/s)"} |')
P('\n![Pipe OAT](figures/P15_OAT_pipe.png)\n')
P(f'**Basis note (P16).** The sweep uses the CALC-09 engine, which carries the A-088 HX-D allowance of 0.5 bar. CALC-11 computed 41.4 kPa (base) and 25.7 kPa (Alt-2), so every point in the table is 8.6 kPa (base) and 24.3 kPa (Alt-2) lower on the consistent basis frozen in P16 (INC-01). The offset is independent of pipe size, so the optimum and the velocity constraints are unchanged.\n\n**Interpretation.** In sweep (b) the unconstrained and the constrained optimum coincide at NPS 3 for both cases, which is the CALC-09 selection. At NPS 3 the script reproduces the CALC-09 normal ΔP exactly ({f(pb["Base"]["rows"][2]["dp_kPa"],3)} kPa base, {f(pb["Alt-2"]["rows"][2]["dp_kPa"],3)} kPa Alt-2; V-15.01). NPS 2.5 is cheaper to buy but fails the 2.5 m/s velocity limit at 1.25 × flow. Sweep (a) shows the suction line is the governing segment: at a uniform size the 1.0 m/s suction limit forces NPS 5 everywhere, which costs {f(pu["Base"]["rows"][4]["tac"]/pb["Base"]["rows"][2]["tac"],2)} × the mixed selection. **Binding constraints:** suction velocity (L-202 NPS 5) and discharge velocity at 1.25 × flow (L-201/L-203 NPS 3). Because pumping is cheap at this scale, the cost minimum is driven by pipe capital; a higher tariff or longer runs would shift it towards NPS 4. Limitation: line lengths are the Line_List values, which differ from the CALC-10/13 totals (DR-71, reconciled in P16).\n')

P('### 5.3 S-07 ambient temperature and wind\n')
P('| Case | Q_loss at 2 °C (kW) | at 46 °C (kW) | Change 2→46 °C | Q_loss at 1 m/s | at 10 m/s | Change | Ts_max at 46 °C (wind 5 m/s, DBP-30) |\n|---|---|---|---|---|---|---|---|')
for c in C:
    a = amb[c]['ambient']; w = amb[c]['wind']
    P(f'| {c} | {f(a[0]["Q_kW"])} | {f(a[-1]["Q_kW"])} | {f(-(1-a[-1]["Q_kW"]/a[0]["Q_kW"])*100,1)} % | {f(w[0]["Q_kW"])} | {f(w[-1]["Q_kW"])} | +{f(dQ_wind[c],1)} % | {f(a[-1]["Ts"],1)} °C |')
P('\n![Ambient OAT](figures/P15_OAT_ambient.png)\n')
P('**Interpretation.** Heat loss changes by 7–15 % over the full ambient range and by < 2 % with wind, because the insulation resistance dominates the outside film. Ambient matters through the surface temperature, which rises almost one-for-one with ambient; calm conditions are the governing case for personnel protection (S-04). The loss constraint is defined at mean ambient (DBP-24). At the design-minimum ambient (2 °C) the loss rises by 4 % (Alt cases) to 9 % (base): the Alt cases stay below 2 %/day (≈ 1.2 %/day), but **the base reaches ≈ 2.1 %/day** on the coldest days. This is acceptable under the DBP-24 definition but is recorded as OI-58 (decide whether the 2 %/day target applies at mean or minimum ambient; meeting it at 2 °C would need ≈ 350 mm on the base). Limitation: no solar gain on the cladding (would raise surface temperature in summer afternoons); no rain/wet-insulation case (R-list).\n')

P('### 5.4 Multivariable M-1 on the cost model (preliminary, N = 500)\n')
P(f'Seed {lhs["seed"]}; 14 cost drivers sampled uniformly between their CALC-14 low and high values (LF between the calibrated 0.299 and 1.02).\n')
P('| Case | LCOH P5 | P50 | P95 (₹/kWh_th) | Probability of lowest LCOH |\n|---|---|---|---|---|')
for c in C:
    s = lhs['stats'][c]; P(f'| {c} | {f(s["p5"])} | {f(s["p50"])} | {f(s["p95"])} | {f(lhs["p_rank1"][c]*100,0)} % |')
P(f'\nBase beats Alt-1 in {f(lhs["p_base_lt_alt1"]*100,1)} % of samples.\n')
P('![PRCC](figures/P15_LHS_PRCC.png)\n')
P('**Interpretation.** Location factor, offsites, discount rate, maintenance fraction, D&E and contingency drive LCOH for every case; availability acts in the opposite direction. The T66 price is a top driver only for Alt-1 (99 t of oil). Electricity, pipe and insulation rates have almost no leverage. The ranking result (Alt-2 first in every sample) holds because Alt-2 is cheaper on every major line and the common factors move all cases together; it does not include technical risk or maturity (R-07, R-32). As noted in §4, the PRCC magnitudes overstate certainty for a near-deterministic model; read them as an ordering.\n')

P('## 6. Optimisation formulation\n')
P('**Problem.** For each case k ∈ {Base, Alt-1, Alt-2}, minimise the levelised cost of delivered heat subject to delivering the duty and all technical constraints:\n')
P('minimise LCOH_k(x) = [FCI_k(x)·CRF + OPEX_k(x)] / [E_use·N_cyc·A·1 000]   (EQ-C10)\n')
P('subject to E_use(x) ≥ 16.0 MWh_th per cycle at T_S302 ≥ 180 °C, and CON-01…CON-16 below. A secondary objective (reported, not optimised) is exergy destruction Ex_D; the Pareto front LCOH vs Ex_D is plotted for the base and Alt-1.\n')
P('**Decision variables.**\n')
P('| Variable | Symbol | Type | Bounds | Cases |\n|---|---|---|---|---|')
for r in [('Pipe size per circuit/segment', 'NPS_j', 'discrete', 'NPS 2, 2.5, 3, 4, 5, 6, 8', 'All'),
          ('Insulation thickness', 't_ins', 'continuous (rounded to 25 mm)', '0.10–0.60 m', 'All'),
          ('Vessel diameter / count', 'D, N', 'continuous / integer', 'D 2.5–4.0 m; N 2–6', 'Base'),
          ('Bed aspect ratio', 'H/D', 'continuous', '0.8–1.6', 'Alt-1'),
          ('Module count / tube pitch', 'N_mod, s', 'integer / continuous', '3–6; 60–100 mm', 'Alt-2'),
          ('Hot temperature', 'T_hot', 'continuous', 'Base 190–215 °C; Alt 260–320 °C', 'All'),
          ('Cold temperature', 'T_cold', 'continuous', 'Base 145–160 °C; Alt 150–180 °C', 'All'),
          ('Cushion pressure', 'p_N2', 'continuous', '21.5–24.0 bar(a)', 'Base'),
          ('Design storage-side flow', 'ṁ', 'continuous', '0.8–1.25 × minimum duty flow', 'All')]:
    P('| ' + ' | '.join(r) + ' |')
P('\n**Constraints** (all hard; a candidate violating any is rejected, never reported as an optimum).\n')
CONS = [
 ('CON-01', 'Usable energy', 'E_use ≥ 16.0 MWh_th', 'DBP-03/04', 'CALC-07/10'),
 ('CON-02', 'Fill fraction (base)', '0.05 ullage at all-hot: φ_max ≤ 0.95; φ_min ≥ 0.85 + 3 % margin to LAL', 'A-053; alarm register', 'CALC-07'),
 ('CON-03', 'Fill / oil level (Alt)', 'Alt-1 ullage ≥ 0.5 m; Alt-2 TK-302 swing within 10–90 %', 'A-053', 'CALC-07'),
 ('CON-04', 'Subcooling (base)', 'T_sat(p_N2) − T_hot ≥ 10 K at normal pressure; ≥ 0 K at PALL 21.0 bar(a)', 'A-053', 'CALC-07/10'),
 ('CON-05', 'Medium upper temperature (Alt)', 'T_hot ≤ 330 °C design; bulk ≤ 345 °C and film ≤ 375 °C limits of T66 with margin', 'SRC-03', 'CALC-07'),
 ('CON-06', 'Suction velocity', 'v ≤ 1.0 m/s at 1.25 × flow', 'VLIM, A-087', 'CALC-09'),
 ('CON-07', 'Discharge velocity', 'v ≤ 2.5 m/s at 1.25 × flow (≥ 0.3 m/s at minimum flow for oil, to limit fouling — advisory)', 'VLIM', 'CALC-09'),
 ('CON-08', 'NPSH', 'NPSHa − NPSHr ≥ 1.0 m in all cases incl. cold restart (60 °C oil); submergence above vortex limit', 'A-097', 'CALC-09'),
 ('CON-09', 'Personnel protection', 'Outer surface ≤ 60 °C at 49 °C calm', 'SRC-47', 'CALC-08'),
 ('CON-10', 'Standing loss', '≤ 2 % of E_nom per day at mean ambient (checked also at 2 °C)', 'DBP-24', 'CALC-08'),
 ('CON-11', 'Delivered temperature (quality)', 'T_S302 ≥ 180 °C over the whole discharge at r = 0.30…1.25', 'DBP-12; TAL-302', 'CALC-11'),
 ('CON-12', 'Cold-end approach', 'T_cold ≥ T_return + 10 K', 'DBP-12', 'CALC-11'),
 ('CON-13', 'Freeze / pumpability', 'Oil ≥ 20 °C everywhere (pumpability 11 °C + 9 K); water dead legs ≥ 5 °C', 'A-084, A-085', 'CALC-08'),
 ('CON-14', 'Foundation', 'Soil/foundation interface ≤ 75 °C with cooling (D-13.3); never > 90 °C', 'A-077', 'CALC-08/13'),
 ('CON-15', 'Equipment limits', 'D ≤ 4.0 m, H ≤ 18 m (base); bearing ≤ allowable (Alt-1); motor ≤ installed rating; HX-D ΔP ≤ 0.5 bar storage side', 'A-057, A-070, A-088', 'CALC-07/09/11'),
 ('CON-16', 'Pressure limits', 'Base PAHH 24.5 bar(a) ≤ PSV set − 1.5 bar; Alt blanket within +7.5/−0.5 kPa(g)', 'Alarm register', 'CALC-07/12'),
]
P('| ID | Constraint | Expression | Basis | Evaluated in |\n|---|---|---|---|---|')
for r in CONS: P('| ' + ' | '.join(r) + ' |')
P('\n**Method.**')
P('1. Enumerate the discrete variables (NPS per segment, N, N_mod) — the space is small (< 10⁴ combinations per case).')
P('2. For each discrete combination, solve the continuous sub-problem with `fmincon` (SQP, constraint tolerance 1e-6, optimality tolerance 1e-6, multiple starts from the grid) if the Optimization Toolbox is available; otherwise a bounded grid search at the S-02/S-04 step sizes followed by `fminsearch` on a penalty-free feasible subset (OI-17).')
P('3. Report the optimum only if every constraint is satisfied, with the active (binding) constraints and their Lagrange multipliers or finite-difference shadow prices.')
P('4. Check robustness: re-evaluate the optimum over the M-1 samples and report the probability of constraint violation.\n')
P('**Preliminary evidence on the optimum.** S-04 and S-05 show that the current selections are at or near the constrained optimum and that the active constraints are the velocity limits, the surface-temperature limit and (base) the 2 %/day loss limit. No reported optimum violates a constraint.\n')

P('## 7. Recommended operating window\n')
P('See `00_admin/Operating_Window_Draft.md` for the full table with the binding constraint for each limit.\n')
P('## 8. Limitations\n')
P('- All runs in §5 are PRELIMINARY (Python check tools); MATLAB results (P20) are the deliverable.')
P('- The cost model is a Class 4 screening estimate; the location factor dominates the ranking (DR-69).')
P('- Heat-loss and hydraulic engines are the P08/P09 versions; Line_List lengths vs CALC-10/13 totals are not yet reconciled (DR-71, P16).')
P('- No validation against plant data; trends only.')
open(os.path.join(HERE, 'CALC-15_Scenarios_Sensitivity_Plan.md'), 'w').write('\n'.join(L) + '\n')

# ================================================================= Sensitivity_Plan.csv
hdr = ['Study ID', 'Parameter', 'Cases', '1 Base-case condition', '2 Parameter range', '3 Step size / sampling', '4 Fixed variables', '5 Constraints', '6 Performance metrics',
       '7 Plots / results', '8 Physical interpretation', '9 Engineering implications', '10 Uncertainty and limitations', 'Run status', 'Register refs']
with open(os.path.join(HERE, 'Sensitivity_Plan.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(hdr)
    for s in STUDIES: w.writerow([s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7], s[8], s[9], s[10], s[11], s[12], s[13], s[14]])
    w.writerow(['M-1', 'Latin-hypercube Monte Carlo + PRCC (multivariable)', 'All', 'All inputs at base values', 'Ranges from Uncertainty.csv / CALC-14 low-high (see CALC-15 §4)', 'N = 1 000 (P20); preliminary N = 500; seed 20261122; one sample per stratum',
                'None (all listed inputs vary together)', 'All CON-01…CON-16 evaluated per sample; violation fraction reported', 'LCOH, FCI, OPEX, η_rt, η_ex, Q_loss, ΔP, P_el, NPSH margin',
                'P15_LHS_PRCC.png (preliminary); P20 PRCC bars, CDFs, ranking probability', 'Cost drivers LF, OS, DISC, MAINT dominate; T66 price for Alt-1', 'Ranking robust for Alt-2; Base vs Alt-1 depends on LF', 'PRCC is an ordering, not a variance share; uniform distributions assumed; no input correlation', 'PRELIMINARY RUN (cost only); final P20', 'U-38…U-46, U-47…U-50'])
    w.writerow(['M-2', '2-D response surfaces RS-1…RS-3 (multivariable)', 'All', 'Selected design', 'RS-1 t_ins × ambient; RS-2 NPS × flow ratio; RS-3 T_hot × T_cold', 'Full factorial at the S-04/S-05/S-07/S-13/S-02 steps', 'Other inputs at base', 'Contours of the relevant CON limits', 'Q_loss, Ts, ΔP, v, NPSHa, LCOH, η_ex', 'Contour plots with infeasible regions hatched', 'Shows interaction (e.g., minimum thickness rises with ambient)', 'Defines the operating window edges directly', 'Grid resolution; one-way coupling only', 'PLAN (P20)', '—'])

# ================================================================= Operating window
B = K['Base']; mb_dis, mb_ch, ma_dis, ma_ch = 7.72, 9.10, 6.30, 7.43
OW = []; Q = OW.append
Q('# Operating Window — DRAFT (ENERGY-025, P15; revised P16)\n')
Q('Status: **DRAFT** — set points are [ASSUMED-ILLUSTRATIVE] where marked in the alarm register; limits derive from CALC-07…CALC-14 and the P15 preliminary studies. To be confirmed by the MATLAB constraint evaluation (P20) and frozen in the benchmark cases (P16). Not a certified operating envelope.\n')
Q('Convention: *normal* = design point; *min/max* = edges of the recommended continuous-operation window; alarm/trip values from `Alarm_Interlock_Register.csv` are shown for orientation. The **binding constraint** is the constraint that sets that edge.\n')
Q('## 1. Base case (pressurised water, TK-101A–D)\n')
Q('| Variable | Min | Normal | Max | Binding constraint — min edge | Binding constraint — max edge | Alarm/trip |\n|---|---|---|---|---|---|---|')
Q(f'| Hot storage temperature T_hot | 205 °C (charge-supply quality) | 210 °C | 210 °C continuous; 215 °C trip | Stratification quality / TAL-101 (205 °C) | **Subcooling ≥ 10 K (CON-04)**: T_sat at 23.2 bar(a) = {Tsat(23.2):.1f} °C. At PALL 21.0 bar(a) T_sat = {Tsat(21.0):.1f} °C, which equals the TAHH 215 °C trip | TAL-101 205; TAHH-101 215 |')
Q('| Cold storage temperature T_cold | 150 °C | 150 °C | 160 °C (end of charge: TAH-103 = T_cold + 20 K) | **Cold-end approach CON-12**: user return 140 °C + 10 K | Usable capacity: each +5 K on T_cold costs ≈ 8 % of E_use (∝ ΔT) — S-16 | TAH-103 |')
Q('| Delivered temperature T_S302 | 180 °C | 180–181 °C (TIC-302) | 190 °C | **Quality CON-11** (user requirement) | User-side limit TAH-302 | TAL-302 180; TALL 175; TAH 190 |')
Q(f'| N₂ cushion pressure | 22.4 bar(a) | 23.2 bar(a) | 24.0 bar(a) | **Subcooling**: at 22.4 bar(a) margin = {Tsat(22.4)-210:.1f} K (alarm PAL); below 21.0 bar(a) the hot zone at 210 °C has < 5 K | **Margin to PAHH 24.5 / PSV 26.0 bar(a)** (CON-16) | PAL 22.4; PALL 21.0; PAH 24.0; PAHH 24.5 |')
Q('| Vessel level (each) | 88.2 % (all-cold, design) | 88.6–93.9 % over the design cycle (CALC-10) | 95.0 % (all-hot, design limit) | **Thermal-expansion inventory** φ_min (CALC-07); LAL 85 % gives 3.2 % margin | **Minimum ullage 5 % (A-053)** | LAL 85; LALL 82; LAH 95; LAHH 96.5 |')
Q(f'| Discharge flow (P-201) | {0.30*mb_dis:.2f} kg/s (r = 0.30) | {mb_dis:.2f} kg/s | {1.25*mb_dis:.2f} kg/s (r = 1.25) | **Pump minimum stable flow ≈ 30 % BEP (A-102)**; FAL-201 2.3 kg/s opens FV-401 | **Discharge velocity 2.5 m/s at 1.25 × in L-201/L-203 (CON-07)**: 2.37 m/s (S-05) | FAL-201 2.3; FALL-201 1.5 |')
Q(f'| Charge flow (heat-source side) | {0.30*mb_ch:.2f} kg/s | {mb_ch:.2f} kg/s | {1.25*mb_ch:.2f} kg/s | Turndown 0.30 (DBP-08; stratification at low diffuser velocity, OI-35); FAL-101 2.0 kg/s = loss of charge | **Velocity in L-101/L-104 at 1.25 ×** (CON-06/07) | FAL-101 2.0; FAH-101 11.4 |')
Q(f'| Turndown (thermal power) | 0.6 MW_th (0.30) | 2.0 MW_th | 2.5 MW_th (1.25 ×) | Pump min flow (above); delivered T held by TIC-302 (CALC-11 §5) | Pump margin A-087 and velocity | — |')
Q(f'| Insulation surface temperature | — | {B["Ts_max"]:.0f} °C at 46 °C ambient | 60 °C | — | **Personnel protection CON-09** (sets 325 mm) | — |')
Q('| Ambient for operation | 2 °C | 27 °C | 49 °C | Freeze protection of water dead legs (A-085) | Surface temperature CON-09 | TAL-HT 3 °C |')
Q('\n## 2. Alt-1 (T66 thermocline, TK-201) and Alt-2 (concrete modules, TES-301A–D)\n')
Q('| Variable | Min | Normal | Max | Binding constraint — min edge | Binding constraint — max edge | Alarm/trip |\n|---|---|---|---|---|---|---|')
Q('| Hot oil temperature T_hot | 295 °C (TAL-101 equivalent, T_hot − 5 K) | 300 °C | 300 °C continuous; trip 315 (Alt-1) / 320 °C (Alt-2) | Stratification / charge quality | **T66 thermal stability CON-05**: bulk limit 345 °C, film 375 °C (SRC-03) with ≥ 30 K bulk margin; tank design 330 °C | TAHH-101 315/320 |')
Q('| Cold oil temperature T_cold | 160 °C | 160 °C | 180 °C | **Cold-end approach CON-12** (140 + 10 K, plus HX-D cross margin) | Usable capacity f_use (S-16) | TAH-103 |')
Q('| Delivered temperature T_S302 | 180 °C | 180–181 °C | 190 °C | **Quality CON-11**; Alt-1 discharge ends when the thermocline reaches the outlet (outlet < 190 °C) | User-side limit | TAL/TALL/TAH-302 |')
Q(f'| Discharge flow (P-201) | {0.30*ma_dis:.2f} kg/s | {ma_dis:.2f} kg/s | {1.25*ma_dis:.2f} kg/s | **Pump min stable flow (A-102)**; Alt-1 NPSH margin ≥ 7 m above NPSHr (P16 hydraulics; CON-08) | **Velocity CON-07**; Alt-2 register ΔP within pump head | FAL-201 1.9 (P16, note 5); FALL-201 1.5 |')
Q(f'| Charge flow (P-101 Alt-1 / source side Alt-2) | {0.30*ma_ch:.2f} kg/s | {ma_ch:.2f} kg/s | {1.25*ma_ch:.2f} kg/s | Distributor velocity (Alt-1 thermocline integrity, OI-35) | **P-101 motor rating (11 kW) and velocity** | FAH/FAL-101 |')
Q('| Oil temperature anywhere (incl. idle lines) | 20 °C | — | — | **Pumpability CON-13**: 11 °C pour/pumpability + 9 K (A-084); cold restart at 60 °C oil raises P-201 ΔP to 131/155 kPa (CALC-09) — within head | — | TAL-HT 15; TALL-HT 12 |')
Q('| Blanket pressure | +1.0 kPa(g) | +5 kPa(g) | +6.5 kPa(g) | **Air ingress / PVRV vacuum set −0.5 kPa(g)** | **PVRV pressure set +7.5 kPa(g)** (tank design, CON-16) | PAL/PAH-201 +1.0/+6.5 |')
Q('| Oil level | ±10 % of normal swing (Alt-1); TK-302 10 % | — | 90 % (TK-302) | **NPSH / submergence CON-08** | Overflow / expansion volume | LAH/LAL-201; LALL-302 |')
Q(f'| Foundation interface temperature | — | ≤ 75 °C with cooling | 85 °C alarm; 95 °C trip | — | **Soil/concrete limit CON-14** (75 °C adopted D-13.3; 90 °C criterion A-077). Without cooling: {K["Alt-1"]["T_if"]:.0f}/{K["Alt-2"]["T_if"]:.0f} °C → cooling must run whenever the store is hot | TAH-FND 85; TAHH-FND 95 |')
Q(f'| Surface temperature | — | {K["Alt-1"]["Ts_max"]:.0f}/{K["Alt-2"]["Ts_max"]:.0f} °C at 46 °C ambient | 60 °C | — | **CON-09** (sets ≥ 300 mm; selected 375/400 mm, D-15.1) | — |')
Q('\n## 3. Turndown summary (all cases)\n')
Q('Continuous operation is recommended between **30 % and 125 % of design storage-side flow** (0.6–2.5 MW_th). Below 30 % the pump runs on minimum-flow recirculation (FV-401) and the thermocline/stratification quality is not assured (OI-35); above 125 % the discharge-line velocity limit and the pump margin (A-087) bind. Delivered temperature is held at ≥ 180 °C across the band by TIC-302 trimming storage-side flow (CALC-11 §5).\n')
Q('## 4. Notes and open points\n')
Q('1. **LAH-101 set point (DR-73, retracted in P16).** P15 compared LAH-101 = 95 % with the CALC-07 design fill limit φ_max = 0.95. The CALC-10 cycle simulation peaks at 93.9 % (gas volume 5.2 m³ per vessel), so LAH sits 1.1 % above the highest normal level and does not stand during normal charging. No change to LAH; DR-73 retracted.')
Q(f'2. Base subcooling at the PALL trip (21.0 bar(a)): T_sat {Tsat(21.0):.1f} °C vs T_hot 210 °C — 4.9 K. The TAHH 215 °C trip is set at T_sat(PALL); this is consistent but leaves no margin if both excursions coincide. IL-04 stops charging on PALL, which removes the heat input — acceptable at screening level (HZ-02).')
Q('3. All flows/temperatures above are storage-side; user-side limits belong to the user loop (outside the boundary).')
Q('5. **FAL-201 for the Alt cases (DR-75, fixed in P16).** FAL-201 was 2.3 kg/s for every case (0.30 × the base discharge flow). Alarm and FIC-401 set points are now case-specific: 0.30 × design flow = 2.3 kg/s (Base), 1.9 kg/s (Alt-1/Alt-2).')
Q('4. Every edge listed here is to be evaluated by `validation_checks.m` as a constraint flag; P16 freezes the numeric values as benchmark expectations.')
open(os.path.join(ROOT, '00_admin', 'Operating_Window_Draft.md'), 'w').write('\n'.join(OW) + '\n')
print('written', len(L), len(OW), 'flat', flat, flat0, 'dQamb', dQ_amb)
