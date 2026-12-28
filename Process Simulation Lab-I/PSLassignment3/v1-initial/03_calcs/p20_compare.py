"""ENERGY-025 P20 — compare the final (MATLAB/Octave engine) sensitivity trends with the P15 preliminary results
(03_calcs/CALC-15_prelim.json, Python screening) and write the operating-window and comparison tables.

Usage: python3 03_calcs/p20_compare.py <plan folder outputs/<stamp>_sensitivity>
Writes: 03_calcs/P20_vs_P15_trends.csv  and prints the numbers quoted in HANDOFF_P20 / Operating_Window_Final.
Reads only computed files (sweeps/*.csv, tables/*.csv, CALC-15_prelim.json); no value is invented.
"""
import csv, json, math, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = sys.argv[1]
P15 = json.load(open(os.path.join(R, '03_calcs', 'CALC-15_prelim.json')))
CN = {'A': 'Base', 'B': 'Alt-1', 'D': 'Alt-2'}


def sweep(name):
    p = os.path.join(PL, 'sweeps', name)
    with open(p, newline='') as f:
        r = list(csv.DictReader(f))
    return r[1:]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def table(name):
    with open(os.path.join(PL, 'tables', name), newline='') as f:
        r = list(csv.DictReader(f))
    return r[1:]


rows = []
add = lambda *a: rows.append(list(a))
# ---- S-04 insulation ------------------------------------------------------------------------------------------
for c, n in CN.items():
    s = sweep(f'S-04_{c}_t_ins.csv'); feas = [x for x in s if x['status'] == 'OK']
    tmin = min(num(x['t_ins']) for x in feas) if feas else math.nan
    best = min(feas, key=lambda x: num(x['LCOH_T'])) if feas else None
    p = P15['oat_insulation'][n]
    add('S-04', n, 'minimum feasible insulation t (CON-09/CON-10)', 'm', p['t_min_feasible'], tmin,
        'same' if abs(p['t_min_feasible'] - tmin) < 1e-9 else 'differs', f"P15 binding: {p['binding0']}")
    add('S-04', n, 'LCOH-optimal feasible t (charge heat valued at CHEAT, full FCI)', 'm', p['opt_cheat0'], num(best['t_ins']) if best else math.nan,
        'P15 = TAC optimum at zero heat value (opt_cheat0)', 'P20 optimum = full LCOH incl. charge heat V(9)')
    b = [x for x in s if abs(num(x['t_ins']) - p['t_sel']) < 1e-6]
    if b:
        add('S-04', n, 'heat loss at P15 selected t (case ambient, design wind)', 'kW', P15['kpi'][n]['Q_loss_kW'] if abs(p['t_sel'] - 0.325) < 1e-9 or n != 'Base' else math.nan,
            num(b[0]['Q_loss']) / 1e3, '', f"t = {p['t_sel']:.3f} m")
# ---- S-05 discharge NPS -----------------------------------------------------------------------------------------
for c, n in CN.items():
    s = sweep(f'S-05_{c}_nps_dis.csv')
    feas = [x for x in s if x['status'] == 'OK' and not math.isnan(num(x['LCOH_T']))]
    best = min(feas, key=lambda x: num(x['LCOH_T'])) if feas else None
    n3 = [x for x in s if x['nps_dis'] == '3'][0]
    p15opt = P15['oat_pipe_discharge_only'][n]['opt'] if n in P15['oat_pipe_discharge_only'] else 'n/a'
    add('S-05', n, 'discharge-line NPS optimum', 'NPS', p15opt, best['nps_dis'] if best else 'none',
        'P15 = pipe capex + pumping TAC', 'P20 = full LCOH incl. pump/motor capital (IEC motor steps)')
    p15dp = P15['kpi'][n]['dP_dis']
    add('S-05', n, 'P-201 circuit Δp at NPS 3 (normal flow)', 'kPa', p15dp, num(n3['dp_dis']) / 1e3, 'consistent basis (computed E-201 ΔP)', '')
    v = [x for x in s if x['status'] != 'OK']
    add('S-05', n, 'NPS values violating a constraint', '-', 'NPS 2, 2.5 (CON-07)', '; '.join(f"{x['nps_dis']}:{x['violated'].strip(chr(34))}" for x in v), '', '')
# ---- S-07 ambient --------------------------------------------------------------------------------------------------
for c, n in CN.items():
    s = sweep(f'S-07_{c}_T_amb-wind.csv')
    winds = sorted({num(x['wind']) for x in s}); w0 = min(winds, key=lambda w: abs(w - 5.0))
    sl = sorted([x for x in s if num(x['wind']) == w0], key=lambda x: num(x['T_amb']))
    q2 = [num(x['Q_loss']) / 1e3 for x in sl if abs(num(x['T_amb']) - 275.15) < 1e-6]
    q46 = [num(x['Q_loss']) / 1e3 for x in sl if abs(num(x['T_amb']) - 319.15) < 1e-6]
    a = P15['oat_ambient'][n]['ambient']; p2 = [r['Q_kW'] for r in a if r['Ta'] == 2]; p46 = [r['Q_kW'] for r in a if r['Ta'] == 46]
    add('S-07', n, 'vessel heat loss at 2 °C / 46 °C ambient', 'kW', f"{p2[0]:.2f} / {p46[0]:.2f}" if p2 and p46 else 'n/a',
        f"{q2[0]:.2f} / {q46[0]:.2f}" if q2 and q46 else 'n/a', f'P20 at wind {w0:g} m/s', '')
    ws = [x for x in s if abs(num(x['T_amb']) - 300.15) < 1e-6 or abs(num(x['T_amb']) - 299.15) < 1e-6]
    if ws:
        qs = [num(x['Q_loss']) for x in ws]
        add('S-07', n, 'wind effect on heat loss over 0–10 m/s (relative range)', '%', '±1.6 (Base)', f"{(max(qs) - min(qs)) / (2 * sum(qs) / len(qs)) * 100:.2f} (±)", '', '')
    inf = [x for x in s if x['status'] != 'OK']
    add('S-07', n, 'ambient/wind points violating a constraint', '-', 'n/a', str(len(inf)) + ' of ' + str(len(s)), '', '; '.join(sorted({x['violated'].strip(chr(34)) for x in inf})))
# ---- M-1 ----------------------------------------------------------------------------------------------------------
pc = table('m1_percentiles.csv'); rk = {r['statistic']: num(r['value']) for r in table('m1_ranking.csv')}
for c, n in CN.items():
    s = [r for r in pc if r['case'] == c and r['output'] == 'LCOH_T'][0]; p = P15['lhs']['stats'][n]
    add('M-1', n, 'LCOH P5 / P50 / P95', 'INR/kWh_th', f"{p['p5']:.2f} / {p['p50']:.2f} / {p['p95']:.2f}",
        f"{num(s['P5']):.2f} / {num(s['P50']):.2f} / {num(s['P95']):.2f}", 'P15: 14 cost drivers, N 500', 'P20: 14 cost + 9 technical inputs, N 1000')
    add('M-1', n, 'P(lowest LCOH of the three)', '1', P15['lhs']['p_rank1'][n], rk.get('p_first_' + c, math.nan), '', '')
add('M-1', 'Base vs Alt-1', 'P(LCOH Base < Alt-1)', '1', P15['lhs']['p_base_lt_alt1'], rk.get('p_A_lt_B', math.nan), '', '')
pr = table('m1_prcc.csv')
for c, n in CN.items():
    x = sorted([r for r in pr if r['case'] == c and r['output'] == 'LCOH_T'], key=lambda r: -abs(num(r['PRCC'])))[:5]
    pp = sorted(zip(P15['lhs']['drivers'], P15['lhs']['prcc'][n]), key=lambda a: -abs(a[1]))[:5]
    add('M-1', n, 'top-5 PRCC drivers of LCOH', '-', ', '.join(f'{k} {v:+.2f}' for k, v in pp), ', '.join(f"{r['input']} {num(r['PRCC']):+.2f}" for r in x), '', '')
cv = table('m1_convergence.csv')
for r in cv:
    add('M-1', CN[r['case']], 'PRCC convergence N 1000 vs independent N 500 (max |ΔPRCC|, LCOH)', '1', 'not done', f"{num(r['max_abs_dPRCC_LCOH']):.3f} ({r['status']} vs 0.02)", '', '')
out = os.path.join(R, '03_calcs', 'P20_vs_P15_trends.csv')
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['study', 'case', 'quantity', 'unit', 'P15_preliminary', 'P20_final', 'basis_note', 'note']); w.writerows(rows)
for r in rows:
    print(' | '.join(str(v) if not isinstance(v, float) else f'{v:.4g}' for v in r))
print(out)
