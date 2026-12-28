function CC = load_config(ctx)
%CTL.LOAD_CONFIG  Read config/control_config.json (generated from the registers by tools/make_control_config.py)
%   and index it: CC.states, CC.interlocks (with id list), CC.action_map, CC.elements, CC.alarms, CC.plant, CC.tests.
%   Values are SI already (K, Pa, kg/s, s; levels in %, vibration in mm/s RMS).
% ERRORS ENERGY025:control_logic:badTable (missing section or malformed entry)
if isfield(ctx, 'CC'), CC = ctx.CC; return; end
CC = io.read_json(io.find_input('control_config.json', 'config', ctx));
need = {'states', 'interlocks', 'action_map', 'elements', 'alarms', 'plant', 'tests'};
for k = 1:numel(need)
    if ~isfield(CC, need{k})
        error('ENERGY025:control_logic:badTable', 'control_config.json lacks section %s.', need{k});
    end
end
CC.il_ids = {CC.interlocks.id};
CC.state_ids = {CC.states.id};
CC.elem_tags = {CC.elements.tag};
CC.test_ids = {CC.tests.id};
for i = 1:numel(CC.interlocks)
    if ischar(CC.interlocks(i).actions), CC.interlocks(i).actions = {CC.interlocks(i).actions}; end
end
for i = 1:numel(CC.alarms)
    a = CC.alarms(i).active_states;
    if isempty(a), CC.alarms(i).active_states = {}; elseif ischar(a), CC.alarms(i).active_states = {a}; end
end
end
