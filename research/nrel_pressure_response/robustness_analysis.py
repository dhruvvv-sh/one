"""Conditional within-file error distributions and sensitivity to moving-block length."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
w=pd.read_csv(p/'wave_predictions.csv.gz');supp=pd.read_csv(p/'wave_supplementary_predictions.csv.gz');h=pd.read_csv(p/'separate_history_predictions.csv.gz');out=[]
for name,df,groupcols,actual,pred in [('wave',w,['file','horizon_s','model'],'actual','prediction'),('wave_supplementary_posthoc',supp,['file','horizon_s','model'],'actual','prediction'),('exploratory',h,['file','horizon_s','model','features'],'actual','prediction')]:
 for key,g in df.groupby(groupcols,sort=True):
  if not isinstance(key,tuple):key=(key,)
  err=g[pred]-g[actual];row={'cohort':name,**dict(zip(groupcols,key)),'n':len(g),'bias':err.mean(),'mae':err.abs().mean(),'rmse':np.sqrt((err**2).mean()),'median_absolute_error':err.abs().median(),'p90_absolute_error':err.abs().quantile(.9),'p95_absolute_error':err.abs().quantile(.95),'p99_absolute_error':err.abs().quantile(.99)};out.append(row)
pd.DataFrame(out).to_csv(p/'error_distributions_per_file.csv',index=False)
# paired fixed-model moving-block bootstrap conditional on each single observed file;
# contiguous origins separated by skipped grid slots form distinct runs, no blocks cross gaps.
rng=np.random.default_rng(42);rows=[]
for (file,horizon),g in w.groupby(['file','horizon_s']):
 a=g[g.model=='current'].set_index('origin_row').sort_index();b=g[g.model=='pressure_history'].set_index('origin_row').sort_index();joined=a[['actual','prediction']].join(b[['actual','prediction']],lsuffix='_current',rsuffix='_history',how='inner');assert np.allclose(joined.actual_current,joined.actual_history)
 diff=(joined.prediction_history-joined.actual_history).abs()-(joined.prediction_current-joined.actual_current).abs();ids=diff.index.to_numpy();segments=np.split(diff.to_numpy(),np.where(np.diff(ids)!=20)[0]+1);n=len(diff)
 for block in [12,24]:
  blocks=[s[i:i+block] for s in segments for i in range(len(s)-block+1)]
  if not blocks:continue
  draws=[]
  for _ in range(2000):
   selected=[];size=0
   while size<n:
    v=blocks[rng.integers(len(blocks))];selected.append(v);size+=len(v)
   draws.append(np.concatenate(selected)[:n].mean())
  rows.append({'file':file,'horizon_s':horizon,'n':n,'n_contiguous_runs':len(segments),'block_origins':block,'nominal_block_seconds':block*5,'bootstrap_replicates':2000,'difference_mae_history_minus_current':diff.mean(),'conditional_2_5_percentile':np.quantile(draws,.025),'conditional_97_5_percentile':np.quantile(draws,.975),'seed':42})
pd.DataFrame(rows).to_csv(p/'wave_conditional_block_bootstrap.csv',index=False)
print(pd.DataFrame(rows).round(4).to_string(index=False))
