"""Paired current-only versus five-second history forecasts on identical origins."""
import io,zipfile,sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
out=Path(__file__).resolve().parent
path=Path(sys.argv[1] if len(sys.argv)>1 else '/Users/satishshankar/Downloads/649.zip')
y='Permeate 1 Flowrate (L/min)';pressure='Feed Pressure (psi)';base=[y,pressure,'Feed Flowrate (L/min)','Feed Conductivity (mS/cm)','Feed Temperature (C)','Reject Pressure (psi)'];lag=[y+'_lag5',pressure+'_lag5']
with zipfile.ZipFile(path) as z:
 def read(k):
  with zipfile.ZipFile(io.BytesIO(z.read(k))) as f:return {Path(n).name:pd.read_csv(f.open(n)) for n in f.namelist() if n.endswith('.csv') and not n.startswith('__MACOSX/')}
 ramp=read('ramp.zip'); sine=read('sine.zip')
splits={**{n:('train' if n in ['ramp_dp_100.csv','ramp_dp_200.csv'] else 'ramp_holdout') for n in ramp},**{n:'sine_transfer' for n in sine}}
def origins(d,h):
 t=pd.to_numeric(d['Runtime (min)'],errors='coerce')*60;delta=t.diff();b=delta.isna()|(delta<=0)|(delta>0.375)
 if 'dt (s)' in d:b|=d['dt (s)'].ne(d['dt (s)'].shift())
 d=d.copy();d['_t']=t;d['_segment']=b.cumsum();parts=[]
 for _,g in d.groupby('_segment',sort=False):
  a=g['_t'].to_numpy();i=np.arange(0,len(g),20);j=np.searchsorted(a,a[i]+h-1e-6);k=np.searchsorted(a,a[i]-5+1e-6,side='right')-1
  good=(j<len(a))&(k>=0);i=i[good];j=j[good];k=k[good];good=(a[j]-a[i]>=h-1e-5)&(a[j]-a[i]<=h+.26)&(a[i]-a[k]>=5-1e-5)&(a[i]-a[k]<=5.26);i=i[good];j=j[good];k=k[good]
  q=g.iloc[i].copy();q['truth']=g[y].to_numpy()[j];q[lag[0]]=g[y].to_numpy()[k];q[lag[1]]=g[pressure].to_numpy()[k];q['origin_row']=g.index.to_numpy()[i];q['target_row']=g.index.to_numpy()[j];q['phase']=g['Cycle Phase'].to_numpy()[i] if 'Cycle Phase' in g else 'sinusoid';parts.append(q)
 if not parts:return pd.DataFrame()
 return pd.concat(parts).replace([np.inf,-np.inf],np.nan).dropna(subset=base+lag+['truth'])
records=[];pred=[]
for h in [5,10,30,60]:
 ds={n:origins(d,h) for n,d in {**ramp,**sine}.items()};names=[n for n in ramp if splits[n]=='train'];train=pd.concat([ds[n] for n in names]);w=np.concatenate([np.full(len(ds[n]),1/len(ds[n])) for n in names]);w*=len(w)/w.sum();models={}
 for form,fs in [('current',base),('flow_history',base+[lag[0]]),('pressure_history',base+[lag[1]]),('both_history',base+lag)]:
  for kind in ['ridge','random_forest','gradient_boosting']:
   m={'ridge':lambda:make_pipeline(StandardScaler(),Ridge(alpha=10.0)),'random_forest':lambda:RandomForestRegressor(n_estimators=100,min_samples_leaf=5,random_state=42,n_jobs=-1),'gradient_boosting':lambda:HistGradientBoostingRegressor(max_iter=150,max_leaf_nodes=15,min_samples_leaf=20,random_state=42)}[kind]()
   if kind=='ridge':m.fit(train[fs],train.truth,standardscaler__sample_weight=w,ridge__sample_weight=w)
   else:m.fit(train[fs],train.truth,sample_weight=w)
   models[(kind,form)]=(m,fs)
 for name,d in ds.items():
  if splits[name]=='train' or d.empty:continue
  vals={('persistence','current'):d[y].to_numpy()};vals.update({k:m.predict(d[fs]) for k,(m,fs) in models.items()})
  for (kind,form),v in vals.items():
   for phase in ['all']+sorted(d.phase.unique().tolist()):
    mask=np.ones(len(d),bool) if phase=='all' else d.phase.to_numpy()==phase;err=v[mask]-d.truth.to_numpy()[mask];records.append({'horizon_s':h,'file':name,'split':splits[name],'phase':phase,'model':kind,'features':form,'n':len(err),'mae':np.mean(np.abs(err)),'rmse':np.sqrt(np.mean(err**2))})
   pred.extend((h,name,int(d.origin_row.iloc[i]),int(d.target_row.iloc[i]),d.phase.iloc[i],kind,form,float(d.truth.iloc[i]),float(v[i])) for i in range(len(d)))
pd.DataFrame(records).to_csv(out/'separate_history_metrics.csv',index=False)
pd.DataFrame(pred,columns=['horizon_s','file','origin_row','target_row','phase','model','features','actual','prediction']).to_csv(out/'separate_history_predictions.csv.gz',index=False,compression='gzip')
print('Finished',len(records),'metrics',len(pred),'predictions')
