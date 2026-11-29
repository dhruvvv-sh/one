function history = run_dynamic_demo()
% Illustrative values, not calibrated to a particular plant.
[~,feed,components] = run_modular_demo();
options = struct('duration_h',720,'step_h',1,'fouling_rate_per_h',0.0002, ...
    'cleaning_interval_h',168,'cleaning_recovery',0.7, ...
    'pressure_rise_bar_per_fraction',10);
history = swro_dynamic(feed,components,options);
figure('Name','Illustrative operating trends');
subplot(3,1,1); plot(history.time_h,history.product_m3h); ylabel('Product (m3/h)'); grid on;
subplot(3,1,2); plot(history.time_h,history.power_kW); ylabel('Power (kW)'); grid on;
subplot(3,1,3); plot(history.time_h,history.sec_kWh_m3); ylabel('SEC (kWh/m3)'); xlabel('Time (h)'); grid on;
end
