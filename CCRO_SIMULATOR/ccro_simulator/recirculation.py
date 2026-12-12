"""Recirculation is an internal control-volume flow, not an external feed."""
import math

def check_recirculation_flow(flow_m3_s: float) -> float:
    if not math.isfinite(flow_m3_s) or flow_m3_s < 0:
        raise ValueError('Recirculation flow must be finite and nonnegative.')
    return flow_m3_s
