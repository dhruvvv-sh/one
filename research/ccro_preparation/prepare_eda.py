#!/usr/bin/env python3
"""Create fixed NAWI Dataset-2 development split and training-only exploratory figures; no training."""
import csv, io, json, platform, re, zipfile
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
Z=ROOT/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip'
inv=pd.read_csv(ROOT/'research/nawi_audit/run_inventory.csv').fillna('')
rows=[]
for _,r in inv[inv.archive==Z.name].iterrows():
 m=r.member
 if 'Subset1-1' in m: family='feed_perturbation'
 elif 'Subset1-2' in m: family='recycle_perturbation'
 elif 'Subset1-3' in m: family='joint_perturbation'
 else: family='no_perturbation'
 reason=''
 if 'dryrun' in m.lower():reason='dry-run; operating status unconfirmed'
 if m.endswith('/1_HP_12_CP_50_HPwave.csv'):reason='README-documented end glitch; boundaries not verified'
 if 'Subset1-4' in m:reason='60 headers / 61 fields; no subsecond runtime'
 rows.append(dict(member=m,family=family,start=r.first_date_time,rows=int(r.rows),exclusion_reason=reason,split='excluded' if reason else ('test_joint_family' if family=='joint_perturbation' else 'candidate_development')))
man=pd.DataFrame(rows);man['start_parsed']=pd.to_datetime(man.start,errors='coerce')
for family in ('feed_perturbation','recycle_perturbation'):
 idx=man.index[(man.family==family)&(man.split=='candidate_development')].tolist()
 idx=sorted(idx,key=lambda i:(man.loc[i,'start_parsed'],man.loc[i,'member']))
 for i in idx[:-3]:man.loc[i,'split']='train_eda'
 for i in idx[-3:]:man.loc[i,'split']='validation_later_runs'
man=man.drop(columns='start_parsed'); man.to_csv(OUT/'dataset2_split_manifest.csv',index=False)
cols={'Runtime (hr)':'runtime_h','Permeate Flow (L/min)':'permeate_lpm','Approx. Feed Pump Power Consumption (kW)':'feed_power_kw','Approx. Recirc. Pump Power Consumption (kW)':'recycle_power_kw','Feed Pump Power (%)':'feed_command_pct','Recirculation Pump Power (%)':'recycle_command_pct','Feed Pressure (psi)':'feed_pressure_psi','Reject Conductivity (mS.cm)':'reject_cond_mscm','Feed Temperature (C)':'feed_temp_c','Brine Discharge Valve Position':'valve'}
parts=[];runstats=[]
with zipfile.ZipFile(Z) as z:
 for _,r in man[man.split=='train_eda'].iterrows():
  with z.open(r.member) as f:
   data=pd.read_csv(f,skiprows=1,usecols=list(cols),na_values=['NaN','Inf','-Inf'])
  data=data.rename(columns=cols);data['file']=r.member;data['family']=r.family
  t=pd.to_numeric(data.runtime_h,errors='coerce')*3600
  data['relative_s']=t-t.iloc[0];data['dt_s']=t.diff();data['gap_segment']=(data.dt_s.isna()|(data.dt_s<=0)|(data.dt_s>2)).cumsum()
  data['phase']=data.valve.map({'RECIRCULATE':'recirculate','DISCHARGE':'discharge'}).fillna('unknown')
  data['run_id']=Path(r.member).stem
  data['elapsed_bin']=np.floor(data.relative_s/5).astype('Int64')
  for c in cols.values():
   if c not in ('valve',):data[c]=pd.to_numeric(data[c],errors='coerce')
  # Descriptive sampling only: first observed row per 5-s bin, no imputation.
  sample=data.drop_duplicates('elapsed_bin',keep='first').copy();parts.append(sample)
  runstats.append(dict(member=r.member,family=r.family,raw_rows=len(data),sampled_rows=len(sample),duration_s=float(data.relative_s.iloc[-1]),gaps_over_2s=int((data.dt_s>2).sum()),nonpositive_steps=int((data.dt_s<=0).sum()),unknown_phase_rows=int((data.phase=='unknown').sum()),feed_power_negative_rows=int((data.feed_power_kw<0).sum()),permeate_below_range_rows=int((data.permeate_lpm<0.5).sum())))
df=pd.concat(parts,ignore_index=True);pd.DataFrame(runstats).to_csv(OUT/'training_run_quality.csv',index=False)
features=['permeate_lpm','feed_power_kw','recycle_power_kw','feed_command_pct','recycle_command_pct','feed_pressure_psi','reject_cond_mscm','feed_temp_c']
summary=df.groupby('phase')[features].agg(['count','median',lambda s:s.quantile(.05),lambda s:s.quantile(.95)])
summary.columns=['_'.join(c).replace('<lambda_0>','p05').replace('<lambda_1>','p95') for c in summary.columns];summary.to_csv(OUT/'eda_phase_summary.csv')
cor=[]
for name,g in df.groupby('file'):
 for x,y in [('feed_command_pct','feed_power_kw'),('recycle_command_pct','recycle_power_kw'),('feed_pressure_psi','permeate_lpm'),('reject_cond_mscm','permeate_lpm')]:
  d=g[[x,y]].dropna(); val=d[x].corr(d[y]) if len(d)>2 and d[x].nunique()>1 and d[y].nunique()>1 else np.nan
  cor.append(dict(member=name,x=x,y=y,n=len(d),pearson=val))
pd.DataFrame(cor).to_csv(OUT/'eda_within_run_correlations.csv',index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
fig,ax=plt.subplots(1,3,figsize=(12,3.5),constrained_layout=True)
for a,(c,label) in zip(ax,[('permeate_lpm','Permeate flow (L/min)'),('feed_power_kw','Recorded feed-pump power (kW)'),('recycle_power_kw','Recorded recirculation-pump power (kW)')]):
 for phase,color in [('recirculate','#126782'),('discharge','#cc7b29')]:
  v=df.loc[df.phase==phase,c].dropna();a.hist(v,bins=35,density=True,alpha=.5,label=phase,color=color)
 a.set(xlabel=label,ylabel='Density');a.legend(frameon=False,fontsize=8)
fig.suptitle('Dataset 2 development-training runs: 5 s descriptive sample');fig.savefig(OUT/'figures/phase_distributions.png');plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(9,3.8),constrained_layout=True)
for a,(x,y,xlab,ylab) in zip(ax,[('feed_command_pct','feed_power_kw','Feed-pump command (%)','Recorded feed-pump power (kW)'),('recycle_command_pct','recycle_power_kw','Recirculation-pump command (%)','Recorded recirculation-pump power (kW)')]):
 for phase,col in [('recirculate','#126782'),('discharge','#cc7b29')]:
  d=df[df.phase==phase];a.scatter(d[x],d[y],s=3,alpha=.12,label=phase,color=col,rasterized=True)
 a.set(xlabel=xlab,ylabel=ylab);a.legend(frameon=False,fontsize=8,markerscale=3)
fig.suptitle('Descriptive associations; points are temporally dependent');fig.savefig(OUT/'figures/command_power.png');plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(9,3.8),constrained_layout=True)
for a,(x,label) in zip(ax,[('feed_pressure_psi','Feed pressure (psi)'),('reject_cond_mscm','Reject conductivity (mS/cm)')]):
 for phase,col in [('recirculate','#126782'),('discharge','#cc7b29')]:
  d=df[df.phase==phase];a.scatter(d[x],d.permeate_lpm,s=3,alpha=.12,label=phase,color=col,rasterized=True)
 a.set(xlabel=label,ylabel='Permeate flow (L/min)');a.legend(frameon=False,fontsize=8,markerscale=3)
fig.suptitle('Operating associations in development-training runs');fig.savefig(OUT/'figures/flow_conditions.png');plt.close(fig)
print(json.dumps({'python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__,'matplotlib':matplotlib.__version__,'split_counts':man.split.value_counts().to_dict(),'training_sample_rows':len(df),'phase_rows':df.phase.value_counts().to_dict(),'run_count':df.file.nunique()},indent=2))
# Temporal dependence is described only for adjacent bins within the same run,
# segment and valve phase; it is not an independent-sample significance test.
pairs=[]
for name,g in df.groupby('file'):
 g=g.sort_values('elapsed_bin')
 for c in ['permeate_lpm','feed_power_kw','recycle_power_kw']:
  prev=g[c].shift(1);good=(g.elapsed_bin.diff()==1)&(g.gap_segment==g.gap_segment.shift(1))&(g.phase==g.phase.shift(1))
  x=g.loc[good,c];y=prev.loc[good];pairs.append({'member':name,'variable':c,'pairs':int((x.notna()&y.notna()).sum()),'lag_5s_pearson':x.corr(y)})
pd.DataFrame(pairs).to_csv(OUT/'eda_temporal_dependence.csv',index=False)
example=sorted(df.file.unique())[0];g=df[df.file==example]
fig,axes=plt.subplots(3,1,figsize=(9,6.5),sharex=True,constrained_layout=True)
for a,c,label in zip(axes,['permeate_lpm','feed_power_kw','recycle_power_kw'],['Permeate flow (L/min)','Feed-pump channel (kW)','Recirculation channel (kW)']):
 for phase,color in [('recirculate','#126782'),('discharge','#cc7b29')]:
  d=g[g.phase==phase];a.scatter(d.relative_s,d[c],s=5,color=color,label=phase)
 a.set_ylabel(label)
axes[0].legend(frameon=False,ncol=2);axes[-1].set_xlabel('Elapsed recorded runtime (s)');fig.suptitle('Example training run: '+Path(example).stem,fontsize=10)
fig.savefig(OUT/'figures/example_time_series.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,4),constrained_layout=True)
for i,(phase,color) in enumerate([('recirculate','#126782'),('discharge','#cc7b29')]):
 vals=[g[g.phase==phase].permeate_lpm.dropna().to_numpy() for _,g in sorted(df.groupby('file'))]
 ax.boxplot(vals,positions=np.arange(len(vals))*2+i*.65,widths=.5,showfliers=False,patch_artist=True,boxprops={'facecolor':color,'alpha':.6},medianprops={'color':'black'})
ax.set_xticks(np.arange(df.file.nunique())*2+.325,[str(i+1) for i in range(df.file.nunique())]);ax.set(xlabel='Training run (arbitrary index; sorted path)',ylabel='Permeate flow (L/min)',title='Between-run and valve-state distributions');ax.legend(handles=[plt.Rectangle((0,0),1,1,color='#126782',label='recirculate'),plt.Rectangle((0,0),1,1,color='#cc7b29',label='discharge')],frameon=False)
fig.savefig(OUT/'figures/run_variability.png');plt.close(fig)
