"""Steady hydraulic pressure work E10; no electrical-power inference."""
import math

def hydraulic_power_w(flow_m3_s: float, inlet_pressure_pa: float, outlet_pressure_pa: float) -> float:
    if not all(math.isfinite(v) for v in (flow_m3_s,inlet_pressure_pa,outlet_pressure_pa)):
        raise ValueError('Pump inputs must be finite.')
    if flow_m3_s < 0 or inlet_pressure_pa < 0 or outlet_pressure_pa < inlet_pressure_pa:
        raise ValueError('Require nonnegative flow/pressure and nonnegative pressure rise.')
    return flow_m3_s*(outlet_pressure_pa-inlet_pressure_pa)
