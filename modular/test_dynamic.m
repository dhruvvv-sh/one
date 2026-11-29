function test_dynamic()
feed = struct('flow',100,'pressure',1,'temperature',25,'tds',35000,'tss',10);
c = {struct('name','pump','type','pump','pressure',51,'efficiency',0.8), ...
     struct('name','ro','type','ro','recovery',0.4,'rejection',0.99,'permeate_pressure',1)};
o = struct('duration_h',4,'step_h',1,'fouling_rate_per_h',0.1, ...
    'cleaning_interval_h',2,'cleaning_recovery',0.5,'pressure_rise_bar_per_fraction',10);
h = swro_dynamic(feed,c,o);
assert(abs(h.product_m3h(1)-40)<1e-9);
assert(h.product_m3h(2)<h.product_m3h(1));
assert(h.cleaned(3) && abs(h.fouling(3)-0.1)<1e-9);
assert(h.power_kW(2)>h.power_kW(1));
fprintf('Dynamic checks passed.\n');
end
