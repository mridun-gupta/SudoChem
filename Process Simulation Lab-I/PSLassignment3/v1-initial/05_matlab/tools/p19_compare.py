"""ENERGY-025 P19 — manual (independent) checks vs the MATLAB/Octave engine, and the comparison tables.

Usage: python3 05_matlab/tools/p19_compare.py <run_folder_name>
Reads   05_matlab/outputs/test_runs/<run>/{chain_<c>.mat, regression_p19_<c>.csv, fixture_vs_computed_<c>.csv,
        validation_<c>.csv, control_results.csv, summary.csv}
Writes  06_tests/P19_Manual_vs_MATLAB.md
The hand checks recompute selected results with plain arithmetic and CoolProp (an implementation independent of
the MATLAB tables and of the Python CALC engines), from the inputs the engine reports.
"""
import csv, json, math, os, sys
import scipy.io as sio
from scipy.optimize import brentq
import CoolProp.CoolProp as CP

HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(HERE); ROOT = os.path.dirname(M)
RUN = sys.argv[1]; RD = os.path.join(M, 'outputs', 'test_runs', RUN)
g = 9.80665
EB = json.load(open(os.path.join(M, 'config', 'equipment_basis.json')))
val = lambda sec, k: EB[sec][k]['value']
load = lambda c: sio.loadmat(os.path.join(RD, f'chain_{c}.mat'), squeeze_me=True, struct_as_record=False)
rows = []
def chk(case, item, hand, model, tol, how):
    dev = (model - hand) / hand if hand != 0 else model - hand
    rows.append((case, item, hand, model, dev, tol, 'PASS' if abs(dev) <= tol else 'FAIL', how))

# ------------------------------------------------------------------ Case A (Base)
A = load('A'); sz = A['sz']; v = sz.vessel
S = val('vessel_base', 'S_allow'); E = val('vessel_base', 'E_joint'); CA = val('vessel_base', 'CA') / 1e3; Pd = val('vessel_base', 'P_design_g') * 1e5
rho_c = CP.PropsSI('D', 'T', 423.15, 'P', v.p_op, 'Water')
Pb = Pd + rho_c * g * v.H
chk('A', 'Bottom design pressure P_d + ρ_c g H [Pa(g)]', Pb, v.P_bottom_g, 1e-4, 'CoolProp ρ(150 °C, p_op)')
chk('A', 'Shell thickness t = P R/(S E − 0.6 P) + CA [m]', Pb * v.D / 2 / (S * E - 0.6 * Pb) + CA, v.t_shell, 1e-4, 'thin-wall formula from the reported P_b, D')
dh = CP.PropsSI('H', 'T', 483.15, 'P', v.p_op, 'Water') - CP.PropsSI('H', 'T', 423.15, 'P', v.p_op, 'Water')
chk('A', 'Active mass M_act = E_nom/Δh [kg]', v.E_nom / dh, v.M_act, 1e-4, 'CoolProp Δh at p_op')
# L-201 segment (discharge suction line) at normal flow
p = sz.pumps.P201; c = p.circuits.normal; seg = [r for r in c.rows if r.tag == 'L-201'][0]; r = seg.r
segL = [s for s in sz.net.segs if s.tag == 'L-201'][0]; T = segL.T; P = val('hydraulics', 'p_ref_water') * 1e5
rho = CP.PropsSI('D', 'T', T, 'P', P, 'Water'); mu = CP.PropsSI('V', 'T', T, 'P', P, 'Water')
D = r.D; vel = r.m / (rho * math.pi * D ** 2 / 4); Re = rho * vel * D / mu; eD = val('hydraulics', 'roughness') / D
f = brentq(lambda f: 1 / math.sqrt(f) + 2 * math.log10(eD / 3.7 + 2.51 / (Re * math.sqrt(f))), 1e-4, 0.2)
Lseg = [s.L for s in sz.net.segs if s.tag == 'L-201'][0]
chk('A', 'L-201 Reynolds number', Re, r.Re, 2e-3, f'CoolProp ρ, μ at the segment temperature {T - 273.15:.0f} °C, 23.2 bar')
chk('A', 'L-201 Colebrook friction factor (brentq)', f, r.f, 2e-3, 'independent root solve')
chk('A', 'L-201 friction Δp = f L/D ρv²/2 [Pa]', f * Lseg / D * rho * vel ** 2 / 2, r.dpf, 5e-3, 'Darcy–Weisbach')
rho_s = p.rho_s
chk('A', 'P-201 shaft power ρ g Q_r H_r/η_p [W]', rho_s * g * p.Q_r * p.H_r / val('hydraulics', 'eta_pump'), p.P_shaft, 1e-9, 'arithmetic')
chk('A', 'P-201 rated head 1.10 × H_max [m]', 1.10 * p.dp.max / (rho_s * g), p.H_r, 1e-9, 'arithmetic')
th = sz.thermal; top = th.ambient.mean.rows[1]
Ts = top.Ts; Ta = 300.15; Tsur = Ta - 20; sig = 5.670374419e-8; eps = val('heat_loss', 'eps_clad')
qout = top.h * top.Aout * (Ts - Ta) + eps * sig * top.Aout * (Ts ** 4 - Tsur ** 4)
chk('A', 'Top-head surface balance: q_out(Ts) = q_cond [W/vessel]', qout, top.Q, 1e-6, 'convection + radiation at the reported Ts')
hx = sz.hx
F = hx.F
Q_UA = hx.U * hx.A_req * F * hx.LMTD
chk('A', 'E-201 duty U·A_req·F·LMTD vs Q (ε-NTU) [W]', hx.Q, Q_UA, 0.05, 'LMTD-F cross-check (F from NTU_cf/NTU)')
ec = A['ec'].towler; i = 0.10; n = 25
chk('A', 'CRF i(1+i)^n/((1+i)^n−1)', i * (1 + i) ** n / ((1 + i) ** n - 1), ec.CRF, 1e-12, 'closed form (DISC 10 %, LIFE 25 yr)')
chk('A', 'LCOH = (FCI·CRF + OPEX)/(delivered kWh) [INR/kWh]', (ec.FCI * ec.CRF + ec.OPEX) / (ec.DELIV * 1e3), ec.LCOH, 1e-12, 'arithmetic')
E_ = A['ut'].annual.electricity_MWh
comp = sum(getattr(E_, k) for k in ['pumps', 'N2_supply', 'instrument_air', 'controls_instr', 'foundation_fans', 'heat_tracing', 'makeup_pumps', 'transfer_pump', 'immersion_heaters'])
chk('A', 'Annual electricity = Σ components [MWh]', comp, E_.total, 1e-12, 'sum')
cdn = th.cooldown.mean
chk('A', 'Cool-down 16 h: ΔT ≈ Q_unit·16 h / C [K] (linearised)', th.ambient.mean.Qunit * 16 * 3600 / cdn.C, cdn.dT16, 0.03, 'first-order estimate (loss falls slightly with T)')

# ------------------------------------------------------------------ Case B (Alt-1): Ergun
B = load('B'); sb = B['sz']; bed = sb.pumps.P201.circuits.normal.bed
Tb = 503.15; rows_t66 = list(csv.reader(open(os.path.join(ROOT, '02_data', 'raw', 'SRC-03_Therminol66_TB7239146D_rows.csv'))))
hdr = rows_t66[0]; data = [r for r in rows_t66[1:] if r and r[0]]
def t66(col, TK):
    ti = hdr.index('T_C'); ci = hdr.index(col)
    pts = sorted((float(r[ti]) + 273.15, float(r[ci])) for r in data if r[ci] not in ('', None))
    for (t1, y1), (t2, y2) in zip(pts, pts[1:]):
        if t1 <= TK <= t2:
            if col.startswith('mu'):
                return math.exp(math.log(y1) + (math.log(y2) - math.log(y1)) * (1 / TK - 1 / t1) / (1 / t2 - 1 / t1))
            return y1 + (y2 - y1) * (TK - t1) / (t2 - t1)
    raise ValueError
try:
    rho = t66([h for h in hdr if h.startswith('rho')][0], Tb); mu = t66('mu_mPa_s', Tb) * 1e-3
    e = val('vessel_alt1', 'eps'); dp_ = val('hydraulics', 'dp_ergun'); Dt = sb.vessel.D; Hb = sb.vessel.H_bed
    u = sb.net.flow.dis / (rho * math.pi * Dt ** 2 / 4)
    dPL = 150 * mu * (1 - e) ** 2 * u / (e ** 3 * dp_ ** 2) + 1.75 * rho * (1 - e) * u ** 2 / (e ** 3 * dp_)
    chk('B', 'Ergun bed Δp at 230 °C [Pa]', dPL * Hb, bed.dp, 2e-3, 'SRC-03 rows (ρ linear, ln μ–1/T), own Ergun')
except Exception as ex:
    rows.append(('B', 'Ergun bed Δp', float('nan'), bed.dp, float('nan'), 0, 'NOT RUN', f'SRC-03 column lookup failed: {ex}'))
pb = sb.pumps.P101
chk('B', 'P-101 shaft power ρ g Q_r H_r/η_p [W]', pb.rho_s * g * pb.Q_r * pb.H_r / 0.6, pb.P_shaft, 1e-9, 'arithmetic')

# ------------------------------------------------------------------ write
def fmt(x):
    return f'{x:.6g}' if isinstance(x, float) and not math.isnan(x) else str(x)
L = [f'# P19 — Manual (independent) checks vs MATLAB/Octave engine\n', f'Run `{RUN}` (GNU Octave 8.4.0; MATLAB NOT RUN). Generated by `05_matlab/tools/p19_compare.py`.\n']
L.append('## 1. Benchmark reproduction (full chain, computed equipment interface)\n')
L.append('| Case | Rows | PASS | FAIL | max rel. dev. (rel-tolerance rows) | rows by owner |\n|---|---|---|---|---|---|')
tot = [0, 0]
for c in 'ABCD':
    rr = list(csv.DictReader(open(os.path.join(RD, f'regression_p19_{c}.csv'))))
    own = {}
    for r in rr: own[r['Owner']] = own.get(r['Owner'], 0) + 1
    np_ = sum(r['Status'] == 'PASS' for r in rr); tot[0] += np_; tot[1] += len(rr)
    mx = max(abs(float(r['Rel_err'])) for r in rr if r['Tol_type'] == 'rel')
    L.append(f'| {c} | {len(rr)} | {np_} | {len(rr) - np_} | {mx:.2e} | ' + ', '.join(f'{k} {v}' for k, v in sorted(own.items())) + ' |')
L.append(f'\nTotal: **{tot[0]}/{tot[1]}** rows within the frozen P16 tolerance (rule: rel |M−E| ≤ tol·|E|, abs |M−E| ≤ tol, exact M = E). Per-row values: `06_tests/logs/{RUN}_regression_p19_<case>.csv`.\n')
L.append('### 1.1 Rows using the largest share of their tolerance, per case (P19-owned rows)\n')
L.append('| Case | ID | Quantity | Expected | Model | abs(M−E) | Tolerance | Share of tolerance used |\n|---|---|---|---|---|---|---|---|')
for c in 'ABCD':
    rr = [r for r in csv.DictReader(open(os.path.join(RD, f'regression_p19_{c}.csv'))) if r['Owner'] in ('equipment_sizing', 'utilities_model', 'economics')]
    def used(r):
        a = abs(float(r['Abs_err'])); t = float(r['Tolerance']); e = abs(float(r['Expected']))
        return a / (t * e) if r['Tol_type'] == 'rel' and t * e > 0 else (a / t if t > 0 else (0.0 if a == 0 else float('inf')))
    rr = sorted(rr, key=lambda r: -used(r))[:4]
    for r in rr:
        L.append(f"| {c} | {r['ID']} | {r['Quantity']} | {r['Expected']} | {float(r['Model']):.8g} | {float(r['Abs_err']):.3g} | {r['Tol_type']} {r['Tolerance']} | {used(r):.2f} |")
L.append('\n## 2. Independent hand checks\n')
L.append('| Case | Quantity | Hand / independent | Engine | Rel. dev. | Tol. | Status | Method |\n|---|---|---|---|---|---|---|---|')
for r in rows:
    L.append(f'| {r[0]} | {r[1]} | {fmt(r[2])} | {fmt(r[3])} | {fmt(r[4])} | {r[5]:g} | {r[6]} | {r[7]} |')
L.append('\n## 3. Computed equipment interface vs the P18 fixture (OI-69)\n')
L.append('| Case | Item | max rel. dev. |\n|---|---|---|')
for c in 'ABCD':
    p = os.path.join(RD, f'fixture_vs_computed_{c}.csv')
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            L.append(f"| {c} | {r['Item']} | {float(r['Max_rel_dev']):.2e} |")
L.append('\nThe fixture carries rounded CALC-09 field Δp (21.29/0.30 kPa) and CoolProp air properties; the engine uses the unrounded network and the tabulated air properties.\n')
L.append('## 4. Control test cases — expected vs actual\n')
cr = list(csv.DictReader(open(os.path.join(RD, 'control_results.csv'))))
L.append('| Test | Config | Criterion | Expected | Actual | Status |\n|---|---|---|---|---|---|')
for r in cr:
    L.append(f"| {r['Test_ID']} | {r['Config']} | {r['Criterion']} | {r['Expected']} | {r['Actual']} | {r['Status']} |")
ids = sorted({r['Test_ID'] for r in cr}); fails = sorted({r['Test_ID'] for r in cr if r['Status'] == 'FAIL'})
L.append(f'\n{len(ids)} cases implemented and run; {len(ids) - len(fails)} PASS; FAIL: {", ".join(fails) if fails else "none"}. Event/alarm logs: `06_tests/logs/{RUN}_control_events.csv`.\n')
L.append('## 5. validation_checks report\n')
L.append('| Case | Checks | PASS | FAIL (error) | FAIL (warning) | NOT RUN | Warnings |\n|---|---|---|---|---|---|---|')
for c in 'ABCD':
    p = os.path.join(RD, f'validation_{c}.csv')
    if not os.path.exists(p): continue
    vv = list(csv.DictReader(open(p)))
    w = [r['Check_ID'] for r in vv if r['Status'] == 'FAIL' and r['Severity'] == 'warning']
    L.append(f"| {c} | {len(vv)} | {sum(r['Status'] == 'PASS' for r in vv)} | {sum(r['Status'] == 'FAIL' and r['Severity'] == 'error' for r in vv)} | {len(w)} | {sum(r['Status'] == 'NOT RUN' for r in vv)} | {', '.join(w) or '—'} |")
open(os.path.join(ROOT, '06_tests', 'P19_Manual_vs_MATLAB.md'), 'w').write('\n'.join(L) + '\n')
print('hand checks:', sum(r[6] == 'PASS' for r in rows), '/', len(rows), 'PASS; benchmark rows', tot)
for r in rows:
    if r[6] != 'PASS': print('  ', r)
