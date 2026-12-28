"""Write 03_calcs/CALC-14_CAPEX_OPEX.xlsx (live formulas) from calc14_model definitions."""
import os, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter
import calc14_model as M

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'CALC-14_CAPEX_OPEX.xlsx')
F = 'Arial'
BLUE, BLACK, GREEN = Font(name=F, color='0000FF', size=10), Font(name=F, size=10), Font(name=F, color='008000', size=10)
BOLD = Font(name=F, bold=True, size=10)
TITLE = Font(name=F, bold=True, size=13)
HDR = PatternFill('solid', start_color='D9E1F2')
YEL = PatternFill('solid', start_color='FFFF00')
SUB = PatternFill('solid', start_color='F2F2F2')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
INR = '#,##0;(#,##0);"-"'
DEC = '#,##0.000;(#,##0.000);"-"'
D2 = '#,##0.00;(#,##0.00);"-"'
PCT = '0.0%;(0.0%);"-"'
WRAP = Alignment(wrap_text=True, vertical='top')
CASES = M.CASES
QCOL = {'Base': 'D', 'Alt-1': 'E', 'Alt-2': 'F'}     # Quantities columns
CCOL = {'Base': 'C', 'Alt-1': 'D', 'Alt-2': 'E'}     # CAPEX/OPEX/Metrics columns

wb = Workbook()

def header(ws, row, cols, widths=None):
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = BOLD; c.fill = HDR; c.alignment = WRAP; c.border = BOX
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

def title(ws, t, sub=None):
    ws['A1'] = t; ws['A1'].font = TITLE
    if sub:
        ws['A2'] = sub; ws['A2'].font = Font(name=F, italic=True, size=9)

# ---------------------------------------------------------------- Inputs
wsI = wb.active; wsI.title = 'Inputs'
title(wsI, 'Inputs — cost parameters (low-cost / base / high-cost)',
      'Blue = hardcoded input; yellow = scenario lever. Active value = CHOOSE(selector, low, base, high). Every value has a source or an [ASSUMED-ILLUSTRATIVE] label.')
wsI['A3'] = 'Global scenario'; wsI['A3'].font = BOLD
wsI['B3'] = '0 = use row selectors (column G); 1 = all low-cost; 2 = all base; 3 = all high-cost'
wsI['C3'] = 0; wsI['C3'].font = BLUE; wsI['C3'].fill = YEL
header(wsI, 5, ['ID', 'Parameter', 'Unit', 'Low-cost', 'Base', 'High-cost', 'Selector (1/2/3)', 'Active', 'Source / basis'],
       [10, 52, 16, 13, 13, 13, 10, 14, 90])
IREF = {}
for k, p in enumerate(M.P):
    r = 6 + k
    wsI.cell(r, 1, p[0]); wsI.cell(r, 2, p[1]).alignment = WRAP; wsI.cell(r, 3, p[2])
    for j, val in enumerate(p[3:6]):
        c = wsI.cell(r, 4 + j)
        if val is None:
            c.value = '=Crosscheck!$C$17'; c.font = GREEN
        else:
            c.value = val; c.font = BLUE
        c.number_format = '#,##0.0000' if (isinstance(val, float) and abs(val) < 10) or val is None else '#,##0.##'
    s = wsI.cell(r, 7, 2); s.font = BLUE; s.fill = YEL
    a = wsI.cell(r, 8, f'=CHOOSE(IF($C$3=0,G{r},$C$3),D{r},E{r},F{r})'); a.font = BLACK
    a.number_format = wsI.cell(r, 5).number_format
    wsI.cell(r, 9, p[6]).alignment = WRAP
    IREF[p[0]] = f'Inputs!$H${r}'
wsI.freeze_panes = 'A6'

# ---------------------------------------------------------------- Quantities
wsQ = wb.create_sheet('Quantities')
title(wsQ, 'Quantities — design quantities per case (from CALC-07…CALC-13)',
      'Values transcribed by calc14_build.py from the CALC JSON results; blue = hardcoded input.')
header(wsQ, 5, ['ID', 'Description', 'Unit', 'Base', 'Alt-1', 'Alt-2', 'Source'], [10, 58, 12, 14, 14, 14, 70])
QREF = {}
for k, q in enumerate(M.Q):
    r = 6 + k
    wsQ.cell(r, 1, q[0]); wsQ.cell(r, 2, q[1]).alignment = WRAP; wsQ.cell(r, 3, q[2])
    for j, c in enumerate(CASES):
        cell = wsQ.cell(r, 4 + j, q[3][j]); cell.font = BLUE; cell.number_format = DEC
    wsQ.cell(r, 7, q[4]).alignment = WRAP
    QREF[q[0]] = r
qr = lambda qid, c: f'Quantities!${QCOL[c]}${QREF[qid]}'
wsQ.freeze_panes = 'A6'

# ---------------------------------------------------------------- Correlations
wsC = wb.create_sheet('Correlations')
title(wsC, 'Purchased-equipment cost correlations  Ce = a + b·S^n  (USD, US Gulf Coast, January 2010, CEPCI 532.9)',
      'SRC-64 Towler & Sinnott, Chemical Engineering Design 2nd ed., Table 7.2 (carbon steel unless stated). Outside [S_min, S_max] the correlation is extrapolated and flagged.')
header(wsC, 5, ['Correlation', 'a', 'b', 'n', 'S unit', 'S min', 'S max', 'Source'], [30, 12, 12, 8, 12, 10, 10, 60])
CROW = {}
for k, (nm, (a, b, n, u, lo, hi)) in enumerate(M.CORR.items()):
    r = 6 + k
    for j, v in enumerate([nm, a, b, n, u, lo, hi, 'SRC-64 Table 7.2']):
        c = wsC.cell(r, 1 + j, v); c.font = BLUE if j in (1, 2, 3, 5, 6) else BLACK
    CROW[nm] = r

# ---------------------------------------------------------------- Crosscheck
wsX = wb.create_sheet('Crosscheck')
title(wsX, 'Crosscheck — Indian bottom-up cost of one TK-101 vessel vs Towler correlation (location-factor calibration)',
      'Purpose: test the 2003 India location factor (1.02) against 2026 Indian market rates for the dominant cost item. Result feeds the LOW case of LF.')
header(wsX, 5, ['ID', 'Item', 'Value', 'Unit', 'Source'], [10, 70, 16, 10, 50])
XR = {}
for k, x in enumerate(M.XC):
    r = 6 + k
    wsX.cell(r, 1, x[0]); wsX.cell(r, 2, x[1]); c = wsX.cell(r, 3, x[3]); c.font = BLUE; c.number_format = D2
    wsX.cell(r, 4, x[2]); wsX.cell(r, 5, x[4]); XR[x[0]] = f'$C${r}'
r = 15
wsX.cell(r, 1, 'INDIA'); wsX.cell(r, 2, 'Indian bottom-up vessel cost = [shell×plate×wastage + heads×ends + (shell+heads)×fab×PVF] × OH')
wsX.cell(r, 3, f"=({XR['SHELL']}*{XR['PLATE']}*{XR['WAST']}+{XR['HEADS']}*{XR['ENDS']}+({XR['SHELL']}+{XR['HEADS']})*{XR['FAB']}*{XR['PVF']})*{XR['OH']}").number_format = INR
wsX.cell(r, 4, 'INR')
cr = CROW['PV vertical CS']
wsX.cell(16, 1, 'TOWLER'); wsX.cell(16, 2, 'Correlation cost of the same vessel at LF = 1 (CEPCI-escalated, converted at FX)')
wsX.cell(16, 3, f"=(Correlations!$B${cr}+Correlations!$C${cr}*({XR['SHELL']}+{XR['HEADS']})^Correlations!$D${cr})*{IREF['CEPCI26']}/{IREF['CEPCI10']}*{IREF['FX']}").number_format = INR
wsX.cell(16, 4, 'INR')
wsX.cell(17, 1, 'LF_CAL'); wsX.cell(17, 2, 'Market-calibrated location factor = INDIA / TOWLER  (used as LOW case of LF)')
wsX.cell(17, 3, '=C15/C16').number_format = '0.000'
wsX.cell(18, 1, 'INR/kg'); wsX.cell(18, 2, 'Indian bottom-up specific cost'); wsX.cell(18, 3, f"=C15/({XR['SHELL']}+{XR['HEADS']})").number_format = INR
wsX.cell(19, 1, 'Note'); wsX.cell(19, 2, 'Calibrated on one item (heavy CS pressure vessel) and applied to all correlated equipment in the low case — a simplification recorded as DR-69.')
for rr in (15, 16, 17): wsX.cell(rr, 2).font = BOLD

# ---------------------------------------------------------------- Equipment
wsE = wb.create_sheet('Equipment')
title(wsE, 'Equipment — purchased cost by correlation (or lump sum) and conversion to INR 2026, India',
      'Cost (INR) = Count × (a + b·S^n) × factor × CEPCI_2026/CEPCI_2010 × LF × FX.  Lump sums are [ASSUMED-ILLUSTRATIVE] inputs (no vendor data, SR-2).')
header(wsE, 5, ['Case', 'Item', 'Correlation', 'a', 'b', 'n', 'Size S', 'S unit', 'S min', 'S max', 'In range?', 'Count', 'Factor',
                'Class', 'Ce (USD, 2010 USGC)', 'Cost (INR 2026, India)', 'Note'],
       [8, 30, 24, 9, 8, 6, 11, 9, 8, 9, 13, 7, 8, 9, 15, 17, 50])
conv = f"*{IREF['CEPCI26']}/{IREF['CEPCI10']}*{IREF['LF']}*{IREF['FX']}"
for k, e in enumerate(M.EQ):
    r = 6 + k
    case, item, corr, sid, cnt, fac, cls, lump, note = e
    wsE.cell(r, 1, case); wsE.cell(r, 2, item); wsE.cell(r, 3, corr); wsE.cell(r, 14, cls); wsE.cell(r, 17, note)
    cntv = cnt if isinstance(cnt, (int, float)) else f'={qr(cnt, case)}'
    facv = fac if isinstance(fac, (int, float)) else f'={IREF[fac]}'
    c = wsE.cell(r, 12, cntv); c.font = BLUE if isinstance(cnt, (int, float)) else GREEN
    c = wsE.cell(r, 13, facv); c.font = BLUE if isinstance(fac, (int, float)) else GREEN; c.number_format = '0.00'
    if corr == 'LUMP':
        for col in (4, 5, 6, 7, 9, 10): wsE.cell(r, col, 'n/a')
        wsE.cell(r, 11, 'lump')
        wsE.cell(r, 16, f'=L{r}*M{r}*{IREF[lump]}').number_format = INR
    else:
        cr = CROW[corr]
        for col, src in zip((4, 5, 6, 8, 9, 10), ('B', 'C', 'D', 'E', 'F', 'G')):
            cc = wsE.cell(r, col, f'=Correlations!${src}${cr}'); cc.font = GREEN
        g = wsE.cell(r, 7, f'={qr(sid, case)}'); g.font = GREEN; g.number_format = D2
        wsE.cell(r, 11, f'=IF(AND(G{r}>=I{r},G{r}<=J{r}),"yes","OUT OF RANGE")')
        wsE.cell(r, 15, f'=L{r}*(D{r}+E{r}*G{r}^F{r})*M{r}').number_format = INR
        wsE.cell(r, 16, f'=O{r}{conv}').number_format = INR
NE = 6 + len(M.EQ) - 1
wsE.freeze_panes = 'C6'

# ---------------------------------------------------------------- CAPEX
wsK = wb.create_sheet('CAPEX')
title(wsK, 'CAPEX — fixed capital investment by assignment §16 line (INR, 2026, India)',
      'Hybrid method: Towler factors on equipment where they apply; bottom-up for piping, valves, I&C, insulation, foundations and media (see Basis). Screening estimate — NOT a vendor quotation.')
header(wsK, 4, ['ID', 'Cost line (assignment §16)', 'Base', 'Alt-1', 'Alt-2', 'Basis / source'], [8, 58, 17, 17, 17, 90])
KR = {}
def qx(qid, col):  # quantity ref for CAPEX column
    case = {v: k for k, v in CCOL.items()}[col]
    return qr(qid, case)
I = IREF
CAP = [
 ('C1', 'Storage vessels / modules, purchased', lambda c: f'=SUMIFS(Equipment!$P$6:$P${NE},Equipment!$A$6:$A${NE},{c}$4,Equipment!$N$6:$N${NE},"Storage")', 'Equipment sheet, class Storage (SRC-64 correlations × CEPCI × LF × FX)'),
 ('C2', 'Process equipment (pumps, motors, HX, small vessels, packages), purchased', lambda c: f'=SUMIFS(Equipment!$P$6:$P${NE},Equipment!$A$6:$A${NE},{c}$4,Equipment!$N$6:$N${NE},"Process")', 'Equipment sheet, class Process'),
 ('C3', 'Installation — equipment erection', lambda c: f"={I['FER']}*({c}{{C1}}+{c}{{C2}})", 'f_er × all equipment (SRC-64 Table 7.5)'),
 ('C4', 'Electrical systems (incl. MCC, VFD, cabling)', lambda c: f"={I['FEL']}*{c}{{C2}}", 'f_el × process equipment (SRC-64)'),
 ('C5', 'Civil — process-equipment foundations', lambda c: f"={I['FC']}*{c}{{C2}}", 'f_c × process equipment (SRC-64)'),
 ('C6', 'Structures and buildings', lambda c: f"={I['FS']}*{c}{{C2}}", 'f_s × process equipment (SRC-64)'),
 ('C7', 'Storage foundations (RCC + insulating layer + cooling ducts)', lambda c: f"={qx('VRCC',c)}*({I['CONC']}+{I['REBARQ']}*{I['REBAR']}+{I['FORM']})+{qx('VFINS',c)}*{I['FDNINS']}", 'Bottom-up (replaces f_c on storage items): concrete SRC-69, rebar SRC-68, formwork/insulating layer [ASSUMED]'),
 ('C8', 'Piping (pipe, fittings, supports, fabrication, erection)', lambda c: f"=({qx('L2',c)}*{qx('W2',c)}+{qx('L3',c)}*{qx('W3',c)}+{qx('L4',c)}*{qx('W4',c)}+{qx('L5',c)}*{qx('W5',c)})*{I['PIPE']}*{I['PIPEM']}", 'Bottom-up: Line_List lengths × Sch 40 mass × ₹/kg × installed multiplier (replaces f_p, which on storage vessels would be unrealistic)'),
 ('C9', 'Valves (actuated, control, relief, check)', lambda c: f"=({qx('NXV',c)}*{I['XV']}+{qx('NCV',c)}*{I['CV']}+{qx('NPSV',c)}*{I['PSV']}+{qx('NNRV',c)}*{I['NRV']})*(1+{qx('OILSVC',c)}*({I['OILV']}-1))", 'Counts from VLV/PSV datasheets × unit costs [ASSUMED]; fire-safe premium for oil'),
 ('C10', 'Instrumentation and control (field + PLC/HMI)', lambda c: f"={qx('NINST',c)}*{I['INST']}+{I['PLC']}", 'Instrument_Index tag count × ₹/tag + PLC lump [ASSUMED] (replaces f_i)'),
 ('C11', 'Insulation (mineral wool + Al cladding, vessels and lines)', lambda c: f"={qx('VINS',c)}*{I['INSMAT']}+{qx('AINS',c)}*{I['INSCLAD']}", 'CALC-13 volumes × SRC-70 rates (replaces f_l and A-081)'),
 ('C12', 'Heat tracing', lambda c: f"={qx('LHT',c)}*{I['HT']}", 'Traced length × ₹/m [ASSUMED]'),
 ('C13', 'Storage medium and filler inventory (first fill)', lambda c: f"={qx('MWAT',c)}*{I['DMW']}+{qx('MOIL',c)}*1000/{I['RHOT66']}*{I['T66L']}+{qx('MQZ',c)}*{I['QZ']}*{I['QZF']}+{qx('MSAND',c)}*{I['SAND']}+{qx('VCONC',c)}*({I['CONC']}*{I['CONCHT']}+{I['CONCPL']})", 'Water (DM), T66 SRC-67, quartzite/sand SRC-68, concrete SRC-69 × HT premium + placing'),
 ('C14', 'DIRECT COST (sum C1…C13)', lambda c: f'=SUM({c}{{C1}}:{c}{{C13}})', 'Sum'),
 ('C15', 'Offsites (tie-ins, utilities connections, roads)', lambda c: f"={I['OS']}*{c}{{C14}}", 'OS × direct (SRC-64 0.3 greenfield; base 0.1 brownfield)'),
 ('C16', 'Design and engineering', lambda c: f"={I['DE']}*({c}{{C14}}-{c}{{C13}}+{c}{{C15}})", 'D&E × (direct excl. media + offsites) (SRC-64)'),
 ('C17', 'Contingency', lambda c: f"={I['X']}*({c}{{C14}}+{c}{{C15}})", 'X × (direct + offsites) (SRC-64)'),
 ('C18', 'Commissioning and start-up (incl. first fill / first heat-up)', lambda c: f"={I['COMM']}*{c}{{C14}}+{qx('HEATUP',c)}*1000*{I['CHEAT']}", 'COMM × direct + first heat-up MWh × value of heat (0 in base); no melting step in any case'),
 ('FCI', 'FIXED CAPITAL INVESTMENT (C14…C18)', lambda c: f'={c}{{C14}}+{c}{{C15}}+{c}{{C16}}+{c}{{C17}}+{c}{{C18}}', 'Excludes land, solar field, heat-source plant, user plant, taxes/duties, owner costs, working capital, IDC'),
 ('FCICR', 'FCI (INR crore)', lambda c: f'={c}{{FCI}}/1E7', '1 crore = 10⁷ INR'),
 ('FCIUSD', 'FCI (USD million)', lambda c: f"={c}{{FCI}}/{I['FX']}/1E6", 'at FX'),
 ('FCILO', 'Accuracy range — low (INR crore)', lambda c: f"={c}{{FCICR}}*(1+{I['ACCL']})", 'AACE 18R-97 Class 4 (SRC-66)'),
 ('FCIHI', 'Accuracy range — high (INR crore)', lambda c: f"={c}{{FCICR}}*(1+{I['ACCH']})", 'AACE 18R-97 Class 4 (SRC-66)'),
 ('SPU', 'Specific CAPEX per usable capacity (INR/kWh_th)', lambda c: f"={c}{{FCI}}/({qx('EUSE',c)}*1000)", 'E_use = 16.0 MWh_th (CALC-10)'),
 ('SPN', 'Specific CAPEX per nominal capacity (INR/kWh_th)', lambda c: f"={c}{{FCI}}/({qx('ENOM',c)}*1000)", 'E_nom (CALC-07)'),
 ('SPUSD', 'Specific CAPEX per usable capacity (USD/kWh_th)', lambda c: f"={c}{{SPU}}/{I['FX']}", 'at FX'),
 ('MEDSH', 'Share of FCI: storage medium inventory', lambda c: f'={c}{{C13}}/{c}{{FCI}}', ''),
]
for k, (cid, name, fn, basis) in enumerate(CAP):
    KR[cid] = 5 + k
for k, (cid, name, fn, basis) in enumerate(CAP):
    r = KR[cid]
    wsK.cell(r, 1, cid); wsK.cell(r, 2, name).alignment = WRAP; wsK.cell(r, 6, basis).alignment = WRAP
    for c in CASES:
        col = CCOL[c]
        wsK[f'{col}4'] = c
        f = fn(col).replace('{{', '{').replace('}}', '}')
        f = f.format(**{k2: v for k2, v in KR.items()})
        cell = wsK[f'{col}{r}']; cell.value = f
        cell.number_format = PCT if cid == 'MEDSH' else (D2 if cid in ('FCICR', 'FCIUSD', 'FCILO', 'FCIHI', 'SPUSD') else INR)
    if cid in ('C14', 'FCI'):
        for col in 'ABCDEF': wsK[f'{col}{r}'].font = BOLD; wsK[f'{col}{r}'].fill = SUB
for c in CASES: wsK[f'{CCOL[c]}4'].font = BOLD; wsK[f'{CCOL[c]}4'].fill = HDR
wsK.freeze_panes = 'C5'

# ---------------------------------------------------------------- OPEX
wsO = wb.create_sheet('OPEX')
title(wsO, 'OPEX — annual operating cost by assignment §17 line (INR/yr, 2026)',
      'Variable costs scale with operation; fixed costs do not. By-product credit = 0 (see row BYP).')
header(wsO, 4, ['ID', 'Cost line (assignment §17)', 'Base', 'Alt-1', 'Alt-2', 'Basis / source'], [8, 58, 17, 17, 17, 90])
OR_ = {}
FCIR = lambda c: f"CAPEX!{c}${KR['FCI']}"
OPX = [
 ('HV', 'VARIABLE COSTS', None, ''),
 ('V1', 'Electricity — energy (pumps, N₂, IA, controls, fans, make-up)', lambda c: f"={qx('ELMWH',c)}*1000*{I['ELEC']}", 'CALC-13 MWh × tariff (SRC-23)'),
 ('V2', 'Electricity — heat tracing', lambda c: f"={qx('HTMWH',c)}*1000*{I['ELEC']}", 'CALC-13 MWh × tariff'),
 ('V3', 'Electricity — demand charge on added load', lambda c: f"={qx('PEAK',c)}/{I['PF']}*{I['DEMAND']}*12", 'Coincident peak kW / PF × ₹/kVA/month × 12 (SRC-23)'),
 ('V4', 'Demineralised water', lambda c: f"={qx('DM',c)}*{I['DMW']}", 'CALC-13 × DM price'),
 ('V5', 'Cooling water', lambda c: f"={qx('CW',c)}*{I['CWP']}", 'CALC-13'),
 ('V6', 'Consumables — water-conditioning chemicals', lambda c: f"={qx('CHEMQ',c)}*{I['CHEM']}", 'CALC-13 A-141'),
 ('V7', 'Storage medium make-up / degradation replacement', lambda c: f"={qx('OILMU',c)}*1000/{I['RHOT66']}*{I['T66L']}", 'CALC-13 oil make-up × T66 price'),
 ('V8', 'Waste treatment (hazardous, non-hazardous, wastewater)', lambda c: f"=({qx('SPENT',c)}+{qx('HAZSOL',c)})*{I['HAZ']}+{qx('NHSOL',c)}*{I['NONHAZ']}+{qx('WW',c)}*{I['ETP']}", 'CALC-13 Table 5.3 × rates'),
 ('V9', 'Charged heat (C_feed)', lambda c: f"={qx('ECH',c)}*{qx('NCYC',c)}*1000*{I['CHEAT']}", 'E_ch × cycles × value of heat (0 in base, OI-11)'),
 ('VAR', 'TOTAL VARIABLE', lambda c: f'=SUM({c}{{V1}}:{c}{{V9}})', ''),
 ('HF', 'FIXED COSTS', None, ''),
 ('F1', 'Operating labour', lambda c: f"={I['FTE']}*{I['WAGE']}", 'FTE × loaded cost [ASSUMED]'),
 ('F2', 'Supervision and overhead', lambda c: f"={I['OVH']}*{c}{{F1}}", '[ASSUMED]'),
 ('F3', 'Maintenance', lambda c: f"={I['MAINT']}*{FCIR(c)}", '% of FCI (SRC-72)'),
 ('F4', 'Insurance', lambda c: f"={I['INSUR']}*{FCIR(c)}", '% of FCI (SRC-72)'),
 ('F5', 'Inspection (statutory/periodic) incl. re-heat of inspection refill', lambda c: f"={qx('NINSP',c)}*{I['INSPV']}+{qx('INSPHEAT',c)}*1000*{I['CHEAT']}", '[ASSUMED]'),
 ('F6', 'Quality testing (water chemistry / oil analysis)', lambda c: f"={qx('NQTW',c)}*{I['QTW']}+{qx('NQTO',c)}*{I['QTO']}", 'Samples/yr × ₹/sample [ASSUMED]; oil programme per HZ-08'),
 ('FIX', 'TOTAL FIXED', lambda c: f'=SUM({c}{{F1}}:{c}{{F6}})', ''),
 ('PACK', 'Packaging', lambda c: '=0', 'NOT APPLICABLE (TI-55): no product is packaged; heat is delivered by pipe'),
 ('BYP', 'By-product credit', lambda c: '=0', 'Zero: no saleable product; recovered vent heat (E-701) is already in the energy balance; used T66 sold to recyclers taken at zero (conservative)'),
 ('OPEX', 'TOTAL OPEX (VAR + FIX − BYP)', lambda c: f'={c}{{VAR}}+{c}{{FIX}}-{c}{{BYP}}', ''),
 ('MEMO', 'Memo (excluded from OPEX): downtime cost = backup heat for unavailable storage', lambda c: f"={qx('EUSE',c)}*{qx('NCYC',c)}*(1-{I['AVAIL']})*1000*{I['BACKUP']}", 'Borne by user plant; excluded to avoid double counting because LCOH uses available delivered heat'),
]
for k, x in enumerate(OPX): OR_[x[0]] = 5 + k
for k, (oid, name, fn, basis) in enumerate(OPX):
    r = OR_[oid]
    wsO.cell(r, 1, oid); wsO.cell(r, 2, name).alignment = WRAP; wsO.cell(r, 6, basis).alignment = WRAP
    if fn is None:
        wsO.cell(r, 2).font = BOLD; continue
    for c in CASES:
        col = CCOL[c]; wsO[f'{col}4'] = c
        f = fn(col).replace('{{', '{').replace('}}', '}').format(**OR_)
        wsO[f'{col}{r}'] = f; wsO[f'{col}{r}'].number_format = INR
    if oid in ('VAR', 'FIX', 'OPEX'):
        for col in 'ABCDEF': wsO[f'{col}{r}'].font = BOLD; wsO[f'{col}{r}'].fill = SUB
for c in CASES: wsO[f'{CCOL[c]}4'].font = BOLD; wsO[f'{CCOL[c]}4'].fill = HDR
wsO.freeze_panes = 'C5'

# ---------------------------------------------------------------- Metrics
wsM = wb.create_sheet('Metrics')
title(wsM, 'Metrics — specific CAPEX, annualised cost and levelised cost of delivered heat (LCOH)',
      'LCOH = (FCI × CRF + OPEX) / heat delivered by storage. Storage-only cost adder: the solar field and heat source are outside the boundary.')
header(wsM, 4, ['ID', 'Metric', 'Base', 'Alt-1', 'Alt-2', 'Basis'], [8, 58, 17, 17, 17, 80])
MR = {}
MET = [
 ('CRF', 'Capital recovery factor', lambda c: f"={I['DISC']}*(1+{I['DISC']})^{I['LIFE']}/((1+{I['DISC']})^{I['LIFE']}-1)", 'CRF = i(1+i)^n/[(1+i)^n − 1] (EQ-C03)', DEC),
 ('ACC', 'Annual capital charge (INR/yr)', lambda c: f"=CAPEX!{c}${KR['FCI']}*{c}{{CRF}}", 'FCI × CRF', INR),
 ('OPX', 'OPEX (INR/yr)', lambda c: f"=OPEX!{c}${OR_['OPEX']}", 'OPEX sheet', INR),
 ('TAC', 'Total annualised cost (INR/yr)', lambda c: f'={c}{{ACC}}+{c}{{OPX}}', '', INR),
 ('DEL', 'Heat delivered by storage (MWh_th/yr)', lambda c: f"={qx('EUSE',c)}*{qx('NCYC',c)}*{I['AVAIL']}", 'E_use × cycles × availability', D2),
 ('LCOH', 'LCOH (INR/kWh_th)', lambda c: f'={c}{{TAC}}/({c}{{DEL}}*1000)', 'EQ-C04', DEC),
 ('LCOHU', 'LCOH (USD/MWh_th)', lambda c: f"={c}{{LCOH}}*1000/{I['FX']}", 'at FX', D2),
 ('CAPSH', 'Capital share of LCOH', lambda c: f'={c}{{ACC}}/{c}{{TAC}}', '', PCT),
 ('SPU', 'Specific CAPEX (INR/kWh_th usable)', lambda c: f"=CAPEX!{c}${KR['SPU']}", 'CAPEX sheet', INR),
 ('SPUSD', 'Specific CAPEX (USD/kWh_th usable)', lambda c: f"=CAPEX!{c}${KR['SPUSD']}", 'CAPEX sheet', D2),
 ('RANK', 'Rank by LCOH (1 = lowest)', lambda c: f'=RANK({c}{{LCOH}},$C${{LCOH}}:$E${{LCOH}},1)', 'Ranking changes with LF — see Tornado', '0'),
 ('LFA', 'Location factor in use', lambda c: f"={I['LF']}", 'Inputs LF', '0.000'),
]
for k, x in enumerate(MET): MR[x[0]] = 5 + k
for k, (mid, name, fn, basis, fmt) in enumerate(MET):
    r = MR[mid]
    wsM.cell(r, 1, mid); wsM.cell(r, 2, name); wsM.cell(r, 6, basis).alignment = WRAP
    for c in CASES:
        col = CCOL[c]; wsM[f'{col}4'] = c
        wsM[f'{col}{r}'] = fn(col).replace('{{', '{').replace('}}', '}').format(**MR); wsM[f'{col}{r}'].number_format = fmt
    if mid in ('LCOH', 'TAC'):
        for col in 'ABCDEF': wsM[f'{col}{r}'].font = BOLD; wsM[f'{col}{r}'].fill = SUB
for c in CASES: wsM[f'{CCOL[c]}4'].font = BOLD; wsM[f'{CCOL[c]}4'].fill = HDR

# ---------------------------------------------------------------- Tornado (static, from calc14_model.py)
wsT = wb.create_sheet('Tornado')
title(wsT, 'Uncertainty — one-at-a-time low/high swings on LCOH and FCI (static values from calc14_model.py)',
      'Reproduce any row live: set that row\'s selector on Inputs to 1 or 3 (others 2). Values here are recorded outputs of calc14_model.compute(), which implements the same equations (checked against this workbook).')
header(wsT, 4, ['Driver ID', 'Parameter', 'Low-cost value', 'High-cost value', 'Base LCOH low', 'Base LCOH high', 'Alt-1 LCOH low',
                'Alt-1 LCOH high', 'Alt-2 LCOH low', 'Alt-2 LCOH high', 'Max |ΔLCOH| (INR/kWh)', 'Base FCI low (Cr)', 'Base FCI high (Cr)',
                'Alt-1 FCI low (Cr)', 'Alt-1 FCI high (Cr)', 'Alt-2 FCI low (Cr)', 'Alt-2 FCI high (Cr)'],
       [10, 46, 12, 12, 11, 11, 11, 11, 11, 11, 13, 11, 11, 11, 11, 11, 11])
R0 = M.compute()
rows = []
for d in M.TORNADO:
    lo, hi = M.compute({d: 0}), M.compute({d: 2})
    p = M.P[M.PIDX[d]]
    lov = lo['Base']['LF'] if d == 'LF' else p[3]
    sw = max(abs(hi[c]['LCOH'] - lo[c]['LCOH']) for c in CASES)
    rows.append((sw, d, p[1], lov, p[5], lo, hi))
rows.sort(key=lambda x: -x[0])
for k, (sw, d, nm, lov, hiv, lo, hi) in enumerate(rows):
    r = 5 + k
    vals = [d, nm, lov, hiv] + sum([[lo[c]['LCOH'], hi[c]['LCOH']] for c in CASES], []) + [sw] + sum([[lo[c]['FCI'] / 1e7, hi[c]['FCI'] / 1e7] for c in CASES], [])
    for j, v in enumerate(vals):
        cell = wsT.cell(r, 1 + j, v); cell.number_format = '0.000' if j >= 2 else 'General'
rS = 5 + len(rows) + 2
wsT.cell(rS, 1, 'Full scenarios (all drivers together)').font = BOLD
header(wsT, rS + 1, ['Scenario', '', 'Base LCOH', 'Alt-1 LCOH', 'Alt-2 LCOH', 'Base FCI (Cr)', 'Alt-1 FCI (Cr)', 'Alt-2 FCI (Cr)', 'Rank (B/A1/A2)'])
FULL = {}
for j, (nm, s) in enumerate([('All low-cost', 0), ('Base', 1), ('All high-cost', 2), ('Base, LF market-calibrated', None)]):
    sel = {p[0]: s for p in M.P} if s is not None else {'LF': 0}
    R = M.compute(sel); FULL[nm] = R
    rk = sorted(CASES, key=lambda c: R[c]['LCOH'])
    vals = [nm, ''] + [R[c]['LCOH'] for c in CASES] + [R[c]['FCI'] / 1e7 for c in CASES] + ['/'.join(str(rk.index(c) + 1) for c in CASES)]
    for i, v in enumerate(vals):
        cell = wsT.cell(rS + 2 + j, 1 + i, v); cell.number_format = '0.000'
wsT.cell(rS + 7, 1, f'Generated {datetime.date(2026, 11, 21).isoformat()} by calc14_build.py (calc14_model.compute). Base-case model values: '
         + '; '.join(f"{c} LCOH {R0[c]['LCOH']:.3f} INR/kWh_th, FCI {R0[c]['FCI']/1e7:.2f} Cr" for c in CASES))

# ---------------------------------------------------------------- Sources
wsS = wb.create_sheet('Sources')
title(wsS, 'Sources used in this workbook (full entries in 01_registers/Source_Register.csv)')
header(wsS, 3, ['ID', 'Source', 'Used for', 'Status'], [9, 90, 50, 18])
SRC = [
 ('SRC-03', 'Solutia, Therminol 66 Technical Bulletin 7239146D (2004)', 'T66 density', 'OPENED (P05)'),
 ('SRC-22', 'FBIL reference rate, ₹94.1997/USD, 13 Nov 2026', 'FX', 'Snippet'),
 ('SRC-23', 'Mercom India: Rajasthan FY2026 tariff ₹6.50/kWh; demand ₹300/kVA/month (conflict ₹380)', 'Electricity', 'Partial'),
 ('SRC-24', 'Chemical Engineering: 2025 CEPCI annual average 1.6 % above 2024', 'CEPCI', 'Snippet'),
 ('SRC-64', 'Towler G., Sinnott R., Chemical Engineering Design, 2nd ed., Ch. 7 (Tables 7.2, 7.5, 7.6, 7.7; CEPCI Jan 2010 = 532.9) — third-party copy e-tarjome.com', 'Correlations, installation factors, OS/D&E/X, LF', 'OPENED (fetched)'),
 ('SRC-65', 'Chemical Engineering, Economic Indicators Sept 2024 (2023 annual 797.9; June 2024 798.8; 2024 "hovering around 800")', 'CEPCI', 'Snippet'),
 ('SRC-66', 'AACE International RP 18R-97 Table 1 (Class 4: L −15 to −30 %, H +20 to +50 %) — scribd copy', 'Estimate class', 'Snippet'),
 ('SRC-67', 'IndiaMart listings: Therminol 66 ₹650/L (Ravi Association) and ₹1,050/L (Royal Lubricants), 2026', 'T66 price', 'Snippet'),
 ('SRC-68', 'InfraLens price tracker: Jaipur aggregates (20 mm ₹1,298/t; M-sand ₹2,006/t), Delhi steel (TMT ₹62/kg; MS plate ₹69/kg), 2026', 'Filler, rebar, pipe anchor', 'Snippet'),
 ('SRC-69', 'Studio Matrx Material Price Pulse, June 2026: RMC M25 ₹5,200–7,000/m³; M30 +₹400–700', 'Concrete', 'Snippet'),
 ('SRC-70', 'IndiaMart: rockwool LRB ₹321/m² (50 mm, 100 kg/m³), ₹643/m² (75 mm, 150 kg/m³); insulation service ₹80/ft², ₹1,400/m²', 'Insulation', 'Snippet'),
 ('SRC-71', 'IndiaMart: SA-516 Gr 70 plate ₹67/kg, dished ends ₹110–120/kg (dishindia); MS heavy fabrication ₹78,000/t (Makson)', 'Crosscheck', 'Snippet'),
 ('SRC-72', 'PMC article PMC10448658, Table 3 (maintenance 2 % FCI; insurance 0.4 % FCI; local taxes 1 %)', 'Maintenance, insurance', 'Snippet'),
 ('SRC-73', 'WageIndicator: Rajasthan minimum wage, highly skilled ₹395/day (w.e.f. 1 Jan 2023)', 'Labour floor', 'Snippet'),
 ('SRC-74', 'McKinsey, India: the next chemicals manufacturing hub — water $0.6–0.8/m³', 'Water price anchor', 'Snippet'),
 ('SRC-75', 'CERC RE Tariff Regulations 2024 (discount at post-tax WACC); Powerline Aug 2026 (normative RoE 14 %)', 'Discount rate context', 'Snippet'),
]
for k, s in enumerate(SRC):
    for j, v in enumerate(s): wsS.cell(4 + k, 1 + j, v).alignment = WRAP

# ---------------------------------------------------------------- Basis (first sheet)
wsB = wb.create_sheet('Basis', 0)
title(wsB, 'ENERGY-025 — CALC-14 Screening CAPEX/OPEX Model (assignment §16–§17)',
      'PRELIMINARY ACADEMIC SCREENING ESTIMATE — NOT A VENDOR QUOTATION, NOT AN INVESTMENT-GRADE ESTIMATE (SR-1, SR-2)')
wsB.column_dimensions['A'].width = 34; wsB.column_dimensions['B'].width = 110
basis = [
 ('Currency', 'INR; USD shown at ₹94.1997/USD (FBIL, 13 Nov 2026, SRC-22)'),
 ('Estimate year', '2026. Correlations escalated from Jan 2010 (CEPCI 532.9) by CEPCI ratio to 812.8 (2025 annual = latest published, SRC-24/65)'),
 ('Location', 'Jodhpur, Rajasthan (India). Location factor base 1.02 (Towler Table 7.7, 2003 data); low case = market-calibrated factor (Crosscheck sheet)'),
 ('Method', 'Hybrid factored estimate: equipment by Towler correlations × installation factors (erection all equipment; electrical/civil/structures on process equipment); bottom-up for piping, valves, I&C, insulation, foundations, media'),
 ('Estimate class / accuracy', 'AACE 18R-97 Class 4 methodology (equipment-factored, study level); expected accuracy −30 % / +50 % (wide end of Class 4 range, SRC-66). Project definition is at the low end of Class 4, so Class 5 ranges (−20 to −50 % / +30 to +100 %) cannot be ruled out'),
 ('Exclusions', 'Land; solar field, receiver and heat-source plant; user process and backup boiler; GST, customs duties and other taxes (decision: excluded); owner\'s costs; financing/IDC; working capital; escalation beyond 2026; decommissioning'),
 ('Charged heat', 'Value of charged heat = 0 in base (storage adder only, OI-11); sensitivity to ₹4/kWh_th (A-080)'),
 ('Scenario control', 'Inputs!C3 global selector (0 = row selectors, 1 = low-cost, 2 = base, 3 = high-cost); each input row has its own selector in column G'),
 ('Colour legend', 'Blue = hardcoded input; black = formula; green = link to another sheet; yellow fill = scenario lever'),
 ('Hand-off', 'Structure (Inputs → Quantities → Equipment → CAPEX → OPEX → Metrics) is to be reproduced by economics.m; reference implementation calc14_model.py'),
]
for k, (a, b2) in enumerate(basis):
    wsB.cell(4 + k, 1, a).font = BOLD; wsB.cell(4 + k, 2, b2).alignment = WRAP
r = 16
wsB.cell(r, 1, 'Live summary').font = BOLD
for j, h in enumerate(['Metric', 'Base', 'Alt-1', 'Alt-2']):
    c = wsB.cell(r + 1, 1 + j if j == 0 else 2 + j, h)
# simple 4-column summary in A/C/D/E
wsB.cell(r + 1, 1, 'Metric').font = BOLD
for j, cs in enumerate(CASES):
    cc = wsB.cell(r + 1, 3 + j, cs); cc.font = BOLD; cc.fill = HDR
    wsB.column_dimensions[get_column_letter(3 + j)].width = 16
wsB.cell(r + 1, 2, '').fill = HDR
summ = [('FCI (INR crore)', 'CAPEX', KR['FCICR'], D2), ('FCI accuracy low (INR crore)', 'CAPEX', KR['FCILO'], D2),
        ('FCI accuracy high (INR crore)', 'CAPEX', KR['FCIHI'], D2), ('Specific CAPEX (INR/kWh_th usable)', 'CAPEX', KR['SPU'], INR),
        ('OPEX (INR lakh/yr)', 'OPEX', OR_['OPEX'], D2), ('LCOH (INR/kWh_th)', 'Metrics', MR['LCOH'], DEC),
        ('Rank by LCOH', 'Metrics', MR['RANK'], '0'), ('Location factor in use', 'Metrics', MR['LFA'], '0.000')]
for k, (nm, sh, rr, fmt) in enumerate(summ):
    wsB.cell(r + 2 + k, 1, nm)
    for j, cs in enumerate(CASES):
        col = CCOL[cs]
        f = f'={sh}!{col}{rr}' + ('/1E5' if nm.startswith('OPEX') else '')
        cc = wsB.cell(r + 2 + k, 3 + j, f); cc.font = GREEN; cc.number_format = fmt

for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if c.font is None or c.font.name != F:
                c.font = Font(name=F, size=c.font.size if c.font and c.font.size else 10, bold=c.font.bold if c.font else False,
                              italic=c.font.italic if c.font else False, color=c.font.color if c.font else None)
wb.save(OUT)
print('saved', OUT, {c: round(R0[c]['LCOH'], 4) for c in CASES})
