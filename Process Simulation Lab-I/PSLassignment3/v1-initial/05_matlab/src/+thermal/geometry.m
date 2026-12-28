function G = geometry(conf, st, EB)
%THERMAL.GEOMETRY  Heat-loss geometry of the storage unit from the vessel sizing (CALC-08 CASES).
%   G: N, Ti, Tc [K], E_nom [J], ftb (thermal-bridge factor), surf (struct array), found ([] or struct D),
%   C [J/K] lumped heat capacity per unit for the cool-down ODE, roles (cycle loss-table role per surface).
HL = EB.heat_loss;
mk = @(name, geo, kind, Do, L, Ln, A, Lf) struct('name', name, 'geo', geo, 'kind', kind, 'Do', Do, 'L', L, 'Ln', Ln, 'A', A, 'Lf', Lf);
switch conf
    case 'Base'
        B = EB.vessel_base;
        Do = st.D + 2 * st.t_shell; Ah = B.head_area_factor * Do ^ 2;
        surf = [mk('shell', 'cyl', 'vcyl', Do, st.L_shell, st.H, NaN, NaN), ...
                mk('top head', 'pl', 'hup', NaN, NaN, Do / 4, Ah, Do), ...
                mk('bottom head', 'pl', 'hdown', NaN, NaN, Do / 4, Ah, Do)];
        G = struct('N', st.N, 'Ti', B.T_hot, 'Tc', B.T_cold, 'ftb', HL.ftb_base, 'found', []);
        G.C = st.M_ves / st.N * HL.cp_water_cool + st.steel / st.N * HL.cp_steel_cool;
        G.roles = {'split', 'hot', 'cold'}; G.found_role = 'none';
    case 'Alt-1'
        A = EB.vessel_alt1;
        surf = [mk('shell', 'cyl', 'vcyl', st.D, st.H_shell, st.H_shell, NaN, NaN), ...
                mk('roof', 'pl', 'hup', NaN, NaN, st.D / 4, pi * st.D ^ 2 / 4, st.D)];
        G = struct('N', 1, 'Ti', A.T_hot, 'Tc', A.T_cold, 'ftb', HL.ftb_alt, 'found', struct('D', st.D));
        G.C = st.filler * HL.cp_filler_cool + st.oil * HL.cp_oil_cool + HL.m_steel_alt1 * HL.cp_steel_cool;
        G.roles = {'split', 'hot'}; G.found_role = 'cold';
    case 'Alt-2'
        A = EB.vessel_alt2;
        L = HL.surf_alt2_L; W = HL.surf_alt2_W; H = HL.surf_alt2_H;
        surf = [mk('long sides (2)', 'pl', 'vplate', NaN, NaN, H, 2 * L * H, L), ...
                mk('ends (2)', 'pl', 'vplate', NaN, NaN, H, 2 * W * H, W), ...
                mk('top', 'pl', 'hup', NaN, NaN, L * W / (2 * (L + W)), L * W, L)];
        G = struct('N', 1, 'Ti', A.T_hot, 'Tc', A.T_cold, 'ftb', HL.ftb_alt, 'found', struct('D', sqrt(4 * L * W / pi)));
        G.C = st.concrete * HL.cp_conc_cool + HL.steel_frac_alt2 * st.V_storage * A.rho_steel * HL.cp_steel_cool + st.oil_inventory * HL.rho_oil_cool * HL.cp_oil_cool;
        G.roles = {'split', 'half', 'split'}; G.found_role = 'split';
    otherwise
        error('ENERGY025:equipment_sizing:badConfiguration', 'Unknown configuration %s.', conf);
end
G.surf = surf; G.E_nom = st.E_nom; G.configuration = conf;
end
