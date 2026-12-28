"""P17 acceptance check -> 00_admin/P17_acceptance_check.txt"""
import csv, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(R, *a)
A = open(P('05_matlab','docs','Software_Architecture.md')).read()
S = open(P('05_matlab','docs','Data_Schema.md')).read()
M = ['input_validation','property_models','material_balance','energy_balance','entropy_exergy','equipment_sizing','utilities_model','control_logic','economics','sensitivity_optimisation','validation_checks','reporting_plots','main']
out = []
def chk(n, ok, det): out.append(f"{'PASS' if ok else 'FAIL'}  {n}: {det}"); return ok
api = [m for m in M if re.search(r'### 7\.\d+ `[^`]*\b' + m + r'\(', A)]
stubs = [m for m in M if os.path.isfile(P('05_matlab','src',m+'.m'))]
hdr = [m for m in stubs if all(k in open(P('05_matlab','src',m+'.m')).read() for k in ['PURPOSE','UNITS','ASSUMPTIONS','DEPENDENCIES','ERROR HANDLING','TEST CASES'])]
chk('AC-1 All 13 modules specified with APIs', len(api)==13 and len(stubs)==13 and len(hdr)==13, f'API sections {len(api)}/13; stubs {len(stubs)}/13; headers complete {len(hdr)}/13')
keys = ["mfilename('fullpath')", 'energy025_project.json', 'Never use `genpath(root)`', 'ambiguousInput', 'notFound', 'Explicit path', 'Exact filename in configured directories', 'never overwrites', 'hash']
miss = [k for k in keys if k not in A]
schema = all(k in S for k in ['paths.json','bounds.csv','manifest.csv','source_id','units row'])
chk('AC-2 Launch and data-discovery rules specified', not miss and schema, f'missing phrases: {miss or "none"}; Data_Schema discovery/validation sections present: {schema}')
T = list(csv.DictReader(open(P('05_matlab','docs','Test_Matrix.csv'))))
rg = [t for t in T if t['Category'].startswith('regression')]; lt = [t for t in T if t['Category']=='limiting case']; ct = [t for t in T if t['Category'].startswith('control')]
LC = list(csv.DictReader(open(P('06_tests','Benchmark_Cases','Limiting_Cases.csv'))))
CT = list(csv.DictReader(open(P('06_tests','Control_Test_Cases.csv'))))
EO = list(csv.DictReader(open(P('06_tests','Benchmark_Cases','expected_outputs.csv'))))
nrg = sum(int(re.search(r'all (\d+)', t['Description']).group(1)) for t in rg)
chk('AC-3 Test plan mapped to benchmarks and control test cases', len(rg)==4 and nrg==len(EO) and len(lt)==len(LC) and len(ct)==len(CT), f'regression cases {len(rg)} covering {nrg}/{len(EO)} outputs; limiting {len(lt)}/{len(LC)}; control {len(ct)}/{len(CT)}')
gui = '## 9. GUI decision' in A and 'Recommendation:' in A and 'OI-64' in open(P('01_registers','Open_Issues.csv')).read()
chk('AC-4 GUI approach decision recorded', gui, 'Software_Architecture §9 comparison + recommendation; OI-64 gate item')
env = os.path.isfile(P('05_matlab','docs','Environment_Check.md'))
mm = list(csv.DictReader(open(P('05_matlab','docs','Module_Requirement_Map.csv'))))
chk('AC-5 Deliverables present', env and len(mm)==14 and os.path.isfile(P('00_admin','HANDOFF_P17.md')), f'Environment_Check {env}; Module_Requirement_Map rows {len(mm)} (13 modules + GUI); HANDOFF_P17.md present')
chk('AC-6 No tested MATLAB release claimed', 'No MATLAB release is claimed as tested' in A, 'Software_Architecture header statement')
res = '\n'.join(out); n = sum(l.startswith('PASS') for l in out)
txt = f"P17 acceptance check (tools/p17_accept.py, 2026-11-23)\n{res}\nRESULT: {n}/{len(out)} PASS\n"
open(P('00_admin','P17_acceptance_check.txt'),'w').write(txt); print(txt)
