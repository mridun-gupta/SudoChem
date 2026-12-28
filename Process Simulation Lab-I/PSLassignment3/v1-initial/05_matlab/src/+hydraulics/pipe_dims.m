function [ID, OD] = pipe_dims(HN, nps)
%HYDRAULICS.PIPE_DIMS  Sch 40 inside and outside diameter [m] for an NPS label (ASME B36.10M dimensions, VERIFY OI-25).
rows = HN.pipe.rows;
for i = 1:numel(rows)
    if strcmp(rows{i}{1}, nps)
        OD = rows{i}{2} / 1e3; ID = (rows{i}{2} - 2 * rows{i}{3}) / 1e3; return;
    end
end
error('ENERGY025:equipment_sizing:badNPS', 'NPS %s not in the pipe table.', nps);
end
