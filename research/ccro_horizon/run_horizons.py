#!/usr/bin/env python3
"""Locked single-pump horizon study. Does not open sealed joint-pump members."""
import os,io,json,hashlib,platform,zipfile
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression,Ridge
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor
from sklearn.metrics import r2_score
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
cfg=json.loads((R/'research/ccro_experiment/protocol.json').read_text()); manifest=pd.read_csv(R/'research/ccro_preparation/dataset2_split_manifest.csv').fillna('');selected=manifest[manifest['split'].isin(['train_eda','validation_later_runs'])]
assert len(selected)==19 and len(manifest[manifest['split']=='test_joint_family'])==13
ren={'Runtime (hr)':'runtime_h','Permeate Flow (L/min)':'flow','Approx. Feed Pump Power Consumption (kW)':'feed_power','Approx. Recirc. Pump Power Consumption (kW)':'recycle_power','Feed Pump Power (%)':'feed_command','Recirculation Pump Power (%)':'recycle_command','Feed Pressure (psi)':'pressure','Reject Conductivity (mS.cm)':'conductivity','Feed Temperature (C)':'temperature','Brine Discharge Valve Position':'valve'}
targets=['flow','feed_power','recycle_power']; covars=['pressure','conductivity','temperature','feed_command','recycle_command','valve_recirculate']; horizons=[10,30,60,120]; data=[]
archive=R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip'
with zipfile.ZipFile(archive) as z:
 for rec in selected.to_dict('records'):
  assert 'Subset1-3' not in rec['member'] and 'Subset1-4' not in rec['member']
  with z.open(rec['member']) as f:d=pd.read_csv(f,skiprows=1,usecols=list(ren)).rename(columns=ren)
  for c in ren.values():
   if c!='valve':d[c]=pd.to_numeric(d[c],errors='coerce')
  t=d.runtime_h.to_numpy()*3600;dt=np.diff(t,prepend=np.nan);segment=np.cumsum(~np.isfinite(t)|~np.isfinite(dt)|(dt<=0)|(dt>2))
  for s in np.unique(segment):
   ids=np.flatnonzero((segment==s)&np.isfinite(t)); ts=t[ids]
   if not len(ids):continue
   assert np.all(np.diff(ts)>0)
   b=np.floor((ts-ts[0])/5).astype(int);opos=np.flatnonzero(np.r_[True,np.diff(b)!=0])
   valves=d.valve.to_numpy()[ids];known=np.isin(valves,['RECIRCULATE','DISCHARGE']);change=np.r_[False,(valves[1:]!=valves[:-1]) & known[1:] & known[:-1]];cs=np.r_[0,np.cumsum(change)];uk=np.r_[0,np.cumsum(~known)]
   for op in opos:
    lag=np.searchsorted(ts,ts[op]-5,side='right')-1
    if lag<0 or ts[op]-ts[lag]>6+1e-7:continue
    i=ids[op];old=ids[lag];a=d.iloc[i];prior=d.iloc[old]
    val=[a[c] for c in targets+covars[:-1]]+[prior[c] for c in targets]
    if not all(np.isfinite(v) for v in val) or not known[op]:continue
    for h in horizons:
     q=np.searchsorted(ts,ts[op]+h,side='left')
     if q>=len(ids) or ts[q]-ts[op]>h+1+1e-7:continue
     j=ids[q];future=d.iloc[j]
     if not known[q] or not all(np.isfinite(future[c]) for c in targets):continue
     assert h-1e-7<=ts[q]-ts[op]<=h+1+1e-7 and 5-1e-7<=ts[op]-ts[lag]<=6+1e-7 and segment[i]==segment[j]==segment[old]
     changes=int(cs[q+1]-cs[op+1]);unknown=int(uk[q+1]-uk[op]);regime='unknown' if unknown else ('transition' if changes else 'stable')
     row={'member':rec['member'],'split':rec['split'],'family':rec['family'],'segment':int(s),'horizon':h,'origin_row':int(i)+1,'target_row':int(j)+1,'origin_s':t[i],'target_s':t[j],'lag_seconds':t[i]-t[old],'actual_horizon':t[j]-t[i],'origin_valve':a.valve,'target_valve':future.valve,'regime':regime,'valve_recirculate':int(a.valve=='RECIRCULATE')}
     for c in targets:row[c+'_origin']=a[c];row[c+'_lag']=prior[c];row[c+'_target']=future[c]
     for c in covars[:-1]:row[c]=a[c]
     data.append(row)
D=pd.DataFrame(data);D.to_csv(O/'origins.csv.gz',index=False,compression='gzip');key=['member','origin_row']
counts=D.groupby(key).horizon.nunique();common=set(counts[counts==4].index);D['common_origin']=[(m,r) in common for m,r in zip(D.member,D.origin_row)]
D.groupby(['horizon','split','common_origin']).size().rename('n').to_csv(O/'eligibility.csv')
assert set(D[D['split']=='train_eda'].member).isdisjoint(D[D['split']=='validation_later_runs'].member)
alpha={'flow':10.,'feed_power':1.,'recycle_power':.1}
def weights(d):
 w=1/d.groupby('member').member.transform('size').to_numpy();return w/w.mean()
def get_model(kind,target):
 if kind=='linear':return Pipeline([('scale',StandardScaler()),('reg',LinearRegression())])
 if kind=='ridge':return Pipeline([('scale',StandardScaler()),('reg',Ridge(alpha=alpha[target]))])
 if kind=='random_forest':return RandomForestRegressor(**cfg['random_forest'])
 return HistGradientBoostingRegressor(**cfg['gradient_boosting'])
def fit(model,x,y,w):
 if isinstance(model,Pipeline):model.fit(x,y,scale__sample_weight=w,reg__sample_weight=w)
 else:model.fit(x,y,sample_weight=w)
allpred=[];ab=[]
for h in horizons:
 dt=D[D.horizon==h];tr=dt[dt['split']=='train_eda'];va=dt[dt['split']=='validation_later_runs']
 for target in targets:
  f=[target+'_origin',target+'_lag']+covars
  def x(d,cols):return d[cols].to_numpy(dtype=float)
  for kind in ['persistence','linear','ridge','random_forest','gradient_boosting']:
   if kind=='persistence':pred=va[target+'_origin'].to_numpy()
   else:
    m=get_model(kind,target);fit(m,x(tr,f),tr[target+'_target'],weights(tr));pred=m.predict(x(va,f))
   q=va[['member','family','segment','horizon','origin_row','origin_s','actual_horizon','origin_valve','target_valve','regime','common_origin','pressure','conductivity','temperature','feed_command','recycle_command',target+'_target']].copy().rename(columns={target+'_target':'observed'})
   q['target']=target;q['model']=kind;q['prediction']=pred;q['residual']=q.prediction-q.observed;allpred.append(q)
  # Fixed ridge only: pre-specified feature-group removals; no held-out selection.
  groups={'full':[], 'without_target_history':[target+'_origin',target+'_lag'],'without_lag_only':[target+'_lag'],'without_commands':['feed_command','recycle_command'],'without_valve':['valve_recirculate'],'without_process_measurements':['pressure','conductivity','temperature']}
  for label,drop in groups.items():
   ff=[v for v in f if v not in drop];m=get_model('ridge',target);fit(m,x(tr,ff),tr[target+'_target'],weights(tr));p=m.predict(x(va,ff));q=va[['member','horizon','origin_row',target+'_target']].copy();q['target']=target;q['ablation']=label;q['prediction']=p;q['observed']=q.pop(target+'_target');ab.append(q)
 print('completed horizon',h,flush=True)
P=pd.concat(allpred,ignore_index=True);P.to_csv(O/'predictions.csv.gz',index=False,compression='gzip');A=pd.concat(ab,ignore_index=True);A.to_csv(O/'ablation_predictions.csv.gz',index=False,compression='gzip')
def met(g):
 y=g.observed.to_numpy();e=g.residual.to_numpy();return {'n':len(g),'mae':float(np.mean(abs(e))) if len(g) else np.nan,'rmse':float(np.sqrt(np.mean(e**2))) if len(g) else np.nan,'bias':float(np.mean(e)) if len(g) else np.nan,'abs_p50':float(np.quantile(abs(e),.5)) if len(g) else np.nan,'abs_p95':float(np.quantile(abs(e),.95)) if len(g) else np.nan,'r2':float(r2_score(y,y+e,force_finite=False)) if len(g)>1 and np.var(y)>1e-20 else np.nan}
metrics=[];perfile=[];diag=[];largest=[]
for (h,t,m),g in P.groupby(['horizon','target','model']):
 for cohort in ['all_eligible','common_origin']:
  gg=g if cohort=='all_eligible' else g[g.common_origin]
  primary=gg[gg.observed>=.5] if t=='flow' else gg
  strata={'primary':primary,'below_meter_range':gg[gg.observed<.5] if t=='flow' else gg.iloc[0:0]}
  for name in ['stable','transition','unknown']:strata['regime_'+name]=primary[primary.regime==name]
  for state in ['RECIRCULATE','DISCHARGE']:strata['target_valve_'+state.lower()]=primary[primary.target_valve==state]
  for label,s in strata.items():metrics.append(dict(horizon=h,target=t,model=m,cohort=cohort,stratum=label,**met(s)))
 for member,s in g.groupby('member'):
  s=s[s.observed>=.5] if t=='flow' else s
  for regime in ['all','stable','transition']:
   v=s if regime=='all' else s[s.regime==regime]
   perfile.append(dict(horizon=h,target=t,model=m,member=member,regime=regime,**met(v)))
 for member,s in g.groupby('member'):
  s=s.sort_values('origin_s');lag=s.residual.shift();same=(s.segment==s.segment.shift())&s.origin_s.diff().between(4,6)
  for cond in ['feed_command','recycle_command','pressure','conductivity','temperature']:
   diag.append({'horizon':h,'target':t,'model':m,'member':member,'kind':'residual_vs_'+cond,'n':len(s),'correlation':s.residual.corr(s[cond])})
  diag.append({'horizon':h,'target':t,'model':m,'member':member,'kind':'residual_lag_near5s','n':int(same.sum()),'correlation':s.loc[same,'residual'].corr(lag.loc[same])})
 largest.append(g.assign(abs_error=abs(g.residual)).nlargest(10,'abs_error'))
pd.DataFrame(metrics).to_csv(O/'metrics.csv',index=False);pd.DataFrame(perfile).to_csv(O/'per_trajectory.csv',index=False);pd.DataFrame(diag).to_csv(O/'residual_correlations.csv',index=False);pd.concat(largest).to_csv(O/'largest_errors.csv',index=False)
A['abs_error']=abs(A.prediction-A.observed);A['squared_error']=(A.prediction-A.observed)**2
A=A[(A.target!='flow')|(A.observed>=.5)];A.groupby(['horizon','target','ablation']).agg(n=('abs_error','size'),mae=('abs_error','mean'),rmse=('squared_error',lambda x:np.sqrt(x.mean()))).to_csv(O/'ablation_metrics.csv')
# Sum of squared and absolute errors contributed by the worst 10% of absolute errors.
tail=[]
for (h,t,m),g in P.groupby(['horizon','target','model']):
 if t=='flow':g=g[g.observed>=.5]
 a=np.sort(np.abs(g.residual.to_numpy()))[::-1];n=max(1,int(np.ceil(len(a)*.1)))
 tail.append(dict(horizon=h,target=t,model=m,n=len(a),top_10pct_mae_share=float(a[:n].sum()/a.sum()) if a.sum() else 0,top_10pct_squared_share=float((a[:n]**2).sum()/(a**2).sum()) if (a**2).sum() else 0))
pd.DataFrame(tail).to_csv(O/'error_tail_contributions.csv',index=False)
fig,axes=plt.subplots(1,3,figsize=(12,3.5),constrained_layout=True)
M=pd.DataFrame(metrics)
for ax,t in zip(axes,targets):
 v=M[(M.target==t)&(M.cohort=='common_origin')&(M.stratum=='primary')]
 for model in ['persistence','ridge','random_forest','gradient_boosting','linear']:
  q=v[v.model==model].sort_values('horizon');ax.plot(q.horizon,q.mae,marker='o',label=model)
 ax.set(title=t,xlabel='Forecast horizon (s)',ylabel='MAE (L/min)' if t=='flow' else 'MAE (provisional kW)')
axes[-1].legend(fontsize=7,frameon=False);fig.savefig(O/'horizon_mae.png',dpi=160);plt.close(fig)
meta={'horizons':horizons,'source_sha256':hashlib.file_digest(open(archive,'rb'),'sha256').hexdigest(),'methodology_sha256':hashlib.sha256((O/'METHODOLOGY.md').read_bytes()).hexdigest(),'python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'sealed_files_read':0,'initial_30s_ridge_penalties':alpha,'lag_s':5,'ridge_alpha_source':'previous training-only 30s grouped CV; no new folds'}
(O/'run_metadata.json').write_text(json.dumps(meta,indent=2)); print(json.dumps(meta,indent=2))
