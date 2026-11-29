function test_swro_api()
request = ['{"feed":{"flow":100,"pressure":1,"temperature":25,"tds":35000,"tss":10},' ...
    '"components":[{"name":"pump","type":"pump","pressure":51,"efficiency":0.8},' ...
    '{"name":"ro","type":"ro","recovery":0.4,"rejection":0.99,"permeate_pressure":1}]}'];
r = jsondecode(swro_api(request));
assert(r.ok, 'API request failed: %s', swro_api(request));
assert(abs(r.result.product.flow-40)<1e-9);
assert(abs(r.result.product.tds-350)<1e-9);
bad = jsondecode(swro_api('{"feed":{}}'));
assert(~bad.ok && ~isempty(bad.error));
fprintf('API checks passed.\n');
end
