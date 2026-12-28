function i = idx(S, tag)
%CTL.IDX  Index of a final element by tag (error if unknown).
i = find(strcmp(S.el.tag, tag), 1);
if isempty(i), error('ENERGY025:control_logic:badTable', 'Unknown final element %s.', tag); end
end
