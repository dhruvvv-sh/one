"""Exploratory sinusoid periodic baseline and ramp transition error analysis."""
import io,zipfile,sys
from pathlib import Path
import numpy as np
import pandas as pd
out=Path(__file__).resolve().parent
archive=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
with zipfile.ZipFile(archive) as a:
 def files(k):
  with zipfile.ZipFile(io.BytesIO(a.read(k))) as z:
   return {Path(n).name:pd.read_csv(z.open(n)) for n in z.namelist() if n.endswith('.csv') and not n.startswith('__MACOSX/')}
 sine=files('sine.zip'); ramp=files('ramp.zip')
p=pd.read_csv(out/'forecast_predictions.csv.gz');target='Permeate 1 Flowrate (L/min)'
# Use last measured flow one recorded waveform period prior to forecast target.
# Only a valid baseline when target-period <= origin; use already-documented period.
rows=[]
for name,d in sine.items():
 ts=d['Runtime (min)'].to_numpy()*60;periods=d['Period (s)'].dropna().unique()
 if len(periods)!=1:continue
 T=float(periods[0]); subset=p[(p.file==name)&(p.model=='persistence')]
 for r in subset.itertuples(index=False):
  if r.horizon_s>T:continue
  origin=int(r.origin_row); dest=int(r.target_row); desired=ts[dest]-T
  j=np.searchsorted(ts,desired,side='right')-1
  if j<0 or j>origin or desired-ts[j]>0.26 or not np.isfinite(d[target].iloc[j]):continue
  rows.append({'file':name,'horizon_s':r.horizon_s,'period_s':T,'origin_row':origin,'target_row':dest,'actual_l_min':r.actual_l_min,'periodic_prediction_l_min':float(d[target].iloc[j])})
periodic=pd.DataFrame(rows)
periodic.to_csv(out/'periodic_predictions.csv.gz',index=False,compression='gzip')
keys=['file','horizon_s','origin_row','target_row']; common=p.merge(periodic[keys+['period_s','periodic_prediction_l_min']],on=keys,how='inner',validate='many_to_one')
common['abs_error']=(common.actual_l_min-common.prediction_l_min).abs();per=periodic.copy();per['model']='periodic';per['abs_error']=(per.actual_l_min-per.periodic_prediction_l_min).abs()
cs=common.groupby(['file','horizon_s','period_s','model']).agg(n=('abs_error','size'),mae=('abs_error','mean')).reset_index();ps=per.groupby(['file','horizon_s','period_s','model']).agg(n=('abs_error','size'),mae=('abs_error','mean')).reset_index();pd.concat([cs,ps]).to_csv(out/'periodic_common_origin_metrics.csv',index=False)
# Each transition is a change in recorded Cycle Phase, scored only on forecasts whose
# windows contain that event. One origin may occur in multiple adjacent event windows.
trans=[]
for name,d in ramp.items():
 if name not in ['ramp_dp_300.csv','ramp_dp_400.csv']:continue
 phase=d['Cycle Phase'].astype(str); event_idx=np.flatnonzero(phase.ne(phase.shift()).to_numpy())[1:]
 # Exclude changes of experiment duration; these are separate segments.
 event_idx=[i for i in event_idx if d['dt (s)'].iloc[i]==d['dt (s)'].iloc[i-1]]
 preds=p[p.file==name]
 for i in event_idx:
  change=phase.iloc[i-1]+' -> '+phase.iloc[i]
  q=preds[(preds.origin_row<i)&(preds.target_row>=i)]
  for (h,model),g in q.groupby(['horizon_s','model']):
   trans.append({'file':name,'event_row':int(i),'transition':change,'horizon_s':h,'model':model,'origins':len(g),'event_mae':float((g.actual_l_min-g.prediction_l_min).abs().mean())})
pd.DataFrame(trans).to_csv(out/'transition_event_metrics.csv',index=False)
print('periodic common predictions',len(periodic),'periodic files',periodic.file.nunique(),'event-metric rows',len(trans))
print(pd.concat([cs,ps]).groupby(['horizon_s','model']).agg(file_count=('file','nunique'),mean_file_mae=('mae','mean'),origins=('n','sum')).round(3).to_string())
print('transitions');print(pd.DataFrame(trans).query('horizon_s == 10').groupby('model').agg(events=('event_mae','size'),mean_event_mae=('event_mae','mean')).round(3).to_string())
