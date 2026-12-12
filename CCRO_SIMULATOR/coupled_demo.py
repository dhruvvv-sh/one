"""Illustrative perfect-rejection coupled physics; not experimental plant data."""
from pathlib import Path
import csv,json,platform
import numpy as np,scipy,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ccro_simulator import InitialState, Interval, simulate
from ccro_simulator.membrane import PerfectRejectionFilmParameters,perfect_rejection_film
from ccro_simulator.operation import Mode

OUT=Path(__file__).resolve().parent/'outputs';OUT.mkdir(exist_ok=True)
# All numerical values are illustrative, NOT equipment specifications or fits.
p=PerfectRejectionFilmParameters(area_m2=2.,water_permeance_m_per_pa_s=1e-11,osmotic_coefficient_pa_m3_per_kg=8e4,mass_transfer_coefficient_m_s=5e-5)
base=dict(duration_s=900.,mode=Mode.FILTRATION,feed_flow_m3_s=0.,feed_concentration_kg_m3=0.,discharge_flow_m3_s=0.,recirculation_flow_m3_s=5e-5,discharge_concentration_kg_m3=None,well_mixed_discharge=True,membrane=p)
a=Interval(**base,membrane_pressure_difference_pa=5e5);b=Interval(**base,membrane_pressure_difference_pa=1e6)
r=simulate(InitialState(.1,1.),[a,b]); t=r['time_s'];press=np.where(t<=900,5e5,1e6)
pi=np.array([perfect_rejection_film(p,float(dp),float(c)).osmotic_pressure_difference_pa for dp,c in zip(press,r['concentration_kg_m3'])])
r['assumed_pressure_difference_pa']=press;r['model_osmotic_difference_pa']=pi
with (OUT/'illustrative_coupled.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(r.keys());w.writerows(zip(*r.values()))
fig,ax=plt.subplots(4,1,figsize=(8,8),sharex=True,constrained_layout=True)
for a,key,label,scale in zip(ax,['permeate_flow_m3_s','concentration_kg_m3','model_osmotic_difference_pa','volume_m3'],['Predicted permeate (L/min)','Loop salt (kg/m³)','Model osmotic difference (bar)','Loop volume (m³)'],[60000,1,1e-5,1]):
 a.plot(t/60,r[key]*scale,color='#176983');a.axvline(15,ls='--',color='#bd7934');a.set_ylabel(label)
ax[-1].set_xlabel('Time (min)');fig.suptitle('Illustrative coupled model — hypothetical parameters, not pilot data',fontsize=11)
fig.savefig(OUT/'illustrative_coupled.png',dpi=160);plt.close(fig)
summary={'classification':'illustrative; parameters and imposed pressure hypothetical; no calibration','initial_volume_m3':.1,'initial_concentration_kg_m3':1.,'area_m2':p.area_m2,'water_permeance_m_per_pa_s':p.water_permeance_m_per_pa_s,'osmotic_coefficient_pa_m3_per_kg':p.osmotic_coefficient_pa_m3_per_kg,'mass_transfer_coefficient_m_s':p.mass_transfer_coefficient_m_s,'pressure_first_pa':5e5,'pressure_second_pa':1e6,'duration_each_s':900,'initial_permeate_m3_s':float(r['permeate_flow_m3_s'][0]),'post_step_permeate_m3_s':float(r['permeate_flow_m3_s'][101]),'final_permeate_m3_s':float(r['permeate_flow_m3_s'][-1]),'final_volume_m3':float(r['volume_m3'][-1]),'final_concentration_kg_m3':float(r['concentration_kg_m3'][-1]),'cumulative_permeate_m3':float(r['cumulative_permeate_m3'][-1]),'max_water_residual_m3':float(np.max(abs(r['water_balance_residual_m3']))),'max_salt_residual_kg':float(np.max(abs(r['salt_balance_residual_kg']))),'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__}
(OUT/'illustrative_coupled_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
