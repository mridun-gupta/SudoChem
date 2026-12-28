function r = compute(CM, v, q, conf)
%COST.COMPUTE  CALC-14 cost model for one configuration, item for item as calc14_model.compute():
%   C1 storage / C2 process equipment (Towler Table 7.2 correlations × CEPCI ratio × LF × FX, or lump sums),
%   C3 erection, C4 electrical, C5 civil, C6 structures (factors on process equipment), C7 foundations,
%   C8 piping, C9 valves, C10 instruments + PLC, C11 insulation, C12 heat tracing, C13 initial inventory,
%   C14 direct total, C15 offsites, C16 design & engineering, C17 contingency, C18 commissioning (+ first
%   heat-up × C_heat); FCI. OPEX V1–V9 (variable), F1–F6 (fixed); CRF, ACC, TAC, delivered heat, LCOH,
%   specific CAPEX. q: struct id -> quantity in CALC-14 units for this configuration.
%   Correlation size outside [S_min, S_max] is reported in r.out_of_range (not clipped).
r = struct(); conv = v.CEPCI26 / v.CEPCI10 * v.LF * v.FX;
sto = 0; pro = 0; items = struct('tag', {}, 'cost', {}, 'cls', {}, 'S', {}, 'in_range', {});
E = CM.equipment;
for i = 1:numel(E)
    e = E(i);
    if ~strcmp(e.xCase, conf), continue; end
    if ischar(e.count), cnt = q.(e.count); else, cnt = e.count; end
    if ischar(e.factor), fac = v.(e.factor); else, fac = e.factor; end
    if strcmp(e.corr, 'LUMP')
        ce = cnt * fac * v.(e.lump); S = NaN; inr = true;
    else
        c = CM.correlations(strcmp({CM.correlations.name}, e.corr));
        S = q.(e.size_q);
        ce = cnt * (c.a + c.b * S ^ c.n) * fac * conv;
        inr = S >= c.S_min && S <= c.S_max;
    end
    if strcmp(e.cls, 'Storage'), sto = sto + ce; else, pro = pro + ce; end
    items(end + 1) = struct('tag', e.tag, 'cost', ce, 'cls', e.cls, 'S', S, 'in_range', inr); %#ok<AGROW>
end
C = zeros(1, 18);
C(1) = sto; C(2) = pro;
C(3) = v.FER * (sto + pro); C(4) = v.FEL * pro; C(5) = v.FC * pro; C(6) = v.FS * pro;
C(7) = q.VRCC * (v.CONC + v.REBARQ * v.REBAR + v.FORM) + q.VFINS * v.FDNINS;
C(8) = (q.L2 * q.W2 + q.L3 * q.W3 + q.L4 * q.W4 + q.L5 * q.W5) * v.PIPE * v.PIPEM;
C(9) = (q.NXV * v.XV + q.NCV * v.CV + q.NPSV * v.PSV + q.NNRV * v.NRV) * (1 + q.OILSVC * (v.OILV - 1));
C(10) = q.NINST * v.INST + v.PLC;
C(11) = q.VINS * v.INSMAT + q.AINS * v.INSCLAD;
C(12) = q.LHT * v.HT;
C(13) = q.MWAT * v.DMW + q.MOIL * 1e3 / v.RHOT66 * v.T66L + q.MQZ * v.QZ * v.QZF + q.MSAND * v.SAND ...
        + q.VCONC * (v.CONC * v.CONCHT + v.CONCPL);
C(14) = sum(C(1:13));
C(15) = v.OS * C(14);
C(16) = v.DE * (C(14) - C(13) + C(15));
C(17) = v.X * (C(14) + C(15));
C(18) = v.COMM * C(14) + q.HEATUP * 1e3 * v.CHEAT;
r.C = C; r.FCI = C(14) + C(15) + C(16) + C(17) + C(18);
V = zeros(1, 9);
V(1) = q.ELMWH * 1e3 * v.ELEC; V(2) = q.HTMWH * 1e3 * v.ELEC; V(3) = q.PEAK / v.PF * v.DEMAND * 12;
V(4) = q.DM * v.DMW; V(5) = q.CW * v.CWP; V(6) = q.CHEMQ * v.CHEM; V(7) = q.OILMU * 1e3 / v.RHOT66 * v.T66L;
V(8) = (q.SPENT + q.HAZSOL) * v.HAZ + q.NHSOL * v.NONHAZ + q.WW * v.ETP;
V(9) = q.ECH * q.NCYC * 1e3 * v.CHEAT;
F = zeros(1, 6);
F(1) = v.FTE * v.WAGE; F(2) = v.OVH * F(1); F(3) = v.MAINT * r.FCI; F(4) = v.INSUR * r.FCI;
F(5) = q.NINSP * v.INSPV + q.INSPHEAT * 1e3 * v.CHEAT; F(6) = q.NQTW * v.QTW + q.NQTO * v.QTO;
r.V = V; r.F = F; r.VAR = sum(V); r.FIX = sum(F); r.PACK = 0; r.BYP = 0; r.OPEX = r.VAR + r.FIX - r.BYP;
i_ = v.DISC; n = v.LIFE;
r.CRF = cost.crf(i_, n);
r.ACC = r.FCI * r.CRF; r.TAC = r.ACC + r.OPEX;
r.DELIV = q.EUSE * q.NCYC * v.AVAIL;                     % MWh_th/yr delivered
r.LCOH = r.TAC / (r.DELIV * 1e3);                          % INR per kWh_th
r.SPEC_USE = r.FCI / (q.EUSE * 1e3); r.SPEC_NOM = r.FCI / (q.ENOM * 1e3);
r.MEMO_DT = q.EUSE * q.NCYC * (1 - v.AVAIL) * 1e3 * v.BACKUP;
r.LF = v.LF; r.items = items; r.out_of_range = {items(~[items.in_range]).tag};
end
