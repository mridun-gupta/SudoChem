function st = size_storage(cfg, props, EB, E_nom)
%VESSEL.SIZE_STORAGE  Inventory, volumes, geometry, hydrostatic pressure and PRELIMINARY thickness of the
%   storage (CALC-07; Python reference calc07_engine). E_nom [J] from energy_balance capacity.
%
%   Base  (pressurised water, N vertical vessels with 2:1 heads): p_op = p_sat(T_hot + ΔT_sub); M_act = E_nom/Δh;
%         heel, margin, external loop; volumes hot/cold; thermal expansion; gross volume with ullage;
%         candidate search (N, D) minimising shell+head steel within H/D, H, D limits; thickness by thin-wall
%         formula t = P R/(S E − 0.6 P) + CA at bottom pressure P = P_d + ρ g H (EQ-V10). PRELIMINARY — not a
%         code calculation, no ASME/IS compliance is claimed (SR-6).
%   Alt-1 (T66/quartzite thermocline): volumetric capacity of bed (solid ∫cp + oil Δh from SRC-03 rows), bed
%         volume, tank D search (H_bed/D closest to 1 within bearing and span limits), oil inventory, expansion,
%         one-foot shell thickness (screening), bearing pressure.
%   Alt-2 (concrete modules with T66 registers): module energy density, storage volume, modules, register
%         steel/oil, oil inventory, expansion-tank volume.
% OUTPUTS st (SI) with fields per configuration plus st.kind and the cycle-interface fields
%   (V_total, M_water, M_act, V_gross, p_op | parts, V_shell, V_solid, M_oil, V_tk, V_inv, V_reg_oil_cold).
% EQUATIONS EQ-S01, EQ-S06, EQ-V02…V05, EQ-V10, EQ-A5.6b
% ERRORS ENERGY025:equipment_sizing:infeasible (no candidate satisfies the limits)
g = 9.80665;
conf = cfg.configuration;
st = struct('configuration', conf);
switch conf
    case 'Base'
        B = EB.vessel_base;
        Th = B.T_hot; Tc = B.T_cold;                % DBP-13/14 storage window (not the cycle inlet temperatures)
        p_op = props.water.psat(Th + B.dT_sub);
        x = props.water.state([Th; Tc], [p_op; p_op]);
        rh = x(1, 1); rc = x(2, 1); dh = x(1, 2) - x(2, 2);
        M_act = E_nom / dh;
        M_ves = (M_act + B.margin * M_act) / (1 - B.f_dead);
        M_ext = B.V_ext * rc; M_tot = M_ves + M_ext;
        V_lh = M_ves / rh; V_lc = M_ves / rc;
        dV = (V_lh - V_lc) + (M_ext / rh - M_ext / rc);
        dV_ext = M_ext / rh - M_ext / rc;
        V_gross = (V_lh + dV_ext) / (1 - B.f_ullage);
        best = [];
        for N = B.N_candidates(:)'
            for D = B.D_candidates(:)'
                Vh = V_gross / N; Vheads = 2 * pi * D ^ 3 / 24;
                L = (Vh - Vheads) / (pi * D ^ 2 / 4); H = L + D / 2;
                Pb = B.P_design_g + rc * g * H;
                t_s = Pb * (D / 2) / (B.S_allow * B.E_joint - 0.6 * Pb) + B.CA;
                t_h = Pb * D / (2 * B.S_allow * B.E_joint - 0.2 * Pb) + B.CA;
                m_st = N * B.rho_steel * (pi * D * L * t_s + 2 * B.head_area_factor * D ^ 2 * t_h);
                ok = L > 0 && H <= B.H_max && H / D >= B.HD_min && H / D <= B.HD_max && D <= B.D_max;
                if isfield(B, 'force_geometry') && B.force_geometry, ok = L > 0; end   % P20 S-11: limits reported as CON-15
                if ok && (isempty(best) || m_st < best.m_st)
                    best = struct('N', N, 'D', D, 'V_each', Vh, 'L_shell', L, 'H', H, 't_shell', t_s, 't_head', t_h, 'P_bottom_g', Pb, 'm_st', m_st);
                end
            end
        end
        if isempty(best)
            error('ENERGY025:equipment_sizing:infeasible', 'Base: no (N, D) candidate meets the geometry limits (A-057).');
        end
        st = merge(st, best);
        st.p_op = p_op; st.rho_h = rh; st.rho_c = rc; st.dh = dh; st.M_act = M_act; st.M_ves = M_ves; st.M_dead = B.f_dead * M_ves;
        st.M_ext = M_ext; st.M_tot = M_tot; st.dV = dV; st.V_gross = V_gross;
        st.phi_max = (V_lh + dV_ext) / V_gross; st.phi_min = V_lc / V_gross;
        st.steel = best.m_st; st.T_design = Th + B.T_design_add; st.P_design_g = B.P_design_g;
        st.thickness_note = 'PRELIMINARY thin-wall estimate (EQ-V10); not an ASME VIII / IS 2825 calculation; allowable stress secondary (A-047r, VERIFY)';
        % cycle interface
        st.kind = 'water'; st.V_total = V_gross; st.M_water = M_ves;
    case 'Alt-1'
        A = EB.vessel_alt1;
        Th = A.T_hot; Tc = A.T_cold;
        % solid ∫cp dT with the PR-F01 linear correlation cp = a + b·T[°C] (as CALC-07 CA1.2); oil Δh from SRC-03 h rows
        tc = Tc - 273.15; th = Th - 273.15;
        int_cp_s = A.cp_s_a * (th - tc) + A.cp_s_b / 2 * (th ^ 2 - tc ^ 2);
        dh_o = props.t66s.h(Th) - props.t66s.h(Tc);
        rho_oc = props.t66s.rho(Tc); rho_oh = props.t66s.rho(Th);
        e_s = (1 - A.eps) * A.rho_solid * int_cp_s; e_o = A.eps * rho_oc * dh_o; e_v = e_s + e_o;
        V_bed = E_nom / e_v; V_bed_d = V_bed * (1 + A.margin);
        G_eff = (rho_oc + A.K_lat * (1 - A.eps) * (A.rho_solid - rho_oc)) / 1000;
        M_oil_bed = A.eps * V_bed_d * rho_oc;
        best = []; Dc = A.D_candidates(:)';
        if isfield(A, 'HD_force'), Dc = (4 * V_bed_d / (pi * A.HD_force)) ^ (1 / 3); end   % P20 S-11 (Alt-1 aspect)
        for D = Dc
            Ar = pi * D ^ 2 / 4; Hb = V_bed_d / Ar;
            M_oil_tank = M_oil_bed + 2 * A.H_plenum * Ar * rho_oc;
            dV1 = M_oil_tank * (1 / rho_oh - 1 / rho_oc) + A.V_ext * rho_oc * (1 / rho_oh - 1 / rho_oc);
            H_liq = Hb + 2 * A.H_plenum + dV1 / Ar; H_sh = H_liq + A.ullage;
            qb = ((1 - A.eps) * A.rho_solid * Hb + A.eps * rho_oc * Hb + 2 * A.H_plenum * rho_oc) * g + A.q_allow_steel;
            t1 = (A.one_foot_coef * D * (H_liq - A.one_foot_offset) * G_eff / (A.S_allow / 1e6) + A.CA * 1e3) / 1e3;
            ok = qb <= A.q_bearing_max && D <= A.D_max && Hb / D >= A.HD_min && Hb / D <= A.HD_max;
            if isfield(A, 'HD_force'), ok = true; end                                  % limits reported as CON-15
            if ok && (isempty(best) || abs(Hb / D - 1) < abs(best.H_bed / best.D - 1))
                best = struct('D', D, 'H_bed', Hb, 'H_liq', H_liq, 'H_shell', H_sh, 'bearing', qb, 't_one_foot', t1, 'M_oil_tank', M_oil_tank, 'dV_oil', dV1);
            end
        end
        if isempty(best)
            error('ENERGY025:equipment_sizing:infeasible', 'Alt-1: no tank diameter meets bearing/span/aspect limits (A-064/A-065).');
        end
        st = merge(st, best);
        st.e_v = e_v; st.V_bed = V_bed_d; st.G_eff = G_eff; st.filler = (1 - A.eps) * A.rho_solid * V_bed_d; st.oil = best.M_oil_tank;
        st.dh_oil = dh_o; st.int_cp_solid = int_cp_s;
        st.V_gross = pi * best.D ^ 2 / 4 * best.H_shell;
        st.thickness_note = 'one-foot method, SCREENING only; no applicable tank standard at 300 °C (DR-55/DR-58)';
        st.kind = 'comp';
        st.parts = struct('material', {'quartzite', 'T66'}, 'mass_kg', {st.filler, st.oil});
        st.V_shell = pi / 4 * best.D ^ 2 * best.H_shell; st.V_solid = st.filler / A.rho_solid;
        st.M_oil = st.oil + A.V_ext * props.t66.rho(cfg.storage.T_oil_ref);
    case 'Alt-2'
        A = EB.vessel_alt2;
        Th = A.T_hot; Tc = A.T_cold;
        rho_cn = props.concrete.rho;
        int_cp_cn = 0.5 * (props.concrete.cp(Tc) + props.concrete.cp(Th)) * (Th - Tc);   % exact for the linear SRC-13 cp
        e_cn = rho_cn * int_cp_cn;
        dh_o = props.t66s.h(Th) - props.t66s.h(Tc); rho_oc = props.t66s.rho(Tc); rho_oh = props.t66s.rho(Th);
        ID = A.tube_OD - 2 * A.tube_wall;
        V_st = pi / 4 * (A.tube_OD ^ 2 - ID ^ 2) * A.tube_m_per_m3;
        V_oil_t = pi / 4 * ID ^ 2 * A.tube_m_per_m3;
        e_st = V_st * A.rho_steel * A.cp_steel * (Th - Tc);
        e_oil = V_oil_t * rho_oc * dh_o;
        e_mod = (1 - V_st - V_oil_t) * e_cn + e_st + e_oil;
        V_tot = E_nom / e_mod * (1 + A.margin);
        V_m = A.module_L * A.module_W * A.module_H;
        st.N_modules = ceil(V_tot / V_m); st.V_module = V_m; st.V_storage = V_tot; st.e_v = e_mod;
        st.concrete = V_tot * (1 - V_st - V_oil_t) * rho_cn; st.tube_length = V_tot * A.tube_m_per_m3;
        oil_reg = V_tot * V_oil_t;
        st.oil_inventory = oil_reg + A.V_ext + A.V_headers;
        dV2 = st.oil_inventory * rho_oc * (1 / rho_oh - 1 / rho_oc);
        st.V_exp_tank = (dV2 + A.exp_tank_free * st.oil_inventory) / A.exp_tank_fill;
        st.V_gross = V_tot + st.V_exp_tank;
        st.steel_reg = V_st * V_tot * A.rho_steel; st.dh_oil = dh_o;
        st.kind = 'comp';
        rho_ref = props.t66.rho(cfg.storage.T_oil_ref);
        st.parts = struct('material', {'concrete', 'steel', 'T66'}, 'mass_kg', {st.concrete, V_st * V_tot * A.rho_steel, V_oil_t * V_tot * rho_ref});
        st.V_tk = st.V_exp_tank; st.V_inv = st.oil_inventory; st.V_reg_oil_cold = V_oil_t * V_tot;
        st.M_oil = st.oil_inventory * rho_ref;
end
st.E_nom = E_nom;
end

function a = merge(a, b)
f = fieldnames(b);
for i = 1:numel(f), a.(f{i}) = b.(f{i}); end
end
