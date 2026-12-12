#!/usr/bin/env python3
"""Bounded non-calibrating readiness screen for NAWI Datasets 1,3,4,5,6.

Experimental records remain unchanged. Dataset 2 (including consumed test)
never opened. Range limits are conditional on global metadata applying to runs.
"""
import hashlib, io, json, zipfile, platform
from pathlib import Path
import numpy as np, pandas as pd

ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
AUDIT=ROOT/'research/nawi_audit/archive_manifest.csv'
archives=pd.read_csv(AUDIT)
archives=archives[archives.archive.str.match(r'Dataset[13456]_')]
assert len(archives)==5 and not archives.archive.str.contains('Dataset2_').any()
files=[]; segments=[]; errors=[]; archive_hashes={}

def numeric(df,name):
    if name not in df: return pd.Series(np.nan,index=df.index,dtype=float)
    return pd.to_numeric(df[name],errors='coerce').replace([np.inf,-np.inf],np.nan)

def contiguous_segments(mask, time, max_gap=2):
    good=mask.to_numpy(dtype=bool); t=time.to_numpy(dtype=float)
    previous=np.r_[False,good[:-1]];dt=np.diff(t,prepend=np.nan)
    starts=good & (~previous | ~np.isfinite(dt) | (dt<=0) | (dt>max_gap))
    labels=np.cumsum(starts); found=[]
    for g in np.unique(labels[good]):
        ix=np.flatnonzero(good&(labels==g))
        if ix.size>1:
            found.append((int(ix[0]),int(ix[-1]),float(t[ix[-1]]-t[ix[0]]),int(ix.size)))
    return found

for ar in archives.itertuples(index=False):
    path=ROOT/'data/external/nawi'/ar.archive
    with path.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    if sha!=ar.sha256: raise ValueError('Archive differs from previous audit: '+ar.archive)
    archive_hashes[ar.archive]=sha
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            if info.is_dir() or not info.filename.lower().endswith('.csv'):continue
            record={'archive':ar.archive,'member':info.filename,'size_bytes':info.file_size,'status':'ok'}
            try:
                with z.open(info) as f:
                    b=f.read()
                record['member_sha256']=hashlib.sha256(b).hexdigest()
                if not b.strip():
                    record.update(status='empty',rows=0);files.append(record);continue
                first=b.splitlines()[0].decode('utf-8-sig',errors='replace')
                skip=1 if first.lower().startswith('date:') else 0
                df=pd.read_csv(io.BytesIO(b),skiprows=skip,low_memory=False)
                record['rows']=len(df)
                if not {'Date','Time'}.issubset(df.columns):
                    record.update(status='unexpected schema');files.append(record);continue
                qf=numeric(df,'Feed Flow (L/min)');qp=numeric(df,'Permeate Flow (L/min)')
                pressure=numeric(df,'Feed Pressure (psi)');pr=numeric(df,'Reject Pressure (psi)')
                cfeed=numeric(df,'Feed Conductivity (mS/cm)');cr=numeric(df,'Reject Conductivity (mS/cm)')
                if cr.isna().all():cr=numeric(df,'Reject Conductivity (mS.cm)')
                cp=numeric(df,'Permeate Conductivity (uS/cm)');temp=numeric(df,'Feed Temperature (C)')
                runtime=numeric(df,'Runtime (hr)')*3600
                feed_range=qf.between(3.78,37.8);perm_range=qp.between(.5,15.)
                reject_cond_range=cr.between(0,50);perm_cond_range=cp.between(10,2000)
                feed_cond_present=cfeed.notna();feed_cond_metadata_range=cfeed.between(15,100)
                # STATE/CCD STATE are logged controller labels, NOT verified physical mode.
                state_col='STATE' if 'STATE' in df else ('CCD STATE' if 'CCD STATE' in df else None)
                state=df[state_col].astype(str).str.strip() if state_col else pd.Series('',index=df.index)
                recirc_proxy=state.isin(['Experiment','CCD-RO: Opperation','CCD-RO: Operation'])
                observed=feed_range & perm_range & pressure.notna() & reject_cond_range & perm_cond_range & temp.notna() & runtime.notna()
                masks={'permeate_proxy_candidate':perm_range & pressure.notna() & reject_cond_range & temp.notna() & runtime.notna() & recirc_proxy,
                       'both_flows_in_range':feed_range & perm_range & runtime.notna(),
                       'sensor_candidate':observed,
                       'sensor_candidate_plus_feed_cond':observed & feed_cond_present,
                       'sensor_candidate_plus_feed_cond_in_range':observed & feed_cond_metadata_range,
                       'state_proxy_sensor_candidate':observed & recirc_proxy,
                       'positive_reject_pressure_sensor_candidate':observed & (pr>0)}
                record.update(state_column=state_col or '',feed_conductivity_header='Feed Conductivity (mS/cm)' in df.columns,
                    feed_pressure_finite=int(pressure.notna().sum()),reject_pressure_finite=int(pr.notna().sum()),reject_pressure_positive=int((pr>0).sum()),
                    feed_in_range=int(feed_range.sum()),permeate_in_range=int(perm_range.sum()),
                    reject_cond_in_range=int(reject_cond_range.sum()),permeate_cond_in_range=int(perm_cond_range.sum()),
                    feed_cond_finite=int(feed_cond_present.sum()),feed_cond_in_metadata_range=int(feed_cond_metadata_range.sum()),
                    experiment_state_proxy_rows=int(recirc_proxy.sum()),runtime_finite=int(runtime.notna().sum()),
                    first_datetime=str(df['Date'].iloc[0])+' '+str(df['Time'].iloc[0]) if len(df) else '',
                    last_datetime=str(df['Date'].iloc[-1])+' '+str(df['Time'].iloc[-1]) if len(df) else '')
                for label,mask in masks.items():
                    record[label+'_rows']=int(mask.sum())
                    seq=contiguous_segments(mask,runtime)
                    longest=max((x[2] for x in seq),default=0.0)
                    record[label+'_longest_s']=longest
                    if label in ('permeate_proxy_candidate','sensor_candidate','sensor_candidate_plus_feed_cond','state_proxy_sensor_candidate','positive_reject_pressure_sensor_candidate'):
                        for first_i,last_i,duration,n in seq:
                            if duration>=5:
                                segments.append({'archive':ar.archive,'member':info.filename,'screen':label,'first_csv_data_row_1based':first_i+1,'last_csv_data_row_1based':last_i+1,'first_runtime_s':float(runtime.iloc[first_i]),'last_runtime_s':float(runtime.iloc[last_i]),'duration_s':duration,'rows':n,'state_column':state_col or '', 'label_note':'range-eligible screen only, NOT verified phase/measurement calibration or identified physical model'})
            except Exception as exc:
                record['status']='error';record['error']=repr(exc);errors.append((ar.archive,info.filename,repr(exc)))
            files.append(record)
    print('Completed',ar.archive,flush=True)
F=pd.DataFrame(files);S=pd.DataFrame(segments,columns=['archive','member','screen','first_csv_data_row_1based','last_csv_data_row_1based','first_runtime_s','last_runtime_s','duration_s','rows','state_column','label_note'])
F.to_csv(OUT/'per_file_screen.csv',index=False)
S.to_csv(OUT/'candidate_segments_5s.csv',index=False)
S[S.duration_s>=60].to_csv(OUT/'candidate_segments_60s.csv',index=False)
summary={'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'archives':archive_hashes,'files':len(F),'status_counts':F.status.value_counts().to_dict(),'errors':errors,'segment_definition':'5 s exploratory and 60 s sustained screens; consecutive qualifying rows; runtime increments >0 and <=2 s','sensor_ranges_conditional':'feed 3.78–37.8 L/min; permeate 0.5–15 L/min; reject conductivity 0–50 mS/cm; permeate conductivity 10–2000 uS/cm','state_proxy':'logged Experiment or CCD-RO Operation spelling only, unverified physical mode; may include non-steady behaviour','joint_cohort_accessed':False}
(OUT/'screen_metadata.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Files',len(F),'statuses',summary['status_counts'],'segments',len(S),flush=True)
