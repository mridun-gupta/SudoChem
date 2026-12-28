function [sel, study] = select_insulation(G, HL, props)
%THERMAL.SELECT_INSULATION  Insulation thickness study (CALC-08 §4) over the grid t_min:step:t_max.
%   t_pp  : first t with max surface T ≤ Ts_PP_max at T_PP, calm (personnel protection)
%   t_loss: first t with daily loss ≤ loss_limit·E_nom at mean ambient, design wind
%   t_econ: t minimising c_ins·V_ins·CRF + Q·t_op·c_heat (V_ins ≈ Σ A_out·t, A-080/081/083)
%   t_sel = max of those found. Empty criteria are reported as NaN (not silently dropped).
ths = HL.t_grid_min:HL.t_grid_step:(HL.t_grid_max + 1e-9);
n = numel(ths); Q = zeros(1, n); Tspp = Q; loss = Q; tcost = Q;
CRF = cost.crf(HL.disc, HL.life);
for i = 1:n
    t = ths(i);
    rm = thermal.case_loss(G, t, HL.T_amb_mean, HL.wind, HL, props);
    rp = thermal.case_loss(G, t, HL.T_PP, 0, HL, props);
    Vins = sum([rm.rows.Aout] * t) * G.N;
    Q(i) = rm.Qtot; Tspp(i) = rp.Ts_max; loss(i) = rm.loss_frac_day;
    tcost(i) = HL.c_ins * Vins * CRF + rm.Qtot * HL.t_op / 3.6e6 * HL.c_heat;     % t_op in s, c_heat per kWh
end
i_pp = find(Tspp <= HL.Ts_PP_max, 1); i_loss = find(loss <= HL.loss_limit, 1); [~, i_ec] = min(tcost);
pick = @(i) ifelse_(isempty(i), NaN, ths(max([i 1])));
sel = struct('t_pp', pick(i_pp), 't_loss', pick(i_loss), 't_econ', ths(i_ec));
sel.t_sel = max([sel.t_pp sel.t_loss sel.t_econ]);   % max ignores NaN
gov = {};
if sel.t_pp == sel.t_sel, gov{end + 1} = 'personnel protection'; end
if sel.t_loss == sel.t_sel, gov{end + 1} = 'loss limit'; end
if sel.t_econ == sel.t_sel, gov{end + 1} = 'economic'; end
sel.governing = strjoin(gov, ', ');
study = struct('t', ths, 'Q', Q, 'Ts_pp', Tspp, 'loss_frac_day', loss, 'cost', tcost, 'CRF', CRF);
end

function v = ifelse_(c, a, b)
if c, v = a; else, v = b; end
end
