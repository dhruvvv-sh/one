function history = swro_dynamic(feed, components, options)
%SWRO_DYNAMIC Illustrative time series with RO fouling and cleaning.
% options: duration_h, step_h, fouling_rate_per_h, cleaning_interval_h,
% cleaning_recovery (fraction), pressure_rise_bar_per_fraction.
% Fouling reduces prescribed RO recovery and increases pump pressure.
validateattributes(options.duration_h,{'numeric'},{'scalar','finite','positive'});
validateattributes(options.step_h,{'numeric'},{'scalar','finite','positive'});
validateattributes(options.fouling_rate_per_h,{'numeric'},{'scalar','finite','nonnegative'});
validateattributes(options.cleaning_interval_h,{'numeric'},{'scalar','finite','positive'});
validateattributes(options.cleaning_recovery,{'numeric'},{'scalar','finite','>=',0,'<=',1});
validateattributes(options.pressure_rise_bar_per_fraction,{'numeric'},{'scalar','finite','nonnegative'});
if abs(options.cleaning_interval_h/options.step_h-round(options.cleaning_interval_h/options.step_h)) > 1e-9
    error('Cleaning interval must be a multiple of the time step.');
end
if abs(options.duration_h/options.step_h-round(options.duration_h/options.step_h)) > 1e-9
    error('Duration must be a multiple of the time step.');
end
ro = find(cellfun(@(c) strcmpi(c.type,'ro'),components));
pump = find(cellfun(@(c) strcmpi(c.type,'pump'),components));
if numel(ro) ~= 1 || isempty(pump) || pump(end) > ro
    error('Provide one RO and a preceding pump in the top-level sequence.');
end
pump = pump(end);
n = round(options.duration_h/options.step_h);
time_h = (0:n)'*options.step_h;
fouling = zeros(n+1,1); product_m3h = fouling; product_tds_mgL = fouling;
power_kW = fouling; sec_kWh_m3 = fouling; cleaned = false(n+1,1);
for i = 1:n+1
    if i > 1
        fouling(i) = min(fouling(i-1)+options.fouling_rate_per_h*options.step_h,0.95);
        if mod(i-1,round(options.cleaning_interval_h/options.step_h)) == 0
            fouling(i) = fouling(i)*(1-options.cleaning_recovery);
            cleaned(i) = true;
        end
    end
    adjusted = components;
    adjusted{ro}.recovery = components{ro}.recovery*(1-fouling(i));
    adjusted{pump}.pressure = components{pump}.pressure + options.pressure_rise_bar_per_fraction*fouling(i);
    r = swro_run(feed,adjusted);
    product_m3h(i) = r.product.flow; product_tds_mgL(i) = r.product.tds;
    power_kW(i) = r.net_power_kW; sec_kWh_m3(i) = r.specific_energy_kWh_m3;
end
history = table(time_h,fouling,cleaned,product_m3h,product_tds_mgL,power_kW,sec_kWh_m3);
end
