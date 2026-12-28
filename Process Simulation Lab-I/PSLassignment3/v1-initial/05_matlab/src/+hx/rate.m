function r = rate(props, d, m_hot, Thin, m_cold, Tcin, p_user)
%HX.RATE  Off-design rating at fixed area (CALC-11 rate): U scaled by film dependence h ∝ ṁ^0.8 (tube),
%   ṁ^0.55 (shell); ε from the counterflow (1-1) or N-shell relation. Returns U, Q, outlet temperatures.
DO = d.tube_OD_; DI = d.tube_ID_; KW = d.k_wall_; RF = d.RF_;
if strcmp(d.tube_stream, 'storage'), ft = (m_hot / d.hot.m) ^ 0.8; else, ft = (m_cold / d.cold.m) ^ 0.8; end
if strcmp(d.shell_stream, 'storage'), fs = (m_hot / d.hot.m) ^ 0.55; else, fs = (m_cold / d.cold.m) ^ 0.55; end
hi = d.tube.h * ft; ho = d.shell.h * fs;
U = 1 / (1 / ho + RF.(d.shell_fluid) + DO * log(DO / DI) / (2 * KW) + DO / DI * RF.(d.tube_fluid) + DO / (DI * hi));
ph = hx.fprops(props, d.hot.fl, 0.5 * (Thin + d.hot.Tout), d.hot.p); pc = hx.fprops(props, 'water', 433.15, p_user);
Ch = m_hot * ph.cp; Cc = m_cold * pc.cp; Cmin = min(Ch, Cc); Cr = Cmin / max(Ch, Cc);
if strcmp(d.type, '1-1'), e = hx.effectiveness('counter', U * d.A_inst / Cmin, Cr);
else, e = hx.effectiveness('N', U * d.A_inst / Cmin, Cr, d.N); end
Q = e * Cmin * (Thin - Tcin);
r = struct('U', U, 'Q', Q, 'Th_out', Thin - Q / Ch, 'Tc_out', Tcin + Q / Cc);
end
