function v = active(CM, sel)
%COST.ACTIVE  Active cost inputs for a selection: sel is a struct id -> 'low'|'base'|'high' (or 0/1/2 as the
%   CALC-14 workbook column G); unspecified inputs take the base value. Returns struct id -> value
%   (LF may be [] for the 'low' selection = market-calibrated factor, resolved by the caller).
if nargin < 2 || isempty(sel), sel = struct(); end
v = struct(); I = CM.inputs;
for i = 1:numel(I)
    id = I(i).id; lev = 'base';
    if isfield(sel, id)
        s = sel.(id);
        if isnumeric(s), lv = {'low', 'base', 'high'}; lev = lv{s + 1}; else, lev = s; end
    end
    v.(id) = I(i).(lev);
end
end
