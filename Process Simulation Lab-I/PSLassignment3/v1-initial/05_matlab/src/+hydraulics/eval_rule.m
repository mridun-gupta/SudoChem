function v = eval_rule(rule, z, const)
%HYDRAULICS.EVAL_RULE  Evaluate an elevation rule such as 'z_pump - z_bot_b' or '-z_mod' from struct z.
%   'const' returns the constant (CALC-09 typed elevation). Only +, − and field names are allowed.
if strcmp(rule, 'const'), v = const; return; end
t = regexp(strrep(rule, ' ', ''), '[+-]?[A-Za-z_][A-Za-z0-9_]*', 'match');
if isempty(t)
    error('ENERGY025:equipment_sizing:badRule', 'Cannot parse elevation rule %s.', rule);
end
v = 0;
for i = 1:numel(t)
    nm = t{i}; sg = 1;
    if any(nm(1) == '+-'), if nm(1) == '-', sg = -1; end; nm = nm(2:end); end
    if ~isfield(z, nm)
        error('ENERGY025:equipment_sizing:badRule', 'Elevation %s in rule %s is not defined.', nm, rule);
    end
    v = v + sg * z.(nm);
end
end
