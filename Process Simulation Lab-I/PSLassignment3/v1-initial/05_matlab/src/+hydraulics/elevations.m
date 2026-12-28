function z = elevations(conf, st, EB)
%HYDRAULICS.ELEVATIONS  Layout elevations [m] from the vessel geometry (CALC-09 §2, A-086 [ASSUMED-ILLUSTRATIVE]).
%   Alt-1 liquid surface z_surf1 = floor + H_liq (computed; CALC-09 typed 0.3 + 8.67 m — deviation < 1 mm, DR).
hy = EB.hydraulics;
z = struct('z_pump', hy.z_pump, 'z_hx', hy.z_hx);
switch conf
    case 'Base'
        z.z_top_b = hy.z_base_plinth + st.H - hy.z_nozzle_below_top; z.z_bot_b = hy.z_bot_base;
    case 'Alt-1'
        z.z_surf1 = hy.z_alt1_floor + st.H_liq;
        z.z_topd1 = hy.z_alt1_floor + EB.vessel_alt1.H_plenum + st.H_bed + hy.z_alt1_dist_offset;
        z.z_botd1 = hy.z_alt1_bot;
    case 'Alt-2'
        z.z_mod = hy.z_alt2_modules; z.z_tk302 = hy.z_tk302;
end
end
