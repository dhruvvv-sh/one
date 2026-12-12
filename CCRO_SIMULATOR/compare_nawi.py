"""Conditional forced water-balance check on ONE previously used training run.

This is not calibration, measured loop-volume comparison, or independent
validation. No joint-pump or held-out trajectory is read. Qd=0 is an explicit
unverified assumption based on a valve-state proxy. Boundary flows are raw
sensor readings, with range flags and no clipping or imputation.
"""
from pathlib import Path
import hashlib,json,zipfile
import numpy as np,pandas as pd
from scipy.integrate import cumulative_trapezoid
R=Path(__file__).resolve().parents[1];OUT=Path(__file__).resolve().parent/'outputs';OUT.mkdir(exist_ok=True)
manifest=pd.read_csv(R/'research/ccro_preparation/dataset2_split_manifest.csv').fillna('')
row=manifest[(manifest['split']=='train_eda') & manifest.member.str.endswith('/2_HP_13.25_CP_51.85_HPwave.csv')]
assert len(row)==1
member=row.iloc[0].member;assert 'Subset1-1' in member
path=R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip'
with zipfile.ZipFile(path) as z:
    data=z.read(member)
from io import BytesIO
d=pd.read_csv(BytesIO(data),skiprows=1)
t=d['Runtime (hr)'].to_numpy()*3600
feed=pd.to_numeric(d['Feed Flow (L/min)'],errors='coerce').to_numpy()
perm=pd.to_numeric(d['Permeate Flow (L/min)'],errors='coerce').to_numpy()
valve=d['Brine Discharge Valve Position'].to_numpy();dt=np.diff(t,prepend=np.nan)
valid=np.isfinite(t)&np.isfinite(feed)&np.isfinite(perm)&(valve=='RECIRCULATE')
# Require consecutive raw observations with no >2 s gaps; never interpolate gaps.
starts=~valid|np.r_[True,~valid[:-1]]|~np.isfinite(dt)|(dt<=0)|(dt>2)
seg=np.cumsum(starts); options=[]
for sid in np.unique(seg[valid]):
 ids=np.flatnonzero((seg==sid)&valid)
 if len(ids)>1: options.append(ids)
if not options:raise ValueError('No continuous RECIRCULATE segment.')
i=max(options,key=len);tt=t[i]-t[i[0]];qf=feed[i];qp=perm[i]
# E1 with explicitly hypothetical Qd=0. Trapezoid is exact for the stated
# piecewise-linear interpolation of sampled external flow, not a plant volume.
dv=cumulative_trapezoid((qf-qp)/60000,tt,initial=0)
f=pd.DataFrame({'source_row_1based':i+1,'relative_time_s':tt,'feed_flow_L_min':qf,'permeate_flow_L_min':qp,'feed_below_metadata_range':qf<3.78,'permeate_below_meter_range':qp<0.5,'conditional_delta_volume_m3':dv})
f.to_csv(OUT/'nawi_conditional_water_balance.csv',index=False)
summary={'dataset':'NAWI Dataset 2 previously used training trajectory','archive':str(path.relative_to(R)),'member':member,'member_sha256':hashlib.sha256(data).hexdigest(),'selection':'longest continuous RECIRCULATE-labelled segment, runtime steps (0,2] s; all finite feed and permeate values','assumptions':['logged valve label is treated as filtration proxy only','discharge hypothetically zero','logged feed and permeate channels are external-boundary flows','linearly interpolate measured samples within segment'],'rows':len(i),'duration_s':float(tt[-1]),'feed_below_range_rows':int(np.sum(qf<3.78)),'permeate_below_range_rows':int(np.sum(qp<.5)),'median_feed_minus_permeate_L_min':float(np.median(qf-qp)),'conditional_delta_volume_m3':float(dv[-1]),'missing':['measured loop volume trajectory','measured external discharge and verified routing','concentration calibration and salt boundary data'],'interpretation':'Conditional data-forced balance diagnostic, not measured volume, calibration, model validation or plant prediction.'}
(OUT/'nawi_conditional_water_balance.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
# Explicitly labelled data-forced diagnostic; not a measured loop volume.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,1,figsize=(8,5.5),sharex=True,constrained_layout=True)
ax[0].plot(tt/60,qf,label='Recorded feed flow',lw=1);ax[0].plot(tt/60,qp,label='Recorded permeate flow',lw=1)
ax[0].axhline(3.78,color='gray',ls=':',label='Feed meter stated lower range');ax[0].set_ylabel('Flow (L/min)');ax[0].legend(fontsize=8)
ax[1].plot(tt/60,dv*1000,color='#a25d26');ax[1].set_ylabel('Conditional ΔV (L)');ax[1].set_xlabel('Time from segment start (min)')
fig.suptitle('Training-run flow diagnostic; Qd=0 assumed, loop volume unmeasured',fontsize=10)
fig.savefig(OUT/'nawi_conditional_water_balance.png',dpi=160);plt.close(fig)
