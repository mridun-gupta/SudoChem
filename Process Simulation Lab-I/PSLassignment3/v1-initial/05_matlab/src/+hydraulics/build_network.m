function H = build_network(H)
%HYDRAULICS.BUILD_NETWORK  Segment list for the configuration with temperatures [K], elevations from the rules,
%   and line sizes chosen by the CALC-09 rule: the first candidate NPS whose velocity at the maximum flow
%   (case_max × design flow; R-401 at the discharge design flow × share) does not exceed the service limit
%   (suction 1.0 m/s, discharge 2.5 m/s, DBP-25). If none passes, the largest candidate is taken and flagged.
key = strrep(H.conf, '-', '_');
S = H.HN.network.(key);
segs = struct([]);
for i = 1:numel(S)
    s = S(i);
    q = struct('tag', s.tag, 'circuit', s.circuit, 'from_', s.from_, 'to', s.to, 'fluid', s.fluid, 'T', s.T_C + 273.15, ...
               'L', s.L, 'dz_rule', s.dz_rule, 'dz', hydraulics.eval_rule(s.dz_rule, H.z, s.dz), 'fittings', s.fittings, ...
               'candidates', {s.candidates}, 'service', s.service, 'share', s.share, 'nps', '', 'ID', NaN, 'OD', NaN, ...
               'v_size', NaN, 'size_ok', false, 'nps_python', s.nps_python);
    if strcmp(q.tag, 'R-401'), mmax = H.flow.dis;
    elseif any(strfind(q.circuit, 'P-201')), mmax = H.flow.dis * H.hy.case_max;
    else, mmax = H.flow.ch * H.hy.case_max;
    end
    fk = strrep(q.tag, '-', '_');
    if isfield(H, 'nps_force') && isfield(H.nps_force, fk), q.candidates = {H.nps_force.(fk)}; end   % P20 sensitivity override
    if strcmp(q.service, 'suction'), vlim = H.hy.v_suction_max; else, vlim = H.hy.v_discharge_max; end
    rows = {};
    for k = 1:numel(q.candidates)
        [q.ID, q.OD] = hydraulics.pipe_dims(H.HN, q.candidates{k}); q.nps = q.candidates{k};
        r = hydraulics.seg_dp(H, q, mmax);
        rows(end + 1, :) = {q.candidates{k}, r.v, r.v <= vlim}; %#ok<AGROW>
        if r.v <= vlim, q.v_size = r.v; q.size_ok = true; break; end
    end
    if ~q.size_ok, q.v_size = r.v; end
    q.sizing = rows;
    if isempty(segs), segs = q; else, segs(end + 1) = q; end %#ok<AGROW>
end
H.segs = segs;
end
