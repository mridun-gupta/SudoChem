"""P18: generate 05_matlab/data/tables/*.csv (property grids) from CoolProp 8.0.0 IAPWS-95 / HEOS
and copy 02_data/processed/*.csv to data/src/. Writes data/manifest.csv with SHA-256 hashes.

Grids (Data_Schema §4.2; Software_Architecture §7.3):
  water_liquid.csv  compressed liquid on (T, dP) with dP = p - p_sat(T)  (always single phase)
                    T 274.0:0.2:500.0 K; dP = 1 kPa, 0.25 … 3.0 MPa   -> rho, h, s
  water_sat.csv     saturation line T 373.0:0.05:500.0 K -> p_sat, rho_v, h_v, s_v
  n2.csv            nitrogen on (T, ln p): T 270:1:630 K; p 1e3 … 3e6 Pa (60 log levels) -> rho, h, s
  steam_lowp.csv    superheated vapour on (T, ln p): T 375:1:630 K; p 500 … 101325 Pa (30 log levels) -> h, s
Run:  python3 05_matlab/tools/make_tables.py
"""
import os, csv, hashlib, shutil, datetime
import numpy as np
import CoolProp
import CoolProp.CoolProp as CP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # 05_matlab
PRJ = os.path.dirname(ROOT)
TAB = os.path.join(ROOT, 'data', 'tables'); SRC = os.path.join(ROOT, 'data', 'src')
os.makedirs(TAB, exist_ok=True); os.makedirs(SRC, exist_ok=True)
VER = CoolProp.__version__
TODAY = datetime.date.today().isoformat()

def write(name, meta, header, units, rows, fmt='%.10g'):
    p = os.path.join(TAB, name)
    with open(p, 'w', newline='') as f:
        for k, v in meta: f.write(f'# {k}: {v}\n')
        f.write(','.join(header) + '\n'); f.write(','.join(units) + '\n')
        for r in rows: f.write(','.join(fmt % x for x in r) + '\n')
    return p

files = []
# ---------------------------------------------------------------- water compressed liquid
T = np.round(np.arange(274.0, 500.0001, 0.2), 4)
DP = np.array([1e3] + list(np.arange(0.25e6, 3.0e6 + 1, 0.25e6)))
psat = CP.PropsSI('P', 'T', T, 'Q', 0, 'Water')
rows = []
for dp in DP:
    p = psat + dp
    rho = CP.PropsSI('D', 'T', T, 'P', p, 'Water'); h = CP.PropsSI('H', 'T', T, 'P', p, 'Water'); s = CP.PropsSI('S', 'T', T, 'P', p, 'Water')
    cpw = CP.PropsSI('C', 'T', T, 'P', p, 'Water'); muw = CP.PropsSI('V', 'T', T, 'P', p, 'Water'); kw = CP.PropsSI('L', 'T', T, 'P', p, 'Water')
    ph = CP.PropsSI('Phase', 'T', T, 'P', p, 'Water')
    assert np.all(ph == CP.get_phase_index('phase_liquid')) | np.all(np.isin(ph, [CP.get_phase_index('phase_liquid'), CP.get_phase_index('phase_supercritical_liquid')])), 'non-liquid point'
    for i in range(len(T)): rows.append((T[i], dp, p[i], rho[i], h[i], s[i], cpw[i], muw[i], kw[i]))
files.append(write('water_liquid.csv', [
    ('source_id', 'SRC-01; SRC-05'), ('generated_by', f'tools/make_tables.py (CoolProp {VER}, HEOS "Water" = IAPWS-95; mu IAPWS 2008, k IAPWS 2011)'), ('generated_on', TODAY),
    ('grid', 'T_K 274.0:0.2:500.0 (1131) x dP_Pa [1e3, 0.25e6:0.25e6:3.0e6] (13); dP = P - Psat(T)'),
    ('interpolation', 'linear in T (uniform), linear in dP; rows ordered dP-major'),
    ('validity', 'compressed liquid 274-500 K, Psat(T)+1 kPa <= P <= Psat(T)+3 MPa'),
    ('valid_range', 'T_K 274.0 500.0')],
    ['T_K', 'dP_Pa', 'P_Pa', 'rho', 'h', 's', 'cp', 'mu', 'k'], ['K', 'Pa', 'Pa', 'kg/m3', 'J/kg', 'J/(kg*K)', 'J/(kg*K)', 'Pa*s', 'W/(m*K)'], rows))
# ---------------------------------------------------------------- saturation
Ts = np.round(np.arange(373.0, 500.0001, 0.05), 4)
r = [(t, CP.PropsSI('P', 'T', t, 'Q', 1, 'Water'), CP.PropsSI('D', 'T', t, 'Q', 1, 'Water'), CP.PropsSI('H', 'T', t, 'Q', 1, 'Water'),
      CP.PropsSI('S', 'T', t, 'Q', 1, 'Water')) for t in Ts]
files.append(write('water_sat.csv', [
    ('source_id', 'SRC-01; SRC-05'), ('generated_by', f'tools/make_tables.py (CoolProp {VER}, HEOS "Water")'), ('generated_on', TODAY),
    ('grid', 'T_K 373.0:0.05:500.0'), ('interpolation', 'linear in T (uniform)'), ('validity', 'saturated vapour Q = 1'),
    ('valid_range', 'T_K 373.0 500.0')],
    ['T_K', 'Psat', 'rho_v', 'h_v', 's_v'], ['K', 'Pa', 'kg/m3', 'J/kg', 'J/(kg*K)'], r))
# ---------------------------------------------------------------- nitrogen
Tn = np.arange(270.0, 630.0001, 1.0)
Pn = np.exp(np.linspace(np.log(1e3), np.log(3e6), 60))
rows = []
for p in Pn:
    rho = CP.PropsSI('D', 'T', Tn, 'P', p, 'Nitrogen'); h = CP.PropsSI('H', 'T', Tn, 'P', p, 'Nitrogen'); s = CP.PropsSI('S', 'T', Tn, 'P', p, 'Nitrogen')
    for i in range(len(Tn)): rows.append((Tn[i], p, rho[i], h[i], s[i]))
files.append(write('n2.csv', [
    ('source_id', 'SRC-29 (CoolProp reference EOS, Span et al. 2000 for N2)'), ('generated_by', f'tools/make_tables.py (CoolProp {VER}, HEOS "Nitrogen")'), ('generated_on', TODAY),
    ('grid', 'T_K 270:1:630 (361) x P_Pa log-spaced 1e3..3e6 (60); rows ordered P-major'),
    ('interpolation', 'linear in T; linear in ln P for h and s; ln(rho) linear in ln P'), ('validity', 'gas phase 270-630 K, 1 kPa-3 MPa'),
    ('valid_range', 'T_K 270 630')],
    ['T_K', 'P_Pa', 'rho', 'h', 's'], ['K', 'Pa', 'kg/m3', 'J/kg', 'J/(kg*K)'], rows))
# ---------------------------------------------------------------- low-pressure steam (vent throttling)
Tv = np.arange(375.0, 630.0001, 1.0)
Pv = np.exp(np.linspace(np.log(500.0), np.log(101325.0), 30))
rows = []
for p in Pv:
    h = CP.PropsSI('H', 'T', Tv, 'P', p, 'Water'); s = CP.PropsSI('S', 'T', Tv, 'P', p, 'Water')
    for i in range(len(Tv)): rows.append((Tv[i], p, h[i], s[i]))
files.append(write('steam_lowp.csv', [
    ('source_id', 'SRC-01; SRC-05'), ('generated_by', f'tools/make_tables.py (CoolProp {VER}, HEOS "Water")'), ('generated_on', TODAY),
    ('grid', 'T_K 375:1:630 (256) x P_Pa log-spaced 500..101325 (30); rows ordered P-major'),
    ('interpolation', 'linear in T; linear in ln P'), ('validity', 'superheated vapour (P < Psat(T) for all grid points)'),
    ('valid_range', 'T_K 375 630')],
    ['T_K', 'P_Pa', 'h', 's'], ['K', 'Pa', 'J/kg', 'J/(kg*K)'], rows))

# ---------------------------------------------------------------- P19: air at site pressure (heat-loss correlations, CALC-08)
import sys, importlib
sys.path.insert(0, os.path.join(PRJ, '03_calcs'))
def load_defs(fname, stop):
    src = open(os.path.join(PRJ, '03_calcs', fname)).read(); src = src[:src.index(stop)]
    ns = {'__file__': os.path.join(PRJ, '03_calcs', fname)}; exec(compile(src, fname, 'exec'), ns); return ns
E8 = load_defs('calc08_engine.py', 'flags = []')
PS = E8['P_SITE']
Ta_ = np.arange(240.0, 700.0001, 1.0)
r = [(t, CP.PropsSI('D', 'T', t, 'P', PS, 'Air'), CP.PropsSI('V', 'T', t, 'P', PS, 'Air'), CP.PropsSI('L', 'T', t, 'P', PS, 'Air'), CP.PropsSI('C', 'T', t, 'P', PS, 'Air')) for t in Ta_]
files.append(write('air_site.csv', [
    ('source_id', 'SRC-29 (CoolProp pseudo-pure air EOS and transport)'), ('generated_by', f'tools/make_tables.py (CoolProp {VER}, "Air" at site pressure {PS:.0f} Pa, CALC-08 P_SITE)'),
    ('generated_on', TODAY), ('grid', 'T_K 240:1:700'), ('interpolation', 'linear in T'), ('validity', f'dry air at {PS:.0f} Pa'), ('valid_range', 'T_K 240 700')],
    ['T_K', 'rho', 'mu', 'k', 'cp'], ['K', 'kg/m3', 'Pa*s', 'W/(m*K)', 'J/(kg*K)'], r))
# ---------------------------------------------------------------- P19: mineral-wool k(T) (SRC-45, as used in CALC-08)
r = [(t + 273.15, k) for t, k in E8['KT']]
files.append(write('insulation_minwool.csv', [
    ('source_id', 'SRC-45 (JM MinWool-1200 pipe, ASTM C335) as transcribed in calc08_engine.KT (A-042r)'), ('generated_by', 'tools/make_tables.py (copied from calc08_engine.KT)'),
    ('generated_on', TODAY), ('grid', 'manufacturer rows (mean temperature)'), ('interpolation', 'linear in T; held constant outside rows as CALC-08 (flagged)'),
    ('validity', 'mineral wool, layer mean temperature 297–644 K'), ('valid_range', 'T_K 297.15 644.15')],
    ['Tm_K', 'k'], ['K', 'W/(m*K)'], r))
# ---------------------------------------------------------------- P19: Therminol 66 SRC-03 rows incl. enthalpy (raw file) and CoolProp INCOMP viscosity below 149 °C
raw = list(csv.DictReader(open(os.path.join(PRJ, '02_data', 'raw', 'SRC-03_Therminol66_TB7239146D_rows.csv'))))
r = [(float(x['T_C']) + 273.15, float(x['rho_kg_m3']), float(x['cp_kJ_kgK']) * 1e3, float(x['k_W_mK']), float(x['mu_mPa_s']) * 1e-3,
      float(x['pv_kPa']) * 1e3 if x['pv_kPa'] else -1.0, float(x['h_kJ_kg_ref0F']) * 1e3) for x in raw]
files.append(write('t66_src03.csv', [
    ('source_id', 'SRC-03 (Therminol 66 technical bulletin TB-7239146D rows; 02_data/raw)'), ('generated_by', 'tools/make_tables.py (unit conversion of 02_data/raw/SRC-03_Therminol66_TB7239146D_rows.csv)'),
    ('generated_on', TODAY), ('grid', 'manufacturer rows'), ('interpolation', 'linear in T (rho, cp, k, h); ln mu, ln pv vs 1/T'),
    ('validity', 'liquid 300–633 K; pv = -1 where the bulletin gives no value; h referenced to 0 °F as in the bulletin'), ('valid_range', 'T_K 300.15 633.15')],
    ['T_K', 'rho', 'cp', 'k', 'mu', 'pv', 'h'], ['K', 'kg/m3', 'J/(kg*K)', 'W/(m*K)', 'Pa*s', 'Pa', 'J/kg'], r))
Ti_ = np.arange(283.15, 423.15001, 1.0)
r = [(t, CP.PropsSI('V', 'T', t, 'P', 2e5, 'INCOMP::T66')) for t in Ti_]
files.append(write('t66_mu_incomp.csv', [
    ('source_id', 'CoolProp INCOMP::T66 fit (used below 149 °C as CALC-09; ±6 % vs SRC-03, flagged)'), ('generated_by', f'tools/make_tables.py (CoolProp {VER}, INCOMP::T66 at 2 bar)'),
    ('generated_on', TODAY), ('grid', 'T_K 283.15:1:423.15'), ('interpolation', 'ln mu linear in T'), ('validity', 'liquid T66 10–150 °C'), ('valid_range', 'T_K 283.15 423.15')],
    ['T_K', 'mu'], ['K', 'Pa*s'], r))

# ---------------------------------------------------------------- copy source CSVs
SRC_SET = []
for fn in sorted(os.listdir(os.path.join(PRJ, '02_data', 'processed'))):
    if fn.endswith('.csv'):
        shutil.copy2(os.path.join(PRJ, '02_data', 'processed', fn), os.path.join(SRC, fn)); SRC_SET.append(fn)

# ---------------------------------------------------------------- check values (stored for unit tests)
chk = []
for (t, p) in [(298.15, 101325.0), (423.15, 2319586.170199737), (483.15, 2319586.170199737), (413.15, 15e5), (453.15, 15e5)]:
    chk.append(('water', t, p, CP.PropsSI('D', 'T', t, 'P', p, 'Water'), CP.PropsSI('H', 'T', t, 'P', p, 'Water'), CP.PropsSI('S', 'T', t, 'P', p, 'Water')))
for (t, p) in [(298.15, 101325.0), (298.15, 2319586.17), (483.15, 4.5e5), (573.15, 1.0e5)]:
    chk.append(('n2', t, p, CP.PropsSI('D', 'T', t, 'P', p, 'Nitrogen'), CP.PropsSI('H', 'T', t, 'P', p, 'Nitrogen'), CP.PropsSI('S', 'T', t, 'P', p, 'Nitrogen')))
for t in [423.15, 483.15]:
    chk.append(('sat', t, CP.PropsSI('P', 'T', t, 'Q', 1, 'Water'), CP.PropsSI('D', 'T', t, 'Q', 1, 'Water'), CP.PropsSI('H', 'T', t, 'Q', 1, 'Water'), CP.PropsSI('S', 'T', t, 'Q', 1, 'Water')))
with open(os.path.join(ROOT, 'tests', 'fixtures', 'property_checkpoints.csv'), 'w', newline='') as f:
    f.write(f'# generated_by: tools/make_tables.py directly from CoolProp {VER} (not from the tables)\n')
    f.write('# columns for kind=sat: T_K, Psat (in P_Pa column), rho_v, h_v, s_v\n')
    f.write('kind,T_K,P_Pa,rho,h,s\nname,K,Pa,kg/m3,J/kg,J/(kg*K)\n')
    for c in chk: f.write(c[0] + ',' + ','.join('%.12g' % x for x in c[1:]) + '\n')

# ---------------------------------------------------------------- manifest
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
with open(os.path.join(ROOT, 'data', 'manifest.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['file', 'format', 'source_ids', 'generated_by', 'sha256', 'validity_min', 'validity_max', 'units_row', 'range_ok', 'notes'])
    for p in files:
        meta = {l[2:].split(':', 1)[0]: l[2:].split(':', 1)[1].strip() for l in open(p) if l.startswith('#')}
        lo, hi = meta['valid_range'].split()[1:]
        w.writerow(['data/tables/' + os.path.basename(p), 'wide', meta['source_id'], meta['generated_by'], sha(p), lo + ' K', hi + ' K', 1, 0, meta['validity']])
    for fn in SRC_SET:
        p = os.path.join(SRC, fn)
        ids = sorted({r['source_id'] for r in csv.DictReader(open(p)) if r['source_id']})
        w.writerow(['data/src/' + fn, 'long', ';'.join(ids), 'copied from 02_data/processed', sha(p), '', '', 0,
                    1 if fn in ('concrete_screening.csv', 'thermocline_filler.csv') else 0, ''])
print('tables', [os.path.basename(p) for p in files], 'src', SRC_SET)
