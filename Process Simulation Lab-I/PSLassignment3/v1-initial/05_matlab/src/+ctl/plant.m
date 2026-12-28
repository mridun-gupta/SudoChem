function S = plant(S, dt)
%CTL.PLANT  Lumped plant proxy (first-order lags, not a process model) driven by the final-element positions:
%   charge flow FT-101 = SP_eff·ṁ_ch·min(XV-101, XV-103)·(1 − XV-102); pump flow FT-201 = speed·ṁ_dis·(demand +
%   0.30·FV-401); user supply TT-302 follows min(T_sp, TT-201 − approach) when the storage flow exceeds 25 % of
%   design, otherwise decays to the user return temperature; Base cushion pressure p = p_sat(T_gas) + m_N2 R T/(M V_g)
%   with V_g changing by the liquid swell/contraction ṁ(1/ρ_h − 1/ρ_c); line/dead-leg and foundation temperatures
%   first-order toward ambient / the no-cooling soil value. Parameters: CC.plant (A-175…A-182) and per_config.
P = S.P; pp = S.pp; x = S.x; el = S.el;
pos = @(tag) el.pos(ctl.idx(S, tag));
tauSP = el.stroke(ctl.idx(S, 'SP-101'));
if dt > 0, x.SPeff = x.SPeff + (pos('SP-101') - x.SPeff) * (1 - exp(-dt / tauSP)); end
x.FT101_target = x.SPeff * pp.m_ch * min(pos('XV-101'), pos('XV-103')) * (1 - pos('XV-102'));
if x.PWR == 0, spd = 0; else, spd = max(pos('P-201A'), pos('P-201B')); end
if spd > 0.01
    x.FT201_target = spd * pp.m_dis * min(1.3, x.demand + 0.30 * pos('FV-401'));
else
    x.FT201_target = 0;
end
if dt > 0
    a = 1 - exp(-dt / P.tau_flow);
    x.FT101 = x.FT101 + (x.FT101_target - x.FT101) * a;
    x.FT201 = x.FT201 + (x.FT201_target - x.FT201) * a;
    if ~isnan(x.FT301_fault), x.FT301 = x.FT301_fault;
    elseif spd > 0.05, x.FT301 = x.FT301 + (11.5 * x.demand - x.FT301) * a;
    else, x.FT301 = x.FT301 * (1 - a); end
    if x.FT201 >= P.min_flow_frac_T302 * pp.m_dis * x.demand
        Tt = min(P.T_user_supply_sp, x.TT201 - P.approach_K); tau = P.tau_T302;
    else
        Tt = P.T_user_return; tau = P.tau_T302_loss;
    end
    x.TT302 = x.TT302 + (Tt - x.TT302) * (1 - exp(-dt / tau));
    % Base cushion: gas volume and N2 inventory
    if strcmp(S.conf, 'Base') && pp.Vg0 > 0
        dv = (1 / pp.rho_h - 1 / pp.rho_c);
        if ~x.gas_fixed, x.Vg = x.Vg + (x.FT201 - x.FT101) * dv * dt; end
        mi = pos('PV-601A') * P.N2_supply_kg_h / 3600 * x.N2; mo = pos('PV-601B') * 50 / 3600;   % vent capacity A-181
        x.mN2 = max(0, x.mN2 + (mi - mo) * dt);
        x.PT601 = pp.p_sat_top + x.mN2 * 8.314462618 * pp.T_gas / (0.0280134 * x.Vg);
    end
    if x.HTPWR == 0 && ~isfield(x, 'TTHT_ramp')
        if strcmp(S.conf, 'Base'), tau = P.tau_deadleg_h * 3600; else, tau = P.tau_line_h * 3600; end
        x.TTHT = x.T_amb + (x.TTHT - x.T_amb) * exp(-dt / tau);
    end
    if x.FANS == 0
        x.TTFND = P.T_fnd_nocool + (x.TTFND - P.T_fnd_nocool) * exp(-dt / (P.tau_fnd_h * 3600));
    end
end
x.PT201 = pp.p_suction + 0.10e5 - x.PDT201;
S.x = x;
end
