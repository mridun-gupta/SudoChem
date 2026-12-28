function [v_si, kind, unit_si] = to_si(v, unit, expectedKind)
%UNITS.TO_SI  Convert a value from a file unit to SI (Data_Schema §2.3).
%
% PURPOSE   Single place where engineering units become SI. No other module converts units.
% INPUTS    v            numeric (scalar/array) or logical/char (returned unchanged for unit '1')
%           unit         char, one of the accepted unit strings (Data_Schema §2.3)
%           expectedKind char (optional) quantity kind required by the field (from config/bounds.csv)
% OUTPUTS   v_si   value in SI;  kind  quantity kind;  unit_si  SI unit string
% UNITS     degC uses an offset (T + 273.15); delta_degC and K differences use none.
% ERRORS    ENERGY025:units:unknownUnit   unit string not in the table
%           ENERGY025:units:kindMismatch  unit belongs to another kind than expectedKind
% TESTS     UT-UN-01, UT-UN-02, IV-02 (tests/test_unit_io_units.m)
% STATUS    P18 implemented.

persistent U
if isempty(U)
    U = unit_table();
end
key = strrep(unit, ' ', '');
if ~isfield(U, keyname(key))
    error('ENERGY025:units:unknownUnit', 'Unknown unit "%s". Accepted units are listed in Data_Schema §2.3.', unit);
end
e = U.(keyname(key));
kind = e{1}; f = e{2}; off = e{3}; unit_si = e{4};
if nargin > 2 && ~isempty(expectedKind)
    ok = strcmp(kind, expectedKind) || (strcmp(expectedKind, 'temperature difference') && strcmp(key, 'K')) ...
        || (strcmp(expectedKind, 'pressure difference') && any(strcmp(key, {'Pa', 'kPa', 'MPa', 'bar'}))) ...
        || (strcmp(expectedKind, 'specific heat') && strcmp(kind, 'specific entropy'));
    if ~ok
        error('ENERGY025:units:kindMismatch', 'Unit "%s" is a %s unit, but the field needs a %s.', unit, kind, expectedKind);
    end
end
if isnumeric(v)
    v_si = v * f + off;
else
    v_si = v;
end
end

function k = keyname(u)
k = ['u_' regexprep(u, '[^A-Za-z0-9]', '_')];
end

function U = unit_table()
T = { % unit, kind, factor, offset, SI
 'K','temperature',1,0,'K'; 'degC','temperature',1,273.15,'K'; 'delta_degC','temperature difference',1,0,'K';
 'Pa','pressure',1,0,'Pa'; 'kPa','pressure',1e3,0,'Pa'; 'MPa','pressure',1e6,0,'Pa'; 'bar_a','pressure',1e5,0,'Pa';
 'Pa_g','gauge pressure',1,0,'Pa'; 'kPa_g','gauge pressure',1e3,0,'Pa'; 'bar_g','gauge pressure',1e5,0,'Pa';
 'bar','pressure difference',1e5,0,'Pa';
 'J','energy',1,0,'J'; 'kJ','energy',1e3,0,'J'; 'MJ','energy',1e6,0,'J'; 'kWh','energy',3.6e6,0,'J'; 'MWh','energy',3.6e9,0,'J';
 'W','power',1,0,'W'; 'kW','power',1e3,0,'W'; 'MW','power',1e6,0,'W';
 'kg','mass',1,0,'kg'; 't','mass',1e3,0,'kg';
 'kg/s','mass flow',1,0,'kg/s'; 'kg/h','mass flow',1/3600,0,'kg/s'; 't/h','mass flow',1/3.6,0,'kg/s';
 'm3','volume',1,0,'m3'; 'L','volume',1e-3,0,'m3';
 'm3/s','volumetric flow',1,0,'m3/s'; 'm3/h','volumetric flow',1/3600,0,'m3/s'; 'L/s','volumetric flow',1e-3,0,'m3/s';
 'm','length',1,0,'m'; 'mm','length',1e-3,0,'m';
 's','time',1,0,'s'; 'min','time',60,0,'s'; 'h','time',3600,0,'s'; 'd','time',86400,0,'s'; 'yr','time',365*86400,0,'s';
 'm/s','velocity',1,0,'m/s'; 'kg/m3','density',1,0,'kg/m3';
 'J/(kg*K)','specific entropy',1,0,'J/(kg*K)'; 'kJ/(kg*K)','specific entropy',1e3,0,'J/(kg*K)';
 'J/(mol*K)','molar entropy',1,0,'J/(mol*K)'; 'kg/mol','molar mass',1,0,'kg/mol';
 'J/kg','specific enthalpy',1,0,'J/kg'; 'kJ/kg','specific enthalpy',1e3,0,'J/kg';
 'Pa*s','viscosity',1,0,'Pa*s'; 'mPa*s','viscosity',1e-3,0,'Pa*s'; 'cP','viscosity',1e-3,0,'Pa*s';
 'W/(m*K)','conductivity',1,0,'W/(m*K)'; 'W/(m2*K)','heat transfer coefficient',1,0,'W/(m2*K)';
 'INR','currency',1,0,'INR'; 'INR_Cr','currency',1e7,0,'INR';
 '1','dimensionless',1,0,'1'; 'percent','dimensionless',0.01,0,'1'};
U = struct();
for i = 1:size(T, 1)
    U.(keyname(T{i,1})) = T(i, 2:5);
end
end
