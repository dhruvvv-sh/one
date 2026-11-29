function test_modular()
% Basic independent checks of balances, power and input validation.
feed = struct('flow',100,'pressure',1,'temperature',25,'tds',35000,'tss',10);
c = {struct('name','pump','type','pump','pressure',51,'efficiency',0.8), ...
     struct('name','ro','type','ro','recovery',0.4,'rejection',0.99,'permeate_pressure',1), ...
     struct('name','erd','type','erd','efficiency',0.9,'outlet_pressure',1)};
r = swro_run(feed,c);
b = r.rejects{end}.stream;
assert(abs(r.product.flow+b.flow-feed.flow)<1e-9);
assert(abs(r.product.flow*r.product.tds+b.flow*b.tds-feed.flow*feed.tds)<1e-6);
assert(abs(r.net_power_kW-(100*50/36/0.8-60*50/36*0.9))<1e-9);
failed = false;
try
    swro_run(feed,[c c(end)]);
catch
    failed = true;
end
assert(failed,'Repeated ERD must be rejected.');
fprintf('Modular checks passed.\n');
end
