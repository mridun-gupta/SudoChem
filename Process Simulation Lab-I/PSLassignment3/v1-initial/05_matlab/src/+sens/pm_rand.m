function [u, state] = pm_rand(state, n)
%SENS.PM_RAND  Park–Miller "minimal standard" generator (multiplier 48271, modulus 2^31 − 1).
%   [u, state] = sens.pm_rand(state, n) returns n uniforms in (0,1) and the updated integer state.
%   All arithmetic is exact in IEEE doubles (48271 × (2^31 − 2) < 2^53), so MATLAB and Octave give
%   bit-identical streams for the same seed (rng/twister differ between the two platforms).
%   Seed 0 is mapped to 1 (0 is a fixed point). Used by sens.lhs (M-1, seed 20261122).
%   Test: TS-RNG-01 (first values for seed 1: 48271/M, 182605794/M; Park & Miller 1993 check value
%   after 10 000 draws from seed 1 = 399268537).
M = 2147483647; a = 48271;
state = mod(double(state), M); if state == 0, state = 1; end
u = zeros(n, 1);
for i = 1:n
    state = mod(a * state, M);
    u(i) = state / M;
end
end
