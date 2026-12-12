"""Inspect predeclared longest Dataset 4 signal-screen segment; no model fitting."""
from pathlib import Path
import hashlib,io,json,zipfile
import pandas as pd, numpy as np
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
s=pd.read_csv(O/'candidate_segments_60s.csv')
x=s[(s.archive=='Dataset4_2021_08_OpenLoopExperiments.zip')&(s.screen=='permeate_proxy_candidate')].sort_values(['duration_s','member'],ascending=[False,True]).iloc[0]
with zipfile.ZipFile(R/'data/external/nawi'/x.archive) as z: raw=z.read(x.member)
df=pd.read_csv(io.BytesIO(raw));d=df.iloc[int(x.first_csv_data_row_1based)-1:int(x.last_csv_data_row_1based)].copy()
cols=['Feed Flow (L/min)','Permeate Flow (L/min)','Feed Pressure (psi)','Reject Pressure (psi)','Reject Conductivity (mS/cm)','Permeate Conductivity (uS/cm)','Feed Conductivity (mS/cm)','Feed Temperature (C)']
summary={}
for c in cols:
 q=pd.to_numeric(d[c],errors='coerce').replace([np.inf,-np.inf],np.nan)
 summary[c]={'n_valid':int(q.notna().sum()),'min':float(q.min()) if q.notna().any() else None,'median':float(q.median()) if q.notna().any() else None,'max':float(q.max()) if q.notna().any() else None}
result={'archive':x.archive,'member':x.member,'member_sha256':hashlib.sha256(raw).hexdigest(),'selection':'longest Dataset 4 permeate_proxy_candidate segment >=60 s, sorted by duration then filename; retrospective quality screen','first_csv_data_row_1based':int(x.first_csv_data_row_1based),'last_csv_data_row_1based':int(x.last_csv_data_row_1based),'duration_s':float(x.duration_s),'state_values':d.STATE.value_counts(dropna=False).to_dict(),'statistics':summary,'caveat':'Exploratory signal candidate; feed flow calibration/range, membrane delta pressure, absolute concentration, valve/flow routing and inventory remain unverified; not a calibration or independent holdout.'}
(O/'dataset4_longest_signal_candidate.json').write_text(json.dumps(result,indent=2,default=str)+'\n');print(json.dumps(result,indent=2,default=str))
