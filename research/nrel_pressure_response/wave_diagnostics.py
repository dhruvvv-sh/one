"""Post-hoc descriptive pressure-range and recent-pressure-change diagnostics."""
import io,zipfile,sys
from pathlib import Path
import numpy as np,pandas as pd
out=Path(__file__).resolve().parent;archive=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
with zipfile.ZipFile(archive) as z:
 def read(n):
  with zipfile.ZipFile(io.BytesIO(z.read(n))) as r:return {Path(k).name:pd.read_csv(r.open(k)) for k in r.namelist() if k.endswith('.csv') and not k.startswith('__MACOSX/')}
 ramp=read('ramp.zip'); wave=read('wec_sim (1).zip')
col='Feed Pressure (psi)'; lo=min(ramp[n][col].min() for n in ['ramp_dp_100.csv','ramp_dp_200.csv']);hi=max(ramp[n][col].max() for n in ['ramp_dp_100.csv','ramp_dp_200.csv'])
p=pd.read_csv(out/'wave_predictions.csv.gz');parts=[]
for name,g in p.groupby('file'):
 d=wave[name];idx=g.origin_row.to_numpy(int);pr=d[col].to_numpy();g=g.copy();g['origin_pressure_psi']=pr[idx];g['below_training_pressure']=pr[idx]<lo;g['pressure_change_5s_psi']=pr[idx]-pr[idx-20];g['abs_pressure_change_bin']=pd.cut(abs(g.pressure_change_5s_psi),[-1,10,30,60,np.inf],labels=['0-10','10-30','30-60','60+']).astype(str);g['abs_error']=(g.actual-g.prediction).abs();parts.append(g)
p=pd.concat(parts);r=[]
for dimension in ['below_training_pressure','abs_pressure_change_bin']:
 for key,g in p.groupby(['file','horizon_s','model',dimension],observed=True):
  if not len(g):continue
  r.append({'file':key[0],'horizon_s':key[1],'model':key[2],'dimension':dimension,'stratum':str(key[3]),'n':len(g),'mae':g.abs_error.mean(),'p95_abs_error':g.abs_error.quantile(.95)})
pd.DataFrame(r).to_csv(out/'wave_error_strata.csv',index=False)
p.sort_values('abs_error',ascending=False).groupby(['file','horizon_s','model']).head(10).to_csv(out/'wave_largest_errors.csv',index=False)
print('training pressure range',lo,hi);print(pd.DataFrame(r).query("dimension == 'below_training_pressure' and horizon_s == 60").round(3).to_string(index=False)); print('\nrate bins');print(pd.DataFrame(r).query("dimension == 'abs_pressure_change_bin' and horizon_s == 60 and model in ['persistence','current','pressure_history']").round(3).to_string(index=False))
