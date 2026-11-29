function [result, feed, components] = run_modular_demo()
% Demonstrates an editable sequence using the existing baseline parameters.
root = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(root,'baseline'));
P = SWRO_Parameters();
feed = struct('flow',P.Q_RAW,'pressure',P.P_RAW,'temperature',P.T_RAW, ...
    'tds',P.TDS_RAW,'tss',P.TSS_RAW);
components = {
    struct('name','DAF','type','filter','loss',P.DAF_WATER_LOSS,'removal',P.DAF_TSS_REMOVAL)
    struct('name','DMF','type','filter','loss',P.DMF_WATER_LOSS,'removal',P.DMF_TSS_REMOVAL)
    struct('name','Cartridge filter','type','filter','loss',P.CF_WATER_LOSS,'removal',P.CF_TSS_REMOVAL)
    struct('name','UF','type','uf','recovery',P.UF_RECOVERY,'rejection',P.UF_TSS_REMOVAL)
    struct('name','High pressure pump','type','pump','pressure',P.RO_FEED_PRESSURE,'efficiency',P.PUMP_EFFICIENCY)
    struct('name','RO','type','ro','recovery',P.RO_RECOVERY,'rejection',P.RO_SALT_REJECTION,'permeate_pressure',P.RO_PERMEATE_PRESSURE)
    };
result = swro_run(feed,components);
fprintf('Product: %.2f m3/h; TDS: %.2f mg/L\n',result.product.flow,result.product.tds);
fprintf('Pump power: %.2f kW; SEC: %.3f kWh/m3 (before energy recovery)\n',result.net_power_kW,result.specific_energy_kWh_m3);
end
