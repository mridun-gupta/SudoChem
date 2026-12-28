"""P19: generate the model-data files used by equipment_sizing.m, utilities_model.m and economics.m.

All values are taken from the Python reference modules (calc07…calc14, frozen P16) or transcribed with the
assumption / source ID that those modules cite. Nothing here is a new design value.

Outputs (05_matlab/config/):
  equipment_basis.json    vessel sizing, heat loss/insulation, HX design, auxiliary sizing constants
  hydraulic_network.json  line network per configuration (CALC-09 layout, [ASSUMED-ILLUSTRATIVE] A-086), fittings, 3-K table
  utilities_basis.json    CALC-13 assumptions A-131…A-148
  cost_model.json         CALC-14 inputs (low/base/high), crosscheck, correlations, equipment list, static quantities
Every leaf is {"value", "unit", "source", "provenance"} or a table {"columns", "units", "rows", "source"}.
"""
import os, sys, json, math
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRJ = os.path.dirname(R)
sys.path.insert(0, os.path.join(PRJ, '03_calcs'))
os.chdir(os.path.join(PRJ, '03_calcs'))
def load_defs(fname, stop):
    src = open(os.path.join(PRJ, '03_calcs', fname)).read(); src = src[:src.index(stop)]
    ns = {'__file__': os.path.join(PRJ, '03_calcs', fname)}; exec(compile(src, fname, 'exec'), ns); return ns
AS = 'ASSUMED-ILLUSTRATIVE'
def P(v, u, s, pr='SOURCED'): return dict(value=v, unit=u, source=s, provenance=pr)

E8 = load_defs('calc08_engine.py', 'out = []; res = {}')
E9 = load_defs('calc09_engine.py', 'out, res = [], {}')
E11 = load_defs('calc11_engine.py', '# ---------------------------------------------------------------- design inputs from CALC-10')
E13 = load_defs('calc13_engine.py', 'import sys; sys.path.insert')
import calc14_model as M

# ================================================================== equipment basis
EB = dict(meta=dict(title='Equipment sizing basis (P19)', produced_by='tools/make_p19_config.py',
                    note='Python reference: calc07_engine, calc08_engine, calc09_engine, calc11_engine (frozen P16)'))
EB['vessel_base'] = dict(
    dT_sub=P(10.0, 'K', 'A-053 subcooling margin (p_op = p_sat(T_hot + ΔT_sub))', AS),
    P_design_g=P(25.0, 'bar_g', 'A-033 design pressure placeholder', AS),
    margin=P(0.05, '1', 'A-050 design margin on active inventory', AS),
    f_dead=P(0.05, '1', 'A-052 diffuser dead-zone fraction', AS),
    V_ext=P(3.0, 'm3', 'A-054 external loop inventory', AS),
    f_ullage=P(0.05, '1', 'A-053 minimum ullage at all-hot', AS),
    S_allow=P(138.0e6, 'Pa', 'A-047r SA-516 Gr 70 ≤ 260 °C (secondary, VERIFY)', AS),
    E_joint=P(0.85, '1', 'A-058 weld joint efficiency', AS),
    CA=P(1.5, 'mm', 'A-059 corrosion allowance (base)', AS),
    rho_steel=P(7850.0, 'kg/m3', 'A-171 carbon steel', AS),
    N_candidates=P([3, 4, 5, 6, 8], '1', 'CALC-07 CB.4 search set'),
    D_candidates=P([3.2, 3.6, 4.0], 'm', 'CALC-07 CB.4 search set (A-057 D ≤ 4.0 m)'),
    H_max=P(18.0, 'm', 'A-057', AS), HD_min=P(2.5, '1', 'A-057', AS), HD_max=P(4.5, '1', 'A-057', AS), D_max=P(4.0, 'm', 'A-057', AS),
    head_area_factor=P(1.084, '1', '2:1 ellipsoidal head surface ≈ 1.084 D² (screening, CALC-07)'),
    T_design_add=P(20.0, 'K', 'A-055 design temperature margin', AS),
    T_hot=P(210.0, 'degC', 'DBP-13 storage hot temperature (Base)'), T_cold=P(150.0, 'degC', 'DBP-14 storage cold temperature (Base)'))
EB['vessel_alt1'] = dict(
    eps=P(0.25, '1', 'A-035r bed porosity (SRC-06)'), rho_solid=P(2500.0, 'kg/m3', 'A-036r (SRC-28)'),
    T_hot=P(300.0, 'degC', 'DBP-13 storage hot temperature (Alt-1)'), T_cold=P(160.0, 'degC', 'DBP-14 storage cold temperature (Alt-1)'),
    cp_s_a=P(830.0, 'J/(kg*K)', 'PR-F01 quartzite cp = a + b·T[°C] (CALC-07 CA1.2)'), cp_s_b=P(0.55, 'J/(kg*K)', 'PR-F01 slope per K (CALC-07 CA1.2; unit per °C)'),
    margin=P(0.05, '1', 'A-050', AS), H_plenum=P(0.5, 'm', 'A-063 each plenum', AS), V_ext=P(3.0, 'm3', 'A-054', AS),
    ullage=P(0.5, 'm', 'A-053 ullage above liquid', AS), S_allow=P(129.6e6, 'Pa', 'A-047r at 343 °C (VERIFY)', AS), CA=P(1.0, 'mm', 'A-059 oil service', AS),
    K_lat=P(0.4, '1', 'A-066 granular lateral pressure coefficient', AS),
    D_candidates=P([6.0, 6.5, 7.0, 7.5, 8.0, 9.0, 10.0], 'm', 'CALC-07 CA1.4 search set'),
    q_bearing_max=P(200.0, 'kPa', 'A-064 allowable soil bearing', AS), q_allow_steel=P(5.0, 'kPa', 'A-064 steel/floor allowance', AS),
    D_max=P(12.0, 'm', 'A-065 roof span', AS), HD_min=P(0.7, '1', 'CALC-07'), HD_max=P(1.5, '1', 'CALC-07'),
    p_blanket_g=P(5.0, 'kPa', 'A-067 N2 blanket', AS),
    one_foot_offset=P(0.3, 'm', 'one-foot method (API 650 form, screening)'), one_foot_coef=P(4.9, '1', 'one-foot method coefficient (US-customary form as CALC-07)'))
EB['vessel_alt2'] = dict(
    margin=P(0.05, '1', 'A-050', AS), tube_OD=P(18.0, 'mm', 'SRC-09 DLR module'),
    T_hot=P(300.0, 'degC', 'DBP-13 storage hot temperature (Alt-2)'), T_cold=P(160.0, 'degC', 'DBP-14 storage cold temperature (Alt-2)'), tube_wall=P(2.0, 'mm', 'A-069', AS),
    tube_m_per_m3=P(132 * 9 / 20, '1', 'SRC-09 DLR reference module: 132 tubes × 9 m per 20 m³ (m tube per m³)'),
    cp_steel=P(500.0, 'J/(kg*K)', 'A-070', AS), rho_steel=P(7850.0, 'kg/m3', 'A-171', AS),
    module_L=P(12.0, 'm', 'A-071', AS), module_W=P(2.4, 'm', 'A-071', AS), module_H=P(2.4, 'm', 'A-071', AS),
    V_headers=P(1.0, 'm3', 'A-072', AS), V_ext=P(3.0, 'm3', 'A-054', AS), exp_tank_free=P(0.2, '1', 'CALC-07 C2: expansion tank holds ΔV + 0.2 × inventory at 80 % fill', AS),
    exp_tank_fill=P(0.8, '1', 'CALC-07 C2', AS))
EB['heat_loss'] = dict(
    eps_clad=P(E8['EPS_CLAD'], '1', 'A-043 cladding emissivity', AS), dT_sky=P(E8['DT_SKY'], 'delta_degC', 'A-079 sky temperature T_amb − 20 K', AS),
    T_amb_min=P(E8['AMB']['min'], 'degC', 'DBP-27'), T_amb_mean=P(E8['AMB']['mean'], 'degC', 'DBP-28'), T_amb_max=P(E8['AMB']['max'], 'degC', 'DBP-29'),
    wind=P(E8['WIND'], 'm/s', 'DBP-30'), p_site=P(E8['P_SITE'], 'Pa', 'site pressure (CALC-08)'),
    T_PP=P(49.0, 'degC', 'A-046 extreme ambient for personnel protection'), Ts_PP_max=P(60.0, 'degC', 'personnel-protection surface limit (CALC-08)'),
    loss_limit=P(2.0, 'percent', 'DBP-24 allowable loss per day'),
    t_grid_min=P(0.05, 'm', 'CALC-08 thickness study'), t_grid_max=P(0.50, 'm', 'CALC-08'), t_grid_step=P(0.025, 'm', 'CALC-08'),
    c_heat=P(4.0, 'INR', 'A-080 value of lost heat ₹/kWh_th', AS), c_ins=P(25000.0, 'INR', 'A-081 installed insulation ₹/m³', AS),
    t_op=P(7200.0, 'h', 'A-083 hours per year hot'), disc=P(0.10, '1', 'CALC-08 CRF basis (A-156)', AS), life=P(25.0, '1', 'A-017 (years)'),
    ftb_base=P(0.15, '1', 'A-078', AS), ftb_alt=P(0.10, '1', 'A-078', AS),
    T_found=P(E8['T_FOUND'], 'm', 'A-075 foundation layer', AS), k_found=P(0.15, 'W/(m*K)', 'A-075', AS), k_soil=P(1.0, 'W/(m*K)', 'A-076', AS),
    T_ground=P(27.0, 'degC', 'CALC-08 foundation: ground at annual mean'),
    pipe_t_ins=P(0.075, 'm', 'CALC-08 pipe insulation (A-145)', AS), pipe_OD_ref=P(0.1143, 'm', 'NPS 4 OD (CALC-08 tracing basis)'),
    T_maint=P(20.0, 'degC', 'A-084 oil-line maintain temperature', AS), tracing_SF=P(1.2, '1', 'A-084', AS),
    grid_lo=P(60.0, 'degC', 'CALC-10 LossModel grid'), grid_hi=P(330.0, 'degC', 'CALC-10 LossModel grid'), grid_step=P(2.0, 'delta_degC', 'CALC-10 LossModel grid'),
    cp_water_cool=P(4400.0, 'J/(kg*K)', 'CALC-08 cool-down lumped capacity'), cp_steel_cool=P(500.0, 'J/(kg*K)', 'A-070'),
    cp_filler_cool=P(957.0, 'J/(kg*K)', 'CALC-08'), cp_oil_cool=P(2300.0, 'J/(kg*K)', 'CALC-08'), m_steel_alt1=P(15.0, 't', 'CALC-08 Alt-1 steel', AS),
    cp_conc_cool=P(1050.0, 'J/(kg*K)', 'CALC-08'), steel_frac_alt2=P(0.006, '1', 'CALC-08 Alt-2 tube steel volume fraction', AS), rho_oil_cool=P(900.0, 'kg/m3', 'CALC-08'),
    surf_alt2_L=P(12.0, 'm', 'CALC-08 Alt-2 block = module length'), surf_alt2_W=P(4.8, 'm', 'CALC-08 Alt-2 block = 2 × module width'),
    surf_alt2_H=P(4.8, 'm', 'CALC-08 Alt-2 block = 2 × module height'))
EB['hx'] = dict(
    tube_OD=P(E11['DO'], 'm', 'A-117'), tube_wall=P(E11['WALL'], 'm', 'A-117'), pitch_ratio=P(1.25, '1', 'A-117 triangular'), k_wall=P(E11['KW'], 'W/(m*K)', 'carbon steel'),
    Rf_water=P(E11['RF']['water'], '1', 'A-116 fouling m²K/W', AS), Rf_oil=P(E11['RF']['oil'], '1', 'A-116 fouling m²K/W', AS),
    area_margin=P(E11['AREA_MARGIN'], '1', 'A-115', AS), dp_storage_max=P(E11['DP_STORAGE'], 'Pa', 'A-119', AS), dp_user_max=P(E11['DP_USER'], 'Pa', 'A-119', AS),
    N_max=P(6, '1', 'CALC-11'), L_try=P([2.44, 3.66, 4.88, 6.10], 'm', 'CALC-11 standard lengths'), baffle_ratios=P([0.3, 0.45, 0.6, 0.8, 1.0], '1', 'CALC-11'),
    F_min=P(0.80, '1', 'CALC-11'), bundle_fill=P(0.90, '1', 'A-117'), shell_clearance=P(0.015, 'm', 'A-117'),
    U_start=P(800.0, 'W/(m2*K)', 'CALC-11 iteration start'), it_max=P(80, '1', 'CALC-11'), tol_U=P(1e-6, 'W/(m2*K)', 'CALC-11'),
    tube_v_min=P(0.5, 'm/s', 'CALC-11'), tube_Re_min=P(1e4, '1', 'CALC-11'), shell_Re_min=P(2e3, '1', 'CALC-11'),
    p_storage_oil=P(3.0, 'bar_a', 'CALC-11 oil-side pressure', AS),
    storage_side_base=P('tube', '1', 'CALC-11 (water at 23 bar on tube side)'), storage_side_alt=P('shell', '1', 'CALC-11 (oil on shell side)'),
    period_design=P('D2', '1', 'CALC-11 design inputs: D2 period averages of the cycle'))
EB['aux'] = dict(
    VC_dT=P(10.0, 'K', 'CALC-10 M4: condenser outlet = max T_cold + 10 K'), M_N2=P(28.0134, '1', 'molar mass g/mol (calc10_report)'), M_H2O=P(18.01528, '1', 'molar mass g/mol'),
    M_T66_VC=P(252.0, '1', 'calc10_report VC (kg/kmol basis)'),
    E701_design_factor=P(1.5, '1', 'A-121', AS), E701_area_factor_base=P(1.25, '1', 'A-121', AS), E701_m_cool=P(1.0, 'kg/s', 'A-121', AS),
    E701_U_base=P(500.0, 'W/(m2*K)', 'SRC-54 lower bound'), E701_U_alt=P(20.0, 'W/(m2*K)', 'SRC-54 gas-water cooler'),
    E701_area_factor_alt=P(1.5, '1', 'CALC-11'), E701_Qmin_alt=P(1000.0, 'W', 'CALC-11'), E701_alt_factor=P(3.0, '1', 'CALC-11'),
    dh_vap_T66_E701=P(221e3, 'J/kg', 'A-112 (CALC-11 E-701 Alt-1)'), cp_N2_E701=P(1040.0, 'J/(kg*K)', 'CALC-11'), dT_cool_alt=P(1.0, 'K', 'CALC-11'),
    p_cool=P(23.2, 'bar_a', 'CALC-11 coolant cp pressure'),
    PK601_min=P(15.0, 'kg/h', 'CALC-11'), PK601_factor=P(1.5, '1', 'CALC-11'), PK601_p_out=P(26.0, 'bar_a', 'CALC-11 booster'), PK601_p_in=P(7.0, 'bar_a', 'CALC-11'),
    PK601_eta=P(0.5, '1', 'CALC-11 booster efficiency', AS),
    PK704_design=P(10.0, 'kg/h', 'CALC-11'), charge_window_VC=P(7.0, 'h', 'CALC-11 (vent recovery over the charge window)'))
EB['hydraulics'] = dict(
    roughness=P(E9['EPS'], 'm', 'A-045'), p_ref_water=P(23.2, 'bar_a', 'CALC-09 water property pressure'),
    case_min=P(E9['CASEF']['min'], '1', 'DBP-23 turndown'), case_max=P(E9['CASEF']['max'], '1', 'A-087 max-flow margin', AS),
    v_suction_max=P(E9['VLIM']['suction'], 'm/s', 'DBP-25'), v_discharge_max=P(E9['VLIM']['discharge'], 'm/s', 'DBP-25'),
    eta_pump=P(E9['ETA_P'], '1', 'A-094', AS), eta_motor=P(E9['ETA_M'], '1', 'A-094', AS), SF=P(E9['SF'], '1', 'A-094', AS), head_margin=P(E9['MARG'], '1', 'A-090', AS),
    NPSH3=P(E9['NPSH3'], 'm', 'A-097', AS), IEC=P(E9['IEC'], 'kW', 'A-099 IEC 60072 series'),
    eta_dis=P(0.98, '1', 'A-049', AS), Q_charge=P(2.406, 'MW', 'DBP-08'),
    dp_HX_allowance=P(0.5, 'bar', 'A-088 (initial value only; replaced by the computed HX-D ΔP)', AS), dp_strainer=P(0.10, 'bar', 'A-093', AS),
    dp_headers_alt2=P(0.2, 'bar', 'A-095', AS), K_diffuser=P(2.0, '1', 'A-092', AS),
    diffuser_nps_base=P('3', '1', 'CALC-09 nozzle NPS 3'), diffuser_nps_alt1=P('4', '1', 'CALC-09 NPS 4'),
    dp_ergun=P(4.96e-3 * 0.65, 'm', 'A-098 Sauter mean × sphericity', AS), bed_T=P(230.0, 'degC', 'CALC-09 mean bed temperature'),
    reg_Ntube=P(342 * 4, '1', 'CALC-09 register tubes (4 modules)'), reg_L=P(12.0, 'm', 'CALC-09'), reg_D=P(0.014, 'm', 'CALC-09 tube ID'), reg_K=P(1.5, '1', 'CALC-09 entry/exit'),
    T_hot_ref=P(300.0, 'degC', 'CALC-09 HX-D viscosity reference (oil)'),
    z_base_plinth=P(1.0, 'm', 'A-086 layout'), z_nozzle_below_top=P(0.5, 'm', 'A-086'), z_bot_base=P(1.5, 'm', 'A-086'), z_pump=P(0.5, 'm', 'A-086'), z_hx=P(1.0, 'm', 'A-086'),
    z_alt1_floor=P(0.3, 'm', 'A-086'), z_alt1_bot=P(0.6, 'm', 'A-086'), z_alt1_dist_offset=P(0.25, 'm', 'A-086'), z_alt2_modules=P(2.4, 'm', 'A-086'),
    z_tk302=P(6.0, 'm', 'A-096'), dp_tk302_conn=P(0.05, 'bar', 'CALC-09 connection loss', AS),
    p_S102_g=P(5.0, 'bar_g', 'A-086 S-102 interface (Alt-1)', AS),
    T_cold_restart=P(60.0, 'degC', 'CALC-09 §6 cold restart'), T_pv_clamp=P(149.0, 'degC', 'CALC-09: below 149 °C p_v taken as the 149 °C row (380 Pa, conservative)'),
    T_mu_switch=P(149.0, 'degC', 'CALC-09: below 149 °C μ from CoolProp INCOMP::T66'),
    npsh_nps_base=P('4', '1', 'CALC-09 NPSHa velocity head: pump suction nozzle NPS 4 (Base)'),
    npsh_nps_alt=P('5', '1', 'CALC-09 NPSHa velocity head: pump suction nozzle NPS 5 (Alt)'),
    p_atm=P(101325.0, 'Pa', 'standard atmosphere (blanket and S-102 gauge references)'))
json.dump(EB, open(os.path.join(R, 'config', 'equipment_basis.json'), 'w'), indent=1, ensure_ascii=False)

# ================================================================== hydraulic network (CALC-09, A-086)
NET = {}
for cn, segs in E9['NET'].items():
    NET[cn] = []
    for s in segs:
        fit = [dict(type=k, n=v) for k, v in s['fit'].items()]
        NET[cn].append(dict(tag=s['tag'], circuit=s['circ'], from_=s['frm'], to=s['to'], fluid=s['fluid'], T_C=s['T'], L=s['L'],
                            dz_rule=None, dz=s['dz'], fittings=fit, candidates=s['cands'], service=s['svc'], share=s['share'],
                            nps_python=s['nps']))
# elevation rules (dz depends on CALC-07 geometry): reproduce the CALC-09 expressions symbolically
RULES = {('Base', 'L-101'): 'z_top_b', ('Base', 'L-103'): 'z_pump - z_bot_b', ('Base', 'L-201'): 'z_hx - z_top_b', ('Base', 'L-202'): 'z_pump - z_hx',
         ('Base', 'L-203'): 'z_bot_b - z_pump', ('Alt-1', 'L-101'): 'z_topd1', ('Alt-1', 'L-102'): 'z_pump - z_botd1', ('Alt-1', 'L-201'): 'z_hx - z_topd1',
         ('Alt-1', 'L-202'): 'z_pump - z_hx', ('Alt-1', 'L-203'): 'z_botd1 - z_pump', ('Alt-2', 'L-101'): 'z_mod', ('Alt-2', 'L-102'): '-z_mod',
         ('Alt-2', 'L-201'): 'z_hx - z_mod', ('Alt-2', 'L-202'): 'z_pump - z_hx', ('Alt-2', 'L-203'): 'z_mod - z_pump', ('Alt-2', 'R-401'): 'const'}
for cn in NET:
    for s in NET[cn]:
        s['dz_rule'] = RULES.get((cn, s['tag']), 'const')
HN = dict(meta=dict(title='Hydraulic network (CALC-09 layout)', source='calc09_engine.NET; lengths, elevations, fittings [ASSUMED-ILLUSTRATIVE] A-086',
                    provenance=AS, note='dz_rule: expression in the elevation variables of equipment_basis.hydraulics (const = use dz)'),
          pipe=dict(columns=['nps', 'OD_mm', 'wall_mm'], units=['1', 'mm', 'mm'], rows=[[k, v[0], v[1]] for k, v in E9['PIPE'].items()],
                    source='ASME B36.10M Sch 40 standard dimensions (not opened; VERIFY OI-25)'),
          K3=dict(columns=['type', 'K1', 'Ki', 'Kd'], units=['1', '1', '1', 'in^0.3'], rows=[[k, *v] for k, v in E9['K3'].items()], source='SRC-48 (Darby 3-K), SRC-49 tee run'),
          KFIX=dict(columns=['type', 'K'], units=['1', '1'], rows=[[k, v] for k, v in E9['KFIX'].items()], source='SRC-49 tee branch; A-091 entrance/exit'),
          network=NET)
json.dump(HN, open(os.path.join(R, 'config', 'hydraulic_network.json'), 'w'), indent=1, ensure_ascii=False)

# ================================================================== utilities basis (CALC-13)
A = E13['A']
U = dict(meta=dict(title='Utilities basis (CALC-13)', source='calc13_engine.A (A-131…A-148)'),
    N_cyc=P(A['N_cyc'], '1', 'A-131 / DBP-17'), N_idle=P(A['N_idle'], '1', 'A-131 standby days', AS),
    P_ctrl=P(A['P_ctrl_kW'], 'kW', 'A-132', AS), e_N2=P(A['e_N2_kWh_Nm3'], '1', 'A-133 kWh/Nm³ PSA', AS), e_air=P(A['e_air_kWh_Nm3'], '1', 'A-134 kWh/Nm³', AS),
    IA_bleed=P(A['IA_bleed_Nm3h'], '1', 'A-135 Nm³/h per modulating positioner', AS), IA_leak=P(A['IA_leak'], '1', 'A-135', AS),
    stroke_L=P(A['stroke_L'], 'L', 'A-135', AS), strokes_day=P(A['strokes_day'], '1', 'A-135', AS), rho_N2_n=P(A['rho_N2_n'], 'kg/m3', 'N2 at 0 °C, 1 atm (ideal gas)'),
    idle_N2_frac_alt=P(A['idle_N2_frac_alt'], '1', 'A-136', AS), HT_days=P(A['HT_days'], '1', 'A-137', AS), HT_duty=P(A['HT_duty'], '1', 'A-137', AS),
    HT_base=P(A['HT_base_kW'], 'kW', 'A-137', AS), HT_base_h=P(A['HT_base_h'], 'h', 'A-137', AS), fan_avg=P(A['fan_avg_kW'], 'kW', 'A-138', AS), fan_rated=P(A['fan_rated_kW'], 'kW', 'A-138', AS),
    CW_m3h=P(A['CW_m3h'], '1', 'A-139 m³/h', AS), samp_h_day=P(A['samp_h_day'], 'h', 'A-139', AS), raw_per_DM=P(A['raw_per_DM'], '1', 'A-140', AS), chem_kg_yr=P(A['chem_kg_yr'], 'kg', 'A-141', AS),
    ins_repl=P(A['ins_repl'], '1', 'A-142', AS), rho_ins=P(A['rho_ins'], 'kg/m3', 'A-142', AS), clad_t=P(A['clad_t'], 'm', 'A-142', AS), rho_al=P(A['rho_al'], 'kg/m3', 'A-142'),
    maint=dict(columns=['case', 'strainer', 'filters', 'gaskets', 'absorbents', 'fines'], units=['1', 'kg', 'kg', 'kg', 'kg', 'kg'],
               rows=[[c] + [A['maint'][c][k] for k in ['strainer', 'filters', 'gaskets', 'absorbents', 'fines']] for c in ['Base', 'Alt-1', 'Alt-2']], source='A-143 [ASSUMED-ILLUSTRATIVE]'),
    insp_vessel_per_yr=P(A['insp_vessel_per_yr'], '1', 'A-144', AS), pipe_ins_t=P(A['pipe_ins_t'], 'm', 'A-145', AS), pipe_OD=P(A['pipe_OD'], 'm', 'A-145'),
    EF=P(A['EF'], '1', 'A-147 tCO2/MWh (SRC-21 CEA v22.0)'), EF_sens=P(A['EF_sens'], '1', 'A-147 sensitivity'), cyl_Nm3=P(A['cyl_Nm3'], '1', 'A-148', AS),
    P704=P(A['P704_kW'], 'kW', 'CALC-13', AS), P704_kgh=P(A['P704_kgh'], '1', 'CALC-13 kg/h', AS), P703=P(A['P703_kW'], 'kW', 'CALC-13', AS), P703_h=P(A['P703_h'], 'h', 'CALC-13', AS),
    n_mod=dict(columns=['case', 'n'], units=['1', '1'], rows=[['Base', 4], ['Alt-1', 4], ['Alt-2', 3]], source='CALC-13 modulating valves (FV-401, PV-601A/B or blanket PVs, TV-701)'),
    n_xv=dict(columns=['case', 'n'], units=['1', '1'], rows=[['Base', 12], ['Alt-1', 8], ['Alt-2', 8]], source='CALC-13 on/off valves'),
    vent_noM4=P(166.0, 'kWh', 'CALC-13: CALC-10 base vent energy without M4 (HANDOFF_P10)', 'CALCULATED'),
    N2_hours_alt=P(17.0, 'h', 'CALC-13: Alt N2 spread over non-charge hours'),
    motor_rating_P201=dict(columns=['case', 'kW'], units=['1', 'kW'], rows=[['Base', 4.0], ['Alt-1', 3.0], ['Alt-2', 3.0]], source='CALC-13 connected load (installed motors)'),
    motor_rating_P101=P(11.0, 'kW', 'CALC-13 connected load'), motor_PK601_conn=P(1.006, 'kW', 'CALC-13 connected load PK-601 booster'))
json.dump(U, open(os.path.join(R, 'config', 'utilities_basis.json'), 'w'), indent=1, ensure_ascii=False)

# ================================================================== cost model (CALC-14)
DYN = {'EUSE', 'ENOM', 'ECH', 'ELMWH', 'HTMWH', 'PEAK', 'DM', 'CW', 'OILMU', 'SPENT', 'HAZSOL', 'NHSOL', 'WW', 'INSPHEAT', 'MV', 'AREG', 'NSH', 'ASH',
       'L2', 'L3', 'L4', 'L5', 'VINS', 'AINS', 'VFINS', 'MWAT', 'MOIL', 'MQZ', 'MSAND', 'VCONC', 'HEATUP'}
CM = dict(meta=dict(title='Cost model (CALC-14)', source='calc14_model.py (P, XC, CORR, EQ, Q); single source of inputs', currency='INR 2026',
                    basis='Towler & Sinnott Table 7.2 (USGC Jan 2010, CEPCI 532.9) → CEPCI 812.8; AACE 18R-97 Class 4 (−30 %/+50 %)',
                    status='screening estimate — NOT a vendor quotation and NOT investment grade'),
          inputs=[dict(id=p[0], name=p[1], unit=p[2], low=p[3], base=p[4], high=p[5], source=p[6]) for p in M.P],
          crosscheck=[dict(id=x[0], item=x[1], unit=x[2], value=x[3], source=x[4]) for x in M.XC if x[0] not in ('SHELL', 'HEADS')],
          correlations=[dict(name=k, a=v[0], b=v[1], n=v[2], S_unit=v[3], S_min=v[4], S_max=v[5], source='SRC-64 Towler & Sinnott Table 7.2') for k, v in M.CORR.items()],
          equipment=[dict(case=e[0], tag=e[1], corr=e[2], size_q=e[3], count=e[4], factor=e[5], cls=e[6], lump=e[7], note=e[8]) for e in M.EQ],
          quantities_static=[dict(id=q[0], description=q[2 - 1], unit=q[2], Base=q[3][0], Alt1=q[3][1], Alt2=q[3][2], source=q[4]) for q in M.Q if q[0] not in DYN],
          quantities_dynamic=[dict(id=q[0], description=q[1], unit=q[2], source=q[4], python_reference=dict(Base=q[3][0], Alt1=q[3][1], Alt2=q[3][2])) for q in M.Q if q[0] in DYN],
          constants=dict(cp_concrete_heatup=P(950.0, 'J/(kg*K)', 'CALC-14 HEATUP', AS), m_steel_reg_heatup=P(11.84, 't', 'CALC-14 HEATUP register steel', AS),
                         dT_heatup_solid=P(135.0, 'K', 'CALC-14 HEATUP 25 → 160 °C'), T_heatup_from=P(298.15, 'K', 'CALC-14'),
                         LHT_base=P(40.0, 'm', 'A-125 base traced dead legs', AS), found_ins_t=P(0.5, 'm', 'A-075', AS),
                         clad_growth=P(1.2, '1', 'CALC-14 ×1.2 outer growth on vessels'), sand_share=P(1 / 3, '1', 'CALC-14 2:1 quartzite:sand'),
                         rho_concrete_t=P(2.25, '1', 'CALC-14 t/m³'), rho_oil_ref_T=P(433.15, 'K', 'P16 INC-05 T66 inventory volume at T_cold'),
                         rho_oil_heatup=P(1005.0, 'kg/m3', 'CALC-14 HEATUP T66 density at 25 °C (CoolProp INCOMP)'),
                         cp_fill_a=P(830.0, 'J/(kg*K)', 'PR-F01 quartzite (CALC-14 HEATUP)'), cp_fill_b=P(0.55, 'J/(kg*K)', 'PR-F01 slope per °C'),
                         T_fill_end=P(160.0, 'degC', 'CALC-14 HEATUP fill end temperature'),
                         ref_vessel_D=P(M.D, 'm', 'Crosscheck reference vessel = CALC-07 Base TK-101 (used for LF_cal in every case)'),
                         ref_vessel_L=P(M.L, 'm', 'CALC-07 Base shell length'), ref_vessel_t_shell=P(M.t_s, 'm', 'CALC-07 Base shell thickness'),
                         ref_vessel_t_head=P(M.t_h, 'm', 'CALC-07 Base head thickness'), rho_steel=P(7850.0, 'kg/m3', 'A-171'),
                         head_area_factor=P(1.084, '1', '2:1 head surface factor')))
# P20 (DR-102): the Alt-2 register count follows the sizing (N_modules) instead of the fixed 4 of calc14_model.EQ,
# so that a sensitivity point with 5 modules is not costed as 4 larger registers. Identical at the anchor (NMOD = 4).
for e in CM['equipment']:
    if e['case'] == 'Alt-2' and e['tag'].startswith('TES-301'):
        e['count'] = 'NMOD'
CM['quantities_static'].append(dict(id='NMOD', description='Concrete storage modules TES-301 (count; P20 linked to N_modules in sensitivity runs)',
                                    unit='–', Base=0, Alt1=0, Alt2=4, source='CALC-07 (N_modules); P20 DR-102'))
json.dump(CM, open(os.path.join(R, 'config', 'cost_model.json'), 'w'), indent=1, ensure_ascii=False, default=float)
print('equipment_basis, hydraulic_network, utilities_basis, cost_model written;', len(CM['quantities_static']), 'static /', len(CM['quantities_dynamic']), 'dynamic quantities')
