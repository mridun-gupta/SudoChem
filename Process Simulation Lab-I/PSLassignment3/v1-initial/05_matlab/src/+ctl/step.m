function S = step(S, dt)
%CTL.STEP  One controller scan / plant step of duration dt [s]:
%   faults → BPCS sequence and loops → permissive transitions → final-element motion (stroke times, stuck,
%   fail-safe) → plant proxy → transmitters → diagnostics → alarms (→ interlocks, state changes) → t += dt.
S = ctl.inject(S, dt);
S = ctl.sequence(S);
if strcmp(S.state, 'S5') && S.el.ovr(ctl.idx(S, 'INH-CHG')) == 1
    S = ctl.goto(S, 'S4', 'charge permissive lost (INH-CHG)');
end
el = S.el; P = S.P;
for i = 1:numel(el.tag)
    c = ctl.effective(S, i);
    switch el.kind{i}
        case 'valve'
            if ~el.stuck(i)
                r = dt / el.stroke(i); el.pos(i) = el.pos(i) + max(-r, min(r, c - el.pos(i)));
            end
        case 'pump'
            if S.x.PWR == 0 || c < 0.5 || el.stuck(i)
                el.pos(i) = 0;
            elseif el.pos(i) <= 0
                if S.t - el.start_t(i) >= P.standby_start_delay - 1e-9, el.pos(i) = P.standby_start_speed; end
            else
                el.pos(i) = min(1, el.pos(i) + P.speed_ramp * dt);
            end
        otherwise
            el.pos(i) = c;
    end
end
if S.flags.failsafe && ~isfield(S.flags, 'failsafe_t'), S.flags.failsafe_t = S.t; end
S.el = el;
S = ctl.plant(S, dt);
[Y, Q] = ctl.measure(S);
S = ctl.diagnostics(S, Y, Q, dt);
S.t = S.t + dt;
S = ctl.alarms(S, Y, Q, dt);
end
