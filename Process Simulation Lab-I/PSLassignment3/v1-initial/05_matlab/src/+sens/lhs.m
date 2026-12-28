function [U, state] = lhs(N, k, seed)
%SENS.LHS  Latin hypercube sample on [0,1)^k with N strata per dimension (McKay et al. 1979).
%   [U, state] = sens.lhs(N, k, seed) — column j: a random permutation of the N strata (sort of N
%   Park–Miller uniforms) plus a uniform jitter inside each stratum: U(:,j) = (perm − 1 + u)/N.
%   Draw order is fixed (column by column, permutation then jitter), so the design is reproducible
%   across platforms for the same seed. Each column has exactly one point per stratum (TS-LHS-01).
state = seed; U = zeros(N, k);
for j = 1:k
    [r, state] = sens.pm_rand(state, N);
    [~, perm] = sort(r);
    [w, state] = sens.pm_rand(state, N);
    U(:, j) = (perm - 1 + w) / N;
end
end
