function K = sens_keys()
%GUICTL.SENS_KEYS  Override keys offered on the Sensitivity tab (subset of sens.evaluate keys) with display units.
K = {'Q_dis', 'MW'; 'tau_dis', 'h'; 'T_hot', 'degC'; 'T_cold', 'degC'; 't_ins', 'm'; 'T_amb', 'degC'; 'wind', 'm/s';
     'nps_dis', 'NPS'; 'eta_pump', '1'; 'r_flow', '1'; 'mu_scale', '1'; 'ELEC', 'INR/kWh'; 'LF', '1'; 'AVAIL', '1'; 'p_cushion', 'bar_a'};
end
