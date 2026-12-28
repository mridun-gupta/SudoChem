function [P_hyd, P_shaft] = pump_power(dp, Qv, eta)
%HYDRAULICS.PUMP_POWER  Hydraulic power P_hyd = Δp·Q [W] and shaft power P_hyd/η (EQ-A5.22). dp [Pa], Qv [m³/s].
P_hyd = dp .* Qv; P_shaft = P_hyd ./ eta;
end
