"""Exploratory ramp-held-out forecasts; reads the user-supplied archive in place."""
import csv, io, json, zipfile, hashlib, sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

archive=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
out=Path(__file__).resolve().parent
sha=hashlib.sha256(archive.read_bytes()).hexdigest()
with zipfile.ZipFile(archive) as outer:
 def files(name):
  with zipfile.ZipFile(io.BytesIO(outer.read(name))) as z:
   return {Path(n).name:pd.read_csv(z.open(n)) for n in z.namelist() if n.endswith('.csv') and not n.startswith('__MACOSX/')}
 steady=files('steady_state.zip')['steady_state.csv']
 ramps=files('ramp.zip')

target='Permeate 1 Flowrate (L/min)'; pressure='Feed Pressure (psi)'
features=[target,pressure,'Feed Flowrate (L/min)','Feed Conductivity (mS/cm)','Feed Temperature (C)','Reject Pressure (psi)']
# Only contemporaneous readings; no future pressure, phase, or target.
def prepare(d):
 d=d.copy();d['_seconds']=pd.to_numeric(d['Runtime (min)'],errors='coerce')*60
 dt=d['_seconds'].diff(); d['_segment']=((dt<=0)|(dt>0.375)|dt.isna()|(d['dt (s)']!=d['dt (s)'].shift())).cumsum()
 chunks=[]
 for _,g in d.groupby('_segment',sort=False):
  t=g['_seconds'].to_numpy(); ix=np.arange(0,len(g),20); j=np.searchsorted(t,t[ix]+10,side='left'); good=j<len(g);ix=ix[good];j=j[good]
  good=(t[j]-t[ix]>=10-1e-5)&(t[j]-t[ix]<=10.26); ix=ix[good];j=j[good]
  a=g.iloc[ix].copy();a['truth']=g.iloc[j][target].to_numpy();a['actual_horizon']=t[j]-t[ix];a['origin_phase']=g.iloc[ix]['Cycle Phase'].to_numpy();chunks.append(a)
 if not chunks:return pd.DataFrame()
 d=pd.concat(chunks);return d.replace([np.inf,-np.inf],np.nan).dropna(subset=features+['truth'])

split={'ramp_dp_100.csv':'train','ramp_dp_200.csv':'train','ramp_dp_300.csv':'validation','ramp_dp_400.csv':'test'}
prepared={name:prepare(ramps[name]) for name in split}
train=pd.concat([prepared[n] for n in split if split[n]=='train'])
# Each pressure condition receives equal overall sample weight.
w=np.concatenate([np.full(len(prepared[n]),1/len(prepared[n])) for n in split if split[n]=='train'])
w *= len(w)/w.sum()
models={'linear':LinearRegression(),'random_forest':RandomForestRegressor(n_estimators=100,min_samples_leaf=5,max_samples=0.8,n_jobs=-1,random_state=42),'gradient_boosting':HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=15,min_samples_leaf=20,random_state=42)}
for m in models.values():m.fit(train[features],train['truth'],sample_weight=w)
# Illustrative static linear pressure/flow relationship calibrated only on steady data;
# not a solution-diffusion membrane or identified permeance model.
s=steady.replace([np.inf,-np.inf],np.nan).dropna(subset=[pressure,target]);static=LinearRegression().fit(s[[pressure]],s[target])
records=[]; audit=[]
for name,group in split.items():
 raw=ramps[name];d=prepared[name];audit.append({'file':name,'split':group,'rows':len(raw),'eligible_origins':len(d),'missing_required_rows':int(raw[features].isna().any(axis=1).sum()),'min_pressure_psi':float(raw[pressure].min()),'max_pressure_psi':float(raw[pressure].max()),'ramp_durations':sorted(raw['dt (s)'].dropna().unique().tolist())})
 if group=='train':continue
 preds={'persistence':d[target].to_numpy(),'steady_pressure_proxy':static.predict(d[[pressure]])}
 preds.update({n:m.predict(d[features]) for n,m in models.items()})
 for regime in ['all']+sorted(d['origin_phase'].unique().tolist()):
  mask=np.ones(len(d),dtype=bool) if regime=='all' else (d['origin_phase'].to_numpy()==regime)
  for model,p in preds.items():
   y=d['truth'].to_numpy()[mask];q=p[mask]
   records.append({'split':group,'file':name,'origin_phase':regime,'model':model,'n':len(y),'mae_l_min':mean_absolute_error(y,q),'rmse_l_min':np.sqrt(mean_squared_error(y,q))})
pd.DataFrame(records).to_csv(out/'metrics.csv',index=False)
(out/'audit.json').write_text(json.dumps({'archive_sha256':sha,'sklearn_version':__import__('sklearn').__version__,'audit':audit,'steady_rows':len(steady),'steady_finite_rows':len(s),'steady_linear_slope':float(static.coef_[0]),'steady_linear_intercept':float(static.intercept_)},indent=2)+'\n')
print(pd.DataFrame(records).query("origin_phase == 'all'").to_string(index=False))
