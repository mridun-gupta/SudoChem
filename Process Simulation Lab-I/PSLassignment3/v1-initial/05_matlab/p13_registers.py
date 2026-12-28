"""P13 register updates (keeps *_pre_P13 copies). Run once."""
import csv, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda f: os.path.join(ROOT, '01_registers', f)

def backup(f):
    src = R(f); dst = R(f.replace('.csv', '_pre_P13.csv').replace('.md', '_pre_P13.md'))
    if not os.path.exists(dst): shutil.copy(src, dst)

def append_rows(f, rows):
    backup(f)
    ids = {r[0] for r in csv.reader(open(R(f)))}
    with open(R(f), 'a', newline='') as fh:
        w = csv.writer(fh)
        for r in rows:
            if r[0] not in ids: w.writerow(r)

# ---- Assumptions ----
TAG = '[ASSUMED-ILLUSTRATIVE]'
append_rows('Assumptions.csv', [
 ['A-131', 'Operating year for utilities/environment', '300 cycles at CALC-10 design day + 65 standby days', 'd/yr', f'{TAG}; 300 cycles = design basis', 'CALC-13 annual totals', 'Y', 'P13'],
 ['A-132', 'Controls, instruments, HMI, UPS losses and panel cooling load', '1.5 (0.8–3.0)', 'kW continuous', f'{TAG}; no vendor data', 'Electricity, OPEX', 'Y', 'P13'],
 ['A-133', 'PSA N₂ (99.5 %) specific energy incl. feed-air compressor', '0.32 (0.19–0.50)', 'kWh/Nm³', f'{TAG}; air factor 2.9 [SRC-56] × A-134; lower bound = manufacturer claim [SRC-57]', 'Base electricity', 'Y', 'P13'],
 ['A-134', 'Compressed-air specific energy (~7 bar(g))', '0.11', 'kWh/Nm³', TAG, 'IA, N₂', 'Y', 'P13'],
 ['A-135', 'Actuators pneumatic spring-return; IA bleed per modulating positioner; stroke volume; leakage', '0.3 Nm³/h; 10 L × 2/day; +20 %', '—', TAG, 'Instrument air', 'Y', 'P13'],
 ['A-136', 'N₂ on standby days', 'Base: H1/H2-weighted hold rate (0.42 kg/h); Alt: 50 % of a cycle day', 'kg/d', TAG, 'N₂ annual', 'N', 'P13'],
 ['A-137', 'Heat-tracing annual operation', 'Base 0.3 kW × 200 h; Alt 15 d × 24 h × 0.6 duty', '—', f'{TAG}; outages > 68 h below 11 °C (CALC-08)', 'Electricity', 'N', 'P13'],
 ['A-138', 'Foundation cooling (Alt-1/2): air ducts with 2 × 100 % fans', '0.25 kW rated; 0.10 kW average', 'kW', f'{TAG}; heat removal ≈1.6–2.4 kW estimated; practice per [SRC-60]', 'Electricity, OI-52', 'Y', 'P13'],
 ['A-139', 'Sample cooler SC-701 cooling water use', '0.5 m³/h × 0.25 h/day', 'm³', TAG, 'CW', 'N', 'P13'],
 ['A-140', 'Raw water per unit DM water', '1.25', 'm³/t', TAG, 'Water', 'N', 'P13'],
 ['A-141', 'Water-conditioning chemicals (base)', '10', 'kg/yr', f'{TAG}; set by water-chemistry spec', 'Consumables', 'N', 'P13'],
 ['A-142', 'Insulation replacement; mineral-wool density; Al cladding', '2 %/yr; 128 kg/m³; 0.7 mm', '—', TAG, 'Maintenance waste', 'N', 'P13'],
 ['A-143', 'Maintenance waste by case (strainer, filters, gaskets, absorbents, fines)', 'Base 27; Alt-1 59; Alt-2 37', 'kg/yr', TAG, 'Waste', 'N', 'P13'],
 ['A-144', 'Base inspection drain: one of four vessels per year (each every 4 yr)', '69.3', 't/yr', f'{TAG}; interval to be set by inspection authority', 'Water, wastewater', 'Y', 'P13'],
 ['A-145', 'Pipe insulation for waste estimate', '75 mm on NPS 4 over Line_List length', '—', f'{TAG} (CALC-08 basis)', 'Waste', 'N', 'P13'],
 ['A-146', 'Annual weighting by design day only; cold day for peaks', '—', '—', TAG, 'Annual losses', 'N', 'P13'],
 ['A-147', 'Grid emission factor choice', '0.675 (sens. 0.710)', 'tCO₂/MWh', 'CEA all-India weighted average v22.0/v21.0 [SRC-21]; no state factor found', 'CO₂', 'Y', 'P13'],
 ['A-148', 'N₂ cylinder content (if bottled supply for Alt)', '7', 'Nm³/cylinder', TAG, 'Option only', 'N', 'P13'],
])

# ---- Sources ----
append_rows('Source_Register.csv', [
 ['SRC-55', 'Ministry of Labour and Employment (GoI)', 'Notification S.O. 5321(E): commencement of the OSH Code 2020', '2025', 'Gazette of India', 'https://labour.gov.in/sites/default/files/e-noti-osh-1.pdf', 'Code in force 21-11-2025', '—', '—', 'RC-05', 'Official; text read in search result only', 'Snippet'],
 ['SRC-56', 'Manufacturer (PSA N₂ generator) via DirectIndustry', 'PSA nitrogen generator capacity table — compressed-air factor vs purity', 'n.d.', 'DirectIndustry', 'https://www.directindustry.com/prod/berg-kompressoren-gmbh/product-4603099-2860151.html', 'Compressed-air factor 2.9 at 99.5 % N₂', '—', 'Nm³/Nm³', 'A-133', 'Manufacturer data for one product; not a selection (SR-8)', 'Snippet'],
 ['SRC-57', 'Manufacturer (modular PSA) via DirectIndustry', 'Modular PSA nitrogen generator — specific power claim', 'n.d.', 'DirectIndustry', 'https://www.directindustry.com/prod/oxymat/product-224000-2295186.html', '≥0.19 kWh/Sm³ at 6 bar(g)', '—', 'kWh/Sm³', 'A-133 lower bound', 'Marketing claim; best case', 'Snippet'],
 ['SRC-58', 'MoEFCC (rules text via casemine; Schedule I via DPCC/PPCB)', 'Hazardous and Other Wastes (M&TM) Rules 2016 — definitions and Schedule I', '2016', 'Gazette G.S.R. 395(E)', 'https://www.casemine.com/act/in/5f5f125f9fca195c05ccf1ab ; https://dpcc.delhi.gov.in/sites/default/files/inline-files/schedulepdf-c0ecbcb4bc2474781f45ceb2d0b51ee6.pdf ; https://ppcb.punjab.gov.in/media/documents/Annex_1HWM.pdf', 'Used oil includes heat-transfer oil; Sched. I 5.1 used/spent oil, 5.2 residues containing oil, 35.1 filters with organic liquids', '—', '—', 'RC-09; CALC-13 §5', 'Statutory text via third-party copies; amendments up to 2026 not checked', 'Snippet'],
 ['SRC-59', 'CPCB (via MPCB page; Lok Sabha answer)', 'Harmonised Red/Orange/Green/White/Blue categorisation; white-category exemption', '2025', 'MPCB / Lok Sabha', 'https://mpcb.gov.in/en/node/4036 ; https://eparlib.sansad.in/bitstream/123456789/2986200/1/AS288_gUTqy2.pdf', 'CPCB directions 12-02-2025; white category (e.g. solar PV) exempt from CTE/CTO', '—', '—', 'RC-07', 'Secondary to CPCB; solar thermal storage not seen in white list', 'Snippet'],
 ['SRC-60', 'SolarPACES conference (authors not read)', 'Design Basis Document / Owner’s Technical Specification for Nitrate Salt Systems in CSP Projects', '2024', 'SolarPACES Conf. Proc. (TIB Open Publishing), CC BY 4.0', 'https://www.tib-op.org/ojs/index.php/solarpaces/article/download/635/885/17770', 'Commercial salt-tank foundations: concrete base mat with parallel cooling pipes, air forced by fan; insulating layer', '—', '—', 'A-138, HZ-15', 'Peer-reviewed proceedings; snippet only', 'Snippet'],
 ['SRC-61', 'Solar Dynamics (B. Kelly)', 'DOE sCO₂ workshop slides — nitrate salt tank and foundation design basis', '2019', 'US DOE', 'https://www.energy.gov/sites/default/files/2019/11/f68/DOE%20sCO2%20Workshop%2C%20Bruce%20Kelly%2C%20Solar%20Dynamics.pdf', 'Nitrate salt oxidising (organic material); foundation cooling to limit soil to 75 °C; forced-convection air cooling', '—', '°C', 'HZ-12, HZ-15, DR-67', 'Industry presentation; snippet only', 'Snippet'],
 ['SRC-62', 'Taxmann; Bar & Bench (secondary)', 'OSH Code 2020 complete guide; Labour Codes key highlights', '2025–2026', 'Taxmann / Bar & Bench', 'https://www.taxmann.com/post/blog/analysis-occupational-safety-health-and-working-conditions-code-2020/ ; https://www.barandbench.com/law-firms/view-point/labour-codes-key-highlights', 'Factories Act 1948 repealed; OSH (Central) Rules 2026 notified 08-05-2026 G.S.R. 345(E)', '—', '—', 'RC-05, DR-66', 'Secondary legal commentary', 'Snippet'],
 ['SRC-63', 'CarbonNeeti (secondary)', 'BEE emission factors 2024-2025 reference for CCTS', '2025', 'carbonneeti.com', 'https://carbonneeti.com/blog/bee-emission-factors-2024-2025-reference', 'CCTS FY2024-25 Scope-2 uses CEA v21 0.710 tCO₂/MWh', '—', 'tCO₂/MWh', 'RC-16', 'Secondary', 'Snippet'],
])

# ---- Uncertainty ----
append_rows('Uncertainty.csv', [
 ['U-38', 'Controls/instrument/panel-cooling load', '1.5 kW', '0.8–3.0 kW', 'Uniform', 'No vendor/IO list; Jodhpur panel cooling', 'P14/P15'],
 ['U-39', 'PSA N₂ specific energy', '0.32 kWh/Nm³', '0.19–0.50', 'Triangular', 'Manufacturer claims; purity; part-load', 'P15'],
 ['U-40', 'Instrument-air bleed', '0.3 Nm³/h per positioner', '0.05–0.6', 'Uniform', 'Positioner type not chosen', 'P15'],
 ['U-41', 'Grid emission factor', '0.675 tCO₂/MWh', '0.675–0.758', 'Discrete', 'Factor version/margin choice; state mix', 'P15'],
 ['U-42', 'Standby-day thermal loss', 'H2 rate × 24 h', '−30 %/0', 'Uniform', 'Upper bound: no store cool-down', 'P15'],
])

# ---- Risks ----
append_rows('Risk.csv', [
 ['R-24', 'Hot-water release with flashing (base)', 'Flange/nozzle leak or drain error at 150–210 °C', '≈21 % flashes to steam; scalding; loss of cushion', 'M', 'H', 'Spray shields, exclusion zone, CUI inspection, LALL trips (HZ-06)', 'P14'],
 ['R-25', 'Hot-oil fire incl. insulation (lagging) fire (Alt)', 'Oil at 300 °C above flash/fire point; oil-soaked insulation', 'Fire, loss of store, contaminated fire water', 'M', 'H', 'Detection, non-absorbent insulation at flanges, bund, fire philosophy (HZ-11, OI-49)', 'P14'],
 ['R-26', 'N₂ asphyxiation', 'Base vents ≈22 t/yr N₂; PSA enclosure; vessel entry', 'Fatality in enclosed space', 'L', 'H', 'O₂ monitors, elevated vent, entry permits (HZ-19)', 'P14'],
 ['R-27', 'Regulatory classification of gas-cushioned vessels and OSH Code transition', 'Boilers Act / SMPV(U) interpretation; Factories Act repealed', 'Licensing, testing, cost and schedule changes; possible redesign of pressurisation', 'M', 'H', 'Early determinations (RC-01/02/05, OI-46)', 'P14 / beyond'],
 ['R-28', 'HX-D tube rupture, base direction (storage → user)', 'Storage side 23 bar(a) > user 15 bar(a)', 'User-side overpressure, N₂ carry-over', 'L', 'M', 'User-side relief case (HZ-18, OI-41)', 'P14'],
 ['R-29', 'Auxiliary electricity under-estimated', 'Controls/panel cooling and PSA energy assumed (U-38/39)', 'OPEX error (small vs heat value)', 'M', 'L', 'Vendor data / IO list in detailed design (OI-47/48)', 'P14/P15'],
 ['R-30', 'Foundation soil limit stricter than assumed', '75 °C used in commercial salt practice vs 90 °C assumed (DR-67)', 'Larger foundation cooling or thicker insulation (Alt)', 'M', 'M', 'Size for 75 °C sensitivity (OI-52)', 'P14/P15'],
])

# ---- Open issues ----
backup('Open_Issues.csv')
rows = list(csv.reader(open(R('Open_Issues.csv'))))
for r in rows:
    if r[0] == 'OI-37': r[6] = 'CLOSED (screening quantities in CALC-13 §5; refine with vendor data)'
    if r[0] == 'OI-32': r[6] = 'IN PROGRESS — air cooling selected (A-138); sizing → OI-52'
    if r[0] == 'OI-12': r[6] = r[6] + '; P13: RC-01/RC-02/RC-05 listed VERIFY → OI-46'
new = [
 ['OI-46', 'Obtain regulatory determinations: Boilers Act 2025 status of the gas-cushioned store (RC-01); SMPV(U) for high-pressure gas cushion (RC-02); PESO on T66 (RC-03); OSH Code/Rajasthan rules (RC-05)', 'Regulatory_Checklist; R-27; DR-57/66', 'User / authorities', 'Before detailed design', 'High', 'OPEN'],
 ['OI-47', 'N₂ supply mode and PSA energy data (base); bottled vs small generator for Alt blankets', 'CALC-13 §4; A-133; U-39', 'P14/P15', 'P15', 'Medium', 'OPEN'],
 ['OI-48', 'Controls/instrument/panel-cooling electrical load — largest base/Alt-2 electricity use, assumed', 'A-132; U-38', 'Detailed design', 'P15', 'Low', 'OPEN'],
 ['OI-49', 'Fire-protection philosophy for oil cases: detection/gas tags, foam/water, separation, NOC (RC-13)', 'Hazard_Screening HZ-11; R-25', 'P14', 'P14', 'High', 'OPEN'],
 ['OI-50', 'Base inspection-drain plan: temporary storage and reuse (≈69 t/yr), discharge temperature limit (RC-08)', 'CALC-13 RR-3', 'P14', 'P14', 'Low', 'OPEN'],
 ['OI-51', 'Alt-1 E-701 oil condensate quality before return (low boilers)', 'CALC-13 RR-2; HZ-08', 'P15 / operation', 'P15', 'Low', 'OPEN'],
 ['OI-52', 'Size Alt foundation air-cooling (ducts, fans, essential bus) for 75 °C and 90 °C soil limits', 'HZ-15; DR-67; A-138', 'P14/P15', 'P15', 'Medium', 'OPEN'],
 ['OI-53', 'Formal HAZOP (then LOPA, OI-44) using Hazard_Screening as input', 'Hazard_Screening', 'Beyond P27', '—', 'High', 'OPEN'],
]
ids = {r[0] for r in rows}
rows += [n for n in new if n[0] not in ids]
csv.writer(open(R('Open_Issues.csv'), 'w', newline='')).writerows(rows)

# ---- Equations ----
append_rows('Equation_Register.csv', [
 ['EQ-U01', 'Utilities', 'P_total = ΣP_i (pumps, N₂, IA, controls, fans, make-up, tracing)', 'P_i end-use power', 'kW', 'Period averages', 'Project', 'All cases', 'utilities_model.m', 'PASS', 'DRAFT — P13'],
 ['EQ-U02', 'Utilities', 'P_N₂ = ṁ_N₂ (e_PSA/ρ_N₂,n + w_boost)', 'e_PSA kWh/Nm³; ρ_N₂,n 1.2506 kg/Nm³; w_boost kWh/kg', 'kW', 'Ideal-gas normal density', 'A-133, CALC-11', 'N₂ supply', 'utilities_model.m', 'PASS', 'DRAFT — P13'],
 ['EQ-U03', 'Environment', 'Q_loss,yr = N_cyc Q_cyc + N_idle · 24 · Q̇_H2', 'N_cyc 300; N_idle 65', 'MWh_th', 'Standby at hold rate (upper bound)', 'Project', 'Annual', 'utilities_model.m', 'PASS', 'DRAFT — P13'],
 ['EQ-U04', 'Environment', 'm_CO₂ = E_el · EF', 'EF tCO₂/MWh', 't', 'Location-based grid factor', 'SRC-21', 'Grid electricity', 'utilities_model.m', 'PASS', 'DRAFT — P13'],
 ['EQ-U05', 'Safety', 'x_flash = (h_l(T) − h_f(P_atm))/h_fg(P_atm)', 'h enthalpies', '–', 'Adiabatic isenthalpic flash', 'Thermodynamics', 'Water release', 'utilities_model.m', 'PASS', 'DRAFT — P13'],
])

# ---- Verification ----
append_rows('Verification_Matrix.csv', [
 ['V-13.01', 'A§15', 'Independent recompute of 7 CALC-13 figures', 'Hand literals + IAPWS-IF97', '≤1 %', '7/7 within tolerance', 'PASS', '03_calcs/independent_checks/CALC13_independent_results.md'],
 ['V-13.02', 'P§14.2', 'Every hazard links to safeguard/recommendation; tags exist in P12 registers', 'Script', 'all', '21/21; 0 missing tags', 'PASS', '00_admin/P13_acceptance_check.txt'],
 ['V-13.03', 'A§15.16', 'Regulatory items all VERIFY', 'Script', 'all', '26/26', 'PASS', '00_admin/P13_acceptance_check.txt'],
 ['V-13.04', 'P§14.3', 'No compliance/HAZOP/SIL claims', 'Regex scan', 'none', 'none found', 'PASS', '00_admin/P13_acceptance_check.txt'],
 ['V-13.05', 'A§15', 'utilities_model.m reproduces CALC-13', 'MATLAB (P19/P22)', '≤0.1 %', 'not implemented', 'NOT RUN', '—'],
])

# ---- Calc register ----
append_rows('Calc_Register.csv', [
 ['CALC-13.1', 'Utilities per scenario and annual; peak/average demand', 'A§2.6, A§15.1–15.9', 'utilities_model.m', 'P13', 'DONE (draft)', 'CALC-13 §2–4'],
 ['CALC-13.2', 'Environmental outputs, wastes, reuse/recovery', 'A§2.3, A§3.9, A§15.10–15.15, P§14.1', 'utilities_model.m', 'P13', 'DONE (draft)', 'CALC-13 §5–7'],
 ['CALC-13.3', 'Regulatory and standards checklist (VERIFY)', 'A§15.16, P§14.4', '—', 'P13', 'DONE (draft)', '00_admin/Regulatory_Checklist.md'],
 ['CALC-13.4', 'Preliminary hazard screening (not HAZOP)', 'A§3.10, P§14.2, P§14.3', '—', 'P13', 'DONE (draft)', '00_admin/Hazard_Screening.md/.csv'],
])

# ---- Discrepancies ----
backup('Discrepancy_Register.md')
d = open(R('Discrepancy_Register.md')).read()
add = [
 '| DR-66 | RG-04 (Standards_Register), DS PK-601 field 22 | Factories Act 1948 repealed by the OSH Code 2020, in force 21-11-2025 [SRC-55, SRC-62]. P05/P11 still cite the Factories Act | Replace with OSH Code 2020 + OSH (Central) Rules 2026 / Rajasthan rules (RC-05); datasheet text to update in P14 | N |',
 '| DR-67 | A-077 foundation criterion | 90 °C assumed vs 75 °C soil limit used for commercial salt-tank foundations [SRC-61] | Size cooling for both (OI-52); adopt 75 °C if no better source | N |',
 '| DR-68 | CALC-10 base run vs M4 default | CALC-10 base design has no E-701; CALC-13 applies the E-701 vent residual by post-processing (−117.8 kWh/cycle, make-up 26.8 kg) | Model E-701 explicitly in MATLAB energy_balance.m (P19) | N |',
]
if 'DR-66' not in d:
    open(R('Discrepancy_Register.md'), 'w').write(d.rstrip('\n') + '\n' + '\n'.join(add) + '\n')

# ---- RTM ----
backup('RTM.csv')
rows = list(csv.reader(open(R('RTM.csv'))))
h = rows[0]; iO, iS, iE = h.index('Owning prompt'), h.index('Status'), h.index('Evidence')
ev = {'A§3.10': '00_admin/Hazard_Screening.md/.csv (P13 draft)', 'P§14.2': '00_admin/Hazard_Screening.md/.csv (P13 draft)', 'P§14.3': 'Hazard_Screening disclaimer; P13_acceptance_check C5',
      'A§15.16': '00_admin/Regulatory_Checklist.md (26 items, VERIFY)', 'P§14.4': 'Regulatory_Checklist columns Researched vs Needs professional verification'}
n = 0
for r in rows[1:]:
    if 'P13' in r[iO]:
        r[iS] = 'IN PROGRESS'; r[iE] = ev.get(r[0], '03_calcs/CALC-13_Utilities_Environment.md; CALC-13_results.json (P13 draft)'); n += 1
csv.writer(open(R('RTM.csv'), 'w', newline='')).writerows(rows)
print('RTM rows updated', n)
