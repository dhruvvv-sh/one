"""Post-hoc supplementary model comparison on consumed wave-profile files."""
import hashlib,io,json,sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd,sklearn
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_absolute_error,mean_squared_error
out=Path(__file__).resolve().parent
expected='5b400995087ddb83c97d6b9d6c924c429087b7b8c9a47ffe95786b972be45005'
assert hashlib.sha256((out/'WAVE_EVALUATION_PROTOCOL.md').read_bytes()).hexdigest()==expected
path=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
y='Permeate 1 Flowrate (L/min)';pressure='Feed Pressure (psi)';base=[y,pressure,'Feed Flowrate (L/min)','Feed Conductivity (mS/cm)','Feed Temperature (C)','Reject Pressure (psi)'];lag=[y+'_lag5',pressure+'_lag5']
with zipfile.ZipFile(path) as z:
 def read(k):
  with zipfile.ZipFile(io.BytesIO(z.read(k))) as f:return {Path(n).name:pd.read_csv(f.open(n)) for n in f.namelist() if n.endswith('.csv') and not n.startswith('__MACOSX/')}
 ramp=read('ramp.zip');wave=read('wec_sim (1).zip')
def origins(d,h):
 t=pd.to_numeric(d['Runtime (min)'],errors='coerce')*60;delta=t.diff();b=delta.isna()|(delta<=0)|(delta>0.375)
 if 'dt (s)' in d:b|=d['dt (s)'].ne(d['dt (s)'].shift())
 d=d.copy();d['_t']=t;d['_segment']=b.cumsum();parts=[]
 for _,g in d.groupby('_segment',sort=False):
  a=g['_t'].to_numpy();i=np.arange(0,len(g),20);j=np.searchsorted(a,a[i]+h-1e-6);k=np.searchsorted(a,a[i]-5+1e-6,side='right')-1
  valid=(j<len(a))&(k>=0);i=i[valid];j=j[valid];k=k[valid];valid=(a[j]-a[i]>=h-1e-5)&(a[j]-a[i]<=h+.26)&(a[i]-a[k]>=5-1e-5)&(a[i]-a[k]<=5.26);i=i[valid];j=j[valid];k=k[valid]
  q=g.iloc[i].copy();q['truth']=g[y].to_numpy()[j];q[lag[0]]=g[y].to_numpy()[k];q[lag[1]]=g[pressure].to_numpy()[k];q['origin_row']=g.index.to_numpy()[i];q['target_row']=g.index.to_numpy()[j];parts.append(q)
 if not parts:return pd.DataFrame()
 return pd.concat(parts).replace([np.inf,-np.inf],np.nan).dropna(subset=base+lag+['truth'])
metrics=[];pred=[]; eligibility=[]
for h in [10,60]:
 names=['ramp_dp_100.csv','ramp_dp_200.csv'];training=[origins(ramp[n],h) for n in names];train=pd.concat(training);weights=np.concatenate([np.full(len(d),1/len(d)) for d in training]);weights*=len(weights)/weights.sum();models={}
 for kind in ['ridge','random_forest']:
  for form,feat in [('current',base),('pressure_history',base+[lag[1]]),('flow_history',base+[lag[0]])]:
   model=make_pipeline(StandardScaler(),Ridge(alpha=10.0)) if kind=='ridge' else RandomForestRegressor(n_estimators=100,min_samples_leaf=5,random_state=42,n_jobs=-1)
   if kind=='ridge':model.fit(train[feat],train.truth,standardscaler__sample_weight=weights,ridge__sample_weight=weights)
   else:model.fit(train[feat],train.truth,sample_weight=weights)
   models[kind+'_'+form]=(model,feat)
 for name,raw in wave.items():
  d=origins(raw,h);eligibility.append({'horizon_s':h,'file':name,'raw_rows':len(raw),'eligible_origins':len(d)})
  estimates={'persistence':d[y].to_numpy(),**{form:model.predict(d[feat]) for form,(model,feat) in models.items()}}
  for form,values in estimates.items():
   metrics.append({'horizon_s':h,'file':name,'model':form,'n':len(d),'mae_l_min':mean_absolute_error(d.truth,values),'rmse_l_min':np.sqrt(mean_squared_error(d.truth,values))})
   pred.extend((h,name,int(d.origin_row.iloc[i]),int(d.target_row.iloc[i]),form,float(d.truth.iloc[i]),float(values[i])) for i in range(len(d)))
pd.DataFrame(metrics).to_csv(out/'wave_supplementary_metrics.csv',index=False)
pd.DataFrame(pred,columns=['horizon_s','file','origin_row','target_row','model','actual','prediction']).to_csv(out/'wave_supplementary_predictions.csv.gz',index=False,compression='gzip')
(out/'wave_supplementary_metadata.json').write_text(json.dumps({'protocol_sha256':expected,'archive_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'sklearn_version':sklearn.__version__,'eligibility':eligibility},indent=2)+'\n')
print(pd.DataFrame(metrics).round(4).to_string(index=False))
