#!/usr/bin/env python3
"""Frozen 30 s joint-pump transfer evaluation. No training or model selection."""
import hashlib,json,os,platform,zipfile
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np,pandas as pd,joblib,sklearn
from sklearn.metrics import r2_score
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
frozen=json.loads((O/'frozen_manifest.json').read_text())
for p,expected in frozen.items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==expected, 'Frozen input mismatch: '+p
manifest=pd.read_csv(R/'research/ccro_preparation/dataset2_split_manifest.csv').fillna(''); files=manifest[manifest['split']=='test_joint_family'];assert len(files)==13
col={'Runtime (hr)':'runtime_h','Permeate Flow (L/min)':'flow','Approx. Feed Pump Power Consumption (kW)':'feed_power','Approx. Recirc. Pump Power Consumption (kW)':'recycle_power','Feed Pump Power (%)':'feed_command','Recirculation Pump Power (%)':'recycle_command','Feed Pressure (psi)':'pressure','Reject Conductivity (mS.cm)':'conductivity','Feed Temperature (C)':'temperature','Brine Discharge Valve Position':'valve'}
targets=['flow','feed_power','recycle_power'];features=['pressure','conductivity','temperature','feed_command','recycle_command','valve_recirculate'];records=[];quality=[]
archive=R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip'
with zipfile.ZipFile(archive) as z:
 for r in files.to_dict('records'):
  assert 'Subset1-3' in r['member']
  with z.open(r['member']) as f:d=pd.read_csv(f,skiprows=1,usecols=list(col)).rename(columns=col)
  for c in col.values():
   if c!='valve':d[c]=pd.to_numeric(d[c],errors='coerce')
  t=d.runtime_h.to_numpy()*3600;delta=np.diff(t,prepend=np.nan);seg=np.cumsum(~np.isfinite(t)|~np.isfinite(delta)|(delta<=0)|(delta>2));q={'member':r['member'],'raw_rows':len(d),'candidate_origins':0,'no_future':0,'invalid':0,'eligible':0,'runtime_gaps_gt_2s':int(np.sum(delta>2)),'nonpositive_steps':int(np.sum(delta<=0))}
  for s in np.unique(seg):
   ids=np.flatnonzero((seg==s)&np.isfinite(t));ts=t[ids]
   if not len(ids):continue
   assert np.all(np.diff(ts)>0)
   bins=np.floor((ts-ts[0])/5).astype(int);ops=np.flatnonzero(np.r_[True,np.diff(bins)!=0]);valve=d.valve.to_numpy()[ids];known=np.isin(valve,['RECIRCULATE','DISCHARGE']);change=np.r_[False,(valve[1:]!=valve[:-1]) & known[1:] & known[:-1]];changes=np.r_[0,np.cumsum(change)];unknown=np.r_[0,np.cumsum(~known)]
   for op in ops:
    q['candidate_origins']+=1;ip=ids[op];at=d.iloc[ip];j=np.searchsorted(ts,ts[op]+30,side='left')
    if j>=len(ids) or ts[j]-ts[op]>31+1e-7:q['no_future']+=1;continue
    jp=ids[j];future=d.iloc[jp];vals=[at[c] for c in targets+features[:-1]]+[future[c] for c in targets]
    if not all(np.isfinite(v) for v in vals) or not known[op] or not known[j]:q['invalid']+=1;continue
    assert 30-1e-7<=ts[j]-ts[op]<=31+1e-7 and seg[ip]==seg[jp]
    reg='unknown' if unknown[j+1]-unknown[op] else ('transition' if changes[j+1]-changes[op+1] else 'stable')
    row={'member':r['member'],'segment':int(s),'origin_row':int(ip)+1,'target_row':int(jp)+1,'origin_s':t[ip],'target_s':t[jp],'actual_horizon_s':t[jp]-t[ip],'origin_valve':at.valve,'target_valve':future.valve,'regime':reg,'valve_recirculate':int(at.valve=='RECIRCULATE')}
    for c in targets:row[c+'_origin']=at[c];row[c+'_target']=future[c]
    for c in features[:-1]:row[c]=at[c]
    records.append(row);q['eligible']+=1
  quality.append(q)
D=pd.DataFrame(records);D.to_csv(O/'origins.csv.gz',index=False,compression='gzip');pd.DataFrame(quality).to_csv(O/'file_eligibility.csv',index=False)
pred=[]
for target in targets:
 for label in ['persistence','linear','ridge','random_forest','gradient_boosting']:
  if label=='persistence':p=D[target+'_origin'].to_numpy()
  else:
   m=joblib.load(R/f'research/ccro_experiment/{target}_{label}.joblib');p=m.predict(D[[target+'_origin']+features].to_numpy(float))
  v=D[['member','segment','origin_row','target_row','origin_s','target_s','actual_horizon_s','origin_valve','target_valve','regime',target+'_target']].copy().rename(columns={target+'_target':'observed'});v['target']=target;v['model']=label;v['prediction']=p;v['residual']=v.prediction-v.observed;pred.append(v)
  if target=='flow' and label=='ridge':
   c=v.copy();c['model']='ridge_nonnegative';c['prediction']=np.maximum(0,p);c['residual']=c.prediction-c.observed;pred.append(c)
P=pd.concat(pred,ignore_index=True);P.to_csv(O/'predictions.csv.gz',index=False,compression='gzip')
def stats(g):
 n=len(g)
 if not n:return {'n':0,'mae':None,'rmse':None,'bias':None,'r2':None}
 y=g.observed.to_numpy();e=g.residual.to_numpy();return {'n':n,'mae':float(np.mean(np.abs(e))),'rmse':float(np.sqrt(np.mean(e**2))),'bias':float(np.mean(e)),'r2':float(r2_score(y,y+e,force_finite=False)) if n>1 and np.var(y)>1e-20 else None}
out=[]
for (t,m),g in P.groupby(['target','model']):
 strata={'all':g,'primary':g[g.observed>=.5] if t=='flow' else g,'below_meter_range':g[g.observed<.5] if t=='flow' else g.iloc[:0]}
 for x in ['stable','transition','unknown']:strata['regime_'+x]=strata['primary'][strata['primary'].regime==x]
 for x in ['RECIRCULATE','DISCHARGE']:strata['target_valve_'+x.lower()]=strata['primary'][strata['primary'].target_valve==x]
 for k,v in strata.items():out.append({'target':t,'model':m,'stratum':k,**stats(v)})
 for member,v in strata['primary'].groupby('member'):out.append({'target':t,'model':m,'stratum':'file:'+member,**stats(v)})
pd.DataFrame(out).to_csv(O/'metrics.csv',index=False)
raw=P[(P.target=='flow')&(P.model=='ridge')];print('Ridge negative flow predictions',int((raw.prediction<0).sum()),'of',len(raw))
meta={'protocol_sha256':frozen['research/CCRO_PHYSICS_INFORMED_MODELLING.md'],'source_sha256':hashlib.file_digest(open(archive,'rb'),'sha256').hexdigest(),'members_read':len(files),'eligible_origins':len(D),'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__,'fitting_performed':False,'frozen_model_hashes_verified':True};(O/'metadata.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))
