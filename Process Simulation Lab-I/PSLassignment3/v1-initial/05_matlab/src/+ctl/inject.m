function S = inject(S, dt)
%CTL.INJECT  Apply the fault-injection schedule (types: signal_set, signal_ramp, meas_freeze, meas_mA, meas_drift,
%   elem_stuck, elem_forced, leak, supply_loss, cmd). One-shot faults act at their time; ramps and leaks act every
%   step after it.
for k = 1:numel(S.faults)
    f = S.faults(k);
    if S.t + 1e-9 < f.t, continue; end
    first = ~f.done;
    switch f.type
        case 'signal_set'
            if first
                if strcmp(f.target, 'FT301'), S.x.FT301_fault = f.value; else, S.x.(f.target) = f.value; end
            end
        case 'signal_ramp'
            tg = f.target;
            if strcmp(tg, 'LEVEL')
                if S.el.pos(ctl.idx(S, 'P-704')) > 0.5 || S.x.FT101 > 0.05, S.x.LEVEL = S.x.LEVEL + f.rate * dt; end
            else
                if strcmp(tg, 'TTHT'), S.x.TTHT_ramp = true; end
                v = S.x.(tg) + f.rate * dt;
                if ~isempty(f.limit)
                    if f.rate > 0, v = min(v, f.limit); else, v = max(v, f.limit); end
                end
                S.x.(tg) = v;
            end
        case 'meas_freeze'
            if first, S.meas.freeze.(f.target) = S.x.(f.target); end
        case 'meas_mA'
            if first, S.meas.mA.LEVEL = f.value; end
        case 'meas_drift'
            if first, S.meas.drift.(f.target) = struct('rate', f.rate, 't0', f.t); end
        case 'elem_stuck'
            if first
                i = ctl.idx(S, f.target); S.el.stuck(i) = true;
                if ~isempty(f.value), S.el.pos(i) = f.value; end
            end
        case 'elem_forced'
            if first
                if strcmp(f.target, 'PIC-601')          % split-range output forced 100 %: admit open, vent closed
                    S.el.forced(ctl.idx(S, 'PV-601A')) = 1; S.el.forced(ctl.idx(S, 'PV-601B')) = 0;
                else
                    S.el.forced(ctl.idx(S, f.target)) = f.value;
                end
            end
        case 'leak'
            S.x.LEVEL = S.x.LEVEL - f.value / S.pp.M_per_pct * dt;
        case 'supply_loss'
            if first, S.x.N2 = 0; end
        case 'cmd'
            if first && strcmp(f.target, 'START-P201'), S = ctl.start_pump(S, 'P-201A', 'operator start command'); end
        otherwise
            error('ENERGY025:control_logic:badTable', 'Unknown fault type %s.', f.type);
    end
    if first
        S.faults(k).done = true;
        S = ctl.logev(S, 'FAULT', f.target, sprintf('fault %s on %s injected', f.type, f.target));
    end
end
end
