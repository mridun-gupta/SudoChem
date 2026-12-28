"""ENERGY-025 P15 — KPI comparison + PRELIMINARY OAT / LHS runs (Python check tools).

Labelled PRELIMINARY: final sensitivity results come from MATLAB sensitivity_optimisation.m (P20).
Reuses (without modification) the function definitions of calc08_engine.py (heat loss) and
calc09_engine.py (hydraulics) and calc14_model.py (cost). Outputs: CALC-15_prelim.json, figures/P15_*.png.
"""
import json, math, os, copy
import numpy as np
from scipy.stats import rankdata
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, 'figures')
J = lambda f: json.load(open(os.path.join(HERE, f)))
def load_defs(fname, stop):
    src = open(os.path.join(HERE, fname)).read()
    src = src[:src.index(stop)]
    ns = {}; exec(compile(src, fname, 'exec'), ns); return ns
E8 = load_defs('calc08_engine.py', 'out = []; res = {}')
E9 = load_defs('calc09_engine.py', 'out, res = [], {}')
import calc14_model as M

COL = {'Base': '#0072B2', 'Alt-1': '#E69F00', 'Alt-2': '#009E73'}   # Okabe–Ito (CVD-safe)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#dddddd', 'grid.linewidth': 0.6, 'lines.linewidth': 2})
CASES = ['Base', 'Alt-1', 'Alt-2']
c7, c8, c9, c10, c11, c13 = J('CALC-07_results.json'), J('CALC-08_results.json'), J('CALC-09_results.json'), J('CALC-10_results.json')['results'], J('CALC-11_results.json'), J('CALC-13_results.json')
R14 = M.compute(); R14L = M.compute({'LF': 0})
_p16 = os.path.join(HERE, 'P16_audit_results.json')
HY16 = json.load(open(_p16))['hydraulics'] if os.path.exists(_p16) else None   # P16 consistent hydraulic engine (CALC-11 HX-D ΔP)
OUT = {}

# ================================================================ 1 KPI comparison (identical boundary S-101 → S-302)
kwh = 3.6e6
pk = {'Base': ['Base P-201'], 'Alt-1': ['Alt-1 P-101', 'Alt-1 P-201'], 'Alt-2': ['Alt-2 P-201']}
geo = {'Base': (c7['base']['V_gross'], 4 * math.pi * (c7['base']['D'] + 2 * 0.325 + 3.0) ** 2 / 4),
       'Alt-1': (math.pi * 49 / 4 * c7['alt1']['H_shell'], 11.0 * 11.0),
       'Alt-2': (c7['alt2']['V_storage'] + c7['alt2']['V_exp_tank'], 13.0 * 6.0)}
K = {}
for c in CASES:
    d = c10[c + '|design']; ck = {'Base': 'base', 'Alt-1': 'alt1', 'Alt-2': 'alt2'}[c]
    E_nom = c7[ck]['E_nom_MWh']; E_use = d['E_use'] / kwh / 1e3
    K[c] = dict(
        T_window=('150 → 210 °C' if c == 'Base' else '160 → 300 °C'),
        medium=('Pressurised water, 23.2 bar(a) N₂ cushion' if c == 'Base' else ('T66 + quartzite/sand thermocline, atmospheric' if c == 'Alt-1' else 'Concrete modules + T66 tube registers')),
        E_nom=E_nom, E_use=E_use, f_use=E_use / E_nom, E_ch=d['E_ch'] / kwh / 1e3, eta_st=d['eta_st'], eta_rt=d['eta_rt'],
        eta_ex=d['eta_ex_KPI'], XD=d['XD_total'] / kwh, Q_loss_kW=c8['cases'][c]['ambient']['mean']['Qtot'] / 1e3,
        f_loss=c8['cases'][c]['ambient']['mean']['loss_pct_day'],
        dP_dis=c11['pump_update'][c]['dp_new_kPa'],   # P16 INC-01: computed HX-D ΔP (CALC-11) replaces A-088 allowance
        dP_fric=c11['pump_update'][c]['dp_new_kPa'] - c9['pumps'][pk[c][-1]]['static_kPa'] - c9['pumps'][pk[c][-1]]['pend_kPa'],
        P_pump=sum(c9['pumps'][p]['P_in_normal_kW'] * (c11['pump_update'][c]['dp_new_kPa'] / c11['pump_update'][c]['dp_old_kPa'] if 'P-201' in p else 1.0) for p in pk[c]),
        W_el=d['W_el'] / kwh, e_pump=d['W_el'] / kwh / E_use,
        NPSH_margin=min((min(HY16[p]['NPSHa'].values()) if HY16 else c9['pumps'][p]['NPSHa_min']) - c9['pumps'][p]['NPSH_req'] for p in pk[c]),   # P16 consistent hydraulics
        V_gross=geo[c][0], v_E=geo[c][0] / E_use, A_plot=geo[c][1],
        p_design=('25 bar(g) / 230 °C' if c == 'Base' else '+7.5/−0.5 kPa(g) / 330 °C (tank); 10 bar(g) registers' if c == 'Alt-2' else '+7.5/−0.5 kPa(g) / 330 °C'),
        elec_MWh=c13[c]['annual']['electricity_MWh']['total'], water_t=c13[c]['water'].get('DM_total_t_yr', 0.0),
        N2_t=c13[c]['annual']['N2_t'], Q_loss_yr=c13[c]['env']['thermal_loss_annual_MWh'], CO2=c13[c]['env']['CO2_t'],
        FCI=R14[c]['FCI'] / 1e7, FCI_L=R14L[c]['FCI'] / 1e7, spec=R14[c]['SPEC_USE'], OPEX=R14[c]['OPEX'] / 1e5,
        LCOH=R14[c]['LCOH'], LCOH_L=R14L[c]['LCOH'], avail=0.95,
        T_if=c8['cases'][c]['ambient']['mean']['T_if'], Ts_max=c8['cases'][c]['ambient']['max']['Ts_max'])
OUT['kpi'] = K

# ================================================================ 2 PRELIMINARY OAT-1: insulation thickness
CRF = R14['Base']['CRF']; IND = 1 + 0.1 + 0.3 * 1.1 + 0.1 * 1.1 + 0.03   # CALC-14 indirect chain (OS, D&E, X, COMM) ≈ 1.57
INSMAT, INSCLAD, CHEAT = 7500.0, 1100.0, 4.0
LIM_LOSS = 2.0       # %/day, DBP-24 (DB-2)
LIM_TS = 60.0        # °C personnel protection (SRC-47, ASTM C1055 summary) at extreme ambient 49 °C (A-046)
def ins_geom(c, t):
    if c == 'Base':
        Do, L, N = c7['base']['D'] + 2 * c7['base']['t_shell_mm'] / 1e3, c7['base']['L_shell'], 4
        V = N * (math.pi / 4 * ((Do + 2 * t) ** 2 - Do ** 2) * L + 2 * 1.084 * Do ** 2 * t)
        A = N * (math.pi * (Do + 2 * t) * L + 2 * 1.084 * (Do + 2 * t) ** 2)
    elif c == 'Alt-1':
        D, H = c7['alt1']['D'], c7['alt1']['H_shell']
        V = math.pi / 4 * ((D + 2 * t) ** 2 - D ** 2) * H + math.pi * D ** 2 / 4 * t
        A = math.pi * (D + 2 * t) * H + math.pi * (D + 2 * t) ** 2 / 4
    else:
        A0 = 2 * 12 * 4.8 + 2 * 4.8 * 4.8 + 12 * 4.8
        V = A0 * t; A = A0 * 1.0
    return V, A
TGRID = np.round(np.arange(0.10, 0.6001, 0.025), 3)
oat1 = {}
for c in CASES:
    rows = []
    for t in TGRID:
        mean = E8['case_loss'](c, t, E8['AMB']['mean']); hot = E8['case_loss'](c, t, 49.0, wind=0.0)   # PP check calm, as CALC-08
        Ts = max(r['Ts'] for r in hot['rows'])
        E_nom = K[c]['E_nom']
        loss_pct = mean['Qtot'] * 24 / 1e6 / E8['CASES'][c]['E_nom'] * 100   # identical to CALC-08 definition
        Nn = E8['CASES'][c]['N']; A = sum(rr['Aout'] for rr in mean['rows']) * Nn; V = A * t   # same area basis as CALC-08
        capex = (V * INSMAT + A * INSCLAD) * IND
        ann_cap = capex * CRF
        loss_MWh = mean['Qtot'] * 7200 / 1e6            # W × h → MWh; A-083 hours hot
        rows.append(dict(t=float(t), Q_kW=mean['Qtot'] / 1e3, loss_pct=loss_pct, Ts=Ts, V=V, capex=capex, ann_cap=ann_cap,
                         loss_MWh=loss_MWh, tac0=ann_cap, tac4=ann_cap + loss_MWh * 1e3 * CHEAT,
                         ok=(loss_pct <= LIM_LOSS and Ts <= LIM_TS)))
    feas = [r for r in rows if r['ok']]
    t_min = min(r['t'] for r in feas)
    opt0 = min(feas, key=lambda r: r['tac0']); opt4 = min(feas, key=lambda r: r['tac4'])
    oat1[c] = dict(rows=rows, t_min_feasible=t_min, t_pp=min(r['t'] for r in rows if r['Ts'] <= LIM_TS), t_loss=min(r['t'] for r in rows if r['loss_pct'] <= LIM_LOSS), opt_cheat0=opt0['t'], opt_cheat4=opt4['t'],
                   binding0='loss ≤ 2 %/day' if opt0['loss_pct'] > 0.95 * LIM_LOSS else ('surface ≤ 60 °C' if opt0['Ts'] > 0.95 * LIM_TS else 'none (interior)'),
                   t_sel=c8['sel'][c]['t_sel'])
OUT['oat_insulation'] = oat1
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
for c in CASES:
    r = oat1[c]['rows']; t = [x['t'] * 1000 for x in r]
    ax[0].plot(t, [x['loss_pct'] for x in r], color=COL[c], label=c)
    ax[1].plot(t, [x['Ts'] for x in r], color=COL[c], label=c)
    ax[2].plot(t, [x['tac4'] / 1e5 for x in r], color=COL[c], label=c)
    o = oat1[c]['opt_cheat4']; ro = [x for x in r if x['t'] == o][0]
    ax[2].plot([o * 1000], [ro['tac4'] / 1e5], 'o', ms=8, color=COL[c], mec='white', mew=2)
ax[0].axhline(LIM_LOSS, color='#555555', ls='--', lw=1); ax[0].text(105, LIM_LOSS + 0.1, 'limit 2 %/day (DBP-24)', fontsize=8, color='#555555')
ax[1].axhline(LIM_TS, color='#555555', ls='--', lw=1); ax[1].text(105, LIM_TS + 1, 'limit 60 °C at 49 °C ambient', fontsize=8, color='#555555')
ax[0].set(title='Heat loss at 27 °C ambient', xlabel='Insulation thickness (mm)', ylabel='% of E_nom per day')
ax[1].set(title='Max surface temperature, 49 °C ambient', xlabel='Insulation thickness (mm)', ylabel='°C')
ax[2].set(title='Insulation + lost heat (₹4/kWh_th)', xlabel='Insulation thickness (mm)', ylabel='₹ lakh/yr')
ax[0].legend(frameon=False)
fig.suptitle('PRELIMINARY OAT — insulation thickness (Python check tools; final results from MATLAB P20)', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'P15_OAT_insulation.png'), dpi=140); plt.close(fig)

# ================================================================ 3 PRELIMINARY OAT-2: discharge-line pipe size (Base P-201 circuit)
KGM = {'2': 5.44, '2.5': 8.63, '3': 11.29, '4': 16.07, '5': 21.77, '6': 28.26}   # ASME B36.10M Sch 40 standard values (NOT ACCESSED)
NPSS = ['2', '2.5', '3', '4', '5', '6']
oat2 = {}
for cn in ['Base', 'Alt-2']:
    segs = [s for s in E9['NET'][cn] if 'P-201' in s['circ']]
    orig = {s['tag']: s['nps'] for s in segs}
    rows = []
    for nps in NPSS:
        for s in segs: s['nps'] = nps
        cn_ = E9['circuit'](cn, 'P-201', 'normal'); cx = E9['circuit'](cn, 'P-201', 'max')
        dp_n = E9['pump_dp'](cn_)
        rho = E9['props']('water' if cn == 'Base' else 'oil', 150 if cn == 'Base' else 160)[0]
        Q = cn_['m'] / rho
        P_el = dp_n * Q / (0.60 * 0.90 * 0.95)          # A-094, A-101
        E_yr = P_el * 8 * 300 / 1e3                     # 8 h discharge/day × 300 d, kWh
        vmax_s = max(r['v'] for s, r in cx['rows'] if s['svc'] == 'suction')
        vmax_d = max(r['v'] for s, r in cx['rows'] if s['svc'] == 'discharge')
        L = sum(s['L'] for s in segs)
        cap = L * KGM[nps] * 110 * 2.5 * IND
        rows.append(dict(nps=nps, dp_kPa=dp_n / 1e3, fric_kPa=cn_['fric'] / 1e3, P_el_kW=P_el / 1e3, E_kWh=E_yr, vmax_suction=vmax_s,
                         vmax_discharge=vmax_d, pipe_capex=cap, tac=cap * CRF + E_yr * 6.5,
                         ok=(vmax_s <= 1.0 and vmax_d <= 2.5)))
    for s in segs: s['nps'] = orig[s['tag']]
    feas = [r for r in rows if r['ok']]
    best = min(feas, key=lambda r: r['tac'])
    unc = min(rows, key=lambda r: r['tac'])
    oat2[cn] = dict(rows=rows, opt=best['nps'], unconstrained_min=unc['nps'], selected=orig,
                    binding='suction velocity ≤ 1.0 m/s at 1.25 × flow' if unc['nps'] != best['nps'] else 'none')
OUT['oat_pipe'] = oat2
oat2b = {}
for cn in ['Base', 'Alt-2']:
    segs = [s for s in E9['NET'][cn] if 'P-201' in s['circ']]
    orig = {s['tag']: s['nps'] for s in segs}
    dis = [s for s in segs if s['svc'] == 'discharge']
    rows = []
    for nps in NPSS:
        for s in dis: s['nps'] = nps
        cn_ = E9['circuit'](cn, 'P-201', 'normal'); cx = E9['circuit'](cn, 'P-201', 'max')
        dp_n = E9['pump_dp'](cn_); rho = E9['props']('water' if cn == 'Base' else 'oil', 150 if cn == 'Base' else 160)[0]
        P_el = dp_n * cn_['m'] / rho / (0.60 * 0.90 * 0.95); E_yr = P_el * 8 * 300 / 1e3
        vd = max(r['v'] for s, r in cx['rows'] if s['svc'] == 'discharge')
        cap = sum(s['L'] for s in dis) * KGM[nps] * 110 * 2.5 * IND
        rows.append(dict(nps=nps, dp_kPa=dp_n / 1e3, P_el_kW=P_el / 1e3, vmax_discharge=vd, pipe_capex=cap, tac=cap * CRF + E_yr * 6.5, ok=vd <= 2.5))
    for s in segs: s['nps'] = orig[s['tag']]
    feas = [r for r in rows if r['ok']]
    oat2b[cn] = dict(rows=rows, opt=min(feas, key=lambda r: r['tac'])['nps'], unconstrained_min=min(rows, key=lambda r: r['tac'])['nps'],
                     L_dis=sum(s['L'] for s in dis), tags=[s['tag'] for s in dis])
OUT['oat_pipe_discharge_only'] = oat2b
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
xs = range(len(NPSS))
for cn in ['Base', 'Alt-2']:
    r = oat2[cn]['rows']; rb = oat2b[cn]['rows']
    ax[0].plot(xs, [x['vmax_suction'] for x in r], color=COL[cn], marker='o', ms=4, label=f'{cn} suction')
    ax[0].plot(xs, [x['vmax_discharge'] for x in r], color=COL[cn], marker='s', ms=4, ls=':', label=f'{cn} discharge')
    ax[1].plot(xs, [x['P_el_kW'] for x in rb], color=COL[cn], marker='o', ms=4, label=cn)
    ax[2].plot(xs, [x['tac'] / 1e5 for x in rb], color=COL[cn], marker='o', ms=4, label=cn)
    k = NPSS.index(oat2b[cn]['opt']); ax[2].plot([k], [rb[k]['tac'] / 1e5], 'o', ms=9, color=COL[cn], mec='white', mew=2)
ax[0].axhline(1.0, color='#555555', ls='--', lw=1); ax[0].axhline(2.5, color='#555555', ls='--', lw=1)
ax[0].text(3.2, 1.08, 'suction limit 1.0', fontsize=8, color='#555555'); ax[0].text(3.2, 2.58, 'discharge limit 2.5', fontsize=8, color='#555555')
for a in ax: a.set_xticks(list(xs)); a.set_xticklabels(['NPS ' + n for n in NPSS], fontsize=8)
ax[0].set(title='Max velocity at 1.25 × flow (line at that NPS)', ylabel='m/s')
ax[1].set(title='P-201 input power (suction line fixed NPS 5)', ylabel='kW')
ax[2].set(title='Discharge pipe (annualised) + pump energy', ylabel='₹ lakh/yr')
ax[0].legend(frameon=False, fontsize=7); ax[2].legend(frameon=False)
fig.suptitle('PRELIMINARY OAT — P-201 discharge-circuit pipe size (Python check tools; final results from MATLAB P20)', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'P15_OAT_pipe.png'), dpi=140); plt.close(fig)


# ================================================================ 4 PRELIMINARY OAT-3: ambient temperature and wind
AMBS = list(range(2, 50, 4)); WINDS = [1, 2, 3, 5, 7, 10]
oat3 = {}
for c in CASES:
    t = c8['sel'][c]['t_sel']
    ra = [dict(Ta=a, Q_kW=E8['case_loss'](c, t, a)['Qtot'] / 1e3, Ts=max(r['Ts'] for r in E8['case_loss'](c, t, a)['rows'])) for a in AMBS]
    rw = [dict(w=w, Q_kW=E8['case_loss'](c, t, 27.0, wind=w)['Qtot'] / 1e3) for w in WINDS]
    oat3[c] = dict(ambient=ra, wind=rw, t=t)
OUT['oat_ambient'] = oat3
fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
for c in CASES:
    ax[0].plot(AMBS, [x['Q_kW'] for x in oat3[c]['ambient']], color=COL[c], label=c)
    ax[1].plot(AMBS, [x['Ts'] for x in oat3[c]['ambient']], color=COL[c], label=c)
    ax[2].plot(WINDS, [x['Q_kW'] for x in oat3[c]['wind']], color=COL[c], label=c)
ax[1].axhline(60, color='#555555', ls='--', lw=1)
ax[0].set(title='Store heat loss vs ambient', xlabel='Ambient (°C)', ylabel='kW'); ax[1].set(title='Max surface temperature', xlabel='Ambient (°C)', ylabel='°C')
ax[2].set(title='Store heat loss vs wind (27 °C)', xlabel='Wind (m/s)', ylabel='kW'); ax[0].legend(frameon=False)
fig.suptitle('PRELIMINARY OAT — ambient temperature and wind at selected insulation (Python check tools)', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'P15_OAT_ambient.png'), dpi=140); plt.close(fig)

# ================================================================ 5 PRELIMINARY LHS + PRCC on the cost model
SEED, N = 20261122, 500
DRV = ['LF', 'T66L', 'CEPCI26', 'OS', 'DE', 'X', 'MAINT', 'DISC', 'AVAIL', 'ELEC', 'PK601', 'CONCHT', 'INSMAT', 'PIPEM']
rng = np.random.default_rng(SEED)
lo = {}; hi = {}
LFcal = M.lf_cal(M.active())[2]
for d in DRV:
    p = M.P[M.PIDX[d]]
    lo[d] = LFcal if d == 'LF' else min(p[3], p[5]); hi[d] = max(p[3] if p[3] is not None else LFcal, p[5])
U = np.empty((N, len(DRV)))
for j in range(len(DRV)):
    U[:, j] = (rng.permutation(N) + rng.random(N)) / N            # Latin hypercube, 1 sample per stratum
X = np.array([[lo[d] + U[i, j] * (hi[d] - lo[d]) for j, d in enumerate(DRV)] for i in range(N)])
base_active = M.active()
Y = {c: np.empty(N) for c in CASES}
orig_active = M.active
for i in range(N):
    v = dict(base_active); v.update({d: X[i, j] for j, d in enumerate(DRV)})
    M.active = lambda sel=None, v=v: dict(v)
    r = M.compute()
    for c in CASES: Y[c][i] = r[c]['LCOH']
M.active = orig_active
def prcc(X, y):
    R = np.column_stack([rankdata(X[:, j]) for j in range(X.shape[1])]); ry = rankdata(y)
    out = []
    for j in range(X.shape[1]):
        Z = np.column_stack([np.ones(len(ry)), np.delete(R, j, axis=1)])
        ex = R[:, j] - Z @ np.linalg.lstsq(Z, R[:, j], rcond=None)[0]
        ey = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
        out.append(float(np.corrcoef(ex, ey)[0, 1]))
    return out
P = {c: prcc(X, Y[c]) for c in CASES}
stats = {c: dict(p5=float(np.percentile(Y[c], 5)), p50=float(np.median(Y[c])), p95=float(np.percentile(Y[c], 95))) for c in CASES}
win = np.argmin(np.column_stack([Y[c] for c in CASES]), axis=1)
OUT['lhs'] = dict(seed=SEED, N=N, drivers=DRV, lo=lo, hi=hi, prcc=P, stats=stats,
                  p_rank1={c: float(np.mean(win == k)) for k, c in enumerate(CASES)},
                  p_base_lt_alt1=float(np.mean(Y['Base'] < Y['Alt-1'])))
fig, ax = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
order = np.argsort(-np.max(np.abs(np.array([P[c] for c in CASES])), axis=0))
for k, c in enumerate(CASES):
    vals = [P[c][j] for j in order]
    ax[k].barh(range(len(DRV)), vals, color=COL[c], height=0.6)
    ax[k].set_yticks(range(len(DRV))); ax[k].set_yticklabels([DRV[j] for j in order]); ax[k].invert_yaxis()
    ax[k].axvline(0, color='#555555', lw=0.8); ax[k].set_xlim(-1, 1)
    ax[k].set(title=f'{c}: PRCC with LCOH', xlabel='PRCC (–)')
fig.suptitle(f'PRELIMINARY LHS ({N} samples, seed {SEED}) — partial rank correlation of cost drivers with LCOH', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'P15_LHS_PRCC.png'), dpi=140); plt.close(fig)

json.dump(OUT, open(os.path.join(HERE, 'CALC-15_prelim.json'), 'w'), indent=1, default=float)
if __name__ == '__main__':
    for c in CASES: print(c, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in K[c].items()})
    for c in CASES: print('INS', c, {k: v for k, v in oat1[c].items() if k != 'rows'}, [(r['t'], round(r['loss_pct'],2), round(r['Ts'],1), round(r['tac4']/1e5,2), round(r['tac0']/1e5,2)) for r in oat1[c]['rows'][4:16:2]])
    for cn in oat2: print('PIPE', cn, {k: v for k, v in oat2[cn].items() if k != 'rows'}); [print('   ', {k: (round(x, 3) if isinstance(x, float) else x) for k, x in r.items()}) for r in oat2[cn]['rows']]
    for c in CASES: print('AMB', c, [(x['Ta'], round(x['Q_kW'], 2), round(x['Ts'], 1)) for x in oat3[c]['ambient']][::3], [(x['w'], round(x['Q_kW'], 2)) for x in oat3[c]['wind']])
    for cn in oat2b: print('PIPEb', cn, {k: v for k, v in oat2b[cn].items() if k != 'rows'}); [print('   ', {k: (round(x, 3) if isinstance(x, float) else x) for k, x in r.items()}) for r in oat2b[cn]['rows']]
    print('LHS', json.dumps({k: OUT['lhs'][k] for k in ['stats', 'p_rank1', 'p_base_lt_alt1']}, default=lambda x: round(x, 3)))
    for c in CASES: print(c, {d: round(p, 2) for d, p in zip(DRV, P[c])})
