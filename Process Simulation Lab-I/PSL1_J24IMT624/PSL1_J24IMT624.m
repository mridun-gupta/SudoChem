clc; clear; close all;
format short g; format compact;

%% Input Variables
P = 1; % bar
y = [0.30, 0.20, 0.15, 0.35];
names = {'Cyclohexane', 'Benzene', 'Toluene', 'n-Heptane'};

% Antoine Constants: ln(Psat [bar]) = A - B / (T [K] + C)
A = [9.1325, 9.2806, 9.3935, 9.2692];
B = [2766.63, 2788.51, 3096.52, 2895.51];
C = [-50.50, -52.36, -53.67, -53.97];

%% Newton-Raphson
T = 320; % Initial guess (K)
tol = 1e-10;

for k = 1:100
    Psat = exp(A - B ./ (T + C));
    dPsat_dT = Psat .* B ./ ((T + C).^2);
    
    f = sum((y .* P) ./ Psat) - 1;
    df_dT = sum(-(y .* P .* dPsat_dT) ./ (Psat.^2));
    
    if abs(f) < tol
        break;
    end
    
    T = T - f / df_dT;
end

%% Results
x = (y .* P) ./ exp(A - B ./ (T + C));

fprintf('Converged in %d iterations.\n', k);
fprintf('Dew Point Temperature: %.4f K (%.4f °C)\n\n', T, T - 273.15);
fprintf('%-15s %-12s %-12s\n', 'Component', 'Vapor (y_i)', 'Liquid (x_i)');
fprintf('------------------------------------------\n');
for i = 1:length(y)
    fprintf('%-15s %-12.4f %-12.4f\n', names{i}, y(i), x(i));
end
fprintf('------------------------------------------\n');
fprintf('%-15s %-12.4f %-12.4f\n', 'Total', sum(y), sum(x));