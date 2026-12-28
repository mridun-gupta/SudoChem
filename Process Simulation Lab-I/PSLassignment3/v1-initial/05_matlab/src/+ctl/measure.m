function [Y, Q] = measure(S)
%CTL.MEASURE  Transmitter layer: copies the true signals and applies injected sensor faults —
%   frozen output, 4–20 mA out of range (bad quality, value from the current), multiplicative drift.
%   Q: struct of quality flags (true = good) for the faulted signals. Independent switches (LSHH/LSLL) read the
%   true level directly (ctl.alarms), as the BPCS/SIS separation in Control_Philosophy §1.
x = S.x; Y = x; Q = struct();
f = fieldnames(S.meas.freeze);
for k = 1:numel(f), Y.(f{k}) = S.meas.freeze.(f{k}); end
f = fieldnames(S.meas.mA);
for k = 1:numel(f)
    mA = S.meas.mA.(f{k});
    Y.(f{k}) = (mA - 4) / 16 * 100;                   % level span 0–100 %
    Q.(f{k}) = mA >= S.P.mA_lo && mA <= S.P.mA_hi;
end
f = fieldnames(S.meas.drift);
for k = 1:numel(f)
    d = S.meas.drift.(f{k}); Y.(f{k}) = x.(f{k}) * (1 + d.rate * (S.t - d.t0));
end
end
