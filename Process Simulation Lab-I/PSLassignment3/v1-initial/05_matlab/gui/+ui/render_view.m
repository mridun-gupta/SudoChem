function render_view(parent, V, onEdit, onExport)
%UI.RENDER_VIEW  Draw a guictl view model into a uigridlayout (MATLAB only): one uitable per V.tables entry
%   (column names "header [unit]"), one uiaxes per V.plots entry, the notes as a label. Layout only — no
%   calculation. onEdit(path, value, unit) makes the value/unit columns of an input table editable (CellEditCallback
%   → guictl.set_field via the app; rejected edits are re-rendered from the unchanged case). ASSUMED rows are
%   highlighted (uistyle). onExport(D) adds an "Export datasheets" button on the Equipment tab.
if nargin < 3, onEdit = []; end
if nargin < 4, onExport = []; end
delete(parent.Children);
nT = numel(V.tables); nP = numel(V.plots); nE = ~isempty(V.datasheets);
rows = repmat({'fit'}, 1, 1 + nT * 2 + nP + 2 * nE);
k = 0; parent.ColumnWidth = {'1x'}; parent.RowHeight = rows;
k = k + 1; uilabel(parent, 'Text', strjoin(V.notes, '   |   '), 'WordWrap', 'on', 'FontColor', [0.55 0.1 0.1]);
for i = 1:nT
    t = V.tables(i);
    k = k + 1; uilabel(parent, 'Text', t.title, 'FontWeight', 'bold');
    cn = t.headers; for j = 1:numel(cn), if ~any(strcmp(t.units{j}, {'-', ''})), cn{j} = sprintf('%s [%s]', cn{j}, t.units{j}); end, end
    k = k + 1; tb = uitable(parent, 'Data', t.data, 'ColumnName', cn, 'RowName', {});
    parent.RowHeight{k} = min(40 + 22 * size(t.data, 1), 420);
    if ~isempty(onEdit) && numel(t.headers) >= 3 && strcmp(t.headers{1}, 'parameter')
        tb.ColumnEditable = [false true true false false false false];
        tb.CellEditCallback = @(src, ev) onEdit(src.Data{ev.Indices(1), 1}, src.Data{ev.Indices(1), 2}, src.Data{ev.Indices(1), 3});
        ia = find(strcmp(t.data(:, 4), 'ASSUMED'));
        if ~isempty(ia), addStyle(tb, uistyle('BackgroundColor', [1.0 0.92 0.70]), 'row', ia); end
    end
    if nE && i == 1
        tb.CellSelectionCallback = @(src, ev) showSheet(parent, V.datasheets, ev.Indices(1));
    end
end
for i = 1:nP
    p = V.plots(i); k = k + 1; ax = uiaxes(parent); parent.RowHeight{k} = 320; hold(ax, 'on');
    for j = 1:numel(p.series)
        s = p.series(j);
        if strcmp(p.kind, 'bar'), bar(ax, categorical(s.x), s.y);
        elseif j == numel(p.series) && strcmp(s.name, 'operating points'), plot(ax, s.x, s.y, 'o', 'MarkerSize', 8, 'DisplayName', s.name);
        else, plot(ax, s.x, s.y, '-', 'LineWidth', 1.5, 'DisplayName', s.name); end
    end
    title(ax, p.title); xlabel(ax, p.xlabel); ylabel(ax, p.ylabel); grid(ax, 'on');
    if numel(p.series) > 1, legend(ax, 'show', 'Location', 'best'); end
end
if nE
    k = k + 1; b = uibutton(parent, 'Text', 'Export datasheets (.md/.csv)');
    if ~isempty(onExport), b.ButtonPushedFcn = @(~, ~) onExport(V.datasheets); end
    k = k + 1; uitable(parent, 'Data', {}, 'ColumnName', {'item', 'value', 'unit', 'note'}, 'Tag', 'sheet'); parent.RowHeight{k} = 300;
end
end

function showSheet(parent, D, i)
tb = findobj(parent, 'Tag', 'sheet'); R = D(i).rows;
if iscell(R) && ~isempty(R) && iscell(R{1}), R = vertcat(R{:}); end
c = cell(size(R, 1), 4);
for r = 1:size(R, 1)
    for j = 1:min(4, size(R, 2)), v = R{r, j}; if isnumeric(v), v = mat2str(v, 6); end, c{r, j} = v; end
end
tb.Data = c;
end
