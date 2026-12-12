"""Piecewise-constant forcing and well-defined E1/E2 conservation balances.

States are volume (m³), salt mass (kg), and integrated external flows/salt.
See research/CCRO_GOVERNING_EQUATIONS.md E1-E2. User must supply all
external boundary flows and concentrations; no mode implies a flow value.
"""
from dataclasses import dataclass
from typing import Optional
import math
import numpy as np
from scipy.integrate import solve_ivp
from .operation import Mode
from .membrane import (MembraneParameters, PerfectRejectionFilmParameters,
                       solution_diffusion, perfect_rejection_film)
from .recirculation import check_recirculation_flow

@dataclass(frozen=True)
class InitialState:
    volume_m3: float
    concentration_kg_m3: float
    def __post_init__(self):
        if not math.isfinite(self.volume_m3) or self.volume_m3 <= 0 or not math.isfinite(self.concentration_kg_m3) or self.concentration_kg_m3 < 0:
            raise ValueError('Initial volume must be positive and concentration nonnegative.')

@dataclass(frozen=True)
class Interval:
    duration_s: float
    mode: Mode
    feed_flow_m3_s: float
    feed_concentration_kg_m3: float
    discharge_flow_m3_s: float
    recirculation_flow_m3_s: float
    discharge_concentration_kg_m3: Optional[float]
    # Exactly one choice: prescribed permeate pair OR membrane plus boundaries.
    permeate_flow_m3_s: Optional[float] = None
    permeate_concentration_kg_m3: Optional[float] = None
    membrane: Optional[MembraneParameters | PerfectRejectionFilmParameters] = None
    membrane_pressure_difference_pa: Optional[float] = None
    membrane_interface_concentration_kg_m3: Optional[float] = None
    # None discharge concentration means well-mixed ONLY when explicitly opted in.
    well_mixed_discharge: bool = False
    def __post_init__(self):
        if not isinstance(self.mode, Mode): raise ValueError('Use a documented Mode enum.')
        if not math.isfinite(self.duration_s) or self.duration_s <= 0: raise ValueError('Duration must be positive.')
        for name in ('feed_flow_m3_s','feed_concentration_kg_m3','discharge_flow_m3_s'):
            v=getattr(self,name)
            if not math.isfinite(v) or v < 0: raise ValueError(f'{name} must be nonnegative and finite.')
        check_recirculation_flow(self.recirculation_flow_m3_s)
        if self.well_mixed_discharge and self.discharge_concentration_kg_m3 is not None:
            raise ValueError('Specify discharge concentration OR well_mixed_discharge, not both.')
        if not self.well_mixed_discharge and self.discharge_concentration_kg_m3 is None:
            raise ValueError('Supply discharge concentration or explicitly choose well-mixed closure.')
        if self.discharge_concentration_kg_m3 is not None and (not math.isfinite(self.discharge_concentration_kg_m3) or self.discharge_concentration_kg_m3 < 0):
            raise ValueError('Discharge concentration must be nonnegative and finite.')
        prescribed=self.permeate_flow_m3_s is not None or self.permeate_concentration_kg_m3 is not None
        if self.membrane is not None:
            if prescribed or self.membrane_pressure_difference_pa is None:
                raise ValueError('Membrane mode requires pressure and no prescribed permeate.')
            if isinstance(self.membrane, PerfectRejectionFilmParameters):
                if self.membrane_interface_concentration_kg_m3 is not None:
                    raise ValueError('Coupled film derives interface concentration from loop state; do not supply it.')
                perfect_rejection_film(self.membrane,self.membrane_pressure_difference_pa,0.)
            elif isinstance(self.membrane, MembraneParameters):
                if self.membrane_interface_concentration_kg_m3 is None:
                    raise ValueError('Fixed-interface membrane requires interface concentration.')
                solution_diffusion(self.membrane,self.membrane_pressure_difference_pa,self.membrane_interface_concentration_kg_m3)
            else:
                raise TypeError('Unsupported membrane parameter type.')
        else:
            if self.membrane_pressure_difference_pa is not None or self.membrane_interface_concentration_kg_m3 is not None:
                raise ValueError('Membrane boundaries require membrane parameters.')
            for name in ('permeate_flow_m3_s','permeate_concentration_kg_m3'):
                v=getattr(self,name)
                if v is None or not math.isfinite(v) or v < 0:
                    raise ValueError('Supply finite nonnegative permeate flow and concentration.')


def simulate(initial: InitialState, intervals: list[Interval], *, samples_per_interval=101,
             rtol=1e-9, atol=1e-12):
    """Integrate over consecutive intervals; samples at boundary use prior mode.

    Outputs dict of NumPy arrays, state, integrated streams and balance errors.
    Stopping on nonpositive volume or negative salt raises ValueError.
    """
    if not intervals or not isinstance(samples_per_interval,int) or samples_per_interval < 2:
        raise ValueError('Supply intervals and at least two samples per interval.')
    if not all(math.isfinite(x) and x>0 for x in (rtol,atol)): raise ValueError('Solver tolerances must be positive.')
    # V, M_s, ∫Qf, ∫Qp, ∫Qd, ∫Qf*Cf, ∫Qp*Cp, ∫Qd*Cd.
    initial_salt=initial.volume_m3*initial.concentration_kg_m3
    state=np.array([initial.volume_m3,initial_salt,0,0,0,0,0,0],dtype=float)
    times=[];states=[];modes=[];pflows=[];rflows=[];fflows=[];dflows=[];t0=0.0
    for interval in intervals:
        if isinstance(interval.membrane, MembraneParameters):
            membrane_result=solution_diffusion(interval.membrane,interval.membrane_pressure_difference_pa,interval.membrane_interface_concentration_kg_m3)
            fixed_qp,fixed_cp=membrane_result.permeate_flow_m3_s,membrane_result.permeate_salt_concentration_kg_m3
        else:
            fixed_qp,fixed_cp=interval.permeate_flow_m3_s,interval.permeate_concentration_kg_m3
        def permeate(y):
            if isinstance(interval.membrane, PerfectRejectionFilmParameters):
                if y[0] <= 0 or y[1] < 0:
                    raise ValueError('Coupled membrane requires positive volume and nonnegative salt.')
                result=perfect_rejection_film(interval.membrane,interval.membrane_pressure_difference_pa,y[1]/y[0])
                return result.permeate_flow_m3_s, 0.
            return fixed_qp,fixed_cp
        def rhs(t,y):
            v,s=y[:2]
            qp,cp=permeate(y)
            # Solver trial values may leave physical domain before a root is found;
            # do not silently alter them. Integration events reject the trajectory.
            if v <= 0: raise ValueError('Loop volume became nonpositive during integration.')
            cd=s/v if interval.well_mixed_discharge else interval.discharge_concentration_kg_m3
            qf,qd,cf=interval.feed_flow_m3_s,interval.discharge_flow_m3_s,interval.feed_concentration_kg_m3
            return [qf-qp-qd,qf*cf-qp*cp-qd*cd,qf,qp,qd,qf*cf,qp*cp,qd*cd]
        def empty_volume(t,y):return y[0]-1e-12
        def negative_salt(t,y):return y[1]+1e-12
        empty_volume.terminal=True;empty_volume.direction=-1
        negative_salt.terminal=True;negative_salt.direction=-1
        t1=t0+interval.duration_s
        grid=np.linspace(t0,t1,samples_per_interval)
        sol=solve_ivp(rhs,(t0,t1),state,t_eval=grid,rtol=rtol,atol=atol,events=(empty_volume,negative_salt),max_step=interval.duration_s/20)
        if not sol.success or sol.status != 0 or len(sol.t)!=len(grid):raise ValueError('Integration failed or left the physical domain.')
        if np.min(sol.y[0])<=0 or np.min(sol.y[1]) < -1e-12:raise ValueError('Invalid simulated physical state.')
        start=0 if not times else 1
        times.extend(sol.t[start:]);states.extend(sol.y[:,start:].T);modes.extend([interval.mode.value]*(len(grid)-start));pflows.extend([permeate(y)[0] for y in sol.y[:,start:].T]);rflows.extend([interval.recirculation_flow_m3_s]*(len(grid)-start));fflows.extend([interval.feed_flow_m3_s]*(len(grid)-start));dflows.extend([interval.discharge_flow_m3_s]*(len(grid)-start))
        state=sol.y[:,-1];t0=t1
    a=np.array(states);vol=a[:,0];salt=a[:,1]
    return {'time_s':np.array(times),'volume_m3':vol,'salt_mass_kg':salt,'concentration_kg_m3':salt/vol,
            'mode':np.array(modes),'permeate_flow_m3_s':np.array(pflows), 'recirculation_flow_m3_s':np.array(rflows), 'feed_flow_m3_s':np.array(fflows), 'discharge_flow_m3_s':np.array(dflows), 'cumulative_feed_m3':a[:,2],
            'cumulative_permeate_m3':a[:,3],'cumulative_discharge_m3':a[:,4],
            'water_balance_residual_m3':vol-initial.volume_m3-(a[:,2]-a[:,3]-a[:,4]),
            'salt_balance_residual_kg':salt-initial_salt-(a[:,5]-a[:,6]-a[:,7])}
