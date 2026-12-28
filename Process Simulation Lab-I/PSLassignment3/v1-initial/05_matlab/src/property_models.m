function props = property_models(cfg, ctx)
%PROPERTY_MODELS  Thermophysical property layer built from data/tables and data/src (SI units).
%
% PURPOSE
%   Return property functions and pre-built uniform tables for water/steam (IAPWS-95 tables generated
%   from CoolProp 8.0.0), nitrogen, Therminol 66 (SRC-03 rows), quartzite (SRC-28), concrete (SRC-13),
%   steel (A-070), insulation-independent air and water transport properties. Step 2 of the main
%   sequence (Software_Architecture §6).
%
% INPUTS
%   cfg  validated SI config (input_validation). Used: cfg.design_basis.T0/P0, cfg.storage.cp_steel,
%        cfg.storage.trouton_J_molK.
%   ctx  START_HERE context (ctx.dirs.tables, ctx.dirs.data_src); optional field ctx.strict (hash
%        mismatch -> error instead of warning).
%
% OUTPUTS (all SI: K, Pa, kg/m3, J/kg, J/(kg K), Pa s, W/(m K))
%   props.T0, props.P0
%   props.water.state(T,p)   -> [rho h s] compressed liquid (bilinear in T and dP = p - psat(T))
%   props.water.at_p(p)      -> uniform table (cols: h s rho cp mu k) on the native 0.2 K grid at fixed p
%   props.water.transport(T,p) -> [cp mu k] (P19)
%   props.air_site (table: rho mu k cp at site pressure), props.ins.k(Tm), props.t66s.* (SRC-03 rows incl. h;
%   mu_low below 149 °C from CoolProp INCOMP) (P19)
%   props.water.psat(T), props.water.mu(T), props.water.k(T)   (mu, k: 25 bar data, SRC-01/05)
%   props.water.h0, props.water.s0     liquid water at (T0, P0) (dead state)
%   props.sat     uniform table T -> [psat rho_v h_v s_v] (saturated vapour)
%   props.n2.state(T,p)      -> [rho h s] (bilinear in T and ln p; ln rho)
%   props.steam.state(T,p)   -> [h s] superheated low-pressure vapour (vent throttling)
%   props.t66.cp/rho/k/mu/pv(T), props.t66.M, .Tb, .dh_vap (Trouton estimate, A-112)
%   props.quartzite.cp(T), props.concrete.cp(T), props.steel.cp(T)
%   props.material(name)     -> uniform table (cols: h s) with h(T0) = s(T0) = 0, from integral of cp
%   props.composite(parts)   -> uniform table (cols: h s) mass-weighted; parts struct array {material, mass_kg}
%   props.air.rho/cp/mu/k(T) (1 atm, SRC-29)
%   props.info               struct array: name, file, source_id, range, scheme
%
% UNITS       SI only; integrals h = int_T0^T cp dT, s = int_T0^T cp/T dT (EQ-S01, EQ-E02 incompressible).
% ASSUMPTIONS A-041 (quartzite bridge 25–125 °C via data node at 298.15 K), U-10r (concrete cp
%             extrapolated below 200 °C), A-070 (steel cp), A-112 (Trouton), T66 cp/rho extrapolated from
%             300.15 K down to 290 K (needed for the T0 reference; flagged).
% EQUATIONS   EQ-S01, EQ-E02, EQ-E06 (reference state), EQ-V06 support (psat)
% DEPENDENCIES +io/read_csv_table, +io/find_input, +io/file_hash, +ptab/ui, +ptab/plin (package renamed from +props: a variable named props shadows a package of the same name)
% ERROR HANDLING ENERGY025:property_models:outOfRange (any call outside a table or allowed range)
%             ENERGY025:io:* (missing/invalid files), warning ENERGY025:io:hashMismatch
%             warning ENERGY025:property_models:extrapolated (allowed extrapolation used at build time)
% TEST CASES  UT-PR-01…05 (tests/test_unit_props.m); LT-13 (dead-state exergy = 0); used by RG-A…D
% TRACEABILITY RTM A§20.2, P§18 property layer; Python reference calc10_props.py
% STATUS      P18 implemented; verified under GNU Octave 8.4.0 (06_tests/logs). MATLAB NOT RUN.

T0 = cfg.design_basis.T0; P0 = cfg.design_basis.P0;
props = struct('T0', T0, 'P0', P0);
props.info = struct('name', {}, 'file', {}, 'source_id', {}, 'range', {}, 'scheme', {});
man = read_manifest(ctx);

% ---------------------------------------------------------------- water, compressed liquid
f = load_wide('water_liquid.csv', {'T_K', 'dP_Pa', 'P_Pa', 'rho', 'h', 's', 'cp', 'mu', 'k'}, ...
              {'K', 'Pa', 'Pa', 'kg/m3', 'J/kg', 'J/(kg*K)', 'J/(kg*K)', 'Pa*s', 'W/(m*K)'}, ctx, man);
D = f.data;
Tg = unique(D(:, 1)); dPg = unique(D(:, 2)); nT = numel(Tg); nP = numel(dPg);
if nT * nP ~= size(D, 1)
    error('ENERGY025:io:badHeader', 'water_liquid.csv is not a full rectangular grid.');
end
W.T = Tg; W.dP = dPg;
W.rho = reshape(D(:, 4), nT, nP); W.h = reshape(D(:, 5), nT, nP); W.s = reshape(D(:, 6), nT, nP);
W.cp = reshape(D(:, 7), nT, nP); W.mu = reshape(D(:, 8), nT, nP); W.k = reshape(D(:, 9), nT, nP);
W.psat = D(1:nT, 3) - D(1:nT, 2);                 % P - dP at the first dP level
W.x0 = Tg(1); W.dx = (Tg(end) - Tg(1)) / (nT - 1);
chk_uniform(Tg, 'water_liquid T grid');
props.water.grid = W;
props.water.psat = @(T) water_psat(W, T);
props.water.state = @(T, p) water_state(W, T, p);
props.water.at_p = @(p) water_at_p(W, p);
props.water.transport = @(T, p) water_state(W, T, p, true);    % [cp mu k] (P19)
x = water_state(W, T0, P0); props.water.h0 = x(2); props.water.s0 = x(3);
props.info(end + 1) = info_rec('water liquid', f, sprintf('%.1f–%.1f K, psat+1 kPa … psat+3 MPa', Tg(1), Tg(end)), 'bilinear (T, dP)');

% ---------------------------------------------------------------- saturated vapour
f = load_wide('water_sat.csv', {'T_K', 'Psat', 'rho_v', 'h_v', 's_v'}, {'K', 'Pa', 'kg/m3', 'J/kg', 'J/(kg*K)'}, ctx, man);
props.sat = utab(f.data(:, 1), f.data(:, 2:5), 'water_sat (psat, rho_v, h_v, s_v)');
props.info(end + 1) = info_rec('saturated vapour', f, sprintf('%.2f–%.2f K', f.data(1, 1), f.data(end, 1)), 'linear in T');

% ---------------------------------------------------------------- nitrogen and low-pressure steam
f = load_wide('n2.csv', {'T_K', 'P_Pa', 'rho', 'h', 's'}, {'K', 'Pa', 'kg/m3', 'J/kg', 'J/(kg*K)'}, ctx, man);
N2 = grid2(f.data, [3 4 5], 'nitrogen'); props.n2.grid = N2;
props.n2.state = @(T, p) gas_state2(N2, T, p, true);
props.info(end + 1) = info_rec('nitrogen', f, '270–630 K, 1 kPa–3 MPa', 'bilinear (T, ln p), ln rho');
f = load_wide('steam_lowp.csv', {'T_K', 'P_Pa', 'h', 's'}, {'K', 'Pa', 'J/kg', 'J/(kg*K)'}, ctx, man);
ST = grid2(f.data, [3 4], 'steam low pressure'); props.steam.grid = ST;
props.steam.state = @(T, p) gas_state2(ST, T, p, false);
props.info(end + 1) = info_rec('steam (superheated, low p)', f, '375–630 K, 500 Pa–101.325 kPa', 'bilinear (T, ln p)');

% ---------------------------------------------------------------- Therminol 66 (SRC-03 rows)
L = load_long('therminol66_manufacturer.csv', ctx, man);
F = load_long('therminol66_fixed_properties.csv', ctx, man);
[Tcp, cp] = rows_of(L, 'T66_cp'); [Tr, rho] = rows_of(L, 'T66_rho'); [Tk, kk] = rows_of(L, 'T66_k');
[Tm, mu] = rows_of(L, 'T66_mu'); [Tpv, pv] = rows_of(L, 'T66_pv');
Tlo_ext = 290.0;                                 % extrapolation of the first segment down to below T0 (flagged)
if T0 < Tcp(1)
    warning('ENERGY025:property_models:extrapolated', ...
        'T66 cp and rho extrapolated from %.2f K down to %.2f K with the first SRC-03 segment (T0 reference).', Tcp(1), Tlo_ext);
end
props.t66.cp = @(T) ptab.plin(Tcp, cp, T, 'T66 cp', Tlo_ext, Tcp(end), 'linear');
props.t66.rho = @(T) ptab.plin(Tr, rho, T, 'T66 rho', Tlo_ext, Tr(end), 'linear');
props.t66.k = @(T) ptab.plin(Tk, kk, T, 'T66 k', Tk(1), Tk(end), 'linear');
props.t66.mu = @(T) ptab.plin(Tm, mu, T, 'T66 mu', Tm(1), Tm(end), 'lny_invx');
props.t66.pv = @(T) ptab.plin(Tpv, pv, T, 'T66 p_v', Tpv(1), Tpv(end), 'lny_invx');
props.t66.M = fixed_of(F, 'T66_molar_mass');
props.t66.Tb = fixed_of(F, 'T66_normal_boiling_point');
props.t66.T_pump_min = fixed_of(F, 'T66_pumpability_300cSt');
props.t66.T_max_bulk = fixed_of(F, 'T66_max_bulk_T');
props.t66.dh_vap = cfg.storage.trouton_J_molK * props.t66.Tb / props.t66.M;   % J/kg (A-112)
props.t66.T_range = [Tlo_ext, Tcp(end)];
props.info(end + 1) = info_rec('Therminol 66', L, sprintf('%.2f–%.2f K (cp, rho down to %.0f K extrapolated)', Tcp(1), Tcp(end), Tlo_ext), ...
    'linear (cp, rho, k); ln y vs 1/T (mu, p_v)');

% ---------------------------------------------------------------- solids
Q = load_long('thermocline_filler.csv', ctx, man);
[Tq, cq] = rows_of(Q, 'quartzite_cp'); [Tq0, cq0] = rows_of(Q, 'quartzite_cp_room');
Tq = [Tq0; Tq]; cq = [cq0; cq];                     % A-041 bridge 25–125 °C through the room-temperature node
props.quartzite.cp = @(T) ptab.plin(Tq, cq, T, 'quartzite cp', Tlo_ext, Tq(end), 'linear');
props.quartzite.rho = fixed_of(Q, 'quartzite_rho_particle');
props.quartzite.k = fixed_of(Q, 'quartzite_k');
C = load_long('concrete_screening.csv', ctx, man);
[Tc_, cc] = rows_of(C, 'concrete_cp');
if strcmp(cfg.configuration, 'Alt-2')     % P23 (P22b-11): warn only where the concrete table is used
    warning('ENERGY025:property_models:extrapolated', ...
        'Concrete cp: two SRC-13 nodes (%.2f, %.2f K) extrapolated linearly outside that span (U-10r).', Tc_(1), Tc_(end));
end
props.concrete.cp = @(T) ptab.plin(Tc_, cc, T, 'concrete cp', Tlo_ext, 700.0, 'linear');
props.concrete.rho = fixed_of(C, 'concrete_rho');
cps = cfg.storage.cp_steel;
props.steel.cp = @(T) cps + 0 * T;                   % A-070 (assumed constant)
props.info(end + 1) = info_rec('quartzite', Q, sprintf('nodes %.2f–%.2f K', Tq(1), Tq(end)), 'linear (A-041 bridge)');
props.info(end + 1) = info_rec('concrete', C, sprintf('nodes %.2f–%.2f K, extrapolated', Tc_(1), Tc_(end)), 'linear (U-10r)');

% ---------------------------------------------------------------- transport properties (P19 users)
Wd = load_long('water_IAPWS95_25bar.csv', ctx, man);
[Twm, wmu] = rows_of(Wd, 'water_mu'); [Twk, wk] = rows_of(Wd, 'water_k');
props.water.mu = @(T) ptab.plin(Twm, wmu, T, 'water mu (25 bar)', Twm(1), Twm(end), 'lny_invx');
props.water.k = @(T) ptab.plin(Twk, wk, T, 'water k (25 bar)', Twk(1), Twk(end), 'linear');
Ad = load_long('air_1atm.csv', ctx, man);
[Ta1, ar] = rows_of(Ad, 'air_rho'); [Ta2, ac] = rows_of(Ad, 'air_cp'); [Ta3, am] = rows_of(Ad, 'air_mu'); [Ta4, ak] = rows_of(Ad, 'air_k');
props.air.rho = @(T) ptab.plin(Ta1, ar, T, 'air rho', Ta1(1), Ta1(end), 'linear');
props.air.cp = @(T) ptab.plin(Ta2, ac, T, 'air cp', Ta2(1), Ta2(end), 'linear');
props.air.mu = @(T) ptab.plin(Ta3, am, T, 'air mu', Ta3(1), Ta3(end), 'linear');
props.air.k = @(T) ptab.plin(Ta4, ak, T, 'air k', Ta4(1), Ta4(end), 'linear');

% ---------------------------------------------------------------- P19 tables: air at site pressure, insulation k(T), T66 SRC-03 rows
f = load_wide('air_site.csv', {'T_K', 'rho', 'mu', 'k', 'cp'}, {'K', 'kg/m3', 'Pa*s', 'W/(m*K)', 'J/(kg*K)'}, ctx, man);
props.air_site = utab(f.data(:, 1), f.data(:, 2:5), 'air at site pressure (rho mu k cp)');
props.info(end + 1) = info_rec('air (site pressure)', f, '240–700 K', 'linear in T');
f = load_wide('insulation_minwool.csv', {'Tm_K', 'k'}, {'K', 'W/(m*K)'}, ctx, man);
Ti = f.data(:, 1); ki = f.data(:, 2);
props.ins.k = @(Tm) ins_k(Ti, ki, Tm);
props.ins.range = [Ti(1) Ti(end)];
props.info(end + 1) = info_rec('mineral wool k(Tm)', f, sprintf('%.2f–%.2f K, held constant outside (CALC-08 rule, flagged)', Ti(1), Ti(end)), 'linear in Tm');
f = load_wide('t66_src03.csv', {'T_K', 'rho', 'cp', 'k', 'mu', 'pv', 'h'}, {'K', 'kg/m3', 'J/(kg*K)', 'W/(m*K)', 'Pa*s', 'Pa', 'J/kg'}, ctx, man);
S3 = f.data;
props.t66s.rows = S3;
props.t66s.h = @(T) ptab.plin(S3(:, 1), S3(:, 7), T, 'T66 h (SRC-03 rows)', S3(1, 1), S3(end, 1), 'linear');
props.t66s.rho = @(T) ptab.plin(S3(:, 1), S3(:, 2), T, 'T66 rho (SRC-03 rows)', S3(1, 1), S3(end, 1), 'linear');
props.t66s.cp = @(T) ptab.plin(S3(:, 1), S3(:, 3), T, 'T66 cp (SRC-03 rows)', S3(1, 1), S3(end, 1), 'linear');
props.t66s.k = @(T) ptab.plin(S3(:, 1), S3(:, 4), T, 'T66 k (SRC-03 rows)', S3(1, 1), S3(end, 1), 'linear');
fm = load_wide('t66_mu_incomp.csv', {'T_K', 'mu'}, {'K', 'Pa*s'}, ctx, man);
Mi = fm.data;
props.t66s.mu_low = @(T) exp(ptab.plin(Mi(:, 1), log(Mi(:, 2)), T, 'T66 mu (CoolProp INCOMP, < 149 °C)', Mi(1, 1), Mi(end, 1), 'linear'));
props.info(end + 1) = info_rec('Therminol 66 rows incl. h', f, '300.15–633.15 K', 'linear; h referenced to 0 °F (bulletin)');

% ---------------------------------------------------------------- material enthalpy/entropy tables
dTm = 0.02;                                                 % as calc10_props.Solidlike
Tmat = (Tlo_ext:dTm:Tcp(end) - 1e-9)';                      % 290 … 633.14 K
props.mat_grid = Tmat;
cpf = struct('T66', props.t66.cp, 'quartzite', props.quartzite.cp, 'concrete', props.concrete.cp, 'steel', props.steel.cp);
mats = fieldnames(cpf);
for i = 1:numel(mats)
    props.mat.(mats{i}) = mat_table(Tmat, cpf.(mats{i})(Tmat), T0, mats{i});
end
props.material = @(name) props.mat.(name);
props.composite = @(parts) composite(props, parts);
end

% =====================================================================================================
function man = read_manifest(ctx)
p = fullfile(ctx.root, 'data', 'manifest.csv');
txt = fileread(p); L = regexp(txt, '\r?\n', 'split'); L = L(~cellfun(@isempty, L));
man = struct('file', {}, 'sha', {});
for i = 2:numel(L)
    m = regexp(L{i}, '^([^,]+),', 'tokens', 'once');
    h = regexp(L{i}, '([0-9a-f]{64})', 'tokens', 'once');
    if ~isempty(m) && ~isempty(h)
        man(end + 1) = struct('file', m{1}, 'sha', h{1}); %#ok<AGROW>
    end
end
end

function check_manifest(p, ctx, man)
rel = strrep(p, [ctx.root filesep], '');
rel = strrep(rel, '\', '/');
k = find(strcmp({man.file}, rel), 1);
if isempty(k)
    error('ENERGY025:io:noProvenance', '%s is not listed in data/manifest.csv.', rel);
end
h = io.file_hash(p);
if ~strcmp(h, man(k).sha)
    if isfield(ctx, 'strict') && ctx.strict
        error('ENERGY025:io:hashMismatch', '%s: SHA-256 differs from data/manifest.csv.', rel);
    end
    warning('ENERGY025:io:hashMismatch', '%s: SHA-256 differs from data/manifest.csv.', rel);
end
end

function f = load_wide(name, req, units, ctx, man)
p = io.find_input(name, 'tables', ctx);
check_manifest(p, ctx, man);
f = io.read_csv_table(p, struct('format', 'wide', 'required', {req}, 'units', {units}));
end

function f = load_long(name, ctx, man)
p = io.find_input(name, 'data_src', ctx);
check_manifest(p, ctx, man);
f = io.read_csv_table(p, struct('format', 'long', 'required', {{'quantity', 'value', 'unit', 'T_K', 'source_id'}}));
end

function [T, v] = rows_of(f, q)
r = f.rows(strcmp({f.rows.quantity}, q));
if isempty(r)
    error('ENERGY025:io:missingValue', '%s: no rows for quantity %s.', f.file, q);
end
T = str2double({r.T_K})'; v = str2double({r.value})';
for i = 1:numel(r)
    [v(i), ~] = units.to_si(v(i), r(i).unit);
end
if any(isnan(T)) || any(isnan(v))
    error('ENERGY025:io:missingValue', '%s: non-numeric T or value for %s.', f.file, q);
end
[T, o] = sort(T); v = v(o);
end

function v = fixed_of(f, q)
r = f.rows(strcmp({f.rows.quantity}, q));
if numel(r) ~= 1
    error('ENERGY025:io:missingValue', '%s: expected one row for %s, found %d.', f.file, q, numel(r));
end
[v, ~] = units.to_si(str2double(r.value), r.unit);
end

function r = info_rec(name, f, range, scheme)
sid = '';
if isfield(f, 'meta') && isfield(f.meta, 'source_id'), sid = f.meta.source_id; end
if isempty(sid) && isfield(f, 'rows'), sid = strjoin(unique({f.rows.source_id}), '; '); end
r = struct('name', name, 'file', f.file, 'source_id', sid, 'range', range, 'scheme', scheme);
end

function chk_uniform(x, name)
d = diff(x);
if any(abs(d - mean(d)) > 1e-6 * abs(mean(d)))
    error('ENERGY025:io:badHeader', '%s is not uniform.', name);
end
end

function t = utab(x, Y, name)
chk_uniform(x, name);
t = struct('x0', x(1), 'dx', (x(end) - x(1)) / (numel(x) - 1), 'n', numel(x), 'y', Y, 'name', name);
end

function ps = water_psat(W, T)
ps = zeros(size(T));
for k = 1:numel(T)
    ps(k) = lin1(W, W.psat, T(k), 'water psat');
end
end

function y = lin1(W, col, T, name)
u = (T - W.x0) / W.dx; i = floor(u);
if i < 0 || u > numel(W.T) - 1 || T ~= T
    error('ENERGY025:property_models:outOfRange', '%s: T = %.6g K outside [%.6g, %.6g] K.', name, T, W.T(1), W.T(end));
end
if i >= numel(W.T) - 1, i = numel(W.T) - 2; end
f = u - i; y = col(i + 1) * (1 - f) + col(i + 2) * f;
end

function out = water_state(W, T, p, tr)
if nargin < 4, tr = false; end
T = T(:); p = p(:) + 0 * T; T = T + 0 * p;
out = zeros(numel(T), 3);
for k = 1:numel(T)
    ps = lin1(W, W.psat, T(k), 'water liquid');
    d = p(k) - ps;
    if d < W.dP(1) - 1e-6 || d > W.dP(end)
        error('ENERGY025:property_models:outOfRange', ...
            'water liquid: p = %.6g Pa at T = %.4g K gives p - psat = %.4g Pa outside [%.4g, %.4g] Pa (not compressed liquid or > table).', ...
            p(k), T(k), d, W.dP(1), W.dP(end));
    end
    j = find(W.dP <= d, 1, 'last'); if isempty(j), j = 1; end
    if j >= numel(W.dP), j = numel(W.dP) - 1; end
    g = (d - W.dP(j)) / (W.dP(j + 1) - W.dP(j));
    u = (T(k) - W.x0) / W.dx; i = min(floor(u), numel(W.T) - 2); f = u - i;
    a = @(M) (M(i + 1, j) * (1 - f) + M(i + 2, j) * f) * (1 - g) + (M(i + 1, j + 1) * (1 - f) + M(i + 2, j + 1) * f) * g;
    if tr
        out(k, :) = [a(W.cp), a(W.mu), a(W.k)];
    else
        out(k, :) = [a(W.rho), a(W.h), a(W.s)];
    end
end
end

function t = water_at_p(W, p)
% uniform table at fixed p on the native grid, trimmed to the compressed-liquid part
ok = (p - W.psat) >= W.dP(1) & (p - W.psat) <= W.dP(end);
i1 = find(ok, 1, 'first'); i2 = find(~ok(i1:end), 1, 'first');
if isempty(i2), i2 = numel(W.T); else, i2 = i1 + i2 - 2; end
if isempty(i1) || i2 - i1 < 2
    error('ENERGY025:property_models:outOfRange', 'water at p = %.6g Pa: no compressed-liquid range in the table.', p);
end
T = W.T(i1:i2);
Y = water_state(W, T, p); Z = water_state(W, T, p, true);
t = struct('x0', T(1), 'dx', W.dx, 'n', numel(T), 'y', [Y(:, [2 3 1]) Z], ...
           'name', sprintf('water liquid at p = %.6g Pa (h s rho cp mu k)', p), 'p', p);
end

function G = grid2(D, cols, name)
Tg = unique(D(:, 1)); Pg = unique(D(:, 2)); nT = numel(Tg); nP = numel(Pg);
if nT * nP ~= size(D, 1)
    error('ENERGY025:io:badHeader', '%s table is not a full rectangular grid.', name);
end
chk_uniform(Tg, [name ' T grid']);
G.T = Tg; G.lnP = log(Pg); G.x0 = Tg(1); G.dx = (Tg(end) - Tg(1)) / (nT - 1); G.name = name;
G.Y = cell(1, numel(cols));
for c = 1:numel(cols)
    G.Y{c} = reshape(D(:, cols(c)), nT, nP);
end
end

function out = gas_state2(G, T, p, has_rho)
T = T(:); p = p(:) + 0 * T; T = T + 0 * p;
nc = numel(G.Y); out = zeros(numel(T), nc);
for k = 1:numel(T)
    u = (T(k) - G.x0) / G.dx; i = floor(u); lp = log(p(k));
    if i < 0 || u > numel(G.T) - 1 || lp < G.lnP(1) - 1e-12 || lp > G.lnP(end) + 1e-12 || T(k) ~= T(k)
        error('ENERGY025:property_models:outOfRange', '%s: (T, p) = (%.6g K, %.6g Pa) outside [%.6g, %.6g] K x [%.6g, %.6g] Pa.', ...
            G.name, T(k), p(k), G.T(1), G.T(end), exp(G.lnP(1)), exp(G.lnP(end)));
    end
    i = min(i, numel(G.T) - 2); f = u - i;
    j = find(G.lnP <= lp, 1, 'last'); if isempty(j), j = 1; end
    j = min(j, numel(G.lnP) - 1); g = (lp - G.lnP(j)) / (G.lnP(j + 1) - G.lnP(j));
    for c = 1:nc
        M = G.Y{c};
        if has_rho && c == 1, M = log(M); end
        v = (M(i + 1, j) * (1 - f) + M(i + 2, j) * f) * (1 - g) + (M(i + 1, j + 1) * (1 - f) + M(i + 2, j + 1) * f) * g;
        if has_rho && c == 1, v = exp(v); end
        out(k, c) = v;
    end
end
end

function t = mat_table(T, cp, T0, name)
cp = cp(:);
h = [0; cumsum(0.5 * (cp(2:end) + cp(1:end - 1)) .* diff(T))];
g = cp ./ T;
s = [0; cumsum(0.5 * (g(2:end) + g(1:end - 1)) .* diff(T))];
u = (T0 - T(1)) / (T(2) - T(1)); i = floor(u); f = u - i;
h = h - (h(i + 1) * (1 - f) + h(i + 2) * f);
s = s - (s(i + 1) * (1 - f) + s(i + 2) * f);
t = struct('x0', T(1), 'dx', T(2) - T(1), 'n', numel(T), 'y', [h s], 'name', [name ' (h s), ref T0']);
end

function t = composite(props, parts)
M = sum([parts.mass_kg]);
Y = 0; w = struct();
for i = 1:numel(parts)
    m = props.mat.(parts(i).material);
    w.(parts(i).material) = parts(i).mass_kg / M;
    Y = Y + parts(i).mass_kg / M * m.y;
end
t = props.mat.(parts(1).material);
t.y = Y; t.M = M; t.w = w; t.name = sprintf('composite (%s), h s ref T0', strjoin({parts.material}, '+'));
end

function k = ins_k(Ti, ki, Tm)
% mineral-wool k at layer mean temperature; CALC-08 holds the end values outside the rows (np.interp)
k = zeros(size(Tm));
for j = 1:numel(Tm)
    if Tm(j) <= Ti(1), k(j) = ki(1);
    elseif Tm(j) >= Ti(end), k(j) = ki(end);
    else
        i = find(Ti <= Tm(j), 1, 'last');
        k(j) = ki(i) + (ki(i + 1) - ki(i)) * (Tm(j) - Ti(i)) / (Ti(i + 1) - Ti(i));
    end
end
end
