"""Post-process predictions; no additional training or raw data access."""
from pathlib import Path
import numpy as np,pandas as pd
O=Path(__file__).resolve().parent
p=pd.read_csv(O/'predictions.csv.gz');
# Same sensor label can represent different physical quality regimes.
q=p.copy();q['range_stratum']=np.where(q.target!='flow','not_applicable',np.where(q.observed>=.5,'flow_ge_0.5','flow_below_0.5'))
q['abs_error']=abs(q.residual);q['squared_error']=q.residual**2
out=q.groupby(['horizon','target','model','range_stratum','target_valve','regime'],dropna=False).agg(n=('residual','size'),mae=('abs_error','mean'),rmse=('squared_error',lambda a:np.sqrt(a.mean())),bias=('residual','mean'),median_residual=('residual','median'),p05_residual=('residual',lambda a:a.quantile(.05)),p95_residual=('residual',lambda a:a.quantile(.95))).reset_index()
out.to_csv(O/'phase_range_metrics.csv',index=False)
# Count per-file paired direction, not inferential significance.
files=pd.read_csv(O/'per_trajectory.csv');stable=files[(files.regime=='stable')&(files.n>0)][['horizon','target','model','member','mae','n']];event=files[(files.regime=='transition')&(files.n>0)][['horizon','target','model','member','mae','n']];r=stable.merge(event,on=['horizon','target','model','member'],suffixes=('_stable','_transition'));r['difference']=r.mae_transition-r.mae_stable;r['ratio']=r.mae_transition/r.mae_stable;r.to_csv(O/'within_file_transition_comparison.csv',index=False)
print('PAIRED PERSISTENCE',r[r.model=='persistence'].groupby(['horizon','target']).agg(files=('member','size'),higher=('difference',lambda x:(x>0).sum()),median_ratio=('ratio','median')).round(3).to_string())
print('\nFLOW BELOW RANGE VALVE 30\n',out[(out.horizon==30)&(out.target=='flow')&(out.model=='persistence')&(out.range_stratum=='flow_below_0.5')].to_string(index=False))
