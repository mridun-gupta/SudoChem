"""Single pipe-length basis (P16 INC-04). Line_List.csv gives the length of ONE branch; 'Flow share' < 1 on the
charge/discharge lines means n = 1/share identical parallel branches (base L-102/L-103: one per vessel, n = 4).
R-401 is the min-flow recirculation line: its 'Flow share' (0.30) is the recirculated flow fraction, not a branch
count, so n = 1.
  physical(case)            — all lines incl. R-401 (material quantity, insulation, tracing)
  heat_loss_lines(case)     — excl. R-401 (CALC-10 cycle model: R-401 carries no flow in normal operation, A-168)
"""
import csv, os
from collections import defaultdict
LL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Line_List.csv')

def lines(case):
    out = []
    for r in csv.DictReader(open(LL_FILE)):
        if r['Case'] != case: continue
        sh = float(r['Flow share'])
        n = 1 if r['Line tag'] == 'R-401' else (round(1 / sh) if sh < 1 else 1)
        out.append(dict(tag=r['Line tag'], nps=r['NPS (Sch 40)'], L=float(r['Length m']), n=n, fluid=r['Fluid']))
    return out

def physical(case, include_r401=True):
    return sum(l['L'] * l['n'] for l in lines(case) if include_r401 or l['tag'] != 'R-401')

def by_nps(case, include_r401=True):
    d = defaultdict(float)
    for l in lines(case):
        if include_r401 or l['tag'] != 'R-401': d[l['nps']] += l['L'] * l['n']
    return dict(d)

if __name__ == '__main__':
    for c in ['Base', 'Alt-1', 'Alt-2']:
        print(c, physical(c), physical(c, False), by_nps(c))
