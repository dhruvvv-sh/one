"""Hypothetical local log-sensitivity example; not a fit to NAWI data."""
from pathlib import Path
import json, numpy as np
from ccro_simulator.membrane import PerfectRejectionFilmParameters,perfect_rejection_film
# Hypothetical parameter point and idealized experimental conditions only.
base=np.array([2.,1e-11,8e4,5e-5]); pairs=[(p,c) for p in (5e5,1e6,1.5e6) for c in (0.5,1.,2.)]
def logflow(theta):
 p=PerfectRejectionFilmParameters(*theta)
 return np.log([perfect_rejection_film(p,pressure,concentration).permeate_flow_m3_s for pressure,concentration in pairs])
eps=1e-5;jac=[]
for j in range(4):
 plus=base.copy();minus=base.copy();plus[j]*=np.exp(eps);minus[j]*=np.exp(-eps)
 jac.append((logflow(plus)-logflow(minus))/(2*eps))
jac=np.array(jac).T;s=np.linalg.svd(jac,compute_uv=False)
res={'status':'synthetic sensitivity illustration; not an experimental estimate or evidence of real-world practical identifiability','hypothetical_parameter_order':['area_m2','water_permeance_m_per_pa_s','osmotic_coefficient_pa_m3_per_kg','mass_transfer_coefficient_m_s'],'hypothetical_parameter_values':base.tolist(),'conditions_pressure_pa_concentration_kg_m3':pairs,'log_sensitivity_singular_values':s.tolist(),'difference_step_log':eps,'unitless_null_direction_area_permeance_mass_transfer':[1.,-1.,0.,-1.],'jacobian_times_null_direction_norm':float(np.linalg.norm(jac@np.array([1.,-1.,0.,-1.])))}
Path(__file__).with_name('outputs').joinpath('illustrative_identifiability.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
