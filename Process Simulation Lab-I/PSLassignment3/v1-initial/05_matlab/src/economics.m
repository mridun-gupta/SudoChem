function ec = economics(cfg, sz, ut, ctx, varargin)
%ECONOMICS  Screening CAPEX/OPEX, annualised and levelised cost (CALC-14 structure, item for item).
%
% PURPOSE
%   Step 12 of the main sequence. Evaluates the CALC-14 cost model — the same inputs (low/base/high), Indian
%   crosscheck, Towler & Sinnott Table 7.2 correlations, equipment list and quantity set as calc14_model.py —
%   for one configuration, with the location factor at the Towler value (1.02) and at the market-calibrated
%   value (LF_cal). Screening estimate (AACE 18R-97 Class 4 methodology, −30 %/+50 %): NOT a vendor
%   quotation and NOT investment grade.
%
% INPUTS
%   cfg  case configuration          sz  equipment_sizing output (through 'aux' and 'hx')
%   ut   utilities_model output      ctx START_HERE context (reads config/cost_model.json) or struct with field CM
%   Name-value:
%     'eb'         energy_balance output (E_use, E_ch) — required for Quantities 'chain'
%     'props'      property_models output (INSPHEAT, HEATUP) — required for Quantities 'chain'
%     'Sel'        struct id -> 'low'|'base'|'high' (or 0/1/2); default all base
%     'QOverride'  struct  quantity id -> value, replaces static/dynamic quantities (P20 sensitivity; default none)
%     'Vals'       struct  input id -> numeric value, replaces the selected level (P20 LHS/OAT; default none)
%     'LF'         'both' (default) | 'towler' | 'calibrated' | numeric
%     'Quantities' 'chain' (default) | 'reference' (frozen Python quantities; unit test UT-CO-01)
%
% OUTPUTS (INR 2026)
%   ec.towler, ec.calibrated (or ec.custom): C (1×18), FCI, V (1×9), F (1×6), VAR, FIX, PACK, BYP, OPEX, CRF,
%     ACC, TAC, DELIV [MWh_th/yr], LCOH [INR/kWh_th], SPEC_USE, SPEC_NOM [INR/kWh_th], MEMO_DT, LF, items,
%     out_of_range (correlation size outside the Table 7.2 range — reported, not clipped)
%   ec.FCI, ec.OPEX, ec.LCOH, ec.CRF mirror ec.towler (base location factor)
%   ec.quantities, ec.quantity_source, ec.inputs (active), ec.LF_cal = [india, towler, ratio]
%   ec.basis: currency, year, CEPCI, FX, accuracy band, exclusions
%
% UNITS
%   INR, INR/yr, INR/kWh_th; quantities in CALC-14 units (see +cost/quantities.m).
%
% ASSUMPTIONS
%   Every input carries its source in cost_model.json; [ASSUMED-ILLUSTRATIVE] items are labelled there. The
%   charged heat is valued at 0 INR/kWh_th in the base case (U-20 / OI-11).
%
% EQUATIONS
%   EQ-A16.17, EQ-A17.12, EQ-C01…C10 (CALC-14)
%
% DEPENDENCIES
%   +cost (active, lf_cal, quantities, compute), io.read_model
%
% ERROR HANDLING
%   ENERGY025:economics:badInput (missing eb/props for chain quantities), :badQuantity, :badLF
%
% TEST CASES
%   RG-A…D C-FCI-T/L, C-OPEX-T/L, C-LCOH-T/L, C-SPEC, C-CRF; UT-CO-01 (reference quantities reproduce
%   calc14_model.compute exactly); UT-CO-02 (CRF limit n → ∞ equals i) (tests/test_p19_units.m)
%
% TRACEABILITY
%   RTM A§15, A§20.8; Python reference calc14_model.py
%
% STATUS
%   P19 implemented; tested under GNU Octave 8.4.0. MATLAB NOT RUN.

op = struct('eb', [], 'props', [], 'Sel', struct(), 'LF', 'both', 'Quantities', 'chain', 'QOverride', struct(), 'Vals', struct());
for k = 1:2:numel(varargin), op.(varargin{k}) = varargin{k + 1}; end
if isfield(ctx, 'CM'), CM = ctx.CM; else, CM = io.read_model('cost_model.json', ctx); end
conf = cfg.configuration;
if strcmp(op.Quantities, 'chain') && (isempty(op.eb) || isempty(op.props))
    error('ENERGY025:economics:badInput', 'Chain quantities need ''eb'' and ''props''.');
end
[q, qsrc] = cost.quantities(CM, conf, op.Quantities, sz, ut, op.eb, op.props);
fq = fieldnames(op.QOverride);                                 % P20: sensitivity overrides of static quantities
for i = 1:numel(fq), q.(fq{i}) = op.QOverride.(fq{i}); qsrc.(fq{i}) = 'override'; end
v = cost.active(CM, op.Sel);
fv = fieldnames(op.Vals);                                      % P20: continuous input values (LHS / OAT)
for i = 1:numel(fv)
    if ~isfield(v, fv{i}), error('ENERGY025:economics:badInput', 'Unknown cost input %s.', fv{i}); end
    v.(fv{i}) = op.Vals.(fv{i});
end
[india, towl, lfc] = cost.lf_cal(CM, v);
ec = struct('configuration', conf, 'quantities', q, 'quantity_source', qsrc, 'LF_cal', [india towl lfc]);
run = {};
if ischar(op.LF)
    switch op.LF
        case 'both', run = {'towler', 'calibrated'};
        case {'towler', 'calibrated'}, run = {op.LF};
        otherwise, error('ENERGY025:economics:badLF', 'LF must be both, towler, calibrated or numeric.');
    end
else
    run = {'custom'};
end
for k = 1:numel(run)
    w = v;
    switch run{k}
        case 'towler'
            if isempty(w.LF), w.LF = lfc; end                  % 'low' selection of LF means calibrated
        case 'calibrated', w.LF = lfc;
        case 'custom', w.LF = op.LF;
    end
    ec.(run{k}) = cost.compute(CM, w, q, conf);
    ec.(run{k}).inputs = w;
end
m = ec.(run{1});
ec.FCI = m.FCI; ec.OPEX = m.OPEX; ec.LCOH = m.LCOH; ec.CRF = m.CRF; ec.TAC = m.TAC;
ec.basis = struct('currency', CM.meta.currency, 'method', CM.meta.basis, 'status', CM.meta.status, ...
                  'CEPCI', [v.CEPCI10 v.CEPCI26], 'FX', v.FX, 'accuracy', [v.ACCL v.ACCH], ...
                  'exclusions', 'land, taxes/duties, owner costs, financing during construction, solar field (outside boundary)');
end
