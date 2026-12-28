function sc = system_curve(H, which, fr)
%HYDRAULICS.SYSTEM_CURVE  System curve Δp(Q) of a circuit at flow fractions fr (default 0.1:0.05:1.3 of design):
%   static part (independent of flow) and dynamic part (friction + minor + equipment). The pump rated point is on
%   or above this curve; no vendor pump curve is used (none available, SR-2).
if nargin < 3, fr = 0.1:0.05:1.3; end
n = numel(fr); dp = zeros(1, n); st = dp; dyn = dp; Q = dp;
for i = 1:n
    c = hydraulics.circuit(H, which, fr(i));
    dp(i) = c.dp_pump; st(i) = c.static + c.p_end_minus_start; dyn(i) = c.fric + c.equip; Q(i) = c.m;
end
sc = struct('which', which, 'fraction', fr, 'mdot', Q, 'dp', dp, 'dp_static', st, 'dp_dynamic', dyn);
end
