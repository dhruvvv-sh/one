function response = swro_api(request)
%SWRO_API Calculate a plant from a JSON request and return JSON.
% Pass JSON text with fields feed and components. Units: m3/h, bar, C, mg/L.
% This function is independent of figures and is suitable for a server wrapper.
try
    if ~(ischar(request) || (isstring(request) && isscalar(request)))
        error('Request must be JSON text.');
    end
    data = jsondecode(request);
    if ~isstruct(data) || ~isfield(data,'feed') || ~isfield(data,'components')
        error('Request must contain feed and components.');
    end
    components = data.components;
    % jsondecode produces a struct array for homogeneous objects, and a
    % cell array for heterogeneous component objects in supported releases.
    if isstruct(components), components = num2cell(components); end
    if ~iscell(components) || isempty(components)
        error('Components must be a nonempty JSON array.');
    end
    result = swro_run(data.feed,components);
    response = jsonencode(struct('ok',true,'result',result));
catch err
    response = jsonencode(struct('ok',false,'error',err.message));
end
end
