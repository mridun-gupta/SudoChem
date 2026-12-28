"""ENERGY-025 P19 — extend config/benchmark_map.csv with the equipment_sizing / utilities_model / economics rows.
The P18 rows are kept unchanged; every remaining expected_outputs.csv row gets a results path in the P19 chain
result (res = struct(sz, eb, mb, ex, ut, ec)) and a multiplicative conversion SI -> expected unit.
Rows whose results field does not exist are reported (none expected)."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(HERE); ROOT = os.path.dirname(M)
EXP = list(csv.DictReader(open(os.path.join(ROOT, '06_tests', 'Benchmark_Cases', 'expected_outputs.csv'))))
MAP = os.path.join(M, 'config', 'benchmark_map.csv')
old = list(csv.DictReader(open(MAP)))
old = [r for r in old if r['note'].startswith('P18')]
have = {r['ID'] for r in old}
V = {  # vessel rows: key -> (path, SI unit, conv)
 'N': ('sz.vessel.N', '1', 1), 'D': ('sz.vessel.D', 'm', 1), 'L_shell': ('sz.vessel.L_shell', 'm', 1), 'H': ('sz.vessel.H', 'm', 1),
 'V_each': ('sz.vessel.V_each', 'm3', 1), 'V_gross': ('sz.vessel.V_gross', 'm3', 1), 't_shell_mm': ('sz.vessel.t_shell', 'm', 1e3),
 'M_tot_t': ('sz.vessel.M_tot', 'kg', 1e-3), 'M_act_t': ('sz.vessel.M_act', 'kg', 1e-3), 'p_op_bar': ('sz.vessel.p_op', 'Pa', 1e-5),
 'dV': ('sz.vessel.dV', 'm3', 1), 'phi_min': ('sz.vessel.phi_min', '1', 1), 'steel_t': ('sz.vessel.steel', 'kg', 1e-3),
 'H_bed': ('sz.vessel.H_bed', 'm', 1), 'H_shell': ('sz.vessel.H_shell', 'm', 1), 'V_bed': ('sz.vessel.V_bed', 'm3', 1),
 'filler_t': ('sz.vessel.filler', 'kg', 1e-3), 'oil_t': ('sz.vessel.oil', 'kg', 1e-3), 'dV_oil': ('sz.vessel.dV_oil', 'm3', 1),
 'bearing_kPa': ('sz.vessel.bearing', 'Pa', 1e-3), 'e_v_kWh_m3': ('sz.vessel.e_v', 'J/m3', 1 / 3.6e6),
 'N_modules': ('sz.vessel.N_modules', '1', 1), 'V_module': ('sz.vessel.V_module', 'm3', 1), 'V_storage': ('sz.vessel.V_storage', 'm3', 1),
 'concrete_t': ('sz.vessel.concrete', 'kg', 1e-3), 'tube_km': ('sz.vessel.tube_length', 'm', 1e-3), 'oil_inventory': ('sz.vessel.oil_inventory', 'm3', 1),
 'V_exp_tank': ('sz.vessel.V_exp_tank', 'm3', 1)}
PUMP = {'dp-N': ('dp.normal', 'Pa', 1e-3), 'dp-Tn': ('dp.min', 'Pa', 1e-3), 'dp-Mx': ('dp.max', 'Pa', 1e-3), 'fric': ('fric.normal', 'Pa', 1e-3),
        'eq': ('equip.normal', 'Pa', 1e-3), 'st': ('static.normal', 'Pa', 1e-3), 'H': ('H.normal', 'm', 1), 'Hr': ('H_r', 'm', 1),
        'Ps': ('P_shaft', 'W', 1e-3), 'mot-rule': ('motor_min_kW', 'kW', 1), 'mot': ('motor_installed_kW', 'kW', 1), 'Pin': ('P_in_normal', 'W', 1e-3),
        'NPSH': ('NPSHa_min', 'm', 1), 'vs': ('vmax_s.max', 'm/s', 1), 'vd': ('vmax_d.max', 'm/s', 1), 'Re-Tn': ('Re_min.min', '1', 1)}
P101 = {'dp': ('dp.normal', 'Pa', 1e-3), 'H_r': ('H_r', 'm', 1), 'P_shaft_kW': ('P_shaft', 'W', 1e-3), 'motor_kW': ('motor_min_kW', 'kW', 1),
        'P_in_normal_kW': ('P_in_normal', 'W', 1e-3), 'mot': ('motor_installed_kW', 'kW', 1), 'NPSH': ('NPSHa_min', 'm', 1)}
COLD = {'dp-Tn': ('dp.min', 'Pa', 1e-3), 'dp-N': ('dp.normal', 'Pa', 1e-3), 'dp-Mx': ('dp.max', 'Pa', 1e-3), 'Re-Tn': ('Re_min.min', '1', 1),
        'Re-N': ('Re_min.normal', '1', 1), 'Re-Mx': ('Re_min.max', '1', 1), 'NPSH': ('NPSHa_min', 'm', 1), 'Ps': ('P_shaft', 'W', 1e-3), 'mot': ('motor_ok', '1', 1)}
UT = {'U01': ('ut.annual.electricity_MWh.total', 'MWh', 1), 'U02': ('ut.annual.N2_t', 't', 1), 'U03': ('ut.env.thermal_loss_annual_MWh', 'MWh', 1),
      'U04': ('ut.env.CO2_t', 't', 1)}
EC = {'FCI-T': ('ec.towler.FCI', 'INR', 1e-7), 'OPEX-T': ('ec.towler.OPEX', 'INR/yr', 1e-5), 'LCOH-T': ('ec.towler.LCOH', 'INR/kWh', 1),
      'FCI-L': ('ec.calibrated.FCI', 'INR', 1e-7), 'OPEX-L': ('ec.calibrated.OPEX', 'INR/yr', 1e-5), 'LCOH-L': ('ec.calibrated.LCOH', 'INR/kWh', 1),
      'SPEC': ('ec.towler.SPEC_USE', 'INR/kWh', 1), 'CRF': ('ec.towler.CRF', '1', 1)}
new, miss = [], []
for r in EXP:
    i = r['ID']
    if i in have: continue
    c, rest = i.split('-', 1)
    row = None
    if rest.startswith('V-'):
        p, u, k = V[rest[2:]]; row = (p, u, k, 'equipment_sizing')
    elif rest in ('L01', 'L02', 'L03', 'L04', 'L05'):
        amb = 'case_ambient' if c == 'C' else 'mean'
        L = {'L01': (f'sz.thermal.ambient.{amb}.Qtot', 'W', 1e-3), 'L02': (f'sz.thermal.ambient.{amb}.loss_frac_day', '1', 100.0),
             'L03': ('sz.thermal.ambient.pp.Ts_max_C' if c == 'C' else 'sz.thermal.ambient.max.Ts_max_C', 'degC', 1),
             'L04': (f'sz.thermal.ambient.{amb}.T_if_C', 'degC', 1), 'L05': ('sz.thermal.t_ins', 'm', 1)}[rest]
        row = (*L, 'equipment_sizing')
    elif rest.startswith('H-P201-cold-'):
        p, u, k = COLD[rest[len('H-P201-cold-'):]]; row = ('sz.pumps_cold.P201.' + p, u, k, 'equipment_sizing')
    elif rest.startswith('H-P101-cold-'):
        p, u, k = {'dp': ('dp.normal', 'Pa', 1e-3), 'NPSH': ('NPSHa_min', 'm', 1)}[rest[len('H-P101-cold-'):]]; row = ('sz.pumps_cold.P101.' + p, u, k, 'equipment_sizing')
    elif rest.startswith('H-P201-'):
        p, u, k = PUMP[rest[len('H-P201-'):]]; row = ('sz.pumps.P201.' + p, u, k, 'equipment_sizing')
    elif rest.startswith('H-P101-'):
        p, u, k = P101[rest[len('H-P101-'):]]; row = ('sz.pumps.P101.' + p, u, k, 'equipment_sizing')
    elif rest == 'H-CH-dp':
        row = ('sz.charge.total', 'Pa', 1e-3, 'equipment_sizing')
    elif rest in UT:
        row = (*UT[rest], 'utilities_model')
    elif rest.startswith('C-'):
        row = (*EC[rest[2:]], 'economics')
    if row is None: miss.append(i); continue
    new.append(dict(ID=i, results_path=row[0], unit_SI=row[1], unit_expected=r['Unit'], conversion=repr(float(row[2])), owner_module=row[3], note='P19'))
with open(MAP, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['ID', 'results_path', 'unit_SI', 'unit_expected', 'conversion', 'owner_module', 'note'])
    w.writeheader(); w.writerows(old + new)
from collections import Counter
print(len(old), 'P18 rows kept;', len(new), 'P19 rows added', dict(Counter(r['owner_module'] for r in new)), '; unmapped:', miss)
