function u = metric_units(name)
%SENS.METRIC_UNITS  Unit string of a sensitivity metric or override key (SI; costs INR; LCOH INR/kWh_th).
U = {'E_nom', 'J'; 'E_use', 'J'; 'V_gross', 'm3'; 'f_use', '1'; 'T_hot', 'K'; 'T_cold', 'K'; 't_ins', 'm'; 'M_store', 'kg';
     'N_ves', '1'; 'D', 'm'; 'H', 'm'; 'HD', '1'; 'steel_t', 't'; 't_shell', 'm'; 'bearing', 'Pa'; 'p_op', 'Pa'; 'p_cushion', 'Pa';
     'A_surf', 'm2'; 'Q_loss', 'W'; 'f_loss', '1/day'; 'f_loss_eval', '1/day'; 'Ts_max', 'K'; 'Ts_pp', 'K'; 'T_if', 'K';
     'E_loss_yr', 'MWh/yr'; 'P_tracing', 'W'; 'dp_dis', 'Pa'; 'dp_ch', 'Pa'; 'P_el', 'W'; 'P_shaft', 'W'; 'motor_kW', 'kW';
     'E_el_yr', 'MWh/yr'; 'E_pump_yr', 'MWh/yr'; 'v_dis_max', 'm/s'; 'v_suc_max', 'm/s'; 'NPSH_margin', 'm'; 'NPSH_margin_cold', 'm';
     'dp_hx', 'Pa'; 'A_hx', 'm2'; 'm_dis', 'kg/s'; 'eta_rt', '1'; 'eta_st', '1'; 'eta_ex', '1'; 'ExD', 'J'; 'N2_t', 't/yr';
     'subcool', 'K'; 'subcool_PALL', 'K'; 'margin_PAHH', 'Pa'; 'p_bottom_g', 'Pa(g)'; 'Q_hx', 'W'; 'T_deliv', 'K';
     'FCI_T', 'INR'; 'OPEX_T', 'INR/yr'; 'LCOH_T', 'INR/kWh_th'; 'TAC_T', 'INR/yr'; 'SPEC_T', 'INR/kWh_th'; 'DELIV', 'MWh_th/yr';
     'C_ins_ann', 'INR/yr'; 'C_pipe_ann', 'INR/yr'; 'C_pump_el', 'INR/yr'; 'FCI', 'INR'; 'LCOH', 'INR/kWh_th'; 'FCI_L', 'INR';
     'LCOH_L', 'INR/kWh_th'; 'OPEX_L', 'INR/yr'; 'T_cut', 'K';
     'Q_dis', 'W'; 'tau_dis', 's'; 'T_ret', 'K'; 'T_amb', 'K'; 'wind', 'm/s'; 'nps_dis', 'NPS'; 'nps_suc', 'NPS'; 'mu_scale', '1';
     'cp_scale', '1'; 'rho_scale', '1'; 'k_ins_scale', '1'; 'K_scale', '1'; 'eps', '1'; 'k_conc', 'W/(m*K)'; 'eta_pump', '1';
     'r_flow', '1'; 'D_ves', 'm'; 'HD_bed', '1'; 'dp_hx_in', 'Pa'; 'ELEC', 'INR/kWh'; 'T66L', 'INR/L'; 'CONCHT', '1'; 'DMW', 'INR/t';
     'AVAIL', '1'; 'LF', '1'; 'CEPCI26', '1'; 'OS', '1'; 'DE', '1'; 'X', '1'; 'MAINT', '1/yr'; 'DISC', '1/yr'; 'PK601', 'INR';
     'INSMAT', 'INR/m3'; 'PIPEM', '1'};
k = find(strcmp(U(:, 1), name), 1);
if isempty(k), u = '-'; else, u = U{k, 2}; end
end
