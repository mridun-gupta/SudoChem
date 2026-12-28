function [choices, default] = units_for(unit_si_or_file)
%GUICTL.UNITS_FOR  Unit choices offered by the GUI for a field stored in unit u (the unit used in the case file).
%   Every choice is a unit known to units.to_si with the same kind, so conversion is done by the engine's unit
%   layer, never by the GUI (test GM-03). default is the display unit preferred for that kind.
[~, kind] = units.to_si(1, unit_si_or_file);
pref = struct('temperature', {{'degC', 'K'}}, 'temperature_difference', {{'delta_degC'}}, 'pressure', {{'bar_a', 'kPa', 'MPa', 'Pa'}}, ...
              'gauge_pressure', {{'bar_g', 'kPa_g', 'Pa_g'}}, 'pressure_difference', {{'kPa', 'bar', 'Pa'}}, ...
              'energy', {{'MWh', 'kWh', 'MJ', 'J'}}, 'power', {{'MW', 'kW', 'W'}}, 'mass', {{'t', 'kg'}}, ...
              'mass_flow', {{'kg/s', 't/h', 'kg/h'}}, 'time', {{'h', 'min', 's', 'd', 'yr'}}, 'length', {{'m', 'mm'}}, ...
              'dimensionless', {{'1', 'percent'}});
k = strrep(kind, ' ', '_');
if isfield(pref, k), choices = pref.(k); else, choices = {unit_si_or_file}; end
if ~any(strcmp(choices, unit_si_or_file)), choices = [{unit_si_or_file}, choices]; end
default = choices{1};
if strcmp(kind, 'pressure difference') && any(strcmp(unit_si_or_file, {'Pa', 'kPa', 'MPa'})), default = 'kPa'; end
end
