"""Aggregate sealed-validation outputs; no estimator fitting or test access."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
p=pd.read_csv(R/'validation_predictions.csv.gz'); origins=pd.read_csv(R/'forecast_origins.csv.gz'); valid=origins[origins['split']=='validation_later_runs']
# Exact common origin and observed-target alignment across all methods.
for target,g in p.groupby('target'):
 reference=None
 for name,h in g.groupby('model'):
  h=h.sort_values(['member','origin_row']); key=list(zip(h.member,h.origin_row,h.target_row))
  if reference is None:reference=key
  else: assert key==reference
 assert len(reference)==len(valid)
assert np.all((valid.actual_horizon_s>=30-1e-7)&(valid.actual_horizon_s<=31+1e-7))
rows=[]
for (target,model,member),g in p.groupby(['target','model','member']):
 if target=='flow':g=g[g.observed>=.5]
 if len(g):rows.append({'target':target,'model':model,'member':member,'n':len(g),'mae':np.abs(g.residual).mean(),'rmse':np.sqrt(np.mean(g.residual**2)),'bias':g.residual.mean()})
r=pd.DataFrame(rows);r.to_csv(R/'validation_per_file_primary.csv',index=False)
print('PER FILE PRIMARY MAE ranges')
print(r.groupby(['target','model']).mae.agg(['mean','min','max','count']).to_string())
print('\nBIAS AND STRATA')
print(p.groupby(['target','model']).residual.agg(['mean','median']).to_string())
fig,axs=plt.subplots(3,1,figsize=(10,7),constrained_layout=True)
for ax,target in zip(axs,['flow','feed_power','recycle_power']):
 g=p[(p.target==target)&(p.model=='persistence')].copy();g['ordinal']=g.groupby('member').cumcount();
 for _,x in g.groupby('member'):ax.plot(x.ordinal,x.residual,lw=.7,alpha=.7)
 ax.axhline(0,color='black',lw=.6);ax.set(ylabel='Residual (L/min)' if target=='flow' else 'Residual (kW)',title=target+' — persistence, separate traces per held-out file')
axs[-1].set_xlabel('Eligible origin index within file');fig.savefig(R/'persistence_residuals_by_file.png',dpi=150);plt.close(fig)
print('\nCommon origin and target horizon assertions passed:',len(valid))
