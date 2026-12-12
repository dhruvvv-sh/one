"""Uniform solution-diffusion RO closure, conditional on supplied interface C.

Equations E5-E7/E9 in research/CCRO_GOVERNING_EQUATIONS.md; membrane
transport adapted from WaterTAP 0D documentation. No polarization estimate,
channel pressure model, real-salt activity or transient permeate holdup.
"""
from dataclasses import dataclass
import math
from scipy.optimize import brentq

@dataclass(frozen=True)
class MembraneParameters:
    area_m2: float
    water_permeance_m_per_pa_s: float
    salt_permeance_m_per_s: float
    osmotic_coefficient_pa_m3_per_kg: float

    def __post_init__(self):
        values=(self.area_m2,self.water_permeance_m_per_pa_s,self.salt_permeance_m_per_s,self.osmotic_coefficient_pa_m3_per_kg)
        if not all(math.isfinite(x) and x > 0 for x in values):
            raise ValueError('All membrane parameters must be finite and positive.')

@dataclass(frozen=True)
class MembraneResult:
    permeate_flow_m3_s: float
    permeate_salt_concentration_kg_m3: float
    water_flux_m_s: float
    salt_flux_kg_m2_s: float


def solution_diffusion(params: MembraneParameters, pressure_difference_pa: float,
                       interface_concentration_kg_m3: float) -> MembraneResult:
    """Solve E5-E7 using Δπ=coefficient*(C_interface-C_permeate).

    Requires positive hydraulic pressure, positive salt permeance and supplied
    membrane-interface concentration. Closure assumes forward solution diffusion
    and uniform flux; it does not infer interface concentration from bulk.
    """
    dp=pressure_difference_pa; cm=interface_concentration_kg_m3
    if not math.isfinite(dp) or dp <= 0 or not math.isfinite(cm) or cm < 0:
        raise ValueError('Pressure difference must be positive and interface concentration nonnegative.')
    a=params.water_permeance_m_per_pa_s; b=params.salt_permeance_m_per_s
    def permeate_concentration(j): return b*cm/(b+j)
    def equation(j):
        cp=permeate_concentration(j)
        return j-a*(dp-params.osmotic_coefficient_pa_m3_per_kg*(cm-cp))
    upper=a*dp
    j=brentq(equation,0.0,upper,xtol=1e-16)
    cp=permeate_concentration(j)
    return MembraneResult(params.area_m2*j,cp,j,b*(cm-cp))

@dataclass(frozen=True)
class PerfectRejectionFilmParameters:
    """Idealized coupled closure with caller-supplied SI parameters.

    Assumes zero salt passage, uniform bulk, steady concentration polarization,
    constant mass-transfer coefficient, and a linear osmotic law. Not calibrated.
    """
    area_m2: float
    water_permeance_m_per_pa_s: float
    osmotic_coefficient_pa_m3_per_kg: float
    mass_transfer_coefficient_m_s: float

    def __post_init__(self):
        values=(self.area_m2,self.water_permeance_m_per_pa_s,
                self.osmotic_coefficient_pa_m3_per_kg,self.mass_transfer_coefficient_m_s)
        if not all(math.isfinite(x) and x > 0 for x in values):
            raise ValueError('All coupled membrane parameters must be finite and positive.')

@dataclass(frozen=True)
class PerfectRejectionFilmResult:
    permeate_flow_m3_s: float
    water_flux_m_s: float
    interface_concentration_kg_m3: float
    osmotic_pressure_difference_pa: float


def perfect_rejection_film(params: PerfectRejectionFilmParameters,
                           pressure_difference_pa: float,
                           bulk_concentration_kg_m3: float) -> PerfectRejectionFilmResult:
    """Solve E5/E8/E9 with Cp=0 and B=0; stop forward flux below threshold.

    J=A*(dp-K*C*exp(J/k)), Cm=C*exp(J/k), Qp=area*J. At dp<=K*C
    choose no-forward-flow J=0 (a check-valve approximation, not reverse
    flux). k is caller supplied; recycle is not implicitly mapped to k.
    """
    dp=pressure_difference_pa; c=bulk_concentration_kg_m3
    if not math.isfinite(dp) or dp < 0 or not math.isfinite(c) or c < 0:
        raise ValueError('Pressure difference and bulk concentration must be finite and nonnegative.')
    a=params.water_permeance_m_per_pa_s; k=params.mass_transfer_coefficient_m_s
    bulk_pi=params.osmotic_coefficient_pa_m3_per_kg*c
    if not math.isfinite(bulk_pi):
        raise ValueError('Osmotic pressure is outside representable numeric range.')
    if dp <= bulk_pi:
        return PerfectRejectionFilmResult(0.,0.,c,bulk_pi)
    if c == 0:
        j=a*dp
        if not math.isfinite(j): raise ValueError('Water flux is outside representable numeric range.')
        return PerfectRejectionFilmResult(params.area_m2*j,j,0.,0.)
    # The pressure bound ensures pi_interface <= dp, avoiding exp overflow.
    upper=min(a*(dp-bulk_pi), k*(math.log(dp)-math.log(bulk_pi)))
    if not math.isfinite(upper) or upper <= 0:
        raise ValueError('Water flux bracket is outside representable numeric range.')
    def equation(j):
        return j-a*(dp-math.exp(math.log(bulk_pi)+j/k))
    j=brentq(equation,0.,upper,xtol=1e-18)
    pi_interface=math.exp(math.log(bulk_pi)+j/k)
    cm=pi_interface/params.osmotic_coefficient_pa_m3_per_kg
    return PerfectRejectionFilmResult(params.area_m2*j,j,cm,pi_interface)
