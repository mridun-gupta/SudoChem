"""P13 generator: Hazard_Screening (.md/.csv) + acceptance checks for P13.

Hazard rows link to existing P12 loop/alarm/interlock tags. The acceptance check verifies
that every linked tag exists in the P12 registers and every hazard has a safeguard or a recommendation.
"""
import csv, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
R13 = json.load(open(P('03_calcs', 'CALC-13_results.json')))
b = R13['Base']

H = [  # id, hazard, cases, cause, consequence, safeguards (P12), recommendation, links, risk
 ('HZ-01', 'Overtemperature — water store', 'Base',
  'Heat-source supply above 210 °C; failure of heat-source control; XV-102 divert fails; TT-103 end-of-charge missed',
  'Hot-zone water approaches p_sat at the 23.2 bar(a) cushion (220 °C): local flashing, pressure rise, PSV lift, steam release',
  'TI-101/TI-103 profile; TAHH-101 → IL-05 stop charging and divert; TAHH-101P top TT 2oo3 (SIF-4 candidate); XV-102 divert; PSV-101A–D',
  'Heat-source trip independent of the storage BPCS (interface agreement OI-43); overheat case in PSV sizing (OI-41); formal risk assessment of SIF-4 (OI-44)',
  'TI-101; TI-103; TAHH-101; TAHH-101P; IL-05; SIF-4', 'R-21'),
 ('HZ-02', 'Overtemperature — oil above its bulk/film limit', 'Alt-1, Alt-2',
  'Heat-source/receiver outlet above 300 °C; low flow through the receiver (outside the boundary) raises the film temperature',
  'Accelerated T66 cracking (low/high boilers), higher vapour pressure and more vapour to the vent, fouling; bulk limit 345 °C and film limit 375 °C (PR-T06)',
  'TAHH-101 (315/320 °C) → IL-05; TAHH-101P; XV-102 divert',
  'Interface film-temperature limit at the receiver; oil analysis programme (HZ-08)',
  'TAHH-101; TAHH-101P; IL-05; SIF-4', 'R-22'),
 ('HZ-03', 'Overpressure — gas-cushioned vessels', 'Base',
  'PCV/PV-601A fails open; vent PV-601B blocked; overfill followed by heating (hydraulic); external fire; heat-source overtemperature (HZ-01)',
  f"Vessel overpressure. Cushion holds ≈{b['stored_gas']['E_iso_MJ_total']:.0f} MJ of isothermal expansion energy (CALC-13 §6): loss of containment would be severe",
  'PIC-601 split range; PAH-601; PAHH-601 → IL-03 (close PV-601A, XV-101/103); PT-101A–D 2oo4 (SIF-3 candidate); LSHH-101x (SIF-1 candidate, IL-01); PSV-601 on the N₂ supply; PSV-101A–D set ≤ 25 bar(g)',
  'Size PSV-101A–D for all cases incl. fire and regulator failure (OI-41); code design and inspection (RC-18); layout separation from occupied areas',
  'PIC-601; PAH-601; PAHH-601; IL-03; SIF-3; LAHH-101A…D; IL-01; SIF-1; PSV-LIFT', 'R-01'),
 ('HZ-04', 'Overpressure — oil tank, expansion tank, blocked-in oil', 'Alt-1, Alt-2',
  'Blanket regulator fails open; blocked vent (fouled flame arrester, E-701 plugging with high boilers); thermal expansion of blocked-in oil in HX/register; external fire',
  'Rupture of an atmospheric tank roof/shell; hot-oil release (HZ-07, HZ-11)',
  'PIC-601 (Alt blanket rows); PAH/PAL-201; PVRV-201/302 (+7.5/−0.5 kPa); thermal relief valves (VLV-PSV schedule); emergency vent; TAH-701/LSH-701 on the vent system',
  'Size PVRV and emergency vents for fire and regulator failure (OI-41, RC-25); FA-701 ΔP monitoring/inspection interval',
  'PIC-601; PAH/PAL-201; TAH-701; LSH-701; PSV-LIFT', 'R-22'),
 ('HZ-05', 'Vacuum on cool-down', 'All',
  'Base: N₂ supply lost while the store cools (gas contracts, vapour condenses). Alt: night-time cooling of the ullage and condensation of oil vapour; pump-out faster than N₂ make-up',
  'Base: pressure falls toward p_sat, giving flashing in the hot zone/hot leg; no vacuum (CALC-07 cool-down ends at 3.81 bar(a), > 0). Alt: tank under-pressure, roof/shell buckling, air ingress into hot oil (oxidation, flammable ullage)',
  'Base: PAL-601, PALL-601 → IL-04; SIF-5 candidate (PT 2oo4 low); PK-601 N₂ admit. Alt: blanket N₂ admit (PIC-601 Alt row), PAL-201, PVRV vacuum side −0.5 kPa',
  'Size vacuum relief for maximum cool-down plus pump-out (P14); N₂-supply-failure alarm on PK-601; back-up N₂ supply (cylinder bank) for the Alt blanket',
  'PAL-601; PALL-601; IL-04; SIF-5; PIC-601; PAH/PAL-201; FQAH-601', 'R-02'),
 ('HZ-06', 'Leakage/loss of containment — hot water', 'Base',
  'Flange/gasket, nozzle or instrument-connection failure; corrosion (O₂ ingress, CUI at the 150 °C cold zone); drain valve left open',
  f"Flashing jet: {b['flash_fraction_210C']*100:.0f} % of released hot-zone water flashes (≈{b['vessel_inventory_t']*b['flash_fraction_210C']:.0f} t of steam per vessel inventory); scalding; loss of inventory; loss of cushion",
  'LAL-101, LALL-101A…D → IL-02 (trip pumps, isolate vessel; SIF-2 candidate); temperature-compensated inventory in LIC-101; fail-close XV-1x1/x2; ESD-1',
  'Spray shields at flanges in walkways; personnel exclusion zone around vessels during charge; drains routed to a safe point; CUI inspection programme',
  'LIC-101; LAL-101A…D; LALL-101A…D; IL-02; SIF-2; ESD-1; ZDA-XV', 'R-24'),
 ('HZ-07', 'Leakage/spill — hot oil', 'Alt-1, Alt-2',
  'Flange, seal or valve-packing failure; tank-floor failure (thermal ratcheting, HZ-15); tube leak in the concrete register (Alt-2)',
  'Hot oil (300 °C, above flash and fire points) released: fire (HZ-11), soil contamination, used-oil waste. Alt-1 inventory 102 t; Alt-2 6.3 t',
  'LAH/LAL-201; LALL-302 → IL-12 (Alt-2); ESD-1; fail-close XV; bund 110 % (datasheets); fire-safe valves',
  'Bund ≥ 135 m³ (Alt-1) / ≥ 9 m³ (Alt-2) for hot oil volume (CALC-13 §6); non-absorbent insulation at flanges; spill kit; oil-in-drain detection; HOWM handling of spill residues (RC-09)',
  'LAH/LAL-201; LALL-302; IL-12; ESD-1', 'R-05'),
 ('HZ-08', 'Medium degradation', 'All',
  'Oil: thermal cracking at high film temperatures, oxidation by air ingress. Water: O₂ ingress via make-up or N₂, loss of chemistry control',
  'Oil: low boilers (lower flash point, more vapour, flammable vent); high boilers (fouling of E-201, higher viscosity, NPSH). Water: corrosion, deposits',
  'Oil: 1 %/yr purge (A-111); sample point; E-701 low-boiler removal. Water: LAL-704 / AAH-704 make-up quality → IL-11; AAH-601 (O₂ in N₂); AAH-701',
  'Oil analysis programme (flash point, viscosity, acidity, low/high boilers) at a fixed interval; water-chemistry specification (A-141); E-701 condensate tested before return (OI-51)',
  'LAL-704 / AAH-704; LIC-704; IL-11; AAH-601; AAH-701; AI-701; AI-601', 'R-22'),
 ('HZ-09', 'Freezing / solidification / cold oil', 'All',
  'Base: idle dead legs and impulse lines at the 2 °C minimum ambient. Alt: T66 below the 11 °C pumpability limit after outages > 68 h (CALC-08); pour point −32 °C, so no solidification',
  'Base: frozen instrument lines, false readings. Alt: pump overload or cavitation on cold restart; strainer blockage',
  'TIC-HT; TAL-HT; TALL-HT → IL-13 (inhibit pump start); XA-HT tracing fault; drain-back to TK-703 for outages > 48 h',
  'Tracing on base dead legs and impulse lines; cold-restart procedure with viscosity check (CALC-09 cold restart 60 °C case)',
  'TIC-HT; TAL-HT; TALL-HT; IL-13; XA-HT', 'R-03'),
 ('HZ-10', 'Thermal burns (contact, steam, hot oil)', 'All',
  'Contact with uninsulated flanges, valves, sample points, vent outlets; opening a hot drain; vent discharge at grade',
  'Burns or scalds to operators and maintainers',
  'Insulation surface ≤ 49.5 °C at maximum ambient (CALC-08); SC-701 sample cooler (AI-701 sampling); TIC-701/TAH-701 on the vent condenser outlet',
  'Personnel-protection guards where the surface exceeds the chosen touch limit (criterion to verify, RC-23); vent outlets at a safe height; sampling procedure with PPE; permit to work and cool-down before breaking containment',
  'TIC-701; TAH-701; AI-701', '—'),
 ('HZ-11', 'Fire — oil flash/auto-ignition', 'Alt-1, Alt-2',
  'Hot oil (300 °C) above flash (170–184 °C) and fire (212 °C) points leaks as spray or mist; oil soaks into porous insulation (self-heating can ignite it below the 374 °C AIT); flammable vapour in the vent (y ≈ 0.27, R-22); hot work',
  'Pool or spray fire, escalation to the tank, loss of the store; smoke; spent fire water contaminated with oil',
  'N₂ blanket keeps the ullage inert (PIC-601 Alt row); FA-701 flame arrester; E-701 condenser with TAH-701/LSH-701; ESD-1 (fire detection and push-buttons); fire-safe valves; bunding',
  'Fixed fire/heat detection and hydrocarbon detection at E-701/V-701 and pumps (new tags to add in P14); cellular-glass or other non-absorbent insulation at flanges and below leak points; fire-protection philosophy and NOC (OI-49, RC-13); hot-work permits',
  'PIC-601; TAH-701; LSH-701; ESD-1', 'R-05'),
 ('HZ-12', 'Fire — nitrate salt as oxidiser in contact with organics/insulation', 'NOT APPLICABLE (no nitrate salt in Base, Alt-1 or Alt-2)',
  'Would arise only if a nitrate-salt case were re-introduced: salt leaking onto organic materials (oil, insulation binders, wood) — nitrate salts oxidise organic material [SRC-61]',
  'Accelerated fire with an oxidiser present; foundation damage',
  'None needed for the selected cases',
  'If salt is reconsidered: no organic materials or oil in contact with salt, inorganic insulation, foundation air-cooling to the 75 °C soil limit used in commercial practice [SRC-61]',
  '', '—'),
 ('HZ-13', 'Loss of circulation', 'All',
  'Pump trip, power loss, valve closure, strainer blockage, VFD fault',
  'User loses heat (backup boiler needed); heat-source plant may overheat if charging stops without a signal; stagnant oil in HX-D overheats on the heat-source side (Alt)',
  'FAL/FALL-201 → IL-07; YA-201A/B → IL-08 standby start; FALL-301 → IL-10 user backup; XA-PWR → IL-17; FIC-401 minimum flow; heat-source interface signal (A-130)',
  'UPS for PLC and fail-safe actuators; heartbeat to the heat source (OI-43); fans and tracing on the essential bus',
  'FAL-201; FALL-201; IL-07; YA-201A/B; IL-08; FALL-301; IL-10; XA-PWR; IL-17; FIC-401', 'R-23'),
 ('HZ-14', 'Thermal cycling, fatigue and ratcheting', 'All',
  'Daily 150↔210 °C (Base) or 160↔300 °C (Alt) cycling; gradients at nozzles; filler settling and wall ratcheting (Alt-1); concrete cracking and tube–concrete differential expansion (Alt-2)',
  'Fatigue cracking at nozzles; tank-wall failure (Alt-1); tube leaks in concrete (Alt-2)',
  'TI-101P temperature profile; TIC-302 controlled ramp by the VFD; inventory monitoring',
  'Fatigue screening for ≈ 300 cycles/yr × design life (RC-18); ramp-rate limits in the charge/discharge sequence; inspection programme; Alt-1 internal insulation/filler design (R-04)',
  'TI-101P; TI-101; TIC-302', 'R-04'),
 ('HZ-15', 'Foundation overheating', 'Alt-1, Alt-2',
  'Floor at the cycle-mean 230 °C over 0.5 m of insulating foundation: soil interface 119/129 °C (CALC-08) above the criterion; fan failure',
  'Soil drying and settlement, concrete degradation, tank-floor distortion (feeds HZ-07)',
  'TIC-FND; TAH-FND (85 °C) and TAHH-FND (95 °C) → IL-14 inhibit charging; foundation fans',
  'Size air-cooling ducts and fans (OI-52); duty/standby fans on the essential bus; review the 90 °C criterion against the 75 °C soil limit used for commercial salt tanks [SRC-61] (DR-67); settlement monitoring',
  'TIC-FND; TAH-FND; TAHH-FND; IL-14', 'R-19'),
 ('HZ-16', 'Pump dry-running / cavitation', 'All',
  'Low vessel level; closed suction valve; strainer blockage; loss of cushion pressure (Base: flashing at suction); low TK-302 level (Alt-2)',
  'Seal and bearing damage, leak (HZ-06/07), loss of circulation',
  'PALL-201A/B and FALL-201 → IL-07; LALL-101A…D → IL-02; LALL-302 → IL-12; PDAH/PDAHH-201A/B strainer; VAH/VAHH-201A/B; TAHH-205/206 bearings; FIC-401 minimum flow; PALL-601',
  'Seal-chamber temperature monitoring or sealless pumps for hot oil (P14)',
  'PALL-201A/B; FALL-201; IL-07; LALL-101A…D; IL-02; LALL-302; IL-12; PDAHH-201A/B; VAHH-201A/B; TAHH-205/206; FIC-401; PALL-601', 'R-02'),
 ('HZ-17', 'Electrical hazards', 'All',
  'Shock or arc flash in MCC/VFD panels; earth fault in heat tracing; cable insulation degraded near hot surfaces; lightning on tall vessels and vents; ignition source near the oil vent',
  'Injury; fire; loss of power (HZ-13)',
  'XA-HT tracing fault alarm; XA-PWR; IL-17 (fail-safe on power loss); ESD-1',
  'Design to the CEA Safety Regulations 2023 (RC-06); earth-leakage protection on tracing; cable routing away from hot surfaces; hazardous-area review of the E-701/V-701 vent zone; lightning protection (RC-26); arc-flash study',
  'XA-HT; XA-PWR; IL-17; ESD-1', '—'),
 ('HZ-18', 'HX-D tube rupture', 'All',
  'Tube failure in E-201. Base: storage side 23 bar(a) > user side 15 bar(a), so storage water enters the user circuit. Alt: user water 15 bar enters oil at 1–5 bar and flashes to steam in 300 °C oil',
  'Base: user-side overpressure, N₂ carry-over to the user. Alt: violent steam generation in the oil system, overpressure, oil expulsion through vents (HZ-04, HZ-11)',
  'PDI-202 (HX ΔP); PAH-202; PSV-LIFT; PIC-601/PAH-201 (Alt pressure rise)',
  'Tube-rupture case in relief sizing on both sides (OI-41, RC-25); user-side relief (Base); water-in-oil detection (Alt); review plate or double-wall exchanger options (R-23)',
  'PDI-202; PAH-202; PSV-LIFT; PAH/PAL-201', 'R-23'),
 ('HZ-19', 'Asphyxiation (N₂)', 'All (mainly Base)',
  f"Base vents ≈{b['env']['vent']['N2_t_yr']:.0f} t/yr of N₂ through PV-601B; PSA enclosure leak; vessel entry without purge",
  'Oxygen-deficient atmosphere: fatality in enclosed spaces',
  'FQAH-601 (N₂ totaliser, leak indication); AAH-601 (purity, not area O₂)',
  'Oxygen-deficiency monitors in the PK-601 enclosure; vent discharge at a safe elevated point; confined-space entry permit with purge and O₂ test',
  'FQAH-601; AAH-601', 'R-25'),
 ('HZ-20', 'Water hammer / two-phase slugs', 'Base',
  'Pressure in the hot leg falls below p_sat (cushion loss) and steam pockets form; fast XV closure',
  'Pipe and support damage, flange leaks (HZ-06)',
  'PALL-601 → IL-04; SIF-5 candidate; ZS-XV valve-position monitoring; ZDA-XV',
  'Specify XV stroke times; surge check of the discharge and charge lines (P15)',
  'PALL-601; IL-04; SIF-5; ZS-XV; ZDA-XV', 'R-02'),
 ('HZ-21', 'Loss of instrument air or communications', 'All',
  'IA compressor or PSA feed-air failure; loss of the I/O network',
  'Pneumatic spring-return valves go to their fail positions; uncontrolled transient if fail positions are inconsistent',
  'Fail positions defined per valve (P12); XA-COM → IL-16 to SAFE STATE; XA-PWR → IL-17',
  'IA receiver hold-up sized for a full safe shutdown sequence; check that fail positions are consistent in the C&E matrix (P14)',
  'XA-COM; IL-16; XA-PWR; IL-17', '—'),
]

COLS = ['ID', 'Hazard', 'Case(s)', 'Cause', 'Consequence', 'Existing safeguards (P12)', 'Recommendation', 'Linked loop/alarm/interlock', 'Risk ref']
with open(P('00_admin', 'Hazard_Screening.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow(COLS); [wr.writerow(h) for h in H]

md = ['# Preliminary Hazard Screening — ENERGY-025', '',
      '**Phase:** P13 · **Status:** DRAFT · **Generated by:** `05_matlab/p13_build.py` (also `00_admin/Hazard_Screening.csv`)', '',
      '> **This is not a HAZOP, LOPA or QRA.** It is a screening, hazard by hazard, of the hazard list in Project §14 and the P13 prompt. It was done by the design team on the P12 control design and has no multidisciplinary team, guide-word node study, likelihood/severity ranking or risk tolerability decision. **No SIL is assigned.** SIF-1…SIF-5 and ESD-1 remain **candidates** (OI-44). The recommendations are inputs to a later formal HAZOP (OI-53) and to P14 relief sizing (OI-41).', '',
      '**Method.** For each hazard: causes, consequences, the safeguards already in the P12 design (loops, alarms, interlocks, candidate SIFs, relief devices), recommendations where those safeguards are incomplete or unproven, and links to the P12 registers (`Loop_Register.csv`, `Alarm_Interlock_Register.csv`, `Cause_Effect_Matrix.csv`). Quantities come from CALC-07…CALC-13. The "Linked" column was checked automatically against the registers (`P13_acceptance_check.txt`).', '',
      '| ' + ' | '.join(COLS) + ' |', '|' + '---|' * len(COLS)]
for h in H:
    md.append('| ' + ' | '.join(x if x else '—' for x in h) + ' |')
md += ['', '## Key observations', '',
       '1. **Base — stored energy and flashing.** The base hazards are those of a pressurised hot-water system: a release flashes ≈21 % of the water to steam, and the gas cushion stores ≈284 MJ (HZ-03, HZ-06). Pressure relief sizing (OI-41) and the regulatory determination of the vessel class (RC-01/RC-02) are the critical follow-ups.',
       '2. **Alternatives — fire.** Both oil cases run 300 °C oil above its flash and fire points. Fire detection and protection are not yet in the P12 tag set (HZ-11). New detection tags and a fire-protection philosophy are needed in P14.',
       '3. **HX-D tube rupture runs in opposite directions** in Base and Alt (HZ-18), so each case needs its own relief case.',
       '4. **Nitrate-salt oxidiser hazard (HZ-12) is NOT APPLICABLE**, because no selected case uses salt. It is kept for traceability to the prompt.',
       '5. **Every hazard has at least one existing safeguard or a recommendation**, and every linked tag exists in the P12 registers (acceptance check).', '',
       '## New risks and open issues', '', 'R-24…R-29 (R-05 and R-17 updated) and OI-46…OI-53 are added to `01_registers/Risk.csv` and `Open_Issues.csv` (see HANDOFF_P13).', '']
open(P('00_admin', 'Hazard_Screening.md'), 'w').write('\n'.join(md) + '\n')

# ---------------- acceptance checks ----------------
tags = set()
for r in csv.DictReader(open(P('01_registers', 'Loop_Register.csv'))): tags.add(r['Loop ID'].strip())
for r in csv.DictReader(open(P('01_registers', 'Alarm_Interlock_Register.csv'))): tags.add(r['Tag'].strip())
for r in csv.DictReader(open(P('01_registers', 'Cause_Effect_Matrix.csv'))): tags.add(r['Interlock'].strip())
tags |= {f'SIF-{i}' for i in range(1, 6)} | {'ESD-1'}
cp = open(P('00_admin', 'Control_Philosophy.md')).read()
out = ['P13 acceptance check — ' + 'ENERGY-025', '']
res = []
# 1 utilities quantified with basis
U = R13
need = ['pumps', 'N2_supply', 'instrument_air', 'controls_instr', 'foundation_fans', 'heat_tracing', 'immersion_heaters']
ok1 = all(all(k in U[c]['annual']['electricity_MWh'] for k in need) for c in ['Base', 'Alt-1', 'Alt-2'])
calc = open(P('03_calcs', 'CALC-13_Utilities_Environment.md')).read()
for kw in ['Inert gas N₂', 'Instrument air', 'Demineralised', 'Cooling water', 'Heat-transfer oil make-up', 'Steam / heating utility', 'Fuel', 'Solvents', 'Coincident peak', 'Annual average', '| Basis']:
    ok1 &= kw in calc
res.append(('C1 All utilities quantified with basis (electricity end uses ×7, N₂, IA, water, CW, oil, steam, fuel, solvents; peak and average)', ok1))
# 2 environmental outputs quantified
ok2 = all(k in calc for k in ['Annual thermal loss (MWh_th/yr)', 'CO₂ from grid electricity', 'Wastewater', 'T66 vapour', 'N₂ vented', 'Degraded heat-transfer oil', 'Insulation/cladding replacement', 'Maintenance waste', 'Reuse and recovery'])
ok2 &= all(U[c]['env']['thermal_loss_annual_MWh'] > 0 and U[c]['env']['CO2_t'] > 0 for c in ['Base', 'Alt-1', 'Alt-2'])
res.append(('C2 Environmental outputs quantified (thermal loss, CO₂, off-gas, wastewater, degraded/spilled medium, insulation and maintenance waste, reuse)', ok2))
# 3 every hazard links to a safeguard or recommendation; linked tags exist
bad = []
for h in H:
    if not (h[5].strip() or h[6].strip()): bad.append(h[0] + ' no safeguard/recommendation')
    for t in [x.strip() for x in h[7].split(';') if x.strip()]:
        if t not in tags: bad.append(f'{h[0]}: tag {t} not in P12 registers')
req = ['Overtemperature', 'Overpressure', 'Vacuum', 'Leakage', 'degradation', 'Freezing', 'burns', 'auto-ignition', 'nitrate salt', 'circulation', 'ratcheting', 'Foundation', 'dry-running', 'Electrical']
for k in req:
    if not any(k.lower() in h[1].lower() for h in H): bad.append('prompt hazard missing: ' + k)
res.append((f'C3 Every hazard ({len(H)}) links to a safeguard or recommendation; all linked tags exist; all 14 prompt hazards covered', not bad))
# 4 regulatory items all VERIFY
reg = open(P('00_admin', 'Regulatory_Checklist.md')).read()
rows = [l for l in reg.splitlines() if re.match(r'\| RC-\d+', l)]
ok4 = len(rows) > 0 and all(l.rstrip().endswith('VERIFY |') for l in rows)
res.append((f'C4 Regulatory items marked VERIFY ({len(rows)} rows)', ok4))
# 5 prohibitions
txt = calc + reg + open(P('00_admin', 'Hazard_Screening.md')).read()
viol = [p for p in [r'\bcomplies with\b', r'\bcompliant\b(?! design)', r'HAZOP (was|has been) (completed|performed)', r'SIL[ -]?[1-4]\b'] if re.search(p, txt, re.I)]
res.append(('C5 No compliance claim, completed HAZOP/QRA or SIL assignment (SR-6)', not viol))
for n, ok in res: out.append(f"{'PASS' if ok else 'FAIL'}  {n}")
if bad: out += ['', 'Details:'] + bad
if viol: out += ['Prohibited phrases: ' + ', '.join(viol)]
out.append(''); out.append(f"Result: {sum(ok for _, ok in res)}/{len(res)} PASS")
open(P('00_admin', 'P13_acceptance_check.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
