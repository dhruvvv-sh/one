from pathlib import Path
import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
p=Path(__file__).resolve().parent;root=p.parent
fig,ax=plt.subplots(figsize=(10,3.3),layout='constrained');ax.axis('off')
boxes=[(.02,.3,.18,.4,'Ramp data\n100 & 200 psi'),(.28,.3,.18,.4,'Train forecasts\ncurrent / history'),(.54,.3,.18,.4,'Held-out ramps\n300 & 400 psi'),(.79,.3,.18,.4,'Wave profiles\n2 experimental files')]
for x,y,w,h,t in boxes:ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.02',facecolor='#eaf2f8',edgecolor='#286187'));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=10)
for x,y in [(.20,.28),(.46,.54),(.72,.79)]:ax.add_patch(FancyArrowPatch((x,.5),(y,.5),arrowstyle='->',mutation_scale=14,color='#286187'))
ax.text(.5,.08,'Sinusoidal files: separate exploratory transfer and known-period baseline',ha='center',fontsize=9);fig.savefig(p/'study_design.png',dpi=180);plt.close(fig)
m=pd.read_csv(root/'separate_history_metrics.csv');m=m.query("split=='ramp_holdout' and phase=='all' and horizon_s in [10,60]"); fig,axs=plt.subplots(1,2,figsize=(9,3.6),sharey=True,layout='constrained')
for ax,h in zip(axs,[10,60]):
 q=m[m.horizon_s==h]; combos=[('persistence','current'),('gradient_boosting','current'),('gradient_boosting','pressure_history'),('gradient_boosting','flow_history')]; vals=[q[(q.model==a)&(q.features==b)].mae.mean() for a,b in combos]; ax.bar(['Persistence','Current','+ Pressure\nhistory','+ Flow\nhistory'],vals,color=['#808080','#3c78a8','#eb9b38','#55a868']);ax.set_title(f'{h}-second forecast');ax.set_ylabel('Mean per-file MAE (L/min)');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('Ramp holdout: two files, equal file weighting');fig.savefig(p/'ramp_comparison.png',dpi=180);plt.close(fig)
w=pd.read_csv(root/'wave_metrics.csv'); fig,axs=plt.subplots(1,2,figsize=(9,3.6),sharey=True,layout='constrained');order=['persistence','current','pressure_history','flow_history'];labels=['Persistence','Current','+ Pressure\nhistory','+ Flow\nhistory']
for ax,h in zip(axs,[10,60]):
 for k,f in enumerate(['wec_sim_ss4.csv','wec_sim_ss6.csv']):
  q=w[(w.horizon_s==h)&(w.file==f)].set_index('model').loc[order];ax.bar(np.arange(4)+(k-.5)*.37,q.mae_l_min,width=.37,label=f.replace('wec_sim_','').replace('.csv','').upper())
 ax.set_xticks(range(4),labels);ax.set_title(f'{h}-second forecast');ax.set_ylabel('MAE (L/min)');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
axs[0].legend();fig.suptitle('Wave-profile evaluation: per-file results');fig.savefig(p/'wave_comparison.png',dpi=180);plt.close(fig)
# Matched periodic baseline: equal file-level MAE, distinct eligible cohorts.
s=pd.read_csv(root/'separate_history_periodic_matched.csv'); fig,ax=plt.subplots(figsize=(8.5,4.1),layout='constrained');hs=[5,10,30,60];series=[('periodic','known_period','Known-period baseline'),('persistence','current','Persistence'),('gradient_boosting','current','Boosting: current')];x=np.arange(len(hs));width=.25
for k,(model,features,label) in enumerate(series):
 vals=[s[(s.horizon_s==h)&(s.model==model)&(s.features==features)].mae.mean() for h in hs];ax.bar(x+(k-1)*width,vals,width,label=label)
ax.set_xticks(x,['5 s\n23 files','10 s\n23 files','30 s\n12 files','60 s\n6 files']);ax.set_ylabel('Mean per-file MAE (L/min)');ax.set_xlabel('Forecast horizon and eligible files');ax.set_title('Sinusoidal forecasts on matched origins');ax.legend();ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);fig.savefig(p/'sinusoid_periodic.png',dpi=180);plt.close(fig)
# Post-hoc descriptive breakdown; same-file cohort within each horizon.
a=pd.read_csv(root/'wave_error_strata.csv');a=a[(a.horizon_s==60)&(a.dimension=='below_training_pressure')]; fig,axs=plt.subplots(1,2,figsize=(9,3.7),sharey=True,layout='constrained')
for ax,f in zip(axs,['wec_sim_ss4.csv','wec_sim_ss6.csv']):
 for k,(mod,label) in enumerate([('persistence','Persistence'),('current','Boosting: current'),('pressure_history','Boosting: pressure history')]):
  q=a[(a.file==f)&(a.model==mod)].set_index('stratum');vals=[q.loc[v,'mae'] for v in ['True','False']];ax.bar(np.arange(2)+(k-1)*.25,vals,.25,label=label)
 ax.set_xticks([0,1],['Below minimum','Within range']);ax.set_xlabel('Feed pressure at forecast origin');ax.set_title(f.replace('wec_sim_','').replace('.csv','').upper());ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
axs[0].set_ylabel('MAE (L/min)');axs[1].legend(fontsize=8);fig.suptitle('Exploratory wave errors at 60 seconds');fig.savefig(p/'wave_pressure_strata.png',dpi=180);plt.close(fig)
