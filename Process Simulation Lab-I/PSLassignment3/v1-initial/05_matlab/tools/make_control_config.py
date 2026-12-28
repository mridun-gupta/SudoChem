"""ENERGY-025 P19 — machine-readable control configuration for control_logic.m.

Sources (single sources, read here; nothing is retyped where a register field exists):
  00_admin/State_Table.csv            states S0…S11 (names, safe states)
  01_registers/Cause_Effect_Matrix.csv interlocks IL-01…IL-17 and their actions (X marks)
  01_registers/Alarm_Interlock_Register.csv  alarm priorities, deadbands, delays (set points are text there;
                                       the numeric values below are transcribed per tag and the register text is
                                       copied next to each value for traceability)
  06_tests/Control_Test_Cases.csv     CT-01…CT-25 (text); the structured fault/expectation spec below is a
                                       transcription of each row (columns quoted in 'source_text')
Plant-proxy parameters come from the P19 engine results where available (flows, gas volume, densities) or are
[ASSUMED-ILLUSTRATIVE] (stroke times, lags) with an A-ID proposal (A-175…A-182).
Output: config/control_config.json
"""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
M = os.path.join(ROOT, '05_matlab')
C = lambda T: T + 273.15
BAR = 1e5

# ------------------------------------------------------------------ states
states = [dict(id=r['State'], name=r['Name'], safe_state=r['Safe state']) for r in csv.DictReader(open(os.path.join(ROOT, '00_admin', 'State_Table.csv')))]

# ------------------------------------------------------------------ interlocks from the C&E matrix
ce = list(csv.reader(open(os.path.join(ROOT, '01_registers', 'Cause_Effect_Matrix.csv'))))
hdr = ce[0]
interlocks = []
for row in ce[1:]:
    # P23 (P22b-01): qualified marks were silently dropped (only an exact 'X' was read). 'X(running)' in the
    # 'Trip P-201A/B' column now trips the running pump(s); 'X(duty)' stays represented by 'Start standby pump',
    # whose STANDBY command stops the duty pump and starts the other one (ctl.interlock).
    acts = []
    for i, x in enumerate(row):
        x = x.strip()
        if x == 'X':
            acts.append(hdr[i])
        elif x == 'X(running)' and hdr[i] == 'Trip P-201A/B':
            acts.append('Trip P-201A/B')
        elif x in ('X(duty)', 'X(I/O failsafe)') and hdr[i] == 'Trip P-201A/B':
            pass    # covered: STANDBY swap (IL-08) / fail-safe flag sends all outputs to fail positions (IL-16)
        elif x.startswith('X('):
            raise ValueError(f'Unhandled qualified C&E mark {x!r} in {row[0]} / {hdr[i]}')
    tgt = 'S11' if 'Sequence → SAFE STATE' in acts else ('S4' if 'Sequence → HOLD' in acts else '')
    interlocks.append(dict(id=row[0], cause=row[1], actions=acts, target=tgt, classification=row[-1], source='Cause_Effect_Matrix.csv'))
# heat-source heartbeat loss: CT-12 expected action (XA-COM 10 s branch of the register) — not a separate C&E row
interlocks.append(dict(id='IL-16b', cause='XA-COM heat-source heartbeat lost (> 10 s)', actions=['Close XV-101', 'Close XV-103', 'Interface SP → 0', 'Sequence → HOLD'],
                       target='S4', classification='BPCS', source='Alarm_Interlock_Register XA-COM (2 s / 10 s) + Control_Test_Cases CT-12 (DERIVED, DR)'))
# discharge stop on TALL/IL-09 etc. already in matrix. Action → element commands (fail-safe vocabulary, Control_Philosophy §1)
action_map = {
    'Close XV-101': [['XV-101', 0]], 'Close XV-103': [['XV-103', 0]], 'XV-102 to DIVERT': [['XV-102', 1]],
    'Interface SP → 0': [['SP-101', 0]], 'Trip P-201A/B': [['P-201A', 0], ['P-201B', 0]], 'Start standby pump': [['STANDBY', 1]],
    'Open FV-401': [['FV-401', 1]], 'Close PV-601A': [['PV-601A', 0]], 'Close PV-601B': [['PV-601B', 0]], 'Stop P-704': [['P-704', 0]],
    'Close XV-1x1/x2 (affected vessel)': [['XV-VESSEL', 0]], 'Close all XV-1A1…D2': [['XV-1ALL', 0]], 'Signal user backup': [['BACKUP', 1]],
    'Inhibit pump start': [['INH-PUMP', 1]], 'Inhibit charging': [['INH-CHG', 1], ['XV-101', 0], ['SP-101', 0]],
    'Sequence → HOLD': [], 'Sequence → SAFE STATE': []}

# ------------------------------------------------------------------ final elements (Control_Philosophy §1 fail positions)
AS = '[ASSUMED-ILLUSTRATIVE]'
elements = [
    dict(tag='XV-101', kind='valve', fail=0, stroke_s=15.0, source='fail closed (CP §1); stroke A-175 ' + AS),
    dict(tag='XV-103', kind='valve', fail=0, stroke_s=15.0, source='fail closed; A-175'),
    dict(tag='XV-102', kind='valve', fail=1, stroke_s=15.0, source='fails to DIVERT (1 = divert); A-175'),
    dict(tag='PV-601A', kind='valve', fail=0, stroke_s=10.0, source='fail closed; A-175'),
    dict(tag='PV-601B', kind='valve', fail=0, stroke_s=10.0, source='fail closed; A-175'),
    dict(tag='FV-401', kind='valve', fail=1, stroke_s=5.0, source='fail open; A-175'),
    dict(tag='P-201A', kind='pump', fail=0, stroke_s=3.0, source='stops on power/I-O loss; flow lag A-176'),
    dict(tag='P-201B', kind='pump', fail=0, stroke_s=3.0, source='standby; start delay 3 s A-176'),
    dict(tag='P-101A', kind='pump', fail=0, stroke_s=3.0, source='Alt-1 charge pump'),
    dict(tag='P-704', kind='pump', fail=0, stroke_s=1.0, source='make-up pump (Base)'),
    dict(tag='SP-101', kind='signal', fail=0, stroke_s=10.0, source='interface flow set point; heat-source response lag A-177'),
    dict(tag='BACKUP', kind='flag', fail=1, stroke_s=0.0, source='user backup signal'),
    dict(tag='INH-PUMP', kind='flag', fail=0, stroke_s=0.0, source='pump start inhibit'),
    dict(tag='INH-CHG', kind='flag', fail=0, stroke_s=0.0, source='charging inhibit'),
] + [dict(tag=f'XV-1{v}{k}', kind='valve', fail=0, stroke_s=15.0, source='vessel port isolation (Base), fail closed') for v in 'ABCD' for k in '12']

# ------------------------------------------------------------------ alarms (numeric transcription of the register)
AL = {r['Tag']: r for r in csv.DictReader(open(os.path.join(ROOT, '01_registers', 'Alarm_Interlock_Register.csv')))}
def A(tag, reg, signal, kind, sp, db, delay, il='', states=None, cases='All', mask=''):
    r = AL[reg]
    return dict(tag=tag, register_tag=reg, signal=signal, kind=kind, sp=sp, db=db, delay=delay, priority=r['Priority'], il=il,
                active_states=states or [], cases=cases, mask=mask, register_setpoint=r['Set point'], register_delay=r['Delay'])
alarms = [
    A('TAHH-101', 'TAHH-101', 'TT101', 'H', C(215.0), 2.0, 5.0, 'IL-05', ['S5', 'S7'], 'Base'),
    A('TAHH-101', 'TAHH-101', 'TT101', 'H', C(315.0), 2.0, 5.0, 'IL-05', ['S5', 'S7'], 'Alt-1'),
    A('TAHH-101', 'TAHH-101', 'TT101', 'H', C(320.0), 2.0, 5.0, 'IL-05', ['S5', 'S7'], 'Alt-2'),
    A('PAHH-601', 'PAHH-601', 'PT601', 'H', 24.5 * BAR, 0.2 * BAR, 2.0, 'IL-03', [], 'Base'),
    A('PAH-601', 'PAH-601', 'PT601', 'H', 24.0 * BAR, 0.2 * BAR, 10.0, '', [], 'Base'),
    A('PAL-601', 'PAL-601', 'PT601', 'L', 22.4 * BAR, 0.2 * BAR, 10.0, '', [], 'Base'),
    A('PALL-601', 'PALL-601', 'PT601', 'L', 21.0 * BAR, 0.2 * BAR, 5.0, 'IL-04', [], 'Base'),
    A('LAHH-101', 'LAHH-101A…D', 'LS101', 'H', 96.5, 0.5, 5.0, 'IL-01', [], 'Base'),
    A('LAH-101', 'LAH-101A…D', 'LT101', 'H', 95.0, 0.5, 30.0, '', [], 'Base'),
    A('LAL-101', 'LAL-101A…D', 'LT101', 'L', 85.0, 0.5, 60.0, '', [], 'Base'),
    A('LALL-101', 'LALL-101A…D', 'LS101', 'L', 82.0, 0.5, 5.0, 'IL-02', [], 'Base'),
    A('TAL-302', 'TAL-302', 'TT302', 'L', C(180.0), 1.0, 5.0, '', ['S6', 'S6b', 'S7']),
    A('TALL-302', 'TALL-302', 'TT302', 'L', C(175.0), 1.0, 60.0, 'IL-09', ['S6', 'S6b', 'S7']),
    A('FALL-301', 'FALL-301', 'FT301', 'L', 2.0, 0.2, 10.0, 'IL-10', ['S6', 'S6b', 'S7'], 'All', 'pump_running'),
    A('FAL-201', 'FAL-201', 'FT201', 'L', 2.3, 0.2, 5.0, '', [], 'Base', 'pump_running'),
    A('FAL-201', 'FAL-201', 'FT201', 'L', 1.9, 0.2, 5.0, '', [], 'Alt-1', 'pump_running'),
    A('FAL-201', 'FAL-201', 'FT201', 'L', 1.9, 0.2, 5.0, '', [], 'Alt-2', 'pump_running'),
    A('FALL-201', 'FALL-201', 'FT201', 'L', 1.9, 0.1, 10.0, 'IL-07', [], 'Base', 'pump_running'),    # P23 (P22b-01): above 0.20 x 7.717 kg/s
    A('FALL-201', 'FALL-201', 'FT201', 'L', 1.5, 0.1, 10.0, 'IL-07', [], 'Alt-1', 'pump_running'),
    A('FALL-201', 'FALL-201', 'FT201', 'L', 1.5, 0.1, 10.0, 'IL-07', [], 'Alt-2', 'pump_running'),
    A('PALL-201', 'PALL-201A/B', 'PT201', 'L', 15.0 * BAR, 0.2 * BAR, 3.0, 'IL-07', [], 'Base', 'pump_running'),
    A('PALL-201', 'PALL-201A/B', 'PT201', 'L', 0.4 * BAR, 0.05 * BAR, 3.0, 'IL-07', [], 'Alt-1', 'pump_running'),
    A('PALL-201', 'PALL-201A/B', 'PT201', 'L', 0.4 * BAR, 0.05 * BAR, 3.0, 'IL-07', [], 'Alt-2', 'pump_running'),
    A('PDAH-201', 'PDAH-201A/B', 'PDT201', 'H', 0.25 * BAR, 0.02 * BAR, 60.0, '', [], 'All', 'pump_running'),
    A('PDAHH-201', 'PDAHH-201A/B', 'PDT201', 'H', 0.50 * BAR, 0.02 * BAR, 10.0, 'IL-08', [], 'All', 'pump_running'),
    A('VAH-201', 'VAH-201A/B', 'VT201', 'H', 4.5, 0.3, 30.0, '', [], 'All', 'pump_running'),
    A('VAHH-201', 'VAHH-201A/B', 'VT201', 'H', 7.1, 0.3, 5.0, 'IL-08', [], 'All', 'pump_running'),
    A('YA-201', 'YA-201A/B', 'YA201', 'D', 0.5, 0.0, 0.0, 'IL-08'),
    A('TAL-HT', 'TAL-HT', 'TTHT', 'L', C(3.0), 1.0, 300.0, '', [], 'Base'),
    A('TAL-HT', 'TAL-HT', 'TTHT', 'L', C(15.0), 1.0, 300.0, '', [], 'Alt-1'),
    A('TAL-HT', 'TAL-HT', 'TTHT', 'L', C(15.0), 1.0, 300.0, '', [], 'Alt-2'),
    A('TALL-HT', 'TALL-HT', 'TTHT', 'L', C(12.0), 1.0, 60.0, 'IL-13', [], 'Alt-1'),
    A('TALL-HT', 'TALL-HT', 'TTHT', 'L', C(12.0), 1.0, 60.0, 'IL-13', [], 'Alt-2'),
    A('XA-HT', 'XA-HT', 'HTFAULT', 'D', 0.5, 0.0, 10.0),
    A('TAH-FND', 'TAH-FND', 'TTFND', 'H', C(85.0), 2.0, 600.0, '', [], 'Alt-1'),
    A('TAHH-FND', 'TAHH-FND', 'TTFND', 'H', C(95.0), 2.0, 600.0, 'IL-14', [], 'Alt-1'),
    A('XA-COM', 'XA-COM', 'COMMSLOSS', 'D', 0.5, 0.0, 2.0, 'IL-16'),
    A('XA-COM-HS', 'XA-COM', 'HBLOSS', 'D', 0.5, 0.0, 10.0, 'IL-16b', ['S5', 'S7']),
    A('XA-PWR', 'XA-PWR', 'PWRLOSS', 'D', 0.5, 0.0, 0.0, 'IL-17'),
    A('ESD-1', 'XA-PWR', 'ESD', 'D', 0.5, 0.0, 0.0, 'IL-17'),
    A('ZDA-XV', 'ZDA-XV', 'ZDA', 'D', 0.5, 0.0, 30.0, 'IL-15'),
    A('XA-SEN', 'XA-SEN', 'SENFAULT', 'D', 0.5, 0.0, 0.0, ''),
    A('XA-REC', 'XA-SEN', 'RECFAULT', 'D', 0.5, 0.0, 0.0, ''),
]

# ------------------------------------------------------------------ plant proxy parameters
plant = dict(
    dt_default=1.0,
    T_user_supply_sp=C(182.0), T_user_return=C(140.0), approach_K=10.0, tau_T302=20.0, tau_T302_loss=60.0,
    min_flow_frac_T302=0.25, tau_flow=2.0, standby_start_delay=3.0, standby_start_speed=0.30, speed_ramp=0.10,
    tau_line_h=67.71666666666667 / 2.8655, line_T0=C(160.0), deadleg_T0=C(5.0), tau_deadleg_h=6.0,
    tau_fnd_h=24.0, T_fnd_nocool=C(118.7468887),
    leak_level_rate_per_kg=None, N2_supply_kg_h=15.6, PIC_sp=23.2 * BAR, PIC_band=0.1 * BAR,
    rec_tolerance=0.01, frozen_window=300.0, frozen_change=0.02, crosscheck_K=2.0, crosscheck_delay=60.0,
    mA_lo=3.8, mA_hi=20.5,
    notes=('First-order lumped plant proxy for logic testing (not a process model): lags and stroke times '
           f'{AS} A-175…A-182; tau_line from CALC-08 line cool-down 160 → 11 °C in 67.7 h at 2 °C '
           '(exponential fit, ln(158/9) = 2.8655); T_fnd_nocool from CALC-08 Alt-1 soil interface; '
           'gas volume, flows, densities and suction pressures from the P19 engine (sz) when supplied.'))

# per-configuration proxy parameters from the frozen Phase 2 results (overridden by the P19 sz when supplied)
c7 = json.load(open(os.path.join(ROOT, '03_calcs', 'CALC-07_results.json'))); c9 = json.load(open(os.path.join(ROOT, '03_calcs', 'CALC-09_results.json')))
c13 = json.load(open(os.path.join(ROOT, '03_calcs', 'CALC-13_results.json')))
EXP = {r['ID']: float(r['Expected']) for r in csv.DictReader(open(os.path.join(ROOT, '06_tests', 'Benchmark_Cases', 'expected_outputs.csv')))}
g = 9.80665
plant['per_config'] = {
 'Base': dict(m_dis=c9['flows']['Base']['dis'], m_ch=c9['flows']['Base']['ch'], rho_h=c7['base']['rho_h'], rho_c=c7['base']['rho_c'],
              Vg0=c13['Base']['stored_gas']['Vg_m3_range'][0], T_gas=C(210.0), p_sat_top=19.0646e5, M_per_pct=c7['base']['V_each'] * c7['base']['rho_c'] / 100.0,
              p_suction=EXP['A-H-P201-NPSH'] * c7['base']['rho_c'] * g + 4.76e5, T_hot=C(210.0), TTHT0=C(5.0), source='CALC-07/09/13; TTHT0 = dead-leg temperature with tracing (A-180); p_suction from NPSHa + p_sat(150 °C) (approx.)'),
 'Alt-1': dict(m_dis=c9['flows']['Alt-1']['dis'], m_ch=c9['flows']['Alt-1']['ch'], rho_h=814.0 - 9 * 0.0, rho_c=914.0, Vg0=0.0, T_gas=C(300.0), p_sat_top=0.0,
               M_per_pct=0.0, p_suction=EXP['B-H-P201-NPSH'] * 914.0 * g + 380.0, T_hot=C(300.0), TTHT0=C(20.0), source='CALC-09; TTHT0 = tracing maintain temperature 20 °C (CALC-08); p_suction from NPSHa (approx.)'),
 'Alt-2': dict(m_dis=c9['flows']['Alt-2']['dis'], m_ch=c9['flows']['Alt-2']['ch'], rho_h=805.0, rho_c=914.0, Vg0=0.0, T_gas=C(300.0), p_sat_top=0.0,
               M_per_pct=0.0, p_suction=EXP['D-H-P201-NPSH'] * 914.0 * g + 380.0, T_hot=C(300.0), TTHT0=C(20.0), source='CALC-09; TTHT0 = tracing maintain temperature 20 °C (CALC-08); p_suction from NPSHa (approx.)')}
# ------------------------------------------------------------------ test specifications (transcription of the CSV rows)
TC = {r['Test ID']: r for r in csv.DictReader(open(os.path.join(ROOT, '06_tests', 'Control_Test_Cases.csv')))}
def T(id_, case, init_state, init, faults, t_end, dt, alarms_, ils, final, checks, t_safe, note='', t_safe_ref='onset'):
    r = TC[id_]
    return dict(id=id_, case=case, config={'Base': 'Base', 'Alt-1': 'Alt-1', 'Alt-2': 'Alt-2', 'All': 'Base'}[case], init_state=init_state,
                init=init, faults=faults, t_end=t_end, dt=dt, expect=dict(alarms=alarms_, interlocks=ils, final_state=final, checks=checks, t_safe=t_safe, t_safe_ref=t_safe_ref),
                note=note, source_text=dict(scenario=r['Scenario'], initial=r['Initial conditions (signals)'], fault=r['Injected fault (signal, value/type, t_inject)'],
                                            detection=r['Expected detection (alarm tag, max delay)'], action=r['Expected action (interlock / sequence)'],
                                            final=r['Expected final state'], criteria=r['Pass criteria'], t_safe=r['Max allowed time to safe state (s)']))
F = lambda type_, target, t, value=None, rate=None, until=None: dict(type=type_, target=target, t=t, value=value, rate=rate, limit=until)
K = lambda what, target, op, value, by=None, ref='t_inject': dict(what=what, target=target, op=op, value=value, by=by, ref=ref)
AL_ = lambda tag, max_delay: dict(tag=tag, max_delay=max_delay)
tests = [
 T('CT-01', 'Base', 'S6', dict(T302=C(182.0), PT601=23.2 * BAR), [F('signal_set', 'PWR', 10.0, 0)], 60, 0.1,
   [AL_('XA-PWR', 1.0)], ['IL-17'], 'S11',
   [K('elem_pos', 'XV-ALL', '<=', 0.02, 30), K('elem_pos', 'P-201A', '<=', 0.0, 30), K('elem_pos', 'PV-601A', '<=', 0.02, 30),
    K('elem_pos', 'PV-601B', '<=', 0.02, 30), K('elem_pos', 'FV-401', '>=', 0.98, 30), K('event', 'XA-PWR', 'logged', 1, None)], 30),
 T('CT-02', 'Alt-1', 'S5', dict(FT101=7.4), [F('signal_set', 'PWR', 10.0, 0)], 60, 0.1,
   [AL_('XA-PWR', 1.0)], ['IL-17'], 'S11', [K('elem_pos', 'XV-101', '<=', 0.02, 30), K('elem_pos', 'XV-103', '<=', 0.02, 30), K('signal', 'FT101', '<=', 0.05, 30)], 30),
 T('CT-03', 'Alt-1', 'S4', dict(T_amb=C(2.0), TTHT=C(160.0)), [F('signal_set', 'HTPWR', 0.0, 0), F('cmd', 'START-P201', 70 * 3600.0, 1)], 72 * 3600, 10.0,
   [AL_('XA-HT', 10.0), AL_('TAL-HT', None), AL_('TALL-HT', None)], ['IL-13'], 'S4',
   [K('start_refused', 'P-201A', '==', 1, None), K('elem_pos', 'P-201A', '<=', 0.0, None, 'end')], 60,
   'pump start command issued at 70 h, after TALL-HT; detection limit 60 s applies to XA-HT'),
 T('CT-04', 'Base', 'S4', dict(T_amb=C(2.0), TTHT=C(5.0)), [F('signal_set', 'HTPWR', 0.0, 0)], 12 * 3600, 10.0,
   [AL_('XA-HT', 10.0), AL_('TAL-HT', None)], [], 'S4', [K('no_interlock', 'any', '==', 1, None)], None),
 T('CT-05', 'Base', 'S6', dict(TT201=C(192.0), FT301=11.5), [F('meas_freeze', 'TT302', 60.0), F('signal_ramp', 'TT201', 60.0, rate=-1.0 / 60.0)], 900, 1.0,
   [AL_('XA-SEN', 600.0)], [], 'S6',
   [K('detected_before', 'XA-SEN', 'true_below', C(175.0), 60.0)], 600, 'detection must precede true TT-302 < 175 °C for > 60 s'),
 T('CT-06', 'Base', 'S5', dict(LT101=92.0), [F('meas_mA', 'LT101', 30.0, 22.0)], 120, 0.1,
   [AL_('XA-SEN', 2.0)], [], 'S5', [K('no_interlock', 'any', '==', 1, None), K('no_alarm', 'LAH-101', '==', 1, None)], 2),
 T('CT-07', 'Base', 'S5', dict(FT101=8.86, gas_fixed=1), [F('meas_drift', 'FT101', 0.0, rate=0.005 / 3600)], 48 * 3600, 60.0,
   [AL_('XA-REC', 48 * 3600.0)], [], 'S5', [K('no_interlock', 'any', '==', 1, None)], None,
   'daily reconciliation (charged mass from FT-101 vs inventory change); proxy charges continuously, gas volume held (gas_fixed) so the cushion does not drift over 48 h'),
 T('CT-08', 'Base', 'S5', dict(), [F('elem_stuck', 'XV-101', 0.0), F('signal_set', 'TT101', 0.0, C(217.0))], 120, 0.1,
   [AL_('TAHH-101', 5.0), AL_('ZDA-XV', 40.0)], ['IL-05', 'IL-15'], 'S4', [K('signal', 'FT101', '<=', 0.05, 60), K('elem_pos', 'XV-103', '<=', 0.02, 60)], 60),
 T('CT-09', 'Base', 'S6b', dict(demand=0.20), [F('elem_stuck', 'FV-401', 0.0, 0.0)], 120, 0.1,
   [AL_('FAL-201', 5.0), AL_('FALL-201', 15.0)], ['IL-07'], 'S4', [K('elem_pos', 'P-201A', '<=', 0.0, 60)], 20,
   'pump flow at 20 % demand = 0.20 × design discharge flow (proxy); FV-401 stuck closed'),
 T('CT-10', 'Base', 'S6', dict(), [F('signal_set', 'YA201', 10.0, 1)], 120, 0.1,
   [AL_('YA-201', 0.5)], ['IL-08'], 'S6', [K('elem_pos', 'P-201B', '>=', 0.25, 10), K('signal', 'FT201', 'restored', 0.30, 10), K('signal_min', 'TT302', '>=', C(178.0), None)], 10),
 T('CT-11', 'Base', 'S7', dict(), [F('signal_set', 'COMMS', 0.0, 0)], 30, 0.1,
   [AL_('XA-COM', 2.5)], ['IL-16'], 'S11', [K('elem_cmd', 'FAILSAFE-ALL', '==', 1, 4.5)], 5),
 T('CT-12', 'Base', 'S5', dict(), [F('signal_set', 'HB', 0.0, 0)], 90, 0.1,
   [AL_('XA-COM-HS', 10.5)], ['IL-16b'], 'S4', [K('signal', 'FT101', '<=', 0.05, 40)], 40),
 T('CT-13', 'Base', 'S6', dict(TT201=C(195.0)), [F('signal_ramp', 'TT201', 0.0, rate=-1.0 / 60.0)], 1800, 1.0,
   [AL_('TAL-302', None), AL_('TALL-302', None)], ['IL-09'], 'S4', [K('alarm_after', 'TALL-302', 'true_below', C(175.0), 61.0), K('elem_pos', 'BACKUP', '>=', 1, None, 'end')], 75),
 T('CT-14', 'Base', 'S5', dict(LT101=94.0), [F('signal_ramp', 'LEVEL', 0.0, rate=0.5 / 60.0)], 600, 0.5,
   [AL_('LAH-101', None), AL_('LAHH-101', None)], ['IL-01'], 'S4', [K('zsc_before_level', 'XV-101', '<', 97.5, None)], 35),
 T('CT-15', 'Base', 'S6', dict(LT101=90.0), [F('leak', 'LEVEL', 0.0, 2.0)], 5000, 1.0,
   [AL_('LAL-101', None), AL_('LALL-101', None)], ['IL-02'], 'S11', [K('isolated_after', 'LALL-101', '<=', 35.0, None)], 35),
 T('CT-16', 'Alt-2', 'S4', dict(T_amb=C(2.0), TTHT=C(160.0)), [F('signal_set', 'HTPWR', 0.0, 0), F('cmd', 'START-P201', 71.5 * 3600.0, 1)], 72 * 3600, 10.0,
   [AL_('TAL-HT', None), AL_('TALL-HT', None)], ['IL-13'], 'S4', [K('start_refused', 'P-201A', '==', 1, None)], None),
 T('CT-17', 'Base', 'S4', dict(T_amb=C(1.8), TTHT=C(5.0)), [F('signal_set', 'HTPWR', 0.0, 0), F('signal_ramp', 'TTHT', 0.0, rate=-0.5 / 3600, until=C(1.0))], 10 * 3600, 10.0,
   [AL_('TAL-HT', None)], [], 'S4', [K('alarm_before_true', 'TAL-HT', 'true_above', C(1.0), None)], None),
 T('CT-18', 'Base', 'S4', dict(PT601=23.2 * BAR), [F('elem_forced', 'PIC-601', 0.0, 1.0)], 3 * 3600, 1.0,
   [AL_('PAH-601', None), AL_('PAHH-601', None)], ['IL-03'], 'S4', [K('signal_max', 'PT601', '<', 25.0 * BAR, None)], 60),
 T('CT-19', 'Base', 'S6', dict(PT601=23.2 * BAR), [F('supply_loss', 'N2', 0.0, 0)], 6 * 3600, 1.0,
   [AL_('PAL-601', None)], [], 'S6', [K('flash_margin', 'PT601', '>=', 1.0 * BAR, None)], None,
   'discharge continues; gas expands with the liquid contraction (proxy uses the engine flow and densities)'),
 T('CT-20', 'Alt-1', 'S6', dict(PDT201=0.10 * BAR), [F('signal_ramp', 'PDT201', 0.0, rate=0.5 * BAR / 1800.0)], 2400, 1.0,
   [AL_('PDAH-201', None), AL_('PDAHH-201', None)], ['IL-08'], 'S6', [K('changeover_before', 'PALL-201', '==', 1, None), K('elem_pos', 'P-201B', '>=', 0.25, None, 'end')], 10),
 T('CT-21', 'Base', 'S6', dict(VT201=2.0), [F('signal_set', 'VT201', 10.0, 8.0)], 60, 0.1,
   [AL_('VAHH-201', 5.5)], ['IL-08'], 'S6', [K('elem_pos', 'P-201B', '>=', 0.25, 15), K('elem_pos', 'P-201A', '<=', 0.0, 15)], 15),
 T('CT-22', 'Base', 'S6', dict(FT301=11.5), [F('signal_set', 'FT301', 10.0, 0.0)], 60, 0.1,
   [AL_('FALL-301', 10.5)], ['IL-10'], 'S4', [K('elem_pos', 'P-201A', '<=', 0.0, 15), K('elem_pos', 'BACKUP', '>=', 1, 15)], 15),
 T('CT-23', 'Base', 'S5', dict(TT101=C(210.0)), [F('signal_ramp', 'TT101', 0.0, rate=1.0 / 60.0, until=C(217.0))], 900, 0.5,
   [AL_('TAHH-101', None)], ['IL-05'], 'S4', [K('zsc_after_alarm', 'XV-101', '<=', 35.0, None, 'TAHH-101')], 35, 'ramp rate 1 K/min assumed (A-182); ZSC timed from the TAHH alarm'),
 T('CT-24', 'Alt-1', 'S5', dict(TTFND=C(80.0)), [F('signal_set', 'FANS', 0.0, 0)], 48 * 3600, 10.0,
   [AL_('TAH-FND', None), AL_('TAHH-FND', None)], ['IL-14'], 'S4', [K('flow_stop_after_alarm', 'FT101', '<=', 60.0, None, 'TAHH-FND')], 60, 'time to safe state counted from the TAHH-FND alarm (pass criterion wording)', 'alarm'),
 T('CT-25', 'All', 'S7', dict(), [F('signal_set', 'ESD', 0.0, 1), F('cmd', 'START-P201', 20.0, 1)], 30, 0.1,
   [AL_('ESD-1', 0.5)], ['IL-17'], 'S11', [K('elem_cmd', 'FAILSAFE-ALL', '==', 1, 2.0), K('first_out', 'ESD-1', '==', 1, None), K('start_refused', 'P-201A', '==', 1, None)], 5),
]
CFG = dict(meta=dict(title='Control configuration for control_logic.m (P19)', generated_by='tools/make_control_config.py',
                     sources=['00_admin/State_Table.csv', '01_registers/Cause_Effect_Matrix.csv', '01_registers/Alarm_Interlock_Register.csv', '06_tests/Control_Test_Cases.csv'],
                     status='Logic test harness with a lumped plant proxy — BPCS/SIS candidates are tested as logic only; no SIL claimed'),
           states=states, interlocks=interlocks, action_map=[dict(action=k, commands=[dict(element=e, value=v) for e, v in cmds]) for k, cmds in action_map.items()],
           elements=elements, alarms=alarms, plant=plant, tests=tests)
json.dump(CFG, open(os.path.join(M, 'config', 'control_config.json'), 'w'), indent=1, ensure_ascii=False)
print(len(states), 'states,', len(interlocks), 'interlocks,', len(alarms), 'alarm definitions,', len(tests), 'tests')
