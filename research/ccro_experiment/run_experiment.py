#!/usr/bin/env python3
"""Fixed 30-second CCRO experiment. Never opens joint-perturbation files."""
import hashlib, io, json, os, platform, zipfile
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import joblib, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
cfg=json.loads((O/'protocol.json').read_text()); man=pd.read_csv(R/'research/ccro_preparation/dataset2_split_manifest.csv').fillna('')
selection=man[man['split'].isin(['train_eda','validation_later_runs'])].copy()
assert len(selection)==19 and set(selection.member).isdisjoint(set(man.loc[man['split']=='test_joint_family','member']))
name={'Runtime (hr)':'runtime_h','Permeate Flow (L/min)':'flow','Approx. Feed Pump Power Consumption (kW)':'feed_power','Approx. Recirc. Pump Power Consumption (kW)':'recycle_power','Feed Pump Power (%)':'feed_command','Recirculation Pump Power (%)':'recycle_command','Feed Pressure (psi)':'pressure','Reject Conductivity (mS.cm)':'conductivity','Feed Temperature (C)':'temperature','Brine Discharge Valve Position':'valve'}
targets=['flow','feed_power','recycle_power']; features=['pressure','conductivity','temperature','feed_command','recycle_command','valve_recirculate']
records=[];quality=[]
with zipfile.ZipFile(R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip') as z:
 for r in selection.to_dict('records'):
  assert 'Subset1-3' not in r['member'] and 'Subset1-4' not in r['member']
  with z.open(r['member']) as f:d=pd.read_csv(f,skiprows=1,usecols=list(name)).rename(columns=name)
  for c in name.values():
   if c!='valve':d[c]=pd.to_numeric(d[c],errors='coerce')
  t=d.runtime_h.to_numpy()*3600;delta=np.diff(t,prepend=np.nan)
  invalid=~np.isfinite(t); seg=np.cumsum(invalid|~np.isfinite(delta)|(delta<=0)|(delta>cfg['gap_threshold_seconds']))
  rec=[]; counters={'member':r['member'],'split':r['split'],'raw_rows':len(d),'segments':int(seg.max()),'candidate_origins':0,'no_matching_future':0,'invalid_or_missing':0}
  for s in np.unique(seg):
   ids=np.flatnonzero((seg==s)&np.isfinite(t))
   if not len(ids):continue
   ts=t[ids]; assert np.all(np.diff(ts)>0)
   bins=np.floor((ts-ts[0])/cfg['grid_seconds']).astype(int)
   origins=ids[np.r_[True,np.diff(bins)!=0]]
   for i in origins:
    counters['candidate_origins']+=1
    pos=np.searchsorted(ts,t[i]+cfg['horizon_seconds'],side='left')
    if pos>=len(ids):counters['no_matching_future']+=1;continue
    j=ids[pos]; elapsed=t[j]-t[i]
    if elapsed>cfg['horizon_seconds']+cfg['maximum_target_lateness_seconds']+1e-7:counters['no_matching_future']+=1;continue
    origin=d.iloc[i];future=d.iloc[j]; vals=[origin[c] for c in targets+features[:-1]]+[future[c] for c in targets]
    if not all(np.isfinite(x) for x in vals) or origin.valve not in ('RECIRCULATE','DISCHARGE') or future.valve not in ('RECIRCULATE','DISCHARGE'):
     counters['invalid_or_missing']+=1;continue
    assert j>i and 30-1e-7<=elapsed<=31+1e-7 and seg[i]==seg[j]
    item={'member':r['member'],'family':r['family'],'split':r['split'],'segment':int(s),'origin_row':int(i)+1,'target_row':int(j)+1,'origin_s':float(t[i]),'target_s':float(t[j]),'actual_horizon_s':elapsed,'origin_valve':origin.valve,'target_valve':future.valve,'transition':origin.valve!=future.valve,'valve_recirculate':int(origin.valve=='RECIRCULATE')}
    for c in targets:item[c+'_origin']=origin[c];item[c+'_target']=future[c]
    for c in features[:-1]:item[c]=origin[c]
    rec.append(item)
  counters['eligible_origins']=len(rec);records.extend(rec);quality.append(counters)
D=pd.DataFrame(records);Q=pd.DataFrame(quality); D.to_csv(O/'forecast_origins.csv.gz',index=False,compression='gzip');Q.to_csv(O/'origin_eligibility.csv',index=False)
assert not set(D.loc[D['split']=='train_eda','member']) & set(D.loc[D['split']=='validation_later_runs','member'])
train=D[D['split']=='train_eda'].copy();valid=D[D['split']=='validation_later_runs'].copy()
assert len(train)>0 and len(valid)>0 and set(train.member)==set(selection.loc[selection['split']=='train_eda','member'])
# Whole-file expanding folds; globally chronological with rounded recorded starts.
file_order=selection[selection['split']=='train_eda'].copy();file_order['dt']=pd.to_datetime(file_order.start,format='mixed');file_order=file_order.sort_values(['dt','member']);files=file_order.member.tolist()
folds=[(files[:5],files[5:8]),(files[:8],files[8:11]),(files[:11],files[11:13])]
json.dump([{'train':a,'validation':b} for a,b in folds],open(O/'ridge_folds.json','w'),indent=2)
def weights(data):
 sizes=data.groupby('member').member.transform('size').to_numpy();w=1/sizes;return w/w.mean()
def xx(d,target):return d[[target+'_origin']+features].to_numpy(dtype=float)
def model(label,alpha=1.0):
 if label=='linear':return Pipeline([('scale',StandardScaler()),('reg',LinearRegression())])
 if label=='ridge':return Pipeline([('scale',StandardScaler()),('reg',Ridge(alpha=alpha))])
 if label=='random_forest':return RandomForestRegressor(**cfg['random_forest'])
 if label=='gradient_boosting':return HistGradientBoostingRegressor(**cfg['gradient_boosting'])
def fit(m,x,y,w):
 if isinstance(m,Pipeline):m.fit(x,y,scale__sample_weight=w,reg__sample_weight=w)
 else:m.fit(x,y,sample_weight=w)
def metrics(y,p):
 if len(y)==0:return {'n':0,'mae':None,'rmse':None,'r2':None}
 return {'n':len(y),'mae':float(mean_absolute_error(y,p)),'rmse':float(np.sqrt(mean_squared_error(y,p))),'r2':float(r2_score(y,p,force_finite=False)) if len(y)>1 and np.var(y)>1e-20 else None}
cv=[];results=[];predictions=[];chosen={}
for target in targets:
 for alpha in cfg['ridge_alphas']:
  for k,(tr,va) in enumerate(folds):
   a=train[train.member.isin(tr)];b=train[train.member.isin(va)];m=model('ridge',alpha);fit(m,xx(a,target),a[target+'_target'],weights(a))
   p=m.predict(xx(b,target))
   # Equal-weight mean of file MAEs; flow uses in-range outcomes only.
   score=b[['member',target+'_target']].copy();score['prediction']=p
   if target=='flow':score=score[score[target+'_target']>=cfg['minimum_permeate_meter_lpm']]
   by=score.groupby('member').apply(lambda g:float(np.mean(np.abs(g[target+'_target']-g.prediction))),include_groups=False)
   cv.append({'target':target,'alpha':alpha,'fold':k,'equal_file_mae':float(by.mean()),'files_scored':len(by),'n':len(score)})
 candidates=pd.DataFrame([r for r in cv if r['target']==target]).groupby('alpha').equal_file_mae.mean();alpha=float(candidates.idxmin());chosen[target]=alpha
 for label in ['persistence','linear','ridge','random_forest','gradient_boosting']:
  if label=='persistence':p=valid[target+'_origin'].to_numpy()
  else:
   m=model(label,alpha);fit(m,xx(train,target),train[target+'_target'],weights(train));p=m.predict(xx(valid,target));joblib.dump(m,O/(target+'_'+label+'.joblib'))
  out=valid[['member','family','origin_row','target_row','origin_s','target_s','actual_horizon_s','origin_valve','target_valve','transition',target+'_target']].copy();out=out.rename(columns={target+'_target':'observed'});out['prediction']=p;out['residual']=out['prediction']-out['observed'];out['target']=target;out['model']=label;predictions.append(out)
  def add(group,tag):results.append(dict(target=target,model=label,stratum=tag,**metrics(group.observed,group.prediction)))
  add(out,'all')
  for state in ['RECIRCULATE','DISCHARGE']:add(out[out.target_valve==state],'target_valve_'+state.lower())
  for transition in [True,False]:add(out[out.transition==transition],'transition_'+str(transition).lower())
  if target=='flow':
   add(out[out.observed>=.5],'meter_in_range_ge_0.5');add(out[out.observed<.5],'below_meter_range_lt_0.5')
  for n,g in out.groupby('member'):add(g,'file:'+n)
pd.DataFrame(cv).to_csv(O/'ridge_cv.csv',index=False);pd.DataFrame(results).to_csv(O/'validation_metrics.csv',index=False);P=pd.concat(predictions,ignore_index=True);P.to_csv(O/'validation_predictions.csv.gz',index=False,compression='gzip')
for target in targets:
 sets=P[P.target==target]; figs,ax=plt.subplots(1,2,figsize=(9,3.7),constrained_layout=True)
 for label,color in [('persistence','#a25927'),('ridge','#156d85')]:
  g=sets[sets.model==label];ax[0].scatter(g.observed,g.prediction,s=4,alpha=.22,label=label,color=color);ax[1].scatter(g.observed,g.residual,s=4,alpha=.22,label=label,color=color)
 ax[0].set(xlabel='Observed',ylabel='Predicted');ax[1].set(xlabel='Observed',ylabel='Prediction − observed');ax[1].axhline(0,c='black',lw=.6);ax[0].legend(frameon=False)
 unit='L/min' if target=='flow' else 'kW (provisional recorded channel)';figs.suptitle(f'Validation: {target}, {unit}');figs.savefig(O/f'{target}_validation.png',dpi=150);plt.close(figs)
meta={'protocol_sha256':hashlib.sha256((O/'protocol.json').read_bytes()).hexdigest(),'source_sha256':hashlib.file_digest(open(R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip','rb'),'sha256').hexdigest(),'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__,'matplotlib':matplotlib.__version__,'training_origins':len(train),'validation_origins':len(valid),'chosen_ridge_alpha':chosen,'sealed_joint_files_read':0,'eligible_origin_rule':'common to all targets and models'}
(O/'run_metadata.json').write_text(json.dumps(meta,indent=2)); print(json.dumps(meta,indent=2))
