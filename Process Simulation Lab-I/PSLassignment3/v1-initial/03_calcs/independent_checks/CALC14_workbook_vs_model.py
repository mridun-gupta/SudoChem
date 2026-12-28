"""Compare recalculated CALC-14 workbook values with calc14_model.compute() line by line,
and recompute key lines by hand from literals (no import of the model's equations)."""
import os, sys, math
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import calc14_model as M
here = os.path.dirname(os.path.abspath(__file__))
wb = load_workbook(os.path.join(here, '..', 'CALC-14_CAPEX_OPEX.xlsx'), data_only=True)
R = M.compute()
out = ['# CALC-14 checks', '', '## A. Workbook (LibreOffice recalculation) vs Python model, base scenario', '',
       '| Sheet | Line | Case | Workbook | Model | Rel. diff | Status |', '|---|---|---|---|---|---|---|']
n = bad = 0
for sh in ('CAPEX', 'OPEX', 'Metrics'):
    ws = wb[sh]
    for row in ws.iter_rows(min_row=5):
        lid = row[0].value
        key = {'OPX': 'OPEX', 'DEL': 'DELIV', 'MEMO': 'MEMO_DT', 'SPU': 'SPEC_USE'}.get(lid, lid)
        for j, c in enumerate(M.CASES):
            v = row[2 + j].value
            if not isinstance(v, (int, float)) or key not in R[c]: continue
            m = R[c][key]
            d = abs(v - m) / max(abs(m), 1e-9) if m else abs(v)
            n += 1; ok = d < 1e-9 or abs(v - m) < 1e-6
            bad += (not ok)
            if lid in ('FCI', 'OPEX', 'LCOH', 'C1', 'C13', 'CRF') or not ok:
                out.append(f'| {sh} | {lid} | {c} | {v:,.4f} | {m:,.4f} | {d:.1e} | {"PASS" if ok else "FAIL"} |')
out.append(f'\n{n - bad}/{n} line values agree (tolerance 1e-9 relative).\n')

# B. hand recomputation from literals (Towler Table 7.2 constants, CEPCI, LF, FX typed here)
conv = 812.8 / 532.9 * 1.02 * 94.1997
hand = {}
vessel = 4 * (11600 + 34 * 34733.4 ** 0.85) * conv
hx_b = 3 * (28000 + 54 * (120.911 / 3) ** 1.2) * conv
oil_a1 = (99.278 + 3.0 * 0.914) * 1000 / 1.005 * 850   # P16 INC-05: external 3 m³ at ρ(160 °C) = 914 kg/m³ (SRC-03)
crf = 0.10 * 1.1 ** 25 / (1.1 ** 25 - 1)
rows = [('TK-101A–D purchased (INR)', vessel, R['Base']['C1']),
        ('Base E-201 purchased (INR)', hx_b, None),
        ('Alt-1 T66 inventory (INR)', oil_a1, None),
        ('CRF (10 %, 25 yr)', crf, R['Base']['CRF']),
        ('Base LCOH from FCI, OPEX (INR/kWh)', (R['Base']['FCI'] * crf + R['Base']['OPEX']) / (16.0 * 300 * 0.95 * 1000), R['Base']['LCOH'])]
ws = wb['Equipment']
for row in ws.iter_rows(min_row=6):
    if row[0].value == 'Base' and str(row[1].value).startswith('E-201'): rows[1] = (rows[1][0], hx_b, row[15].value)
wq = wb['CAPEX']
for row in wq.iter_rows(min_row=5):
    if row[0].value == 'C13': rows[2] = (rows[2][0], oil_a1, row[3].value - 0)  # Alt-1 C13 includes filler
out += ['## B. Hand recomputation from literals', '', '| Item | Hand | Workbook/model | Rel. diff | Status |', '|---|---|---|---|---|']
for nm, h, w in rows:
    if nm.startswith('Alt-1 T66'):
        filler = 350.68 * 1298 * 1.5 + 175.34 * 2006
        h2 = h + filler; d = abs(w - h2) / h2
        out.append(f'| {nm} + filler | {h2:,.0f} | {w:,.0f} | {d:.2e} | {"PASS" if d < 1e-3 else "FAIL"} |'); bad += d >= 1e-3
    else:
        d = abs(w - h) / h
        out.append(f'| {nm} | {h:,.4f} | {w:,.4f} | {d:.2e} | {"PASS" if d < 1e-3 else "FAIL"} |'); bad += d >= 1e-3
out.append(f'\n**Overall: {"PASS" if bad == 0 else "FAIL"}**')
open(os.path.join(here, 'CALC14_independent_results.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
