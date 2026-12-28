function tests = test_layout(ctx)
%TEST_LAYOUT  P17 layout checks (not engine tests). Category 'layout'.
%   L-01 root resolved by marker and equals folder of START_HERE
%   L-02 path contains src and tests but not root, gui, docs, tools
%   L-03 each of the 13 modules resolves to exactly one file under src
%   L-04 each stub raises ENERGY025:<module>:notImplemented
%   L-05 START_HERE called from another working directory gives same root
%   L-06 implemented modules (P18, P19, P20: all 13) carry the full P17 header and no notImplemented stub
mods = {'input_validation','property_models','material_balance','energy_balance', ...
        'entropy_exergy','equipment_sizing','utilities_model','control_logic','economics', ...
        'sensitivity_optimisation','validation_checks','reporting_plots','main'};
tests = struct('name', {}, 'fn', {}, 'category', {}, 'platform', {});
tests(end+1) = mk('L-01', @() tf.assert_true(exist(fullfile(ctx.root, 'energy025_project.json'), 'file') == 2 ...
    && exist(fullfile(ctx.root, 'START_HERE.m'), 'file') == 2, 'marker/START_HERE not at root'));
tests(end+1) = mk('L-02', @() check_path(ctx));
for k = 1:numel(mods)
    m = mods{k};
    tests(end+1) = mk(['L-03-' m], @() check_unique(ctx, m)); %#ok<AGROW>
end
impl = {'input_validation','property_models','material_balance','energy_balance','entropy_exergy', ...
        'equipment_sizing','utilities_model','control_logic','economics','validation_checks', ...
        'sensitivity_optimisation','reporting_plots','main'};   % P18 + P19 + P20 (all 13)
for k = 1:numel(mods)
    m = mods{k};
    if any(strcmp(m, impl))
        tests(end+1) = mk(['L-06-' m], @() check_impl(ctx, m)); %#ok<AGROW>
    else
        tests(end+1) = mk(['L-04-' m], @() tf.assert_error(@() feval(m), ['ENERGY025:' m ':notImplemented'])); %#ok<AGROW>
    end
end
tests(end+1) = mk('L-05', @() check_other_dir(ctx));
end

function t = mk(name, fn)
t = struct('name', name, 'fn', fn, 'category', 'layout', 'platform', 'any');
end

function check_path(ctx)
p = strsplit(path, pathsep);
tf.assert_true(any(strcmp(p, fullfile(ctx.root, 'src'))), 'src not on path');
tf.assert_true(any(strcmp(p, fullfile(ctx.root, 'tests'))), 'tests not on path');
bad = {ctx.root, fullfile(ctx.root, 'gui'), fullfile(ctx.root, 'docs'), fullfile(ctx.root, 'tools')};
for k = 1:numel(bad)
    tf.assert_true(~any(strcmp(p, bad{k})), ['uncontrolled folder on path: ' bad{k}]);
end
end

function check_unique(ctx, m)
p = strsplit(path, pathsep);   % portable scan (Octave 8.4 lacks which -all)
w = {};
for k = 1:numel(p)
    f = fullfile(p{k}, [m '.m']);
    if exist(f, 'file') == 2, w{end+1} = f; end %#ok<AGROW>
end
tf.assert_true(numel(w) == 1 && strcmp(w{1}, fullfile(ctx.root, 'src', [m '.m'])), ...
    sprintf('%s resolves to %d locations', m, numel(w)));
end

function check_other_dir(ctx)
old = pwd;
c = onCleanup(@() cd(old)); %#ok<NASGU>
cd(tempdir);                     % working directory unrelated to the project
addpath(ctx.root);               % caller's minimal step to reach START_HERE
c2 = START_HERE('Tests', true);
rmpath(ctx.root);
tf.assert_true(strcmp(c2.root, ctx.root), 'root differs when called from tempdir');
end

function check_impl(ctx, m)
txt = fileread(fullfile(ctx.root, 'src', [m '.m']));
keys = {'PURPOSE', 'INPUTS', 'OUTPUTS', 'UNITS', 'ASSUMPTIONS', 'DEPENDENCIES', 'ERROR HANDLING', 'TEST CASES'};
for k = 1:numel(keys)
    tf.assert_true(~isempty(strfind(txt, keys{k})), sprintf('%s header lacks %s', m, keys{k}));
end
tf.assert_true(isempty(strfind(txt, 'notImplemented')), [m ' still contains the stub']);
end
