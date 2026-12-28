function S = sequence(S, init)
%CTL.SEQUENCE  BPCS commands for the current state (State_Table.csv line-ups) and the regulatory loops used by
%   the tests: FIC-401 minimum flow (split of the recirculation share), PIC-601 split-range N2 admit/vent (Base).
%   Commands are written to S.el.bpcs; interlock overrides and fail-safe values take precedence in ctl.step.
if nargin < 2, init = false; end
st = S.state; b = S.el.bpcs; pp = S.pp; P = S.P;
for tag = {'XV-101', 'XV-103', 'XV-102', 'SP-101', 'P-704', 'P-101A', 'BACKUP'}
    b(ctl.idx(S, tag{1})) = 0;
end
isCh = any(strcmp(st, {'S5', 'S7'})); isDis = any(strcmp(st, {'S6', 'S6b', 'S7'}));
if isCh
    b(ctl.idx(S, 'XV-101')) = 1; b(ctl.idx(S, 'XV-103')) = 1; b(ctl.idx(S, 'SP-101')) = 1;
    if strcmp(S.conf, 'Base'), b(ctl.idx(S, 'P-704')) = 1; end
    if strcmp(S.conf, 'Alt-1'), b(ctl.idx(S, 'P-101A')) = 1; end
end
iA = ctl.idx(S, 'P-201A'); iB = ctl.idx(S, 'P-201B');
if isDis
    if init, b(iA) = 1; b(iB) = 0; end                  % duty A at start; changeover handled by IL-08
else
    b(iA) = 0; b(iB) = 0;
end
if any(strcmp(st, {'S4', 'S5', 'S6', 'S6b', 'S7'})) && strcmp(S.conf, 'Base')
    for v = 'ABCD', for k = '12', b(ctl.idx(S, ['XV-1' v k])) = 1; end, end
end
% FIC-401 minimum-flow control (FAL-201 set point as the minimum continuous flow)
if strcmp(S.conf, 'Base'), fmin = 2.3; else, fmin = 1.9; end
run = max(S.el.pos([iA iB])) > 0.05 || (init && isDis);
if run
    b(ctl.idx(S, 'FV-401')) = min(1, max(0, (fmin / pp.m_dis - S.x.demand) / 0.30));
else
    b(ctl.idx(S, 'FV-401')) = 0;
end
% PIC-601 split range (Base): output > 50 % admits (PV-601A), < 50 % vents (PV-601B)
if strcmp(S.conf, 'Base')
    e = (P.PIC_sp - S.x.PT601) / P.PIC_band;
    b(ctl.idx(S, 'PV-601A')) = min(1, max(0, e)); b(ctl.idx(S, 'PV-601B')) = min(1, max(0, -e - 1));
else
    b(ctl.idx(S, 'PV-601A')) = 0; b(ctl.idx(S, 'PV-601B')) = 0;
end
S.el.bpcs = b;
end
