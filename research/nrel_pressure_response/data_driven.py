"""Exploratory forecasts on NREL RO ramp data, with sinusoid transfer evaluation."""
import hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import sklearn

OUT=Path(__file__).resolve().parent
archive=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
target='Permeate 1 Flowrate (L/min)'; pressure='Feed Pressure (psi)'; time='Runtime (min)'
features=[target,pressure,'Feed Flowrate (L/min)','Feed Conductivity (mS/cm)','Feed Temperature (C)','Reject Pressure (psi)']
with zipfile.ZipFile(archive) as outer:
 def readset(name):
  with zipfile.ZipFile(io.BytesIO(outer.read(name))) as z:
   return {Path(k).name:pd.read_csv(z.open(k)) for k in z.namelist() if k.endswith('.csv') and not k.startswith('__MACOSX/')}
 ramps=readset('ramp.zip'); sine=readset('sine.zip')

# Upfront design: earlier ramp cohort is exploratory; all sine files form a separate
# unmodified waveform transfer cohort, not an independent plant or final test.
splits={**{k:('train' if k in ('ramp_dp_100.csv','ramp_dp_200.csv') else 'ramp_holdout') for k in ramps},**{k:'sine_transfer' for k in sine}}
all_data={**ramps,**sine}

def segment(d):
 t=pd.to_numeric(d[time],errors='coerce')*60
 diff=t.diff(); boundary=diff.isna() | (diff<=0) | (diff>0.375)
 if 'dt (s)' in d: boundary |= d['dt (s)'].ne(d['dt (s)'].shift())
 return t, boundary.cumsum()

def audit(name,d):
 t,seg=segment(d); diff=t.diff(); flow=d['Feed Flowrate (L/min)']-d[target]-d['Reject Flowrate (L/min)']
 return {'file':name,'split':splits[name],'rows':len(d),'segments':int(seg.nunique()),'nonpositive_time_steps':int((diff<=0).sum()),'time_gaps_over_0375s':int((diff>0.375).sum()),'missing_required_rows':int(d[features].isna().any(axis=1).sum()),'missing_time_rows':int(t.isna().sum()),'flow_balance_median_l_min':float(flow.median()),'flow_balance_abs_p95_l_min':float(flow.abs().quantile(.95)),'feed_pressure_min_psi':float(d[pressure].min()),'feed_pressure_max_psi':float(d[pressure].max()),'negative_permeate_count':int((d[target]<0).sum())}

def lag_summary(name,d):
 # Correlation is descriptive: changing pressure, shared trends, filters and transport
 # affect this estimate; it is not a validated sensor lag.
 t,seg=segment(d); records=[]
 for sec in [0,1,2,5,10]:
  n=int(sec*4); x=d[pressure].diff();y=d[target].diff().shift(-n); good=(seg==seg.shift(-n)) if n else seg.notna();xx=x[good];yy=y[good];
  records.append({'file':name,'split':splits[name],'lag_seconds':sec,'pressure_change_vs_later_flow_change_correlation':float(xx.corr(yy))})
 return records

def origins(d,h):
 t,seg=segment(d); d=d.copy(); d['_time']=t;d['_segment']=seg; chunks=[]
 for _,g in d.groupby('_segment',sort=False):
  a=g['_time'].to_numpy(); i=np.arange(0,len(g),20); j=np.searchsorted(a,a[i]+h-1e-6); ok=j<len(g);i=i[ok];j=j[ok];ok=(a[j]-a[i]>=h-1e-5)&(a[j]-a[i]<=h+0.26);i=i[ok];j=j[ok]
  o=g.iloc[i].copy();o['truth']=g.iloc[j][target].to_numpy();o['phase']=g.iloc[i]['Cycle Phase'].to_numpy() if 'Cycle Phase' in g else 'sinusoid';o['origin_row']=g.index.to_numpy()[i];o['target_row']=g.index.to_numpy()[j];chunks.append(o)
 if not chunks:return pd.DataFrame()
 return pd.concat(chunks).replace([np.inf,-np.inf],np.nan).dropna(subset=features+['truth'])

pd.DataFrame(audit(n,d) for n,d in all_data.items()).to_csv(OUT/'data_audit.csv',index=False)
pd.DataFrame(x for n,d in all_data.items() for x in lag_summary(n,d)).to_csv(OUT/'timing_diagnostics.csv',index=False)
metrics=[]; pred=[]
for h in [5,10,30,60]:
 data={n:origins(d,h) for n,d in all_data.items()}; names=[n for n in ramps if splits[n]=='train']; train=pd.concat([data[n] for n in names]);weights=np.concatenate([np.full(len(data[n]),1/len(data[n])) for n in names]);weights*=len(weights)/weights.sum()
 models={'linear':LinearRegression(),'ridge':make_pipeline(StandardScaler(),Ridge(alpha=10.0)),'random_forest':RandomForestRegressor(n_estimators=100,min_samples_leaf=5,n_jobs=-1,random_state=42),'gradient_boosting':HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=15,min_samples_leaf=20,random_state=42)}
 for n,m in models.items():
  if n=='ridge':m.fit(train[features],train.truth,standardscaler__sample_weight=weights,ridge__sample_weight=weights)
  else:m.fit(train[features],train.truth,sample_weight=weights)
 for n,d in data.items():
  if splits[n]=='train' or d.empty:continue
  estimates={'persistence':d[target].to_numpy(),**{k:m.predict(d[features]) for k,m in models.items()}}
  for model,values in estimates.items():
   for phase in ['all']+sorted(d.phase.unique().tolist()):
    mask=np.ones(len(d),bool) if phase=='all' else (d.phase.to_numpy()==phase);y=d.truth.to_numpy()[mask];p=values[mask]
    metrics.append({'horizon_s':h,'file':n,'split':splits[n],'phase_at_origin':phase,'model':model,'n':len(y),'mae_l_min':mean_absolute_error(y,p),'rmse_l_min':np.sqrt(mean_squared_error(y,p))})
   for j in range(len(d)):
    pred.append((h,n,splits[n],int(d.origin_row.iloc[j]),int(d.target_row.iloc[j]),d.phase.iloc[j],model,float(d.truth.iloc[j]),float(values[j])))
pd.DataFrame(metrics).to_csv(OUT/'forecast_metrics.csv',index=False)
pd.DataFrame(pred,columns=['horizon_s','file','split','origin_row','target_row','phase_at_origin','model','actual_l_min','prediction_l_min']).to_csv(OUT/'forecast_predictions.csv.gz',index=False,compression='gzip')
(OUT/'data_driven_metadata.json').write_text(json.dumps({'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'sklearn':sklearn.__version__,'horizons_s':[5,10,30,60],'sampling_origin_rows':20,'features':features,'splits':splits,'random_seed':42,'ridge_alpha':10.0},indent=2)+'\n')
print('Finished',len(metrics),'metric rows and',len(pred),'prediction rows')
