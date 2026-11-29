function result = swro_run(feed, components)
%SWRO_RUN Run a sequence of steady-state component models.
% Streams use m3/h, bar, degC and mg/L. Power is in kW.
required = {'flow','pressure','temperature','tds','tss'};
for i = 1:numel(required)
    if ~isfield(feed,required{i}) || ~isscalar(feed.(required{i})) || ...
            ~isfinite(feed.(required{i})) || (~strcmp(required{i},'temperature') && feed.(required{i}) < 0)
        error('Invalid feed property: %s',required{i});
    end
end
if feed.flow <= 0, error('Feed flow must be positive.'); end
stream = feed; totalPower = 0; rejects = {}; erdUsed = false;
result.steps = struct('name',{},'type',{},'outlet',{},'power_kW',{});
for i = 1:numel(components)
    c = components{i}; inlet = stream; power = 0;
    switch lower(c.type)
        case 'filter'
            fraction(c.loss,'loss'); fraction(c.removal,'removal');
            if c.loss >= 1, error('Filter loss must be less than one.'); end
            stream.flow = inlet.flow*(1-c.loss);
            stream.tss = inlet.tss*(1-c.removal);
            % Solids captured by the filter are retained separately from water.
            reject = inlet; reject.flow = inlet.flow-stream.flow;
            if reject.flow > 0
                reject.tss = (inlet.flow*inlet.tss-stream.flow*stream.tss)/reject.flow;
                rejects{end+1} = struct('component',c.name,'stream',reject); %#ok<AGROW>
            end
            if isfield(c,'pressure_drop')
                if ~isscalar(c.pressure_drop) || ~isfinite(c.pressure_drop) || c.pressure_drop < 0
                    error('Invalid filter pressure drop.');
                end
                stream.pressure = inlet.pressure-c.pressure_drop;
            end
        case 'parallel'
            if ~iscell(c.branches) || numel(c.branches) ~= numel(c.fractions) || ...
                    any(~isfinite(c.fractions)) || any(c.fractions <= 0) || abs(sum(c.fractions)-1) > 1e-9
                error('Parallel fractions must be positive and sum to one.');
            end
            outputs = cell(size(c.branches)); power = 0;
            for k = 1:numel(c.branches)
                branchFeed = inlet; branchFeed.flow = inlet.flow*c.fractions(k);
                branchResult = swro_run(branchFeed,c.branches{k});
                outputs{k} = branchResult.product;
                power = power + branchResult.net_power_kW;
                rejects = [rejects branchResult.rejects]; %#ok<AGROW>
            end
            stream.flow = 0; stream.tds = 0; stream.tss = 0; stream.temperature = 0;
            stream.pressure = inf;
            for k = 1:numel(outputs)
                o = outputs{k}; stream.flow = stream.flow + o.flow;
                stream.tds = stream.tds + o.flow*o.tds;
                stream.tss = stream.tss + o.flow*o.tss;
                stream.temperature = stream.temperature + o.flow*o.temperature;
                stream.pressure = min(stream.pressure,o.pressure);
            end
            stream.tds = stream.tds/stream.flow; stream.tss = stream.tss/stream.flow;
            stream.temperature = stream.temperature/stream.flow;
        case 'pump'
            if ~isscalar(c.efficiency) || ~isfinite(c.efficiency) || c.efficiency <= 0 || c.efficiency > 1 || ...
                    ~isscalar(c.pressure) || ~isfinite(c.pressure) || c.pressure < inlet.pressure
                error('Invalid pump pressure or efficiency.');
            end
            power = inlet.flow*(c.pressure-inlet.pressure)/36/c.efficiency;
            stream.pressure = c.pressure;
        case {'uf','ro'}
            fraction(c.recovery,'recovery');
            if c.recovery <= 0 || c.recovery >= 1
                error('Recovery must be between zero and one.');
            end
            fraction(c.rejection,'rejection');
            stream.flow = inlet.flow*c.recovery;
            reject = inlet; reject.flow = inlet.flow-stream.flow;
            if strcmpi(c.type,'uf')
                stream.tss = inlet.tss*(1-c.rejection);
                reject.tss = (inlet.flow*inlet.tss-stream.flow*stream.tss)/reject.flow;
            else
                stream.tds = inlet.tds*(1-c.rejection);
                reject.tds = (inlet.flow*inlet.tds-stream.flow*stream.tds)/reject.flow;
                if isfield(c,'permeate_pressure'), stream.pressure = c.permeate_pressure; end
            end
            rejects{end+1} = struct('component',c.name,'stream',reject); %#ok<AGROW>
            erdUsed = false;
        case 'erd'
            fraction(c.efficiency,'efficiency');
            if isempty(rejects) || ~strcmpi(result.steps(end).type,'ro') || erdUsed
                error('ERD must immediately follow an RO component.');
            end
            erdUsed = true;
            reject = rejects{end}.stream;
            if ~isscalar(c.outlet_pressure) || ~isfinite(c.outlet_pressure) || c.outlet_pressure < 0 || c.outlet_pressure > reject.pressure
                error('Invalid ERD outlet pressure.');
            end
            power = -reject.flow*(reject.pressure-c.outlet_pressure)/36*c.efficiency;
        otherwise
            error('Unknown component type: %s',c.type);
    end
    if ~isfinite(stream.pressure) || stream.pressure < 0, error('Negative pressure after %s.',c.name); end
    totalPower = totalPower + power;
    result.steps(end+1) = struct('name',c.name,'type',c.type,'outlet',stream,'power_kW',power); %#ok<AGROW>
end
result.feed = feed; result.product = stream; result.rejects = rejects;
result.net_power_kW = totalPower;
result.specific_energy_kWh_m3 = totalPower/stream.flow;
end

function fraction(x,name)
if ~isscalar(x) || ~isfinite(x) || x < 0 || x > 1
    error('%s must be between zero and one.',name);
end
end
