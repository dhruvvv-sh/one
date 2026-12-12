"""Illustrative alternative loop-volume scenarios, not a measured uncertainty interval."""
import csv,runpy
from pathlib import Path
from ccro_simulator import InitialState,simulate
namespace=runpy.run_path(str(Path(__file__).with_name('demo.py')))
steps=namespace['steps']; rows=[]
for volume in [0.08,0.10,0.12]:
    r=simulate(InitialState(volume,1.0),steps)
    rows.append({'assumed_initial_volume_m3':volume,'final_concentration_kg_m3':float(r['concentration_kg_m3'][-1]),'final_volume_m3':float(r['volume_m3'][-1]),'cumulative_permeate_m3':float(r['cumulative_permeate_m3'][-1])})
out=Path(__file__).resolve().parent/'outputs'/'illustrative_volume_sensitivity.csv'
with out.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Hypothetical sensitivity scenarios:',rows)
