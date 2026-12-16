"""Event-level exploratory error breakdowns and representative transition plots."""
import io, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
archive=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
with zipfile.ZipFile(archive) as z:
 with zipfile.ZipFile(io.BytesIO(z.read('ramp.zip'))) as r:
  data={Path(k).name:pd.read_csv(r.open(k)) for k in r.namelist() if k.endswith('.csv') and not k.startswith('__MACOSX/')}
e=pd.read_csv(out/'transition_event_metrics.csv');p=pd.read_csv(out/'forecast_predictions.csv.gz')
for f,g in e.groupby('file'):
 d=data[f];inds=g.event_row.to_numpy(dtype=int);e.loc[g.index,'duration_s']=d['dt (s)'].to_numpy()[inds];e.loc[g.index,'pressure_at_event_psi']=d['Feed Pressure (psi)'].to_numpy()[inds]
e['pressure_band']=pd.cut(e.pressure_at_event_psi,[-np.inf,650,750,850,np.inf],labels=['<650','650–750','750–850','≥850']).astype(str)
e.to_csv(out/'transition_event_details.csv',index=False)
g=e[e.horizon_s==10].groupby(['file','duration_s','transition','model'],observed=True).agg(events=('event_row','nunique'),mean_event_mae=('event_mae','mean')).reset_index();g.to_csv(out/'transition_by_duration.csv',index=False)
b=e[e.horizon_s==10].groupby(['file','pressure_band','transition','model'],observed=True).agg(events=('event_row','nunique'),mean_event_mae=('event_mae','mean')).reset_index();b.to_csv(out/'transition_by_pressure.csv',index=False)
# One predeclared example per direction: 400 psi, 30 s programmed ramp,
# select the chronologically first event with >=1 crossing forecast.
for direction in ['Low Hold -> Ramp Up','Ramp Down -> Low Hold']:
 cand=e[(e.file=='ramp_dp_400.csv')&(e.horizon_s==10)&(e.duration_s==30)&(e.transition==direction)&(e.model=='persistence')].sort_values('event_row')
 if cand.empty:continue
 row=int(cand.iloc[0].event_row);d=data['ramp_dp_400.csv'];ts=d['Runtime (min)'].to_numpy()*60;t0=ts[row];lo=np.searchsorted(ts,t0-35);hi=np.searchsorted(ts,t0+45);q=p[(p.file=='ramp_dp_400.csv')&(p.horizon_s==10)&(p.origin_row<row)&(p.target_row>=row)]
 fig,axs=plt.subplots(2,1,sharex=True,figsize=(9,6),layout='constrained');axs[0].plot(ts[lo:hi]-t0,d['Feed Pressure (psi)'].iloc[lo:hi]);axs[0].set_ylabel('Feed pressure (psi)');axs[1].plot(ts[lo:hi]-t0,d['Permeate 1 Flowrate (L/min)'].iloc[lo:hi],color='black',label='Measured flow')
 for m,c in [('persistence','tab:orange'),('random_forest','tab:blue')]:
  z=q[q.model==m];axs[1].scatter(ts[z.target_row.to_numpy(dtype=int)]-t0,z.prediction_l_min,label=m,color=c,s=24)
 for a in axs:a.axvline(0,color='gray',linestyle='--');a.grid(alpha=.2)
 axs[1].set(xlabel='Seconds relative to recorded transition',ylabel='Permeate flow (L/min)');axs[1].legend();fig.suptitle(f'{direction}: ramp 400 psi, 30 s, event row {row}');fig.savefig(out/('event_'+('ramp_up' if 'Ramp Up' in direction else 'low_hold')+'.png'),dpi=140);plt.close(fig)
print('details',len(e),'events',e.query("horizon_s==10 and model=='persistence'").shape[0]);print(g[g.model.isin(['persistence','random_forest'])].groupby(['duration_s','transition','model']).mean_event_mae.mean().round(3).to_string())
