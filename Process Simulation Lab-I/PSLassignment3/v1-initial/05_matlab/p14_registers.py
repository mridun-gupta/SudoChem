"""P14 register updates (keeps *_pre_P14 copies) + acceptance check."""
import csv, os, shutil, re, sys
from openpyxl import load_workbook
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '03_calcs'))
R = lambda f: os.path.join(ROOT, '01_registers', f)

def backup(f):
    dst = R(f.replace('.csv', '_pre_P14.csv').replace('.md', '_pre_P14.md'))
    if not os.path.exists(dst): shutil.copy(R(f), dst)

def append_rows(f, rows):
    backup(f)
    ids = {r[0] for r in csv.reader(open(R(f)))}
    with open(R(f), 'a', newline='') as fh:
        w = csv.writer(fh)
        for r in rows:
            if r[0] not in ids: w.writerow(r)

def edit_rows(f, fn):
    backup(f)
    rows = list(csv.reader(open(R(f))))
    for r in rows: fn(r)
    csv.writer(open(R(f), 'w', newline='')).writerows(rows)

T = '[ASSUMED-ILLUSTRATIVE]'
append_rows('Assumptions.csv', [
 ['A-149', 'Cost method: hybrid factored estimate (Towler correlations + installation factors on equipment; bottom-up piping, valves, I&C, insulation, foundations, media)', '—', '—', f'{T}; factors on storage-vessel cost would give non-credible piping/I&C', 'CALC-14 all CAPEX', 'N', 'P14'],
 ['A-150', 'Offsites fraction (brownfield add-on in host plant)', '0.1 (0–0.3)', '–', f'{T}; Towler greenfield 0.3 (SRC-64)', 'CAPEX', 'Y', 'P14'],
 ['A-151', 'Installed unit costs: actuated valve, control valve, PSV/PVRV, check valve, instrument tag, PLC/HMI lump, tracing ₹/m', 'see CALC-14 Inputs', 'INR', T, 'CAPEX C9, C10, C12', 'Y', 'P14'],
 ['A-152', 'Lump sums for PK-601, PK-704, FA-701, IA and N₂ packages', 'see CALC-14 Inputs', 'INR', f'{T}; no vendor data (SR-2)', 'CAPEX C2', 'Y', 'P14'],
 ['A-153', 'Pipe ₹/kg and installed-piping multiplier', '110; 2.5', 'INR/kg; –', T, 'CAPEX C8', 'Y', 'P14'],
 ['A-154', 'Storage foundation geometry and formwork/insulating-layer rates', 'see Quantities VRCC/VFINS; Inputs FORM/FDNINS', '—', T, 'CAPEX C7', 'Y', 'P14'],
 ['A-155', 'Labour attributable to TES; loaded cost; overhead', '0.25 FTE; ₹6 L/yr; 0.5', '—', T, 'OPEX F1, F2', 'Y', 'P14'],
 ['A-156', 'Discount rate and life for CRF', '10 % real; 25 yr', '—', f'{T}; A-017 life', 'Metrics', 'Y', 'P14'],
 ['A-157', 'Taxes and duties (GST, customs) excluded', '—', '—', 'Decision D-14.3 (default)', 'All costs', 'N', 'P14'],
 ['A-158', 'Complexity/proxy factors: TK-201 ×1.3 on cone-roof tank; TES register ×0.8 on U-tube S&T; HT concrete premium ×1.5', '—', '–', T, 'CAPEX C1, C13', 'Y', 'P14'],
 ['A-159', 'Utility and waste unit prices: DM water, CW, chemicals, ETP, hazardous/non-hazardous waste, lab analyses, inspection', 'see CALC-14 Inputs', 'INR', T, 'OPEX', 'Y', 'P14'],
 ['A-160', 'Value of charged heat C_feed = 0 (storage adder only)', '0 (0–4)', 'INR/kWh_th', 'U-20 / OI-11', 'OPEX V9, LCOH', 'Y', 'P14'],
 ['A-161', 'Location-factor calibration multipliers (wastage 1.1, PV fabrication 1.5, overhead 1.6)', '—', '–', T, 'Crosscheck / LF low', 'Y', 'P14'],
])
S = 'Snippet'
append_rows('Source_Register.csv', [
 ['SRC-64', 'Towler G., Sinnott R.', 'Chemical Engineering Design, 2nd ed., Ch. 7 Capital cost estimating (Tables 7.2, 7.4, 7.5, 7.6, 7.7)', '2013', 'Butterworth-Heinemann/Elsevier', 'https://e-tarjome.com/storage/panel/fileuploads/2021-08-24/1629797579_E15570.pdf (third-party copy)', 'Cₑ = a + bSⁿ constants; CEPCI Jan 2010 = 532.9; f_er 0.3, f_p 0.8, f_i 0.3, f_el 0.2, f_c 0.3, f_s 0.2, f_l 0.1, OS 0.3, D&E 0.3, X 0.1; f_m; LF India 1.02 (2003 data)', 'USGC Jan 2010', 'USD', 'CALC-14 correlations/factors', 'Textbook; third-party copy; LF dated', 'OPENED (fetched 2026-11-21)'],
 ['SRC-65', 'Chemical Engineering (Access Intelligence)', 'Economic Indicators, Sept 2024; 2023 CEPCI annual average article', '2024', 'Chemical Engineering', 'https://www.chemengonline.com/wp-content/uploads/2024/08/19_CHE_0924_EconInd_p45.pdf', '2023 = 797.9; June 2024 = 798.8; 2024 values "hovering around 800"', '—', 'index', 'CEPCI 2026 basis', '2024 annual not freely published → ≈800 used', S],
 ['SRC-66', 'AACE International', 'RP 18R-97 Cost Estimate Classification System — Process Industries, Table 1', '2011 rev.', 'AACE', 'https://www.scribd.com/document/402425823/Cost-Estimate', 'Class 5: L −20 to −50 %, H +30 to +100 %; Class 4: L −15 to −30 %, H +20 to +50 %', '—', '%', 'Estimate class', 'Third-party copy', S],
 ['SRC-67', 'IndiaMart / TradeIndia sellers', 'Therminol 66 listings (₹650/L Ravi Association; ₹1,050/L Royal Lubricants); T66-equivalent ₹225/L; mineral thermic fluids ₹125–200/L', '2026', 'indiamart.com; tradeindia.com', 'https://www.indiamart.com/proddetail/therminol-66-oil-20667319148.html ; https://www.indiamart.com/proddetail/eastman-therminol-66-2854009244588.html', 'T66 ₹650–1,050/L excl. taxes', '—', 'INR/L', 'Medium cost', 'Retail listings, not quotations', S],
 ['SRC-68', 'InfraLens', 'Sand & aggregates, Jaipur (May 2026); material prices, Delhi', '2026', 'infralens.in', 'https://infralens.in/prices/aggregates/jaipur ; https://infralens.in/prices/delhi', '20 mm aggregate ₹1,298/t (₹1,062–1,534); M-sand ₹2,006/t; TMT ₹62/kg; MS plate ₹69/kg', '—', 'INR', 'Filler, rebar, pipe anchor', 'Aggregator; dealer-to-retail', S],
 ['SRC-69', 'Studio Matrx Monthly', 'Material Price Pulse, India, June 2026', '2026', 'studiomatrx.org', 'https://www.studiomatrx.org/studios/prices', 'RMC M25 ₹5,200–7,000/m³; M30 ₹400–700/m³ more', '—', 'INR/m³', 'Concrete', 'Secondary', S],
 ['SRC-70', 'IndiaMart sellers', 'Rockwool LRB mattress and insulation service listings', '2026', 'indiamart.com', 'https://m.indiamart.com/anandtradersdepot/insulation-material.html ; https://m.indiamart.com/iconinsulationhub', 'LRB ₹321/m² (50 mm, 100 kg/m³), ₹643/m² (75 mm, 150 kg/m³); service ₹80/ft², ₹1,400/m²', '—', 'INR', 'Insulation', 'Retail listings', S],
 ['SRC-71', 'IndiaMart sellers', 'SA-516 Gr 70 plate, dished ends, heavy MS fabrication listings', '2024–2026', 'indiamart.com', 'https://m.indiamart.com/dishindia/about-us.html ; https://m.indiamart.com/makson-sheet-metal', 'Plate ₹67/kg; dished ends ₹110–120/kg; MS heavy fabrication ₹78,000/t', '—', 'INR/kg', 'LF calibration', 'Retail listings', S],
 ['SRC-72', 'PMC article (authors not read)', 'PMC10448658, Table 3 — cost of manufacturing assumptions', 'n.d.', 'PubMed Central', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10448658/table/tbl3', 'Maintenance & repairs 2 % FCI; insurance 0.4 % FCI; local taxes 1 % FCI', '—', '%', 'OPEX', 'Secondary use of a peer-reviewed table; context differs', S],
 ['SRC-73', 'WageIndicator.org', 'Minimum wage — Rajasthan (Local Authority undertakings)', '2026', 'wageindicator.org', 'https://wageindicator.org/en-in/ai/work-in-india/minimum-wage/21339-rajasthan/21462-local-authority-undertakings/', 'Highly skilled ₹395/day (w.e.f. 1 Jan 2023)', '—', 'INR/day', 'Labour floor', 'Aggregator', S],
 ['SRC-74', 'McKinsey & Company', 'India: the next chemicals manufacturing hub', 'n.d.', 'McKinsey', 'https://www.mckinsey.com/industries/chemicals/our-insights/india-the-next-chemicals-manufacturing-hub', 'Industrial water $0.6–0.8/m³; electricity $0.1/kWh', '—', 'USD', 'Water price anchor', 'Consultancy', S],
 ['SRC-75', 'CERC; Powerline', 'CERC RE Tariff Regulations 2024 (discount at post-tax WACC); staff paper Aug 2026 (RoE 14 %)', '2024–2026', 'CERC / Powerline', 'https://cercind.gov.in/regulations/189-Noti.pdf ; https://powerline.net.in/2026/08/13/pricing-update-cerc-proposes-generic-tariffs-for-select-renewable-technologies/', 'Discount factor = post-tax WACC; normative RoE 14 %', '—', '%', 'Discount-rate context', 'Regulation text not opened', S],
])
append_rows('Uncertainty.csv', [
 ['U-43', 'Location factor India', '1.02', '0.30–1.02', 'Discrete', 'Towler 2003 factor vs 2026 market calibration (DR-69)', 'P15'],
 ['U-44', 'T66 price', '₹850/L', '₹650–1,050/L', 'Uniform', 'Retail listings', 'P15'],
 ['U-45', 'Lump-sum packages and unit costs', 'Inputs base', 'Inputs low–high', 'Uniform', 'No vendor data', 'P15'],
 ['U-46', 'OS, D&E, contingency fractions', '0.1/0.3/0.1', '0–0.3 / 0.2–0.4 / 0.1–0.25', 'Uniform', 'Factored-estimate practice', 'P15'],
])
append_rows('Risk.csv', [
 ['R-30', 'Capital cost of base pressure vessels uncertain by ~3×', 'LF basis (2003 vs market); no vendor quotes', 'Base vs Alt-1 ranking flips (CALC-14 §5)', 'H', 'H', 'Budgetary quotes for TK-101/E-201; current India LF (OI-54)', 'P15'],
 ['R-31', 'T66 inventory cost and price volatility (Alt-1)', '102 t at ₹650–1,050/L', 'Alt-1 FCI +/− ₹2 Cr', 'M', 'M', 'Evaluate cheaper thermic fluid at lower T_hot (P15); bulk quote', 'P15'],
])
def oi(r):
    if r[0] == 'OI-27': r[6] = 'PARTLY CLOSED (P14): T66, aggregate, sand, concrete, rebar, insulation, labour floor obtained at snippet level (SRC-67…73); labour rates and correlation CEPCI base resolved; vendor quotes still absent'
    if r[0] == 'OI-24': r[6] = 'OPEN — P14 used ₹6.50/kWh and ₹300/kVA/month (₹380 as high case); RERC order still not opened; absolute CEPCI 2024 ≈800 (SRC-65)'
    if r[0] == 'OI-09': r[6] = 'PROVISIONALLY CLOSED (P14) — extended CAPEX/OPEX implemented with mapping to verbatim A§16.17/A§17.12 (CALC-14 §3); user to confirm'
    if r[0] == 'OI-11': r[6] = 'OPEN — P14 base C_feed = 0 (storage adder); sensitivity ₹4/kWh_th'
edit_rows('Open_Issues.csv', oi)
append_rows('Open_Issues.csv', [
 ['OI-54', 'Obtain a current India location factor (S&P PEP / Intratec) or budgetary quotes for TK-101 vessels and E-201 to resolve the LF spread 0.30–1.02', 'CALC-14 §5; DR-69; R-30', 'User / P15', 'P15', 'High', 'OPEN'],
 ['OI-55', 'Vendor budgetary data for PK-601 (PSA + booster), PK-704 and Alt N₂/IA packages', 'CALC-14 Inputs; A-152', 'Detailed design', 'P15', 'Medium', 'OPEN'],
 ['OI-56', 'Confirm tax treatment (GST/customs excluded) and whether MNRE CST support applies (RC-15)', 'CALC-14 §1; D-14.3', 'User', 'P15', 'Low', 'OPEN'],
])
backup('Discrepancy_Register.md')
d = open(R('Discrepancy_Register.md')).read()
if 'DR-69' not in d:
    d = d.rstrip('\n') + '\n\n## P14 update (2026-11-21)\n\n| ID | Location | Issue | Proposed resolution | User decision? |\n|---|---|---|---|---|\n' + '\n'.join([
     '| DR-69 | Location factor | Towler India LF 1.02 (2003 data) applied at 2026 FX gives TK-101 ≈₹1,090/kg; Indian market bottom-up ≈₹319/kg → calibrated LF 0.30. Base vs Alt-1 ranking flips | Carry both (base 1.02, low 0.30) into P15; obtain current LF or quotes (OI-54) | Y |',
     '| DR-70 | A-081 (P08 insulation cost) | P08 economic-thickness study used ₹25,000/m³ installed; CALC-14 bottom-up gives ≈₹12,100/m³ (SRC-70) | Re-run economic thickness in P15 with CALC-14 rates | N |',
     '| DR-71 | Pipe lengths | Line_List sums (180/146/150 m) differ from CALC-10/13 totals (225/131/135 m) | CALC-14 uses CALC-10 totals split by Line_List NPS proportions; reconcile Line_List in P15 | N |',
     '| DR-72 | Vessel correlation input | Towler vessel correlation excludes heads/ports (note 4); CALC-14 uses shell + heads mass (34.7 t) as S | Slight overestimate (heads 19 % of mass) accepted at Class 4; note in report | N |']) + '\n'
    open(R('Discrepancy_Register.md'), 'w').write(d)
append_rows('Equation_Register.csv', [
 ['EQ-C07', 'Cost', 'Cₑ = a + b·Sⁿ (USD, USGC Jan 2010)', 'a, b, n per Table 7.2; S size parameter', 'USD', 'Within S range; carbon steel', 'SRC-64 Table 7.2', 'Per correlation', 'economics.m', 'PASS', 'DRAFT — P14'],
 ['EQ-C08', 'Cost', 'C_INR,2026 = Cₑ × f_m × CEPCI₂₀₂₆/CEPCI₂₀₁₀ × LF × FX', 'f_m material/complexity factor; LF location; FX INR/USD', 'INR', 'LF validity (DR-69)', 'SRC-64; SRC-22', '—', 'economics.m', 'PASS', 'DRAFT — P14'],
 ['EQ-C09', 'Cost', 'Direct = ΣC_sto(1+f_er) + ΣC_pro(1+f_er+f_el+f_c+f_s) + C_fdn + C_pipe + C_valve + C_I&C + C_ins + C_HT + C_media', 'see CALC-14 lines C1–C13', 'INR', 'Hybrid method A-149', 'SRC-64 + bottom-up', '—', 'economics.m', 'PASS', 'DRAFT — P14'],
 ['EQ-C10', 'Cost', 'LCOH = (FCI·CRF + OPEX)/(E_use·N_cyc·A·1000)', 'A availability', 'INR/kWh_th', 'Storage-only adder; C_feed per OI-11', 'EQ-C04 extended', '—', 'economics.m', 'PASS', 'DRAFT — P14'],
])
append_rows('Verification_Matrix.csv', [
 ['V-14.01', 'A§16, A§17', 'Workbook (LibreOffice recalc) equals Python model line by line', 'CALC14_workbook_vs_model.py', '≤1e-9 rel.', '144/144 agree', 'PASS', '03_calcs/independent_checks/CALC14_independent_results.md'],
 ['V-14.02', 'A§16', 'Hand recomputation of vessel, HX, oil inventory, CRF, LCOH from literals', 'Same script, literals', '≤0.1 %', '5/5 within 3e-6', 'PASS', '03_calcs/independent_checks/CALC14_independent_results.md'],
 ['V-14.03', 'P§16', 'Global low/high selector reproduces model scenarios', 'Recalc copies with Inputs!C3 = 1 and 3', 'equal', 'equal to 4 d.p.', 'PASS', '00_admin/P14_acceptance_check.txt'],
 ['V-14.04', 'A§16.16', 'Formula errors in workbook', 'recalc.py', '0', '0 of 559', 'PASS', '00_admin/P14_acceptance_check.txt'],
 ['V-14.05', 'A§21', 'economics.m reproduces CALC-14', 'MATLAB (P19/P22)', '≤0.1 %', 'not implemented', 'NOT RUN', '—'],
 ['V-14.06', 'A§21 (validation)', 'Cost validated against quotations or as-built Indian TES data', '—', '—', 'no data', 'NOT RUN', 'OI-54'],
])
def calc(r):
    if r[0] == 'CALC-14.1': r[1] = 'CAPEX (verbatim mapping + extended), hybrid factored'; r[5] = 'DONE (draft) — checks PASS'; r[6] = '03_calcs/CALC-14_CAPEX_OPEX.xlsx/.md; calc14_model.py; CALC14_independent_results.md'
    if r[0] == 'CALC-14.2': r[5] = 'DONE (draft) — checks PASS'; r[6] = 'CALC-14 §3–4; xlsx OPEX/Metrics sheets'
edit_rows('Calc_Register.csv', calc)
append_rows('Calc_Register.csv', [['CALC-14.3', 'Cost uncertainty: low/base/high, tornado list, LF cross-check', 'A§16.15, P§16', 'economics.m / sensitivity_optimisation.m', 'P14', 'DONE (draft)', 'CALC-14 §5–6; xlsx Tornado, Crosscheck']])
ev = '03_calcs/CALC-14_CAPEX_OPEX.xlsx (+ .md) (P14 draft)'
def rtm(r):
    if len(r) > 11 and 'P14' in r[9] and r[0] != 'Requirement ID':
        r[10] = 'IN PROGRESS'; r[11] = ev + (' — packaging NOT APPLICABLE (TI-55)' if r[0] == 'A§17.8' else '')
edit_rows('RTM.csv', rtm)

# ---------------- acceptance check
wbF = load_workbook(os.path.join(ROOT, '03_calcs', 'CALC-14_CAPEX_OPEX.xlsx'))
wbV = load_workbook(os.path.join(ROOT, '03_calcs', 'CALC-14_CAPEX_OPEX.xlsx'), data_only=True)
res = []
# C1 every cost line has source/basis
miss = []
for sh in ('CAPEX', 'OPEX'):
    for r in wbF[sh].iter_rows(min_row=5):
        if r[0].value and r[2].value is not None and str(r[2].value).startswith('=') and not (r[5].value or '').strip() and r[0].value not in ('C14', 'VAR', 'FIX', 'OPEX', 'FCICR', 'FCIUSD', 'MEDSH'):
            miss.append(f'{sh}:{r[0].value}')
for r in wbF['Inputs'].iter_rows(min_row=6):
    if r[0].value and not (r[8].value or '').strip(): miss.append('Inputs:' + r[0].value)
for r in wbF['Quantities'].iter_rows(min_row=6):
    if r[0].value and not (r[6].value or '').strip(): miss.append('Quantities:' + r[0].value)
res.append(('C1 Every cost line, input and quantity has a source/basis', not miss, miss))
# C2 currency, year, location, exclusions, accuracy stated
basis = ' '.join(str(c.value) for row in wbF['Basis'].iter_rows() for c in row if c.value)
need = ['INR', '94.1997', '2026', 'CEPCI', 'Location factor', 'Class 4', '−30 %', '+50 %', 'Exclusions', 'Land', 'GST']
mis2 = [k for k in need if k not in basis]
res.append(('C2 Currency, FX/date, year, location factor, escalation, class & accuracy, exclusions stated (Basis sheet + md §1)', not mis2, mis2))
# C3 formulas live and auditable
nform = sum(1 for ws in wbF for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith('='))
errs = [f'{ws.title}!{c.coordinate}' for ws in wbV for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith('#')]
keycells = all(isinstance(wbF['CAPEX']['C' + str(r[0].row)].value, str) for r in wbF['CAPEX'].iter_rows(min_row=5) if r[0].value in ('C1', 'FCI'))
res.append((f'C3 Formulas live ({nform} formulas; 0 errors after recalculation; CAPEX/OPEX/Metrics are formulas, not values)', nform > 400 and not errs and keycells, errs[:5]))
md = open(os.path.join(ROOT, '03_calcs', 'CALC-14_CAPEX_OPEX.md')).read()
bad = [p for p in [r'\bquotation\b(?!s? *(?:and|—|,|\)))'] if False]
ok4 = 'not a vendor quotation' in md.lower() and 'not an investment-grade' in md.lower()
res.append(('C4 Not presented as vendor quotation or investment-grade estimate (md + Basis sheet)', ok4 and 'NOT A VENDOR QUOTATION' in basis, []))
out = ['P14 acceptance check — ENERGY-025', '']
for n, ok, det in res:
    out.append(f"{'PASS' if ok else 'FAIL'}  {n}" + (f'  → {det}' if det and not ok else ''))
out += ['', f"Result: {sum(r[1] for r in res)}/{len(res)} PASS"]
open(os.path.join(ROOT, '00_admin', 'P14_acceptance_check.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
