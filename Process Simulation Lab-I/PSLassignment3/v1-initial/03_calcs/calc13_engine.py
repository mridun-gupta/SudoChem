"""ENERGY-025 P13 — utilities and environmental outputs engine.

Purpose : quantify utilities (per scenario and annual) and environmental outputs
          for Base / Alt-1 / Alt-2 from CALC-07/08/09/10/11 results.
Inputs  : CALC-07/08/10/11 results JSON (03_calcs), assumptions A-131…A-148.
Outputs : CALC-13_results.json (SI units unless the key says kWh, MWh, t, Nm3).
Note    : Python stand-in for MATLAB utilities_model.m (not run in MATLAB).
"""
import json, math, os
import CoolProp.CoolProp as CP

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
c7, c8, c10, c11 = J('CALC-07_results.json'), J('CALC-08_results.json'), J('CALC-10_results.json')['results'], J('CALC-11_results.json')
c10f = J('CALC-10_results_full.json')
kWh = 3.6e6

# ---------------- assumptions (A-131 … A-148) ----------------
A = dict(
    N_cyc=300, N_idle=65,                      # A-131 (DBP: 300 cycles/yr) + standby days
    P_ctrl_kW=1.5, P_ctrl_rng=(0.8, 3.0),      # A-132 PLC/IO/HMI/instruments/UPS/panel cooling
    e_N2_kWh_Nm3=0.32, e_N2_rng=(0.19, 0.50),  # A-133 PSA 99.5 % incl. feed-air compressor
    air_factor=2.9,                            # SRC-56 compressed-air factor at 99.5 %
    e_air_kWh_Nm3=0.11,                        # A-134 compressed air ~7 bar(g)
    IA_bleed_Nm3h=0.3, IA_leak=0.20, stroke_L=10.0, strokes_day=2,  # A-135
    rho_N2_n=1.2506,                           # kg/Nm3 at 0 °C, 1 atm (ideal-gas value)
    idle_N2_frac_alt=0.5,                      # A-136
    HT_days=15, HT_duty=0.6, HT_base_kW=0.3, HT_base_h=200,          # A-137
    fan_avg_kW=0.10, fan_rated_kW=0.25,        # A-138
    CW_m3h=0.5, samp_h_day=0.25,               # A-139 (base SC-701)
    raw_per_DM=1.25,                           # A-140
    chem_kg_yr=10.0,                           # A-141
    ins_repl=0.02, rho_ins=128.0, clad_t=0.7e-3, rho_al=2700.0,      # A-142
    maint=dict(Base=dict(strainer=2, filters=10, gaskets=10, absorbents=5, fines=0),
               **{'Alt-1': dict(strainer=4, filters=5, gaskets=10, absorbents=20, fines=20),
                  'Alt-2': dict(strainer=2, filters=5, gaskets=10, absorbents=20, fines=0)}),  # A-143
    insp_vessel_per_yr=1.0,                    # A-144 base: one of four vessels drained per year
    pipe_ins_t=0.075, pipe_OD=0.1143,          # A-145 (CALC-08 basis)
    EF=0.675, EF_sens=0.710,                   # A-147: CEA v22.0 FY2025-26 / v21.0 FY2024-25 (SRC-21)
    cyl_Nm3=7.0,                               # A-148 N2 cylinder content (47 L, ~150 bar) — option only
    P704_kW=0.1, P704_kgh=10.0, P703_kW=1.5, P703_h=10.0,
)
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pipe_lengths as PLB
LINE_L = {c: PLB.physical(c) for c in ('Base', 'Alt-1', 'Alt-2')}   # P16 INC-04: physical length incl. parallel branches and R-401
T_amb_design = 298.15

def pump_rated_input(case):
    pu = c11['pump_update'][case]
    return pu['P_shaft_rated_new_kW'] / (0.90 * 0.95)          # η_motor 0.90, η_VFD 0.95 (A-097/A-101)

P101_rated_in = 8.794 / (0.90 * 0.95)                          # CALC-09 Alt-1 P-101 shaft (no HX in its path)

res = {}
for case in ['Base', 'Alt-1', 'Alt-2']:
    d, cold = c10[f'{case}|design'], c10[f'{case}|cold_day']
    per = c10f[f'{case}|design']['periods']
    r = dict(scenario={}, annual={}, peak={}, env={}, water={}, consumables={}, waste={})

    # ---------- N2 ----------
    m_N2_day = d['m_U601']
    if case == 'Base':
        rates = c11['aux']['PK-601']['rates_kg_h']
        idle_rate = (rates['H1'] * 1 + rates['H2'] * 8) / 9.0      # A-136 (hold-period average)
        m_N2_idle = idle_rate * 24
        w_boost = c11['aux']['PK-601']['W_iso_W'] / 0.5 / (c11['aux']['PK-601']['design_kg_h'] / 3600) / kWh  # kWh/kg
    else:
        m_N2_idle = A['idle_N2_frac_alt'] * m_N2_day
        w_boost = 0.0                                               # blanket at +5 kPa(g): no booster
    e_N2_kg = A['e_N2_kWh_Nm3'] / A['rho_N2_n'] + w_boost           # kWh per kg N2 delivered
    N2_yr = A['N_cyc'] * m_N2_day + A['N_idle'] * m_N2_idle

    # ---------- instrument air ----------
    n_mod = {'Base': 4, 'Alt-1': 4, 'Alt-2': 3}[case]               # FV-401, PV-601A/B or blanket PVs, TV-701
    n_xv = {'Base': 12, 'Alt-1': 8, 'Alt-2': 8}[case]
    IA_Nm3h = (n_mod * A['IA_bleed_Nm3h'] + n_xv * A['strokes_day'] * A['stroke_L'] / 1000 / 24) * (1 + A['IA_leak'])
    P_IA = IA_Nm3h * A['e_air_kWh_Nm3']                              # kW, continuous

    P_ctrl = A['P_ctrl_kW']
    P_fan = A['fan_avg_kW'] if case != 'Base' else 0.0

    # ---------- per scenario (period averages, kW) ----------
    nmap = {'charge': 'C', 'hold': 'H2', 'discharge': 'D2', 'discharge D1': 'D1', 'hold H1': 'H1'}
    for scen, p in nmap.items():
        pp = per[p]; hrs = pp['dt'] / 3600
        P_pump = pp['energy']['E_el'] / pp['dt'] / 1e3
        if case == 'Base':
            mN2h = c11['aux']['PK-601']['rates_kg_h'][p]
        else:   # Alt: N2 admitted mainly on cool-down/discharge; spread the daily total over non-charge hours
            mN2h = 0.0 if p == 'C' else m_N2_day / 17.0
        P_N2 = mN2h * e_N2_kg
        mk = d['m_M704'] if case == 'Base' else 0.0
        P_704 = (A['P704_kW'] * (c11['aux']['PK-704']['with_M4'] / A['P704_kgh']) / hrs) if (case == 'Base' and p == 'C') else 0.0
        tot = P_pump + P_N2 + P_IA + P_ctrl + P_fan + P_704
        r['scenario'][scen] = dict(period=p, hours=hrs, P_pumps_kW=P_pump, P_N2_kW=P_N2, P_IA_kW=P_IA,
                                   P_controls_kW=P_ctrl, P_fan_kW=P_fan, P_makeup_kW=P_704, P_tracing_kW=0.0,
                                   P_total_kW=tot, N2_kg_h=mN2h, Q_loss_kW=pp['energy']['Q_all'] / pp['dt'] / 1e3)
    tot_day = sum(v['P_total_kW'] * v['hours'] for v in r['scenario'].values())
    r['daily_cycle_kWh_el'] = tot_day

    # ---------- annual electricity (MWh) ----------
    E_pump = A['N_cyc'] * d['W_el'] / kWh / 1e3
    E_N2 = N2_yr * e_N2_kg / 1e3
    E_IA = P_IA * 8760 / 1e3
    E_ctrl = P_ctrl * 8760 / 1e3
    E_fan = P_fan * 8760 / 1e3
    if case == 'Base':
        E_HT = A['HT_base_kW'] * A['HT_base_h'] / 1e3
        E_mu = A['N_cyc'] * A['P704_kW'] * c11['aux']['PK-704']['with_M4'] / A['P704_kgh'] / 1e3
        E_703 = 0.0
    else:
        P_HT = c11['aux']['HT oil lines']['P_alt1_kW' if case == 'Alt-1' else 'P_alt2_kW']
        E_HT = P_HT * A['HT_days'] * 24 * A['HT_duty'] / 1e3
        E_mu = 0.0
        E_703 = A['P703_kW'] * A['P703_h'] / 1e3
    ann = dict(pumps=E_pump, N2_supply=E_N2, instrument_air=E_IA, controls_instr=E_ctrl,
               foundation_fans=E_fan, heat_tracing=E_HT, makeup_pumps=E_mu, transfer_pump=E_703, immersion_heaters=0.0)
    ann['total'] = sum(ann.values())
    r['annual']['electricity_MWh'] = ann
    r['annual']['N2_t'] = N2_yr / 1e3
    r['annual']['N2_Nm3'] = N2_yr / A['rho_N2_n']
    r['annual']['N2_cylinders_if_bottled'] = N2_yr / A['rho_N2_n'] / A['cyl_Nm3']
    r['annual']['IA_Nm3'] = IA_Nm3h * 8760
    r['IA_Nm3h'] = IA_Nm3h
    r['e_N2_kWh_kg'] = e_N2_kg
    r['annual']['E_N2_range_MWh'] = [N2_yr * (e / A['rho_N2_n'] + w_boost) / 1e3 for e in A['e_N2_rng']]
    r['annual']['E_ctrl_range_MWh'] = [p * 8760 / 1e3 for p in A['P_ctrl_rng']]

    # ---------- peak demand (kW) ----------
    if case == 'Base':
        pk_N2 = c11['aux']['PK-601']['design_kg_h'] * e_N2_kg
        coincident = pump_rated_input('Base') + pk_N2 + P_IA + P_ctrl
        connected = 2 * 4.0 + 2 * 1.006 + pk_N2 + 2 * A['P704_kW'] + A['HT_base_kW'] + P_ctrl + P_IA
    elif case == 'Alt-1':
        P_HT = c11['aux']['HT oil lines']['P_alt1_kW']
        coincident = max(P101_rated_in, pump_rated_input('Alt-1')) + P_IA + P_ctrl + A['fan_rated_kW'] + P_HT
        connected = 2 * 11.0 + 2 * 3.0 + A['P703_kW'] + P_HT + 2 * A['fan_rated_kW'] + P_ctrl + P_IA
    else:
        P_HT = c11['aux']['HT oil lines']['P_alt2_kW']
        coincident = pump_rated_input('Alt-2') + P_IA + P_ctrl + A['fan_rated_kW'] + P_HT
        connected = 2 * 3.0 + A['P703_kW'] + P_HT + 2 * A['fan_rated_kW'] + P_ctrl + P_IA
    avg = ann['total'] * 1e3 / 8760
    r['peak'] = dict(coincident_kW=coincident, connected_kW=connected, annual_average_kW=avg,
                     peak_period_avg_kW=max(v['P_total_kW'] for v in r['scenario'].values()))

    # ---------- thermal losses ----------
    vent_kWh = 0.0
    if case == 'Base':
        vent_noM4 = 166.0                                          # CALC-10 vent energy (HANDOFF_P10)
        vent_kWh = vent_noM4 - c11['aux']['E-701 Base']['Q_avg'] * 7 * 3600 / kWh
    q_cyc = dict(vessels=d['Q_tank'] / kWh, piping=d['Q_line'] / kWh, HX_casing=d['Q_hx'] / kWh, vent=vent_kWh)
    q_cyc['total'] = sum(q_cyc.values())
    idle_kW = per['H2']['energy']['Q_all'] / per['H2']['dt'] / 1e3
    Q_yr = (A['N_cyc'] * q_cyc['total'] + A['N_idle'] * idle_kW * 24) / 1e3
    E_use_yr = A['N_cyc'] * d['E_use'] / kWh / 1e3
    r['env']['thermal_loss_per_cycle_kWh'] = q_cyc
    r['env']['thermal_loss_cold_day_kWh'] = (cold['Q_tank'] + cold['Q_line'] + cold['Q_hx']) / kWh + vent_kWh
    r['env']['thermal_loss_annual_MWh'] = Q_yr
    r['env']['idle_day_loss_kWh'] = idle_kW * 24
    r['env']['delivered_heat_annual_MWh'] = E_use_yr
    r['env']['loss_fraction_of_delivered'] = Q_yr / E_use_yr
    r['env']['drive_losses_annual_MWh'] = A['N_cyc'] * d['Q_drive'] / kWh / 1e3
    r['env']['CO2_t'] = ann['total'] * A['EF']
    r['env']['CO2_t_sens'] = ann['total'] * A['EF_sens']

    # ---------- off-gas ----------
    if case == 'Base':
        r['env']['vent'] = dict(N2_t_yr=A['N_cyc'] * d['m_V702N'] / 1e3,
                                steam_t_yr_noM4=A['N_cyc'] * d['m_V702v'] / 1e3,
                                steam_t_yr_M4=A['N_cyc'] * c11['aux']['E-701 Base']['vent_after'] / 1e3,
                                organic_t_yr=0.0)
    else:
        v = d['m_V702v']
        cond = c11['aux']['E-701 Alt-1']['cond'] if case == 'Alt-1' else 0.0
        r['env']['vent'] = dict(N2_t_yr=A['N_cyc'] * d['m_V702N'] / 1e3,
                                T66_vapour_t_yr_no_condenser=A['N_cyc'] * v / 1e3,
                                T66_vapour_t_yr_with_E701=A['N_cyc'] * max(v - cond, 0) / 1e3,
                                T66_condensate_t_yr=A['N_cyc'] * min(cond, v) / 1e3)

    # ---------- water / medium make-up ----------
    if case == 'Base':
        insp = A['insp_vessel_per_yr'] * c7['base']['M_ves_t'] / 4
        mu_M4 = A['N_cyc'] * c11['aux']['PK-704']['with_M4'] / 1e3
        mu_no = A['N_cyc'] * d['m_M704'] / 1e3
        r['water'] = dict(DM_makeup_t_yr_M4=mu_M4, DM_makeup_t_yr_noM4=mu_no, inspection_refill_t_yr=insp,
                          DM_total_t_yr=mu_M4 + insp, raw_water_m3_yr=(mu_M4 + insp) * A['raw_per_DM'],
                          DM_reject_m3_yr=(mu_M4 + insp) * (A['raw_per_DM'] - 1),
                          CW_SC701_m3_yr=A['CW_m3h'] * A['samp_h_day'] * A['N_cyc'],
                          chemicals_kg_yr=A['chem_kg_yr'])
        r['waste']['wastewater_t_yr'] = dict(sample_drain=A['N_cyc'] * d['m_W703'] / 1e3, inspection_drain=insp,
                                             DM_reject=(mu_M4 + insp) * (A['raw_per_DM'] - 1))
        # flash fraction of a 210 °C hot-zone release to atmosphere (hazard input)
        h_l = CP.PropsSI('H', 'T', 483.15, 'Q', 0, 'Water')
        hf = CP.PropsSI('H', 'P', 101325, 'Q', 0, 'Water'); hg = CP.PropsSI('H', 'P', 101325, 'Q', 1, 'Water')
        r['flash_fraction_210C'] = (h_l - hf) / (hg - hf)
        r['vessel_inventory_t'] = c7['base']['M_ves_t'] / 4
        r['stored_gas'] = dict(Vg_m3_range=d['Vg_range'], p_bar_a=c7['base']['p_op_bar'])
        # isothermal expansion energy of cushion gas to atmosphere (upper-bound indicator, ideal gas)
        Vg = d['Vg_range'][1]; p = c7['base']['p_op_bar'] * 1e5
        r['stored_gas']['E_iso_MJ_total'] = p * Vg * math.log(p / 101325) / 1e6
    else:
        rho_c = CP.PropsSI('D', 'T', 298.15, 'P', 101325, 'INCOMP::T66')
        rho_h = CP.PropsSI('D', 'T', 573.15, 'P', 101325, 'INCOMP::T66')
        inv_t = (c7['alt1']['oil_t'] + 3.0 * rho_c / 1e3) if case == 'Alt-1' else c7['alt2']['oil_inventory'] * rho_c / 1e3
        vap = r['env']['vent']
        r['consumables']['oil_inventory_t'] = inv_t
        r['consumables']['oil_degradation_t_yr'] = A['N_cyc'] * d['m_W703'] / 1e3
        r['consumables']['oil_makeup_t_yr_no_condenser'] = A['N_cyc'] * d['m_M704'] / 1e3
        r['consumables']['oil_makeup_t_yr_with_E701_return'] = r['consumables']['oil_degradation_t_yr'] + vap['T66_vapour_t_yr_with_E701']
        r['consumables']['rho_T66_25C'] = rho_c; r['consumables']['rho_T66_300C'] = rho_h
        r['consumables']['bund_m3_110pct_hot'] = 1.1 * (inv_t * 1e3 / rho_h if case == 'Alt-2' else (c7['alt1']['oil_t'] * 1e3 / rho_h))
        r['water'] = dict(DM_total_t_yr=0.0, CW_m3_yr=0.0, note='No process water; fire water and wash-down excluded (host plant)')
        r['waste']['wastewater_t_yr'] = dict(note='none in normal operation; oily run-off from bund is hazardous waste (5.2)')
        r['waste']['spent_oil_t_yr'] = r['consumables']['oil_degradation_t_yr'] + (vap['T66_condensate_t_yr'] if case == 'Alt-1' else 0.0)
        r['waste']['spent_oil_t_yr_if_condensate_returned'] = r['consumables']['oil_degradation_t_yr']

    # ---------- insulation & maintenance waste ----------
    t_ins = c8['cases'][case]['t_ins']
    if case == 'Base':
        D, L = c7['base']['D'], c7['base']['L_shell']; n = 4
        A_in = n * (math.pi * D * L + 2 * 1.084 * D ** 2)
    elif case == 'Alt-1':
        D, H = c7['alt1']['D'], c7['alt1']['H_shell']
        A_in = math.pi * D * H + math.pi * D ** 2 / 4
    else:
        A_in = 2 * (12.0 * 4.8) * 2 + 2 * 4.8 * 4.8 - 12.0 * 4.8   # 12.0 × 4.8 × 4.8 m block, floor excluded
    V_ins_v = A_in * t_ins * 1.1                                      # +10 % for curvature/outer growth
    Do = A['pipe_OD'] + 2 * A['pipe_ins_t']
    V_ins_p = LINE_L[case] * math.pi / 4 * (Do ** 2 - A['pipe_OD'] ** 2)
    A_clad = A_in * 1.2 + LINE_L[case] * math.pi * Do
    m_ins = (V_ins_v + V_ins_p) * A['rho_ins']
    m_clad = A_clad * A['clad_t'] * A['rho_al']
    mw = A['maint'][case]
    r['waste']['insulation'] = dict(V_vessel_m3=V_ins_v, V_pipe_m3=V_ins_p, mass_total_t=m_ins / 1e3,
                                    cladding_t=m_clad / 1e3, annual_repl_kg=A['ins_repl'] * (m_ins + m_clad))
    r['waste']['maintenance_kg_yr'] = dict(mw, total=sum(mw.values()))
    res[case] = r

res['assumptions'] = A
res['units'] = 'kW, kWh, MWh, t, Nm3 as keyed; annual = 300 cycles + 65 standby days'
json.dump(res, open(os.path.join(HERE, 'CALC-13_results.json'), 'w'), indent=1, default=float)

if __name__ == '__main__':
    for c in ['Base', 'Alt-1', 'Alt-2']:
        r = res[c]
        print(c, {k: round(v, 3) for k, v in r['annual']['electricity_MWh'].items()})
        print('  peak', {k: round(v, 2) for k, v in r['peak'].items()}, 'daily kWh', round(r['daily_cycle_kWh_el'], 1))
        print('  scen', {k: round(v['P_total_kW'], 2) for k, v in r['scenario'].items()})
        print('  loss', {k: round(v, 1) for k, v in r['env']['thermal_loss_per_cycle_kWh'].items()}, 'annual MWh', round(r['env']['thermal_loss_annual_MWh'], 1), 'frac', round(r['env']['loss_fraction_of_delivered'], 4))
        print('  CO2', round(r['env']['CO2_t'], 2), 'N2 t', round(r['annual']['N2_t'], 3), 'IA', round(r['IA_Nm3h'], 2), 'vent', {k: round(v, 3) for k, v in r['env']['vent'].items()})
        print('  water', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r['water'].items()})
        print('  waste', json.dumps(r['waste'], default=lambda x: round(x, 3))[:400])
        if c != 'Base': print('  cons', {k: round(v, 3) for k, v in r['consumables'].items()})
        else: print('  flash', round(r['flash_fraction_210C'], 3), r['stored_gas'])
