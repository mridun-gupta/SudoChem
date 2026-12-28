function ctx = START_HERE(varargin)
%START_HERE  Bootstrap ENERGY-025: resolve project root, set a controlled path, return ctx.
%
% PURPOSE
%   Resolve the project root from this file's own location and the marker file
%   energy025_project.json (never from pwd). Add only controlled folders to the
%   path. Return a context struct used by main, the GUI and run_tests.
%
% USAGE
%   START_HERE                      % single-command launch: bootstrap, run main('A'), print the output folder
%   START_HERE('Case','B')          % same for another case (A, B, C, D or a case JSON file)
%   ctx = START_HERE();             % bootstrap only (no run): adds <root>/src, returns ctx
%   ctx = START_HERE('Run',true);   % bootstrap and run; ctx.lastRun = output folder
%   ctx = START_HERE('Tests',true); % also adds <root>/tests (used by run_tests)
%   ctx = START_HERE('GUI',true);   % also adds <root>/gui (MATLAB only)
%   ctx.restorePath();              % restore the path saved on entry
%
% INPUTS (name-value)
%   'Tests' logical (false)  add tests/ to path
%   'GUI'   logical (false)  add gui/ to path
%   'Run'   logical (true when called without an output argument, else false)  run main
%   'Case'  char ('A')       case passed to main
%   'Render' logical (false) ask reporting_plots to render figures (engine graphics)
%
% OUTPUTS
%   ctx.root        char    absolute project root (folder holding the marker file)
%   ctx.marker      struct  decoded energy025_project.json
%   ctx.dirs        struct  configured search directories (absolute) from config/paths.json
%   ctx.addedPaths  cell    folders added to the path by this call
%   ctx.oldPath     char    path on entry
%   ctx.restorePath handle  @() path(ctx.oldPath)
%   ctx.platform    char    'MATLAB <release>' or 'Octave <version>'
%   ctx.startedAt   char    ISO-8601 timestamp
%
% UNITS
%   None (no physical quantities).
%
% ASSUMPTIONS
%   The marker file lies in this file's folder or at most 3 levels above it.
%
% DEPENDENCIES
%   jsondecode (MATLAB R2016b+, Octave 7+), fileparts, mfilename, addpath, path.
%   Shadowing is checked by scanning path folders (find_on_path), because
%   which(name,'-all') is not implemented in Octave 8.4.
%
% ERROR HANDLING
%   ENERGY025:START_HERE:rootNotFound  marker not found
%   ENERGY025:START_HERE:badMarker     marker unreadable or wrong project/schema
%   ENERGY025:START_HERE:badPaths      config/paths.json missing or invalid
%   ENERGY025:START_HERE:shadowed      (warning) a module name resolves outside src/
%
% TEST CASES
%   SM-01, SM-02, IV-07 (Test_Matrix.csv); P17 layout check tests/test_layout.m
%
% TRACEABILITY
%   Software_Architecture.md §5.1; RTM A§20.14, P§18.1
%
% STATUS
%   P17: functional bootstrap. P20: single-command launch (runs main). Run under GNU Octave 8.4.0 only.

opts = struct('Tests', false, 'GUI', false, 'Run', [], 'Case', 'A', 'Render', false);
for k = 1:2:numel(varargin)
    if ~isfield(opts, varargin{k})
        error('ENERGY025:START_HERE:badOption', 'Unknown option %s (Tests, GUI, Run, Case, Render).', varargin{k});
    end
    if strcmp(varargin{k}, 'Case'), opts.Case = varargin{k+1}; else, opts.(varargin{k}) = logical(varargin{k+1}); end
end
if isempty(opts.Run), opts.Run = (nargout == 0); end    % single-command launch: START_HERE runs Case A

% 1. root from this file's location + marker (not pwd)
here = fileparts(mfilename('fullpath'));
root = '';
d = here;
for lvl = 0:3
    if exist(fullfile(d, 'energy025_project.json'), 'file') == 2
        root = d;
        break;
    end
    parent = fileparts(d);
    if strcmp(parent, d)
        break;
    end
    d = parent;
end
if isempty(root)
    error('ENERGY025:START_HERE:rootNotFound', ...
        'Marker file energy025_project.json not found in %s or up to 3 levels above.', here);
end

% 2. marker check
try
    marker = jsondecode(fileread(fullfile(root, 'energy025_project.json')));
catch err
    error('ENERGY025:START_HERE:badMarker', 'Cannot read marker file: %s', err.message);
end
if ~isfield(marker, 'project') || ~strcmp(marker.project, 'ENERGY-025') || ...
        ~isfield(marker, 'schema_version') || ~strcmp(marker.schema_version, '1.0')
    error('ENERGY025:START_HERE:badMarker', ...
        'Marker file in %s is not an ENERGY-025 schema 1.0 marker.', root);
end

% 3. configured directories
pf = fullfile(root, marker.config_paths_file);
if exist(pf, 'file') ~= 2
    error('ENERGY025:START_HERE:badPaths', 'Configured paths file not found: %s', pf);
end
try
    pj = jsondecode(fileread(pf));
catch err
    error('ENERGY025:START_HERE:badPaths', 'Cannot read %s: %s', pf, err.message);
end
dirs = struct();
fn = fieldnames(pj);
for k = 1:numel(fn)
    v = pj.(fn{k});
    if ischar(v)
        dirs.(fn{k}) = fullfile(root, v);
    else
        if ~iscell(v), v = cellstr(v); end
        dirs.(fn{k}) = cellfun(@(x) fullfile(root, x), v(:)', 'UniformOutput', false);
    end
end

% 4. controlled path: src only (+ tests / gui on request); never genpath(root)
oldPath = path;
added = {fullfile(root, 'src')};
if opts.Tests, added{end+1} = fullfile(root, 'tests'); end
if opts.GUI,   added{end+1} = fullfile(root, 'gui');   end
for k = numel(added):-1:1
    addpath(added{k});
end

% 5. shadowing check for the 13 required modules
mods = {'input_validation','property_models','material_balance','energy_balance', ...
        'entropy_exergy','equipment_sizing','utilities_model','control_logic','economics', ...
        'sensitivity_optimisation','validation_checks','reporting_plots','main'};
for k = 1:numel(mods)
    w = find_on_path(mods{k});   % portable: Octave 8.4 lacks which(...,'-all')
    expected = fullfile(root, 'src', [mods{k} '.m']);
    if numel(w) ~= 1 || ~strcmp(w{1}, expected)
        warning('ENERGY025:START_HERE:shadowed', ...
            '%s resolves to %d location(s); expected only %s', mods{k}, numel(w), expected);
    end
end

% 6. platform
if exist('OCTAVE_VERSION', 'builtin') ~= 0
    platform = ['Octave ' OCTAVE_VERSION];
else
    platform = ['MATLAB ' version('-release')];
end

ctx = struct('root', root, 'marker', marker, 'dirs', dirs, 'addedPaths', {added}, ...
    'oldPath', oldPath, 'platform', platform, ...
    'startedAt', datestr(now, 'yyyy-mm-ddTHH:MM:SS'));
ctx.restorePath = @() path(oldPath);

fprintf('ENERGY-025 root : %s\n', root);
fprintf('Platform        : %s\n', platform);
fprintf('Added to path   : %s\n', strjoin(added, ', '));
fprintf('Model version   : %s\n', marker.model_version);
if opts.Run
    fprintf('Running main(''%s'') — full engine chain (Case A ≈ 2.5 min, B/C ≈ 12 min under Octave 8.4) ...\n', opts.Case);
    results = main(opts.Case, 'Ctx', ctx, 'Render', opts.Render);
    ctx.lastRun = results.meta.run_dir; ctx.lastStatus = results.meta.status;
    fprintf('\nStatus          : %s\n', results.meta.status);
    fprintf('Outputs written : %s\n', results.meta.run_dir);
    fprintf('  tables/ datasheets/ plotdata/ figures/ results.json manifest.json run.log anchor.mat\n');
    fprintf('Figures         : %s\n', results.rep.render_status);
    fprintf('Next            : so = sensitivity_optimisation(''S-04'', sens.anchor(''%s'', ctx));\n', results.meta.run_dir);
else
    fprintf('Quick start     : START_HERE                       %% runs main(''A'') and prints the output folder\n');
    fprintf('                  results = main(''B'');  run_tests(''P20'') after addpath(fullfile(root,''tests''))\n');
end
if nargout == 0
    clear ctx
end
end

function hits = find_on_path(name)
%FIND_ON_PATH  All <folder>/<name>.m on the current path (portable replacement for which -all).
p = strsplit(path, pathsep);
hits = {};
for k = 1:numel(p)
    f = fullfile(p{k}, [name '.m']);
    if exist(f, 'file') == 2
        hits{end+1} = f; %#ok<AGROW>
    end
end
end
