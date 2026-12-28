"""P18 acceptance check -> 00_admin/P18_acceptance_check.txt"""
import csv, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(R, *a)
RUN = sys.argv[1]
out = []
def chk(n, ok, d): out.append(f"{'PASS' if ok else 'FAIL'}  {n}: {d}")
M = ['input_validation', 'property_models', 'material_balance', 'energy_balance', 'entropy_exergy']
keys = ['PURPOSE', 'INPUTS', 'OUTPUTS', 'UNITS', 'ASSUMPTIONS', 'DEPENDENCIES', 'ERROR HANDLING', 'TEST CASES']
doc = {m: all(k in open(P('05_matlab', 'src', m + '.m')).read() for k in keys) for m in M}
helpers = [os.path.join(dp, f) for dp, _, fs in os.walk(P('05_matlab', 'src')) for f in fs if f.endswith('.m') and '+' in dp]
hdoc = all(open(h).read().lstrip().split('\n')[1].lstrip().startswith('%') for h in helpers)
chk('AC-1 All functions documented', all(doc.values()) and hdoc, f'5 modules with full P17 header: {sum(doc.values())}/5; {len(helpers)} package functions with help block: {hdoc}')
tests = [f for f in os.listdir(P('05_matlab', 'tests')) if f.startswith('test_')]
chk('AC-2 Tests written', all(t in tests for t in ['test_unit_io_units.m', 'test_unit_props.m', 'test_invalid_input.m', 'test_limiting.m', 'test_regression.m']),
    'unit, limiting, invalid-input and benchmark-comparison test files present: ' + ', '.join(sorted(tests)))
S = list(csv.DictReader(open(P('06_tests', 'logs', f'{RUN}_summary.csv'))))
reg = [r for c in 'ABCD' for r in csv.DictReader(open(P('06_tests', 'logs', f'{RUN}_regression_{c}.csv')))]
okS = all(s['Status'] == 'PASS' for s in S); okR = all(r['Status'] == 'PASS' for r in reg)
plat = {s['Platform'] for s in S}
chk('AC-3 Results match benchmarks within tolerance, with evidence', okS and okR and len(reg) == 70 and os.path.exists(P('06_tests', 'logs', f'P18_console_{RUN}.log')),
    f'{sum(s["Status"]=="PASS" for s in S)}/{len(S)} tests PASS; {sum(r["Status"]=="PASS" for r in reg)}/{len(reg)} benchmark rows PASS; platform {plat}; logs in 06_tests/logs; MATLAB NOT RUN (stated)')
rtm = {r['Requirement ID']: r for r in csv.DictReader(open(P('01_registers', 'RTM.csv')))}
ok4 = all(rtm[k]['Status'] == 'IN PROGRESS' and RUN in rtm[k]['Evidence'] for k in ['A§20.1', 'A§20.2', 'A§20.3', 'A§20.4', 'A§20.5'])
chk('AC-4 RTM updated', ok4, 'A§20.1–20.5 IN PROGRESS with run evidence (PASS deferred to the MATLAB run / P22)')
cmp_ = os.path.exists(P('06_tests', 'P18_Manual_vs_MATLAB.md')) and os.path.exists(P('00_admin', 'HANDOFF_P18.md'))
chk('AC-5 Deliverables present', cmp_, 'manual-vs-MATLAB comparison table, HANDOFF_P18.md')
code = ''.join(open(h).read() for h in helpers + [P('05_matlab', 'src', m + '.m') for m in M])
claims = re.findall(r'(?i)tested (in|under) MATLAB R20|MATLAB R20\d\d[ab] (PASS|verified)', code + open(P('00_admin', 'HANDOFF_P18.md')).read())
chk('AC-6 No MATLAB execution claimed (SR-1)', not claims, 'no claim of a tested MATLAB release in code or handoff')
txt = f"P18 acceptance check (tools/p18_accept.py, 2026-11-23)\n" + '\n'.join(out) + f"\nRESULT: {sum(l.startswith('PASS') for l in out)}/{len(out)} PASS\n"
open(P('00_admin', 'P18_acceptance_check.txt'), 'w').write(txt); print(txt)
