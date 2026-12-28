function T = tabs()
%GUICTL.TABS  The 13 GUI tabs (union of assignment §21 and Project Instructions §19, DR-01) and what each shows.
%   T(k).id, .title, .kind ('inputs' | 'results' | 'automation' | 'sensitivity' | 'reports'), .content (text).
%   The order is the P17 architecture order (Software_Architecture §9). Test GM-01.
t = {'design_basis', 'Design basis', 'inputs', 'Case meta and design_basis parameters (editable, unit-aware, provenance badges)';
     'streams', 'Streams', 'results', 'Cycle-integrated material streams (material_balance) and circuit stream definitions';
     'operating', 'Operating conditions', 'inputs', 'User interface, daily schedule, drives (editable)';
     'vessel', 'Storage vessel', 'results', 'Vessel sizing, fill levels, insulation, heat loss, cool-down curves';
     'hydraulics', 'Pressure drop and hydraulics', 'results', 'Line table, pump duty and NPSH, system curves (vessel pressure shown separately, SR-4)';
     'equipment', 'Equipment', 'results', 'Equipment list and datasheets (export)';
     'balances', 'Material and energy balances', 'results', 'Energy balance per cycle, closure, material streams';
     'exergy', 'Entropy and exergy', 'results', 'Exergy destruction by source, exergy efficiency, Gouy-Stodola residual';
     'utilities', 'Utilities', 'results', 'Annual electricity breakdown, N2, water, peak demand, environment';
     'economics', 'Economics', 'results', 'CAPEX lines, OPEX, LCOH at Towler and calibrated location factors';
     'automation', 'Automation', 'automation', 'Operating states, alarm/interlock tables, fault-injection replay (control_logic)';
     'sensitivity', 'Sensitivity', 'sensitivity', 'Single-point surrogate evaluation with constraint margins; plan results (tornado, window)';
     'reports', 'Reports', 'reports', 'Validation checks, run files, report/datasheet export'};
T = struct('id', t(:, 1), 'title', t(:, 2), 'kind', t(:, 3), 'content', t(:, 4));
end
