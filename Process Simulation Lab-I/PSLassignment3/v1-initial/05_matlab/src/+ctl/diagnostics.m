function S = diagnostics(S, Y, Q, dt)
%CTL.DIAGNOSTICS  Generic sensor-failure handling (Control_Philosophy §7): bad PV (out-of-range current),
%   TT-302 cross-check against the energy-balance estimate (deviation > crosscheck_K for crosscheck_delay),
%   end-of-day reconciliation of the charged mass (FT-101 integral vs inventory, tolerance rec_tolerance),
%   position discordance of on/off valves (command vs limit switches).
P = S.P; d = S.diag;
bad = false; f = fieldnames(Q);
for k = 1:numel(f), bad = bad || ~Q.(f{k}); end
est = S.x.TT302;                                       % estimate from TT-201, FT-201 and the HX model (proxy)
if abs(Y.TT302 - est) > P.crosscheck_K, d.xc_timer = d.xc_timer + dt; else, d.xc_timer = 0; end
if bad || d.xc_timer >= P.crosscheck_delay, d.sen = 1; end
d.m_meas = d.m_meas + Y.FT101 * dt; d.m_true = d.m_true + S.x.FT101 * dt;
if S.t >= d.next_rec
    if d.m_true > 0 && abs(d.m_meas - d.m_true) / d.m_true > P.rec_tolerance, d.rec = 1; end
    d.m_meas = 0; d.m_true = 0; d.next_rec = d.next_rec + 86400;
end
el = S.el; zda = false;
for i = 1:numel(el.tag)
    if ~strcmp(el.kind{i}, 'valve') || isempty(strfind(el.tag{i}, 'XV')), continue; end
    c = ctl.effective(S, i);
    if abs(c - el.pos(i)) > 0.5
        zda = true;
    end
end
d.zda = zda;
S.diag = d;
end
