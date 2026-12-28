function [st, acc, per, logm, mu] = run_cycle(M, st0, mch, mk, record)
%CYCLE.RUN_CYCLE  Simulate one daily cycle (D1 C H1 D2 H2) with an explicit fixed step (CALC-10 §2).
%
% INPUTS   M (cycle.build), st0 struct Th, Tc [K], Mh, Mc [kg]; mch charge flow [kg/s];
%          mk = [m_makeup m_drain] [kg/s] (cycle-averaged, applied continuously); record (logical)
% OUTPUTS  st     state at the end of the cycle
%          acc    struct of cycle totals (J, kg, J/K) — streams S-101…S-302, U-601, V-702, M-704, W-703,
%                 losses, electricity, constructive entropy generation sg_* by source
%          per    struct array per period: name, mode, t, acc (period totals), H, S [J, J/K] tank CV at
%                 start/end, stA, stB, gas [mN mv Vg] at start/end
%          logm   [t_h Th Tc Mh Mc Vg mN mv] every record_every steps (state at the start of the step)
%          mu     user-side mass flow [kg/s]
% EQUATIONS EQ-A5.1/EQ-V01 (zone and gas inventories), EQ-A8.15 (enthalpy update, rigid CV at constant p:
%          dU = dH), EQ-E01…E05 (constructive S_gen by source), EQ-V07/V08 (gas state, vent/admission),
%          EQ-B01/B02, EQ-B03 (idle-line restart loss), EQ-H14 (pump electricity)
% UNITS    SI.  ERRORS: propagated ENERGY025:property_models:outOfRange
% NOTES    Line-by-line port of calc10_engine.run_cycle (Python reference, frozen P16), including its
%          handling of a non-converged gas iteration (state kept at the evaluated gas inventory, n_unconv
%          counted). Steel heat capacity of idle lines uses cfg.storage.rho_steel / cp_steel.
% STATUS   P18 implemented.

if nargin < 5, record = false; end
dt = M.num.dt; Ta = M.LM.Ta; F = M.F; S = M.S; Wu = M.Wu;
st = st0;
[~, ~, mN, mv, Vg] = cycle.state_HS(M, st);
st.mN = mN; st.mv = mv;
a301 = ptab.ui(Wu, M.T301); a302 = ptab.ui(Wu, M.T302);
hu301 = a301(1); hu302 = a302(1); su301 = a301(2); su302 = a302(2);
ru = ptab.ui(Wu, 0.5 * (M.T301 + M.T302)); rho_u = ru(3);
mu = M.Q_user / (hu302 - hu301);
acc = acc_init();
nper = numel(M.sched);
per = struct('name', {}, 'mode', {}, 't', {}, 'acc', {}, 'H', {}, 'S', {}, 'stA', {}, 'stB', {}, 'gas', {});
nrec = 0; logm = zeros(ceil(M.t_day / dt / max(M.num.record_every, 1)) + nper, 8);
cold_gas = any(strcmp(M.gas, {'tk', 'cold'}));
eta_d = M.eta_vfd; if ~M.vfd, eta_d = 1.0; end
for ip = 1:nper
    P = M.sched(ip);
    a0 = acc;
    [H_a, S_a, mN_a, mv_a, Vg_a] = cycle.state_HS(M, st); stA = st;
    n = round((P.t_b - P.t_a) / dt);
    Tper = P.t_b - P.t_a;
    E_rs = struct('dis_hot', 0, 'dis_cold', 0, 'ch_hot', 0, 'ch_cold', 0);
    if strcmp(P.mode, 'dis')
        E_rs.dis_hot = restart_loss(M, M.circ.dis_hot, st.Th, M.idle.(P.name));
        E_rs.dis_cold = restart_loss(M, M.circ.dis_cold, M.Tret_hx, M.idle.(P.name));
    elseif strcmp(P.mode, 'ch')
        E_rs.ch_hot = restart_loss(M, M.circ.ch_hot, M.T101, M.idle.(P.name));
        E_rs.ch_cold = restart_loss(M, M.circ.ch_cold, st.Tc, M.idle.(P.name));
    end
    acc.Q_line_restart = acc.Q_line_restart + E_rs.dis_hot + E_rs.dis_cold + E_rs.ch_hot + E_rs.ch_cold;
    for k = 0:n - 1
        Th = st.Th; Tc = st.Tc; Mh = st.Mh; Mc = st.Mc;
        xh = Mh / (Mh + Mc);
        [Qh, Qc] = zone_loss(M, Th, Tc, xh);
        dHh = -Qh * dt; dHc = -Qc * dt; dMh = 0; dMc = 0;
        sg_loss = (Qh * (1 / Ta - 1 / Th) + Qc * (1 / Ta - 1 / Tc)) * dt;
        sg_mix = 0; sg_exch = 0; sg_line = 0; sg_fric = 0; sg_drive = 0; sg_hxd = 0; sg_adm = 0;
        acc.Q_tank = acc.Q_tank + (Qh + Qc) * dt;
        fc = ptab.ui(F, Tc);
        % ------------------------------------------------ make-up / drain (cycle-averaged)
        m_mu = mk(1); m_dr = mk(2);
        fmu = ptab.ui(F, M.T_mu); h_mu = fmu(1);
        dHc = dHc + (m_mu * h_mu - m_dr * fc(1)) * dt;
        if M.water
            dMc = dMc + (m_mu - m_dr) * dt;
        end
        sg_mix = sg_mix + m_mu * ((fc(2) - fmu(2)) - (fc(1) - h_mu) / Tc) * dt;
        acc.H_M704 = acc.H_M704 + m_mu * h_mu * dt; acc.S_M704 = acc.S_M704 + m_mu * fmu(2) * dt; acc.m_M704 = acc.m_M704 + m_mu * dt;
        acc.H_W703 = acc.H_W703 + m_dr * fc(1) * dt; acc.S_W703 = acc.S_W703 + m_dr * fc(2) * dt; acc.m_W703 = acc.m_W703 + m_dr * dt;
        % ------------------------------------------------ charge
        if strcmp(P.mode, 'ch')
            m = mch;
            f101 = ptab.ui(F, M.T101); h101 = f101(1); v101 = 1 / f101(3);
            dp = M.hyd.dp_field_a * (m / M.hyd.mdot_field_n) ^ 2 + M.hyd.dp_field_b;
            W_field = m * v101 * dp;
            Ql = line_loss(M, M.circ.ch_hot, M.T101) + E_rs.ch_hot / Tper;
            h_in = h101 + (W_field - Ql) / m; T_in = ptab.uinv(F, 1, h_in);
            fin = ptab.ui(F, T_in);
            Tm1 = 0.5 * (M.T101 + T_in);
            sg_line = sg_line + Ql * (1 / Ta - 1 / Tm1) * dt;
            sg_fric = sg_fric + W_field / Tm1 * dt;
            acc.Q_line = acc.Q_line + Ql * dt; acc.W_field = acc.W_field + W_field * dt;
            acc.m_S101 = acc.m_S101 + m * dt; acc.H_S101 = acc.H_S101 + m * h101 * dt; acc.S_S101 = acc.S_S101 + m * f101(2) * dt;
            acc.mT_S101 = acc.mT_S101 + m * M.T101 * dt;
            acc.H_S103 = acc.H_S103 + m * h_in * dt; acc.m_S103 = acc.m_S103 + m * dt; acc.mT_S103 = acc.mT_S103 + m * T_in * dt;
            acc.S_S103 = acc.S_S103 + m * fin(2) * dt;
            if M.water
                fh = ptab.ui(F, Th);
                dHh = dHh + m * h_in * dt; dMh = dMh + m * dt;
                sg_mix = sg_mix + m * ((fh(2) - fin(2)) - (fh(1) - h_in) / Th) * dt;
                T_out = Tc; dHc = dHc - m * fc(1) * dt; dMc = dMc - m * dt;
            else
                d = M.dint; T_hc = T_in - d; T_out = Tc + d;
                fo = ptab.ui(F, T_out);
                shc = ptab.ui(S, T_hc); sc = ptab.ui(S, Tc); sh = ptab.ui(S, Th);
                r = m * (fin(1) - fo(1)) / (shc(1) - sc(1));
                dHh = dHh + r * shc(1) * dt; dMh = dMh + r * dt;
                dHc = dHc - r * sc(1) * dt; dMc = dMc - r * dt;
                sg_exch = sg_exch + (m * (fo(2) - fin(2)) + r * (shc(2) - sc(2))) * dt;
                sg_mix = sg_mix + r * ((sh(2) - shc(2)) - (sh(1) - shc(1)) / Th) * dt;
            end
            fo = ptab.ui(F, T_out); h_o = fo(1);
            acc.H_S104 = acc.H_S104 + m * h_o * dt; acc.m_S104 = acc.m_S104 + m * dt; acc.mT_S104 = acc.mT_S104 + m * T_out * dt;
            acc.S_S104 = acc.S_S104 + m * fo(2) * dt;
            Ql2 = line_loss(M, M.circ.ch_cold, T_out) + E_rs.ch_cold / Tper;
            W_sh = 0; W_out = 0;
            if M.has_pump_ch
                pc = M.hyd.pump_ch;
                dpp = pc.dp_fixed + pc.dp_dyn * (m / pc.mdot_n) ^ 2;
                Pel = m / fo(3) * dpp / (M.eta_p * M.eta_m * M.eta_vfd);
                W_sh = Pel * M.eta_m * M.eta_vfd;
                acc.E_P101 = acc.E_P101 + Pel * dt; acc.Q_drive = acc.Q_drive + (Pel - W_sh) * dt;
                sg_drive = sg_drive + (Pel - W_sh) / Ta * dt;
            end
            if strcmp(M.cn, 'Alt-1')
                W_out = m / fo(3) * (M.p102 - M.p);
            end
            h102 = h_o + (W_sh - W_out - Ql2) / m; T102 = ptab.uinv(F, 1, h102);
            f102 = ptab.ui(F, T102);
            diss = W_sh - W_out;
            Tm2 = 0.5 * (T_out + T102);
            sg_line = sg_line + Ql2 * (1 / Ta - 1 / Tm2) * dt;
            sg_fric = sg_fric + diss / Tm2 * dt;
            acc.Q_line = acc.Q_line + Ql2 * dt; acc.W_out_S102 = acc.W_out_S102 + W_out * dt;
            acc.m_S102 = acc.m_S102 + m * dt; acc.H_S102 = acc.H_S102 + m * h102 * dt; acc.S_S102 = acc.S_S102 + m * f102(2) * dt;
            acc.mT_S102 = acc.mT_S102 + m * T102 * dt;
        end
        % ------------------------------------------------ discharge
        if strcmp(P.mode, 'dis')
            if M.water, T_to = Th; else, T_to = Th - M.dint; end
            Qd = M.Q_user - mu * M.dp_u / rho_u + M.Q_shell;
            Tret = M.Tret_hx;
            Qlh = line_loss(M, M.circ.dis_hot, T_to) + E_rs.dis_hot / Tper;
            fto = ptab.ui(F, T_to); fre = ptab.ui(F, Tret);
            m = Qd / (fto(1) - fre(1));
            for it = 1:M.num.disch_flow_iter
                h_a = fto(1) - Qlh / m;
                m = Qd / (h_a - fre(1));
            end
            T_a = ptab.uinv(F, 1, h_a); fa = ptab.ui(F, T_a);
            Tm3 = 0.5 * (T_to + T_a);
            sg_line = sg_line + Qlh * (1 / Ta - 1 / Tm3) * dt;
            s_u = mu * (su302 - su301);
            sg_hxd = sg_hxd + (m * (fre(2) - fa(2)) + s_u + M.Q_shell / Ta) * dt;
            acc.Q_hx_shell = acc.Q_hx_shell + M.Q_shell * dt; acc.W_user = acc.W_user + mu * M.dp_u / rho_u * dt;
            dpp = M.hyd.pump_dis.dp_n * (m / M.hyd.pump_dis.mdot_n) ^ 2;
            Pel = m / fre(3) * dpp / (M.eta_p * M.eta_m * eta_d);
            if ~M.vfd
                Pel = m / fre(3) * (dpp + M.dp_cv) / (M.eta_p * M.eta_m);
            end
            W_sh = Pel * M.eta_m * eta_d;
            Qlc = line_loss(M, M.circ.dis_cold, Tret) + E_rs.dis_cold / Tper;
            h_ret = fre(1) + (W_sh - Qlc) / m; T_ret = ptab.uinv(F, 1, h_ret); fr = ptab.ui(F, T_ret);
            Tm4 = 0.5 * (Tret + T_ret);
            sg_line = sg_line + Qlc * (1 / Ta - 1 / Tm4) * dt;
            sg_fric = sg_fric + W_sh / Tm4 * dt;
            sg_drive = sg_drive + (Pel - W_sh) / Ta * dt;
            acc.E_P201 = acc.E_P201 + Pel * dt; acc.Q_drive = acc.Q_drive + (Pel - W_sh) * dt; acc.Q_line = acc.Q_line + (Qlh + Qlc) * dt;
            acc.m_S201 = acc.m_S201 + m * dt; acc.H_S201 = acc.H_S201 + m * h_a * dt; acc.mT_S201 = acc.mT_S201 + m * T_a * dt;
            acc.S_S201 = acc.S_S201 + m * fa(2) * dt;
            acc.m_S202 = acc.m_S202 + m * dt; acc.H_S202 = acc.H_S202 + m * h_ret * dt; acc.mT_S202 = acc.mT_S202 + m * T_ret * dt;
            acc.S_S202 = acc.S_S202 + m * fr(2) * dt;
            acc.m_S201t = acc.m_S201t + m * dt; acc.H_S201t = acc.H_S201t + m * fto(1) * dt; acc.S_S201t = acc.S_S201t + m * fto(2) * dt;
            acc.m_S301 = acc.m_S301 + mu * dt; acc.m_S302 = acc.m_S302 + mu * dt;
            acc.H_S301 = acc.H_S301 + mu * hu301 * dt; acc.H_S302 = acc.H_S302 + mu * hu302 * dt;
            acc.S_S301 = acc.S_S301 + mu * su301 * dt; acc.S_S302 = acc.S_S302 + mu * su302 * dt;
            if M.water
                fh = ptab.ui(F, Th);
                dHh = dHh - m * fh(1) * dt; dMh = dMh - m * dt;
                dHc = dHc + m * h_ret * dt; dMc = dMc + m * dt;
                sg_mix = sg_mix + m * ((fc(2) - fr(2)) - (fc(1) - h_ret) / Tc) * dt;
            else
                d = M.dint; T_cd = T_ret + d;
                sh = ptab.ui(S, Th); scd = ptab.ui(S, T_cd); sc = ptab.ui(S, Tc);
                r = m * (fto(1) - fr(1)) / (sh(1) - scd(1));
                dHh = dHh - r * sh(1) * dt; dMh = dMh - r * dt;
                dHc = dHc + r * scd(1) * dt; dMc = dMc + r * dt;
                sg_exch = sg_exch + (m * (fto(2) - fr(2)) + r * (scd(2) - sh(2))) * dt;
                sg_mix = sg_mix + r * ((sc(2) - scd(2)) - (sc(1) - scd(1)) / Tc) * dt;
            end
        end
        % ------------------------------------------------ zone update (cold first) + gas iteration
        sc0 = ptab.ui(S, Tc);
        Hc_new = Mc * sc0(1) + dHc; Mc_new = Mc + dMc;
        Tc_new = ptab.uinv(S, 1, Hc_new / Mc_new);
        sh0 = ptab.ui(S, Th);
        Hh_old = Mh * sh0(1);
        Tg_old = cycle.Tgas(M, st); Vg_old = cycle.gas_volume(M, st);
        [mN_o, mv_o, Hg_o, ~, gi_o] = cycle.gas_state(M, Tg_old, Vg_old);
        Th_new = Th; Mh_new = Mh + dMh; Tc_it = Tc_new;
        done = false;
        for it = 0:M.num.gas_iter_max - 1
            stn = struct('Mh', Mh_new, 'Th', Th_new, 'Mc', Mc_new, 'Tc', Tc_it);
            Tg_n = cycle.Tgas(M, stn); Vg_n = cycle.gas_volume(M, stn);
            [mN_n, mv_n, Hg_n, ~, gi_n] = cycle.gas_state(M, Tg_n, Vg_n);
            dN = mN_n - mN_o;
            if dN >= 0
                m_adm = dN; m_vN = 0; m_vv = 0;
            else
                m_adm = 0; m_vN = -dN; m_vv = m_vN * mv_o / mN_o;
            end
            m_evap = mv_n - mv_o + m_vv;
            E_gasflow = m_adm * M.h_adm - m_vN * gi_o(6) - m_vv * gi_o(3);
            Mh_iter = Mh + dMh - (M.water && ~cold_gas) * m_evap;
            Mc_iter = Mc + dMc - (M.water && cold_gas) * m_evap;
            if cold_gas
                Tc_iter = ptab.uinv(S, 1, (Mc * sc0(1) + dHc + E_gasflow - (Hg_n - Hg_o)) / Mc_iter);
                Th_iter = ptab.uinv(S, 1, (Hh_old + dHh) / Mh_iter);
            else
                Tc_iter = Tc_it;
                Th_iter = ptab.uinv(S, 1, (Hh_old + Hg_o + dHh + E_gasflow - Hg_n) / Mh_iter);
            end
            done = abs(Mh_iter - Mh_new) < M.num.tol_gas_M && abs(Th_iter - Th_new) < M.num.tol_gas_T && ...
                   abs(Tc_iter - Tc_it) < M.num.tol_gas_T && abs(Mc_iter - Mc_new) < M.num.tol_gas_M;
            if done, break; end
            Mh_new = Mh_iter; Th_new = Th_iter; Tc_it = Tc_iter; Mc_new = Mc_iter;
        end
        acc.it_max = max(acc.it_max, it); acc.n_steps = acc.n_steps + 1;
        if ~done
            acc.n_unconv = acc.n_unconv + 1; acc.unconv_dT = acc.unconv_dT + abs(Th_iter - Th_new);
            Mh_new = stn.Mh; Th_new = stn.Th; Tc_it = stn.Tc; Mc_new = stn.Mc;
        end
        Tc_new = Tc_it;
        Mh_new = Mh_iter;
        if m_adm > 0
            sg_adm = m_adm * ((gi_n(7) - M.s_adm) - (gi_n(6) - M.h_adm) / Tg_n);
        end
        acc.m_U601 = acc.m_U601 + m_adm; acc.H_U601 = acc.H_U601 + m_adm * M.h_adm; acc.S_U601 = acc.S_U601 + m_adm * M.s_adm;
        acc.m_V702N = acc.m_V702N + m_vN; acc.m_V702v = acc.m_V702v + m_vv;
        acc.H_V702 = acc.H_V702 + m_vN * gi_o(6) + m_vv * gi_o(3);
        acc.S_V702t = acc.S_V702t + m_vN * gi_o(7) + m_vv * gi_o(4);
        acc.H_V702N = acc.H_V702N + m_vN * gi_o(6); acc.S_V702N = acc.S_V702N + m_vN * gi_o(7);
        acc.mT_V702 = acc.mT_V702 + (m_vN + m_vv) * Tg_old;
        acc.m_evap = acc.m_evap + m_evap;
        st.Mh = Mh_new; st.Th = Th_new; st.Mc = Mc_new; st.Tc = Tc_new;
        acc.sg_tank_loss = acc.sg_tank_loss + sg_loss; acc.sg_tank_mix = acc.sg_tank_mix + sg_mix;
        acc.sg_tank_exch = acc.sg_tank_exch + sg_exch; acc.sg_line_loss = acc.sg_line_loss + sg_line;
        acc.sg_friction = acc.sg_friction + sg_fric; acc.sg_drive = acc.sg_drive + sg_drive;
        acc.sg_hxd = acc.sg_hxd + sg_hxd; acc.sg_n2_adm = acc.sg_n2_adm + sg_adm;
        if record && mod(k, M.num.record_every) == 0
            nrec = nrec + 1;
            logm(nrec, :) = [(P.t_a + k * dt) / 3600, Th, Tc, Mh, Mc, Vg_n, mN_n, mv_n];
        end
    end
    [H_b, S_b, mN_b, mv_b, Vg_b] = cycle.state_HS(M, st);
    pa = acc_diff(acc, a0);
    per(ip) = struct('name', P.name, 'mode', P.mode, 't', [P.t_a P.t_b], 'acc', pa, 'H', [H_a H_b], 'S', [S_a S_b], ...
                     'stA', stA, 'stB', st, 'gas', [mN_a mv_a Vg_a; mN_b mv_b Vg_b]);
end
logm = logm(1:nrec, :);
end

% =====================================================================================================
function a = acc_init()
k = {'Q_line_restart', 'Q_tank', 'H_M704', 'S_M704', 'm_M704', 'H_W703', 'S_W703', 'm_W703', 'Q_line', 'W_field', ...
     'm_S101', 'H_S101', 'S_S101', 'mT_S101', 'H_S103', 'm_S103', 'mT_S103', 'S_S103', 'H_S104', 'm_S104', 'mT_S104', 'S_S104', ...
     'E_P101', 'E_P201', 'Q_drive', 'W_out_S102', 'm_S102', 'H_S102', 'S_S102', 'mT_S102', 'Q_hx_shell', 'W_user', ...
     'm_S201', 'H_S201', 'mT_S201', 'S_S201', 'm_S202', 'H_S202', 'mT_S202', 'S_S202', 'm_S201t', 'H_S201t', 'S_S201t', ...
     'm_S301', 'm_S302', 'H_S301', 'H_S302', 'S_S301', 'S_S302', 'm_U601', 'H_U601', 'S_U601', 'm_V702N', 'm_V702v', ...
     'H_V702', 'S_V702t', 'H_V702N', 'S_V702N', 'mT_V702', 'm_evap', 'it_max', 'n_steps', 'n_unconv', 'unconv_dT', ...
     'sg_tank_loss', 'sg_tank_mix', 'sg_tank_exch', 'sg_line_loss', 'sg_friction', 'sg_drive', 'sg_hxd', 'sg_n2_adm'};
a = cell2struct(num2cell(zeros(numel(k), 1)), k, 1);
end

function d = acc_diff(a, b)
f = fieldnames(a); d = a;
for i = 1:numel(f), d.(f{i}) = a.(f{i}) - b.(f{i}); end
d.it_max = a.it_max;
end

function [Qh, Qc] = zone_loss(M, Th, Tc, xh)
L = M.LM; xc = 1 - xh;
sp_h = ptab.ui(L.split, Th); sp_c = ptab.ui(L.split, Tc);
bh = sp_h * xh + ptab.ui(L.hot, Th) + 0.5 * ptab.ui(L.half, Th);
bc = sp_c * xc + ptab.ui(L.cold, Tc) + 0.5 * ptab.ui(L.half, Tc);
qh = bh * (1 + L.ftb); qc = bc * (1 + L.ftb);
switch L.found_role
    case 'cold'
        qc = qc + ptab.ui(L.fnd, Tc);
    case 'split'
        qh = qh + xh * ptab.ui(L.fnd, Th); qc = qc + xc * ptab.ui(L.fnd, Tc);
end
Qh = qh * L.N; Qc = qc * L.N;
end

function q = line_loss(M, idx, T)
q = 0;
for i = idx
    l = M.lines(i);
    q = q + ptab.ui(M.LM.pipe.tab{l.ipipe}, T) * l.L_m * l.n;
end
end

function E = restart_loss(M, idx, T, idle_h)
E = 0;
for i = idx
    l = M.lines(i);
    f = ptab.ui(M.F, T);
    if M.water
        a = ptab.ui(M.F, T + 0.05); b = ptab.ui(M.F, T - 0.05); cpf = (a(1) - b(1)) / 0.1;
    else
        cpf = f(4);
    end
    C = (f(3) * pi / 4 * l.ID_m ^ 2 * cpf + M.rho_steel * pi / 4 * (l.OD_m ^ 2 - l.ID_m ^ 2) * M.cp_steel) * l.L_m * l.n;
    UA = ptab.ui(M.LM.pipe.tab{l.ipipe}, T) * l.L_m * l.n / (T - M.LM.Ta);
    E = E + C * (T - M.LM.Ta) * (1 - exp(-idle_h * UA / C));
end
end
