"""Independent re-computation of key CALC-13 figures (does not import calc13_engine).

Hand-style arithmetic from the HANDOFF/CALC values written as literals, plus IAPWS-IF97
(iapws package, an implementation independent of CoolProp's IAPWS-95) for the flash fraction.
"""
import json, os
from iapws import IAPWS97
HERE = os.path.dirname(os.path.abspath(__file__))
eng = json.load(open(os.path.join(HERE, '..', 'CALC-13_results.json')))
rows = []
def chk(name, hand, model, tol):
    dev = (model - hand) / hand if hand else 0.0
    rows.append((name, hand, model, dev, 'PASS' if abs(dev) <= tol else 'FAIL'))

# 1 Base annual electricity, from literal per-day figures (HANDOFF_P10/P11) and assumptions
pump = 12.14 * 300 / 1e3                                  # kWh/day × days (P16 INC-01: CALC-10 rerun with CALC-11 pump Δp; was 13.28)
n2_kg = 72.81 * 300 + 65 * 24 * (0.2456 + 8 * 0.4425) / 9  # kg/yr
e_kg = 0.32 / 1.2506 + (503.5 / 0.5) / (15.609 / 3600) / 3.6e6
n2 = n2_kg * e_kg / 1e3
ia = (4 * 0.3 + 12 * 2 * 0.010 / 24) * 1.2 * 0.11 * 8.760
ctrl = 1.5 * 8.760
other = 0.3 * 200 / 1e3 + 300 * 0.1 * 26.84 / 10 / 1e3
chk('Base annual electricity (MWh)', pump + n2 + ia + ctrl + other, eng['Base']['annual']['electricity_MWh']['total'], 0.01)

# 2 Base annual thermal loss (MWh_th), with M4 vent residual
vent = 166.0 - 16.826 * 7
cyc = 275.09 + 179.36 + 16.0 + vent
chk('Base annual thermal loss (MWh)', (300 * cyc + 65 * 10.73 * 24) / 1e3, eng['Base']['env']['thermal_loss_annual_MWh'], 0.01)

# 3 Alt-1 annual thermal loss
chk('Alt-1 annual thermal loss (MWh)', (300 * (189.4 + 141.5 + 24.0) + 65 * 7.32 * 24) / 1e3, eng['Alt-1']['env']['thermal_loss_annual_MWh'], 0.01)

# 4 CO2 = E × EF
chk('Base CO2 (t/yr)', eng['Base']['annual']['electricity_MWh']['total'] * 0.675, eng['Base']['env']['CO2_t'], 1e-9)

# 5 flash fraction 210 °C → 1 atm (IAPWS-IF97)
a, b, c = IAPWS97(T=483.15, x=0), IAPWS97(P=0.101325, x=0), IAPWS97(P=0.101325, x=1)
chk('Flash fraction 210 °C → 1 atm (–)', (a.h - b.h) / (c.h - b.h), eng['Base']['flash_fraction_210C'], 0.005)

# 6 Alt-1 spent oil (1 %/yr of inventory)
inv = 99.278 + 3.0 * 1.005
chk('Alt-1 degraded oil (t/yr)', 0.01 * inv, eng['Alt-1']['consumables']['oil_degradation_t_yr'], 0.01)

# 7 Base DM water with M4 + inspection refill
chk('Base DM water (t/yr)', 300 * 26.84 / 1e3 + 277.05 / 4, eng['Base']['water']['DM_total_t_yr'], 0.01)

out = ['# CALC-13 independent check — results', '',
       'Independent of `calc13_engine.py`: literal inputs from HANDOFF_P10/P11 and CALC-07; flash fraction via IAPWS-IF97 (`iapws`).', '',
       '| Check | Hand | Engine | Deviation | Status |', '|---|---|---|---|---|']
for n, h, m, d, s in rows:
    out.append(f'| {n} | {h:.4g} | {m:.4g} | {d*100:+.2f} % | {s} |')
out.append('')
out.append(f"**{sum(r[4]=='PASS' for r in rows)}/{len(rows)} PASS.** Tolerance 1 % (0.5 % for the flash fraction; exact for CO₂).")
open(os.path.join(HERE, 'CALC13_independent_results.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
