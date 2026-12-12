"""Run a wholly illustrative CCRO conservation example; not plant data."""
from pathlib import Path
import csv,json,platform
import numpy as np, scipy, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ccro_simulator import InitialState, Interval, simulate
from ccro_simulator.operation import Mode

OUT=Path(__file__).resolve().parent/'outputs'; OUT.mkdir(exist_ok=True)
# All values invented solely as a mathematical demonstration, not calibrated.
initial=InitialState(volume_m3=0.10,concentration_kg_m3=1.0)
steps=[Interval(duration_s=1800,mode=Mode.FILTRATION,feed_flow_m3_s=1e-5,feed_concentration_kg_m3=0.5,discharge_flow_m3_s=0,recirculation_flow_m3_s=5e-5,discharge_concentration_kg_m3=None,well_mixed_discharge=True,permeate_flow_m3_s=1e-5,permeate_concentration_kg_m3=0.02),
       Interval(duration_s=600,mode=Mode.DRAINAGE,feed_flow_m3_s=2e-5,feed_concentration_kg_m3=0.5,discharge_flow_m3_s=1.5e-5,recirculation_flow_m3_s=0,discharge_concentration_kg_m3=None,well_mixed_discharge=True,permeate_flow_m3_s=5e-6,permeate_concentration_kg_m3=0.02)]
r=simulate(initial,steps)
with (OUT/'illustrative_simulation.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(r.keys());w.writerows(zip(*r.values()))
fig,ax=plt.subplots(3,1,figsize=(8,7),sharex=True,constrained_layout=True)
for a,key,label in zip(ax,['volume_m3','concentration_kg_m3','cumulative_permeate_m3'],['Loop volume (m³)','Loop salt concentration (kg/m³)','Cumulative permeate (m³)']):
 a.plot(r['time_s']/60,r[key],color='#176983');a.axvline(30,color='#b26e35',ls='--');a.set_ylabel(label)
ax[-1].set_xlabel('Time (min)');fig.suptitle('Illustrative inputs only — not NAWI pilot measurements');fig.savefig(OUT/'illustrative_simulation.png',dpi=160);plt.close(fig)
summary={'scenario':'illustrative; not plant measurements or calibration','final_volume_m3':float(r['volume_m3'][-1]),'final_concentration_kg_m3':float(r['concentration_kg_m3'][-1]),'cumulative_permeate_m3':float(r['cumulative_permeate_m3'][-1]),'max_abs_water_balance_residual_m3':float(np.max(np.abs(r['water_balance_residual_m3']))),'max_abs_salt_balance_residual_kg':float(np.max(np.abs(r['salt_balance_residual_kg']))),'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__}
(OUT/'illustrative_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
