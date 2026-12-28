function K = kfit(fit, Re, D, HN)
%HYDRAULICS.KFIT  Sum of minor-loss coefficients: Darby 3-K K = K1/Re + Ki(1 + Kd/D_in^0.3) (SRC-48) for valves
%   and fittings; fixed K for tee branch, entrance, exit (SRC-49, A-091). fit: struct array type/n. D in m.
Din = D / 0.0254; K = 0;
t3 = HN.K3.rows; tf = HN.KFIX.rows;
n3 = cellfun(@(r) r{1}, t3, 'UniformOutput', false); nf = cellfun(@(r) r{1}, tf, 'UniformOutput', false);
for i = 1:numel(fit)
    j = find(strcmp(n3, fit(i).type));
    if ~isempty(j)
        r = t3{j}; K = K + fit(i).n * (r{2} / Re + r{3} * (1 + r{4} / Din ^ 0.3));
    else
        j = find(strcmp(nf, fit(i).type));
        if isempty(j)
            error('ENERGY025:equipment_sizing:badFitting', 'Unknown fitting type %s.', fit(i).type);
        end
        K = K + fit(i).n * tf{j}{2};
    end
end
end
