# Sensor-to-model mapping

12 December 2026. The [machine-readable mapping](../CCRO_SIMULATOR/sensor_mapping.json) records exact Dataset 2 fields, unit conversions, source, calibration, limitations and model role. It is descriptive; no missing concentration, flow, pressure or calibration is inferred by code. Dataset 2 differs from later schemas, and plant configuration/sensor assignments require date matching. See [sensor metadata](SENSOR_METADATA.md) for workbook rows and manual details.

| Model quantity | Dataset 2 field | SI unit | Calibration / interpretation |
|---|---|---|---|
| time_s | Runtime (hr) | s | clock origin, accuracy and synchronization unverified; subsecond intervals variable; do not deduplicate whole-second clock strings |
| feed_flow_m3_s | Feed Flow (L/min) | m3/s | individual calibration unverified; workbook range 3.78–37.8 L/min; boundary/routing require verification |
| permeate_flow_m3_s | Permeate Flow (L/min) | m3/s | individual calibration unverified; manufacturer range 0.5–15 L/min; low values cannot validate physical flow |
| recirculation_flow_m3_s | Reject Flow (L/min) | m3/s | mapping and individual calibration unverified; mode-dependent meter routing not confirmed; do not treat as discharge automatically |
| discharge_flow_m3_s | Unavailable | m3/s | unavailable; reject channel may represent recycle; no automatic assignment |
| loop_concentration_kg_m3 | Reject Conductivity (mS.cm) | kg/m3 | conductivity-to-NaCl and temperature calibration unverified; not concentration; concentration and sensor location cannot be inferred |
| feed_concentration_kg_m3 | Unavailable | kg/m3 | unavailable; nominal conductivity does not establish concentration |
| permeate_concentration_kg_m3 | Permeate Conductivity (uS/cm) | kg/m3 | conductivity-to-concentration calibration unavailable; sensor detection limits and temperature compensation not validated |
| discharge_concentration_kg_m3 | Unavailable | kg/m3 | unavailable; well mixed closure is an explicit optional assumption |
| loop_volume_m3 | Unavailable | m3 | unavailable; feed tank volume is not loop volume |
| membrane_pressure_difference_pa | Feed Pressure (psi) | Pa | individual calibration and gauge reference unverified; single feed pressure is not membrane ΔP; permeate and outlet pressures missing |
| mode | Brine Discharge Valve Position | dimensionless | actuator position feedback unverified; RECIRCULATE/DISCHARGE are logged proxy states, not verified physical modes |
| pump_power_electrical_w | Approx. Feed Pump Power Consumption (kW); Approx. Recirc. Pump Power Consumption (kW) | W | conversion and electrical boundary unverified; provisional channels cannot establish verified electrical power or efficiency |

In particular, `Reject Flow` is not automatically a discharge meter, conductivity is not concentration, feed pressure alone is not membrane ΔP, valve labels are proxies and recorded approximate kW channels are not verified electrical power. Sources: [NAWI dataset](https://doi.org/10.7481/1963162), global sensor workbook/manuals, and [Chowdhury et al.](https://doi.org/10.1016/j.wroa.2024.100279).
