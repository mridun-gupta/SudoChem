"""ENERGY-025 P14 — screening-level CAPEX/OPEX model (single source of inputs).

Purpose : define every cost input (low-cost / base / high-cost), every quantity, and the
          cost-model equations once. calc14_build.py writes them to CALC-14_CAPEX_OPEX.xlsx
          as live formulas; compute() evaluates the same equations in Python for the
          tornado study and as the reference for MATLAB economics.m.
Units   : INR (2026), USD where stated; MWh_th; t; m; m3.
Status  : screening estimate (AACE 18R-97 Class 4 methodology) — NOT a vendor quotation
          and NOT investment grade.
"""
import json, math, os
import CoolProp.CoolProp as CP

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
C7, C10, C13 = J('CALC-07_results.json'), J('CALC-10_results.json')['results'], J('CALC-13_results.json')
CASES = ['Base', 'Alt-1', 'Alt-2']
A = '[ASSUMED-ILLUSTRATIVE]'

# ------------------------------------------------------------------ inputs
# (id, parameter, unit, low-cost, base, high-cost, source/basis)
P = [
 ('FX', 'Exchange rate', 'INR/USD', 94.1997, 94.1997, 94.1997, 'SRC-22 FBIL reference rate 13 Nov 2026'),
 ('CEPCI10', 'CEPCI of correlation basis (Jan 2010, USGC)', '–', 532.9, 532.9, 532.9, 'SRC-64 Towler & Sinnott Table 7.2'),
 ('CEPCI26', 'CEPCI used for 2026 (latest annual = 2025)', '–', 800.0, 812.8, 830.0,
  'SRC-65: 2024 monthly values ≈800; SRC-24: 2025 annual = 2024 × 1.016 → 812.8 (2026 annual not yet published). Low = 2024 level; high +2 % for 2026 monthly rises ' + A),
 ('LF', 'Location factor, India vs USGC', '–', None, 1.02, 1.02,
  'Base/high: SRC-64 Table 7.7 India 1.02 (2003 data). Low: market-calibrated factor from Crosscheck sheet (Indian fabricated vessel cost ÷ correlation cost) ' + A),
 ('FER', 'Equipment erection factor f_er', '–', 0.3, 0.3, 0.3, 'SRC-64 Table 7.5 (fluids)'),
 ('FEL', 'Electrical factor f_el (process equipment)', '–', 0.2, 0.2, 0.2, 'SRC-64 Table 7.5 (fluids)'),
 ('FC', 'Civil factor f_c (process equipment)', '–', 0.3, 0.3, 0.3, 'SRC-64 Table 7.5 (fluids)'),
 ('FS', 'Structures & buildings factor f_s (process equipment)', '–', 0.2, 0.2, 0.2, 'SRC-64 Table 7.5 (fluids)'),
 ('OS', 'Offsites fraction of direct cost', '–', 0.0, 0.1, 0.3, 'SRC-64 Table 7.5 gives 0.3 (greenfield); base 0.1 for a brownfield add-on in a host plant ' + A),
 ('DE', 'Design & engineering fraction', '–', 0.2, 0.3, 0.4, 'SRC-64 Table 7.5 = 0.3; range ' + A),
 ('X', 'Contingency fraction', '–', 0.10, 0.10, 0.25, 'SRC-64 Table 7.5 = 0.1; high ' + A),
 ('COMM', 'Commissioning & start-up, fraction of direct cost', '–', 0.02, 0.03, 0.05, A),
 ('TK201CF', 'Thermocline tank complexity factor on cone-roof correlation (distributors, 300 °C, internals)', '–', 1.1, 1.3, 1.6, A),
 ('REGCF', 'Concrete-module tube register factor on U-tube S&T correlation (no shell)', '–', 0.6, 0.8, 1.0, A),
 ('T66L', 'Therminol 66 price', 'INR/L', 650, 850, 1050, 'SRC-67 IndiaMart listings ₹650/L and ₹1,050/L (210 L drums, excl. taxes); base = midpoint'),
 ('RHOT66', 'T66 density at 25 °C', 'kg/L', 1.005, 1.005, 1.005, 'SRC-03 / SRC-05 (CoolProp 1005 kg/m³)'),
 ('QZ', 'Quartzite filler price (proxy: 20 mm coarse aggregate, Jaipur)', 'INR/t', 1062, 1298, 1534, 'SRC-68 InfraLens Jaipur May 2026'),
 ('QZF', 'Filler grading/washing premium on aggregate price', '–', 1.2, 1.5, 2.0, A),
 ('SAND', 'Silica sand price (proxy: M-sand, Jaipur)', 'INR/t', 1652, 2006, 2360, 'SRC-68 InfraLens Jaipur May 2026'),
 ('CONC', 'Ready-mix concrete M30, delivered', 'INR/m3', 5600, 6500, 7700, 'SRC-69 M25 ₹5,200–7,000/m³ + ₹400–700 for M30 (June 2026)'),
 ('CONCHT', 'High-temperature concrete mix premium (Alt-2 storage concrete)', '–', 1.2, 1.5, 2.0, A),
 ('CONCPL', 'Concrete placing, formwork and curing (storage modules)', 'INR/m3', 1500, 2000, 3000, A),
 ('REBAR', 'Reinforcement steel (TMT Fe500D)', 'INR/kg', 59, 62, 65, 'SRC-68 InfraLens Delhi dealer range'),
 ('REBARQ', 'Reinforcement quantity in foundations', 'kg/m3', 80, 100, 120, A),
 ('FORM', 'Foundation formwork, labour and excavation', 'INR/m3', 2000, 3000, 4500, A),
 ('FDNINS', 'Insulating foundation layer (foam-glass/insulating concrete)', 'INR/m3', 15000, 25000, 40000, A + ' (order of A-081)'),
 ('INSMAT', 'Mineral wool (LRB) material', 'INR/m3', 6420, 7500, 8573, 'SRC-70 IndiaMart: ₹321/m² (50 mm, 100 kg/m³) → ₹6,420/m³; ₹643/m² (75 mm, 150 kg/m³) → ₹8,573/m³'),
 ('INSCLAD', 'Insulation application + aluminium cladding', 'INR/m2', 861, 1100, 1400, 'SRC-70 IndiaMart service rates ₹80/ft² (₹861/m²) and ₹1,400/m²'),
 ('PIPE', 'CS seamless pipe material', 'INR/kg', 90, 110, 130, A + ' anchored to MS plate ₹65–72/kg (SRC-68) + seamless premium'),
 ('PIPEM', 'Installed-piping multiplier on pipe material (fittings, supports, fabrication, erection, NDT)', '–', 2.0, 2.5, 3.5, A),
 ('XV', 'Actuated on/off valve, installed', 'INR/each', 100000, 150000, 250000, A),
 ('CV', 'Control valve, installed', 'INR/each', 150000, 250000, 400000, A),
 ('PSV', 'Relief valve / PVRV, installed (sizing NOT RUN, OI-41)', 'INR/each', 80000, 120000, 200000, A),
 ('NRV', 'Check valve, installed', 'INR/each', 40000, 60000, 100000, A),
 ('OILV', 'Fire-safe premium on valves in hot-oil service', '–', 1.2, 1.3, 1.5, A),
 ('INST', 'Field instrument incl. cabling and loop check', 'INR/tag', 40000, 60000, 90000, A),
 ('PLC', 'PLC/HMI/UPS system (lump)', 'INR', 1500000, 2500000, 4000000, A),
 ('HT', 'Electric heat tracing incl. controllers, installed', 'INR/m', 1000, 1500, 2500, A),
 ('PK601', 'PK-601 N₂ PSA + booster + receiver package (lump)', 'INR', 2500000, 4000000, 6000000, A + ' — no vendor data (SR-2, OI-47)'),
 ('PK704', 'PK-704 make-up water package (lump)', 'INR', 500000, 800000, 1200000, A),
 ('FA701', 'Flame arrester FA-701 (lump)', 'INR', 100000, 200000, 300000, A),
 ('IAPK', 'Instrument-air package for Alt cases (lump)', 'INR', 300000, 500000, 800000, A),
 ('N2ALT', 'Small N₂ supply for Alt blanket (lump, D-13.2)', 'INR', 600000, 1000000, 1500000, A),
 ('ELEC', 'Electricity energy charge (Rajasthan large industry)', 'INR/kWh', 5.2, 6.5, 7.8, 'SRC-23 ₹6.50/kWh; ±20 % (U-17)'),
 ('DEMAND', 'Demand charge', 'INR/kVA/month', 300, 300, 380, 'SRC-23 ₹300 (conflicting source ₹380)'),
 ('PF', 'Power factor for demand', '–', 0.9, 0.9, 0.9, A),
 ('DMW', 'Demineralised water', 'INR/m3', 150, 210, 300, 'SRC-74 raw water $0.6–0.8/m³ (≈₹57–75) × ≈3 for DM treatment ' + A),
 ('CWP', 'Cooling water', 'INR/m3', 5, 10, 20, A),
 ('CHEM', 'Water-conditioning chemicals', 'INR/kg', 200, 300, 500, A),
 ('ETP', 'Wastewater treatment at host ETP', 'INR/m3', 20, 30, 50, A),
 ('HAZ', 'Hazardous waste (used oil, oil-wet solids) handling/disposal', 'INR/t', 8000, 12000, 20000, A + '; used-oil credit taken as 0'),
 ('NONHAZ', 'Non-hazardous solid waste disposal', 'INR/t', 1000, 2000, 3000, A),
 ('FTE', 'Operator time attributable to TES', 'FTE', 0.15, 0.25, 0.5, A + ' (automated; host-plant operators)'),
 ('WAGE', 'Loaded cost per operator FTE', 'INR/yr', 400000, 600000, 900000, A + '; legal floor: Rajasthan highly-skilled minimum wage ₹395/day (SRC-73)'),
 ('OVH', 'Supervision and overhead on labour', '–', 0.25, 0.5, 0.65, A),
 ('MAINT', 'Maintenance and repairs', 'fraction of FCI/yr', 0.01, 0.02, 0.04, 'SRC-72 (2 % of FCI); range ' + A),
 ('INSUR', 'Insurance', 'fraction of FCI/yr', 0.004, 0.004, 0.01, 'SRC-72 (0.4 % of FCI); high ' + A),
 ('QTW', 'Water-chemistry laboratory analysis', 'INR/sample', 2000, 3000, 5000, A),
 ('QTO', 'Heat-transfer-oil laboratory analysis (flash point, viscosity, acidity, boilers)', 'INR/sample', 10000, 15000, 25000, A),
 ('INSPV', 'Statutory/periodic inspection per item', 'INR/item/yr', 30000, 50000, 100000, A),
 ('CHEAT', 'Value of charged heat (C_feed)', 'INR/kWh_th', 0.0, 0.0, 4.0, 'U-20 / OI-11: base 0 (solar heat outside boundary); high = A-080 ₹4/kWh_th'),
 ('AVAIL', 'Storage availability', '–', 0.98, 0.95, 0.90, 'A-015 target 0.95'),
 ('DISC', 'Discount rate (real)', '–', 0.08, 0.10, 0.12, A + '; CERC discounts at post-tax WACC, normative RoE 14 % (SRC-75)'),
 ('LIFE', 'Economic life', 'yr', 30, 25, 20, 'A-017 (25 yr)'),
 ('BACKUP', 'Backup heat cost during storage downtime (memo)', 'INR/kWh_th', 4.0, 4.0, 4.0, 'A-080'),
 ('ACCL', 'Expected accuracy, low', '–', -0.30, -0.30, -0.30, 'SRC-66 AACE 18R-97 Class 4: L −15 % to −30 % (wide end)'),
 ('ACCH', 'Expected accuracy, high', '–', 0.50, 0.50, 0.50, 'SRC-66 AACE 18R-97 Class 4: H +20 % to +50 % (wide end)'),
]
PIDX = {p[0]: i for i, p in enumerate(P)}

# ------------------------------------------------------------------ crosscheck (Indian bottom-up vessel)
b = C7['base']
D, L, t_s, t_h = b['D'], b['L_shell'], b['t_shell_mm'] / 1000, b['t_head_mm'] / 1000
SHELL_KG = math.pi * D * L * t_s * 7850
HEAD_KG = 2 * 1.084 * D ** 2 * t_h * 7850
XC = [  # id, item, unit, value, source
 ('SHELL', 'Shell plate mass per vessel (CALC-07: D 3.2 m, L 9.568 m, t 37.45 mm)', 'kg', SHELL_KG, 'CALC-07'),
 ('HEADS', 'Two 2:1 heads per vessel (t 37.05 mm)', 'kg', HEAD_KG, 'CALC-07'),
 ('PLATE', 'SA-516 Gr 70 plate price', 'INR/kg', 67, 'SRC-71 IndiaMart (dishindia)'),
 ('WAST', 'Plate wastage/cutting allowance', '–', 1.10, A),
 ('ENDS', 'Pressed dished ends, supplied', 'INR/kg', 120, 'SRC-71 IndiaMart ₹110–120/kg'),
 ('FAB', 'Heavy MS fabrication rate', 'INR/kg', 78, 'SRC-71 IndiaMart ₹78,000/t'),
 ('PVF', 'Pressure-vessel fabrication multiplier (WPS/PQR, RT, PWHT)', '–', 1.5, A),
 ('OH', 'Nozzles, skirt, NDT, hydrotest, TPI, design, overhead & profit', '–', 1.6, A),
]
XIDX = {x[0]: i for i, x in enumerate(XC)}

# ------------------------------------------------------------------ quantities
def heatup():
    h_w = CP.PropsSI('H', 'T', 423.15, 'P', 23.2e5, 'Water') - CP.PropsSI('H', 'T', 298.15, 'P', 23.2e5, 'Water')
    h_o = CP.PropsSI('H', 'T', 433.15, 'P', 101325, 'INCOMP::T66') - CP.PropsSI('H', 'T', 298.15, 'P', 101325, 'INCOMP::T66')
    q_fill = 0.5 * (0.83 + (5.5e-4 * 160 + 0.83)) * 1e3 * 135   # quartzite cp 0.83→0.918 kJ/kgK (A-041/PR-F01), J/kg
    base = C7['base']['M_tot_t'] * 1e3 * h_w
    a1 = C7['alt1']['oil_t'] * 1e3 * h_o + 3.0 * 1005 * h_o + C7['alt1']['filler_t'] * 1e3 * q_fill
    a2 = C7['alt2']['concrete_t'] * 1e3 * 950 * 135 + C7['alt2']['oil_inventory'] * 1005 * h_o + 11.84e3 * 500 * 135
    return [base / 3.6e9, a1 / 3.6e9, a2 / 3.6e9]

HU = heatup()
reg_area = C7['alt2']['tube_km'] * 1e3 * math.pi * 0.018 / 4          # per module (4 modules)
from calc10_props import rho_oil as _rho_oil
_RHO160 = _rho_oil(433.15) / 1e3                                       # t/m³ at T_cold (P16 INC-05)
import pipe_lengths as PLB                                               # P16 INC-04: single pipe-length basis
LL = {c: PLB.physical(c) for c in CASES}                                 # physical length incl. parallel branches and R-401
NPSL = {c: {k: PLB.by_nps(c).get(str(k), 0.0) for k in (2, 3, 4, 5)} for c in CASES}
Do = 0.1143 + 2 * 0.075
A_in = {'Base': 4 * (math.pi * D * L + 2 * 1.084 * D ** 2),
        'Alt-1': math.pi * C7['alt1']['D'] * C7['alt1']['H_shell'] + math.pi * C7['alt1']['D'] ** 2 / 4,
        'Alt-2': 2 * 12.0 * 4.8 + 12.0 * 4.8 + 2 * 4.8 * 4.8}
CLAD = {c: A_in[c] * 1.2 + LL[c] * math.pi * Do for c in CASES}
E = lambda c, k: C13[c]['annual']['electricity_MWh'][k]

def q3(b_, a1, a2): return [b_, a1, a2]
# (id, description, unit, [Base, Alt-1, Alt-2], source)
Q = [
 ('EUSE', 'Usable energy per cycle', 'MWh_th', q3(*[C10[c + '|design']['E_use'] / 3.6e9 for c in CASES]), 'CALC-10 E_use'),
 ('ENOM', 'Nominal stored energy', 'MWh_th', q3(C7['base']['E_nom_MWh'], C7['alt1']['E_nom_MWh'], C7['alt2']['E_nom_MWh']), 'CALC-07'),
 ('ECH', 'Charged energy per cycle', 'MWh_th', q3(*[C10[c + '|design']['E_ch'] / 3.6e9 for c in CASES]), 'CALC-10 E_ch'),
 ('NCYC', 'Cycles per year', 'cycles/yr', q3(300, 300, 300), 'A-012 / A-131'),
 ('ELMWH', 'Electricity excl. heat tracing', 'MWh/yr', q3(*[E(c, 'total') - E(c, 'heat_tracing') for c in CASES]), 'CALC-13 Table 4.1'),
 ('HTMWH', 'Heat-tracing electricity', 'MWh/yr', q3(*[E(c, 'heat_tracing') for c in CASES]), 'CALC-13 Table 4.1'),
 ('PEAK', 'Coincident peak electrical demand', 'kW', q3(*[C13[c]['peak']['coincident_kW'] for c in CASES]), 'CALC-13 §3'),
 ('DM', 'DM water', 'm3/yr', q3(C13['Base']['water']['DM_total_t_yr'], 0, 0), 'CALC-13 Table 4.2'),
 ('CW', 'Cooling water', 'm3/yr', q3(C13['Base']['water']['CW_SC701_m3_yr'], 0, 0), 'CALC-13 Table 4.2'),
 ('CHEMQ', 'Water chemicals', 'kg/yr', q3(10.0, 0, 0), 'CALC-13 (A-141)'),
 ('OILMU', 'T66 make-up', 't/yr', q3(0, C13['Alt-1']['consumables']['oil_makeup_t_yr_with_E701_return'], C13['Alt-2']['consumables']['oil_makeup_t_yr_with_E701_return']), 'CALC-13 Table 4.2'),
 ('SPENT', 'Used (degraded) oil to recycler', 't/yr', q3(0, C13['Alt-1']['waste']['spent_oil_t_yr_if_condensate_returned'], C13['Alt-2']['waste']['spent_oil_t_yr']), 'CALC-13 Table 5.3'),
 ('HAZSOL', 'Oil-wet maintenance solids (hazardous)', 't/yr', q3(0, C13['Alt-1']['waste']['maintenance_kg_yr']['total'] / 1e3, C13['Alt-2']['waste']['maintenance_kg_yr']['total'] / 1e3), 'CALC-13 Table 5.3'),
 ('NHSOL', 'Non-hazardous solids (insulation repl. + base maintenance waste)', 't/yr',
  q3(*[(C13[c]['waste']['insulation']['annual_repl_kg'] + (C13[c]['waste']['maintenance_kg_yr']['total'] if c == 'Base' else 0)) / 1e3 for c in CASES]), 'CALC-13 Table 5.3'),
 ('WW', 'Wastewater to host ETP', 'm3/yr', q3(C13['Base']['waste']['wastewater_t_yr']['sample_drain'] + C13['Base']['waste']['wastewater_t_yr']['inspection_drain'], 0, 0), 'CALC-13 Table 5.3 (no reuse; RR-3 would remove 69 m³)'),
 ('NINSP', 'Items under periodic inspection', 'items', q3(5, 3, 3), A + ' (Base: 4 vessels + V-601; Alt: storage + TK-703 + TK-302/V-701)'),
 ('INSPHEAT', 'Heat to re-heat inspection drain refill', 'MWh_th/yr', q3(C13['Base']['water']['inspection_refill_t_yr'] * 1e3 * 526346 / 3.6e9, 0, 0), 'CALC-13 A-144; Δh 25→150 °C (CoolProp)'),
 ('NQTW', 'Water-chemistry samples (monthly)', 'samples/yr', q3(12, 0, 0), A + ' (water-chemistry spec A-141)'),
 ('NQTO', 'Oil analysis samples (quarterly, HZ-08)', 'samples/yr', q3(0, 4, 4), A),
 ('NV', 'Storage pressure vessels TK-101 (count)', '–', q3(4, 0, 0), 'CALC-07'),
 ('MV', 'Mass per TK-101 vessel (shell + heads)', 'kg', q3(C7['base']['steel_t'] * 1e3 / 4, 0, 0), 'CALC-07 (no nozzles, skirts, internals)'),
 ('VTK201', 'TK-201 gross volume', 'm3', q3(0, 352.9, 0), 'CALC-07'),
 ('AREG', 'TES-301 register area per module (4 modules)', 'm2', q3(0, 0, reg_area), 'CALC-07 tube 15.0 km × π × 18 mm / 4'),
 ('NSH', 'E-201 shells (count)', '–', q3(3, 2, 2), 'CALC-11'),
 ('ASH', 'E-201 area per shell', 'm2', q3(*[x / n for x, n in zip([120.911, 73.744, 120.911], [3, 2, 2])]), 'CALC-11'),
 ('QP201', 'P-201 rated flow (each of 2)', 'L/s', q3(37.8 / 3.6, 31.0 / 3.6, 31.0 / 3.6), 'CALC-09'),
 ('KWP201', 'P-201 motor (each of 2)', 'kW', q3(4.0, 3.0, 3.0), 'CALC-09/11'),
 ('QP101', 'P-101 rated flow (each of 2)', 'L/s', q3(0, 36.6 / 3.6, 0), 'CALC-09'),
 ('KWP101', 'P-101 motor (each of 2)', 'kW', q3(0, 11.0, 0), 'CALC-09'),
 ('AE701', 'E-701 installed area', 'm2', q3(2.425, 1.582, 0), 'CALC-11 §4'),
 ('ASC701', 'SC-701 sample cooler area', 'm2', q3(1.0, 0, 0), A),
 ('MV701', 'V-701 knock-out pot mass', 'kg', q3(0, 200, 0), A),
 ('MTK302', 'TK-302 mass (D 1.2 m × L 2.3 m × 6 mm)', 'kg', q3(0, 0, 515), 'CALC-07 volume; mass ' + A),
 ('VTK703', 'TK-703 volume', 'm3', q3(0, 10, 10), 'A-126'),
 ('QP703', 'P-703 transfer pump flow', 'L/s', q3(0, 2.0, 2.0), A),
 ('KWP703', 'P-703 motor', 'kW', q3(0, 1.5, 1.5), 'CALC-11'),
 ('QFAN', 'Foundation cooling fan flow (each of 2)', 'm3/h', q3(0, 240, 360), 'CALC-13 §4.4'),
 ('L2', 'Pipe NPS 2 length', 'm', q3(*[NPSL[c][2] * LL[c] / sum(NPSL[c].values()) for c in CASES]), 'Line_List × parallel branches (pipe_lengths.py, P16 INC-04)'),
 ('L3', 'Pipe NPS 3 length', 'm', q3(*[NPSL[c][3] * LL[c] / sum(NPSL[c].values()) for c in CASES]), 'Line_List × parallel branches (pipe_lengths.py, P16 INC-04)'),
 ('L4', 'Pipe NPS 4 length', 'm', q3(*[NPSL[c][4] * LL[c] / sum(NPSL[c].values()) for c in CASES]), 'Line_List × parallel branches (pipe_lengths.py, P16 INC-04)'),
 ('L5', 'Pipe NPS 5 length', 'm', q3(*[NPSL[c][5] * LL[c] / sum(NPSL[c].values()) for c in CASES]), 'Line_List × parallel branches (pipe_lengths.py, P16 INC-04)'),
 ('W2', 'NPS 2 Sch 40 mass', 'kg/m', q3(5.44, 5.44, 5.44), 'ASME B36.10M standard value (NOT ACCESSED)'),
 ('W3', 'NPS 3 Sch 40 mass', 'kg/m', q3(11.29, 11.29, 11.29), 'ASME B36.10M standard value (NOT ACCESSED)'),
 ('W4', 'NPS 4 Sch 40 mass', 'kg/m', q3(16.07, 16.07, 16.07), 'ASME B36.10M standard value (NOT ACCESSED)'),
 ('W5', 'NPS 5 Sch 40 mass', 'kg/m', q3(21.77, 21.77, 21.77), 'ASME B36.10M standard value (NOT ACCESSED)'),
 ('NXV', 'Actuated on/off valves', 'count', q3(11, 4, 4), 'Equipment_Register / VLV datasheets'),
 ('NCV', 'Control valves', 'count', q3(3, 2, 2), 'VLV datasheets'),
 ('NPSV', 'Relief valves / PVRV', 'count', q3(6, 3, 3), 'PSV/VLV datasheets'),
 ('NNRV', 'Check valves', 'count', q3(3, 4, 2), 'VLV datasheets'),
 ('OILSVC', 'Hot-oil service flag', '–', q3(0, 1, 1), '—'),
 ('NINST', 'Instrument tags', 'count', q3(71, 42, 35), 'Instrument_Index.csv'),
 ('VINS', 'Insulation volume (vessels + pipe)', 'm3', q3(*[C13[c]['waste']['insulation']['V_vessel_m3'] + C13[c]['waste']['insulation']['V_pipe_m3'] for c in CASES]), 'CALC-13 / CALC-08 thicknesses'),
 ('AINS', 'Cladded surface area', 'm2', q3(*[CLAD[c] for c in CASES]), 'Geometry (CALC-07/08), ×1.2 outer growth on vessels'),
 ('LHT', 'Heat-traced length', 'm', q3(40, LL['Alt-1'], LL['Alt-2']), 'A-125; all oil lines incl. R-401 (pipe_lengths.py)'),
 ('VRCC', 'Storage foundation RCC volume', 'm3', q3(81, 121, 78), A + ' Base 4 pads 4.5×4.5×1 m; Alt-1 11×11×1 m; Alt-2 13×6×1 m'),
 ('VFINS', 'Insulating foundation layer volume', 'm3', q3(0, math.pi * 3.5 ** 2 * 0.5, 12.0 * 4.8 * 0.5), 'A-075 (0.5 m) × floor area'),
 ('MWAT', 'Water inventory', 't', q3(C7['base']['M_tot_t'], 0, 0), 'CALC-07'),
 ('MOIL', 'T66 inventory', 't', q3(0, C7['alt1']['oil_t'] + 3.0 * _RHO160, C7['alt2']['oil_inventory'] * _RHO160), 'CALC-07 (+3 m³ external, A-054); volumes at T_cold 160 °C as CALC-10 (P16 INC-05)'),
 ('MQZ', 'Quartzite filler', 't', q3(0, C7['alt1']['filler_t'] * 2 / 3, 0), 'CALC-07 (2:1 quartzite:sand)'),
 ('MSAND', 'Silica sand filler', 't', q3(0, C7['alt1']['filler_t'] / 3, 0), 'CALC-07'),
 ('VCONC', 'Storage concrete volume', 'm3', q3(0, 0, C7['alt2']['concrete_t'] / 2.25), 'CALC-07 (ρ 2250 kg/m³)'),
 ('HEATUP', 'First heat-up energy (25 °C → cold-end temperature)', 'MWh_th', q3(*HU), 'CoolProp water/T66; quartzite cp PR-F01/A-041; concrete cp 950 J/kgK ' + A),
]
QIDX = {q[0]: i for i, q in enumerate(Q)}

# ------------------------------------------------------------------ equipment (Towler Table 7.2, SRC-64)
CORR = {  # name: (a, b, n, S unit, Smin, Smax)
 'PV vertical CS': (11600, 34, 0.85, 'kg shell', 160, 250000),
 'PV horizontal CS': (10200, 31, 0.85, 'kg shell', 160, 50000),
 'Tank cone roof': (5800, 1600, 0.7, 'm3', 10, 4000),
 'Pump centrifugal 1-stage': (8000, 240, 0.9, 'L/s', 0.2, 126),
 'Motor explosion-proof': (-1100, 2100, 0.6, 'kW', 1.0, 2500),
 'HX U-tube S&T': (28000, 54, 1.2, 'm2', 10, 1000),
 'HX double pipe': (1900, 2500, 1.0, 'm2', 1.0, 80),
 'Blower': (4450, 57, 0.8, 'm3/h', 200, 5000),
}
# (case, tag, correlation or 'LUMP', size quantity id, count (int or qty id), factor (number or param id), class, lump param, note)
EQ = [
 ('Base', 'TK-101A–D storage vessels', 'PV vertical CS', 'MV', 'NV', 1.0, 'Storage', None, 'S = shell+heads mass (correlation excludes heads/nozzles — note 4)'),
 ('Base', 'E-201 shells', 'HX U-tube S&T', 'ASH', 'NSH', 1.0, 'Process', None, 'Fixed-tubesheet 1-4 shells costed as U-tube'),
 ('Base', 'P-201A/B pumps', 'Pump centrifugal 1-stage', 'QP201', 2, 1.0, 'Process', None, ''),
 ('Base', 'P-201A/B motors', 'Motor explosion-proof', 'KWP201', 2, 1.0, 'Process', None, 'Explosion-proof correlation conservative for safe-area water service'),
 ('Base', 'E-701 vent condenser', 'HX double pipe', 'AE701', 1, 1.0, 'Process', None, ''),
 ('Base', 'SC-701 sample cooler', 'HX double pipe', 'ASC701', 1, 1.0, 'Process', None, ''),
 ('Base', 'PK-601 N₂ package', 'LUMP', None, 1, 1.0, 'Process', 'PK601', 'No correlation in range (compressor <75 kW)'),
 ('Base', 'PK-704 make-up package', 'LUMP', None, 1, 1.0, 'Process', 'PK704', ''),
 ('Alt-1', 'TK-201 thermocline tank', 'Tank cone roof', 'VTK201', 1, 'TK201CF', 'Storage', None, 'Complexity factor for distributors/300 °C'),
 ('Alt-1', 'E-201 shells', 'HX U-tube S&T', 'ASH', 'NSH', 1.0, 'Process', None, ''),
 ('Alt-1', 'P-101A/B pumps', 'Pump centrifugal 1-stage', 'QP101', 2, 1.0, 'Process', None, ''),
 ('Alt-1', 'P-101A/B motors', 'Motor explosion-proof', 'KWP101', 2, 1.0, 'Process', None, ''),
 ('Alt-1', 'P-201A/B pumps', 'Pump centrifugal 1-stage', 'QP201', 2, 1.0, 'Process', None, ''),
 ('Alt-1', 'P-201A/B motors', 'Motor explosion-proof', 'KWP201', 2, 1.0, 'Process', None, ''),
 ('Alt-1', 'E-701 vent condenser', 'HX double pipe', 'AE701', 1, 1.0, 'Process', None, ''),
 ('Alt-1', 'V-701 knock-out pot', 'PV horizontal CS', 'MV701', 1, 1.0, 'Process', None, ''),
 ('Alt-1', 'TK-703 drain/first-fill tank', 'Tank cone roof', 'VTK703', 1, 1.0, 'Process', None, 'At correlation lower bound'),
 ('Alt-1', 'P-703 transfer pump', 'Pump centrifugal 1-stage', 'QP703', 1, 1.0, 'Process', None, 'Gear pump costed as centrifugal'),
 ('Alt-1', 'P-703 motor', 'Motor explosion-proof', 'KWP703', 1, 1.0, 'Process', None, ''),
 ('Alt-1', 'FC-201 foundation fans', 'Blower', 'QFAN', 2, 1.0, 'Process', None, ''),
 ('Alt-1', 'FA-701 flame arrester', 'LUMP', None, 1, 1.0, 'Process', 'FA701', ''),
 ('Alt-1', 'Instrument-air package', 'LUMP', None, 1, 1.0, 'Process', 'IAPK', ''),
 ('Alt-1', 'N₂ blanket supply', 'LUMP', None, 1, 1.0, 'Process', 'N2ALT', ''),
 ('Alt-2', 'TES-301A–D tube registers', 'HX U-tube S&T', 'AREG', 4, 'REGCF', 'Storage', None, 'Proxy correlation; concrete costed separately'),
 ('Alt-2', 'TK-302 expansion tank', 'PV horizontal CS', 'MTK302', 1, 1.0, 'Process', None, ''),
 ('Alt-2', 'E-201 shells', 'HX U-tube S&T', 'ASH', 'NSH', 1.0, 'Process', None, ''),
 ('Alt-2', 'P-201A/B pumps', 'Pump centrifugal 1-stage', 'QP201', 2, 1.0, 'Process', None, ''),
 ('Alt-2', 'P-201A/B motors', 'Motor explosion-proof', 'KWP201', 2, 1.0, 'Process', None, ''),
 ('Alt-2', 'TK-703 drain/first-fill tank', 'Tank cone roof', 'VTK703', 1, 1.0, 'Process', None, ''),
 ('Alt-2', 'P-703 transfer pump', 'Pump centrifugal 1-stage', 'QP703', 1, 1.0, 'Process', None, ''),
 ('Alt-2', 'P-703 motor', 'Motor explosion-proof', 'KWP703', 1, 1.0, 'Process', None, ''),
 ('Alt-2', 'FC-301 foundation fans', 'Blower', 'QFAN', 2, 1.0, 'Process', None, ''),
 ('Alt-2', 'Instrument-air package', 'LUMP', None, 1, 1.0, 'Process', 'IAPK', ''),
 ('Alt-2', 'N₂ blanket supply', 'LUMP', None, 1, 1.0, 'Process', 'N2ALT', ''),
]


# ------------------------------------------------------------------ model
def active(sel=None):
    """sel: dict id -> 0/1/2 (low/base/high); default base."""
    sel = sel or {}
    v = {}
    for p in P:
        k = sel.get(p[0], 1)
        v[p[0]] = p[3 + k]
    return v

def lf_cal(v):
    x = {i[0]: i[3] for i in XC}
    india = (x['SHELL'] * x['PLATE'] * x['WAST'] + x['HEADS'] * x['ENDS'] + (x['SHELL'] + x['HEADS']) * x['FAB'] * x['PVF']) * x['OH']
    a, bb, n = CORR['PV vertical CS'][:3]
    towler = (a + bb * (x['SHELL'] + x['HEADS']) ** n) * v['CEPCI26'] / v['CEPCI10'] * v['FX']
    return india, towler, india / towler

def compute(sel=None):
    v = active(sel)
    if v['LF'] is None:
        v['LF'] = lf_cal(v)[2]
    q = {k[0]: dict(zip(CASES, k[3])) for k in Q}
    R = {}
    conv = v['CEPCI26'] / v['CEPCI10'] * v['LF'] * v['FX']
    for c in CASES:
        r = {}
        sto = pro = 0.0
        for e in EQ:
            if e[0] != c: continue
            cnt = e[4] if isinstance(e[4], (int, float)) else q[e[4]][c]
            fac = e[5] if isinstance(e[5], (int, float)) else v[e[5]]
            if e[2] == 'LUMP':
                cost = cnt * fac * v[e[7]]
            else:
                a, bb, n = CORR[e[2]][:3]
                cost = cnt * (a + bb * q[e[3]][c] ** n) * fac * conv
            if e[6] == 'Storage': sto += cost
            else: pro += cost
        r['C1'] = sto; r['C2'] = pro
        r['C3'] = v['FER'] * (sto + pro)
        r['C4'] = v['FEL'] * pro
        r['C5'] = v['FC'] * pro
        r['C6'] = v['FS'] * pro
        r['C7'] = q['VRCC'][c] * (v['CONC'] + v['REBARQ'] * v['REBAR'] + v['FORM']) + q['VFINS'][c] * v['FDNINS']
        r['C8'] = sum(q['L%d' % k][c] * q['W%d' % k][c] for k in (2, 3, 4, 5)) * v['PIPE'] * v['PIPEM']
        r['C9'] = (q['NXV'][c] * v['XV'] + q['NCV'][c] * v['CV'] + q['NPSV'][c] * v['PSV'] + q['NNRV'][c] * v['NRV']) * (1 + q['OILSVC'][c] * (v['OILV'] - 1))
        r['C10'] = q['NINST'][c] * v['INST'] + v['PLC']
        r['C11'] = q['VINS'][c] * v['INSMAT'] + q['AINS'][c] * v['INSCLAD']
        r['C12'] = q['LHT'][c] * v['HT']
        r['C13'] = (q['MWAT'][c] * v['DMW'] + q['MOIL'][c] * 1e3 / v['RHOT66'] * v['T66L'] + q['MQZ'][c] * v['QZ'] * v['QZF']
                    + q['MSAND'][c] * v['SAND'] + q['VCONC'][c] * (v['CONC'] * v['CONCHT'] + v['CONCPL']))
        r['C14'] = sum(r['C%d' % i] for i in range(1, 14))
        r['C15'] = v['OS'] * r['C14']
        r['C16'] = v['DE'] * (r['C14'] - r['C13'] + r['C15'])
        r['C17'] = v['X'] * (r['C14'] + r['C15'])
        r['C18'] = v['COMM'] * r['C14'] + q['HEATUP'][c] * 1e3 * v['CHEAT']
        r['FCI'] = r['C14'] + r['C15'] + r['C16'] + r['C17'] + r['C18']
        # OPEX
        r['V1'] = q['ELMWH'][c] * 1e3 * v['ELEC']
        r['V2'] = q['HTMWH'][c] * 1e3 * v['ELEC']
        r['V3'] = q['PEAK'][c] / v['PF'] * v['DEMAND'] * 12
        r['V4'] = q['DM'][c] * v['DMW']
        r['V5'] = q['CW'][c] * v['CWP']
        r['V6'] = q['CHEMQ'][c] * v['CHEM']
        r['V7'] = q['OILMU'][c] * 1e3 / v['RHOT66'] * v['T66L']
        r['V8'] = (q['SPENT'][c] + q['HAZSOL'][c]) * v['HAZ'] + q['NHSOL'][c] * v['NONHAZ'] + q['WW'][c] * v['ETP']
        r['V9'] = q['ECH'][c] * q['NCYC'][c] * 1e3 * v['CHEAT']
        r['VAR'] = sum(r['V%d' % i] for i in range(1, 10))
        r['F1'] = v['FTE'] * v['WAGE']
        r['F2'] = v['OVH'] * r['F1']
        r['F3'] = v['MAINT'] * r['FCI']
        r['F4'] = v['INSUR'] * r['FCI']
        r['F5'] = q['NINSP'][c] * v['INSPV'] + q['INSPHEAT'][c] * 1e3 * v['CHEAT']
        r['F6'] = q['NQTW'][c] * v['QTW'] + q['NQTO'][c] * v['QTO']
        r['PACK'] = 0.0
        r['FIX'] = r['F1'] + r['F2'] + r['F3'] + r['F4'] + r['F5'] + r['F6']
        r['BYP'] = 0.0
        r['OPEX'] = r['VAR'] + r['FIX'] - r['BYP']
        deliv = q['EUSE'][c] * q['NCYC'][c] * v['AVAIL']
        r['MEMO_DT'] = q['EUSE'][c] * q['NCYC'][c] * (1 - v['AVAIL']) * 1e3 * v['BACKUP']
        i, n = v['DISC'], v['LIFE']
        r['CRF'] = i * (1 + i) ** n / ((1 + i) ** n - 1)
        r['ACC'] = r['FCI'] * r['CRF']
        r['TAC'] = r['ACC'] + r['OPEX']
        r['DELIV'] = deliv
        r['LCOH'] = r['TAC'] / (deliv * 1e3)
        r['SPEC_USE'] = r['FCI'] / (q['EUSE'][c] * 1e3)
        r['SPEC_NOM'] = r['FCI'] / (q['ENOM'][c] * 1e3)
        r['LF'] = v['LF']
        R[c] = r
    return R


TORNADO = ['LF', 'CEPCI26', 'T66L', 'OS', 'DE', 'X', 'COMM', 'TK201CF', 'REGCF', 'CONC', 'CONCHT', 'INSMAT', 'INSCLAD',
           'PIPE', 'PIPEM', 'XV', 'INST', 'PLC', 'PK601', 'ELEC', 'MAINT', 'INSUR', 'FTE', 'WAGE', 'DISC', 'LIFE', 'AVAIL', 'CHEAT']

if __name__ == '__main__':
    R = compute()
    for c in CASES:
        r = R[c]
        print(c, 'FCI ₹Cr %.2f' % (r['FCI'] / 1e7), 'OPEX ₹L %.2f' % (r['OPEX'] / 1e5), 'LCOH ₹/kWh %.3f' % r['LCOH'],
              'spec ₹/kWh %.0f' % r['SPEC_USE'], {k: round(r[k] / 1e5, 1) for k in ['C1', 'C2', 'C7', 'C8', 'C9', 'C10', 'C11', 'C13']})
    print('LF_cal', lf_cal(active())[2])
    RL = compute({'LF': 0})
    for c in CASES: print('LF low', c, round(RL[c]['FCI'] / 1e7, 2), round(RL[c]['LCOH'], 3))
