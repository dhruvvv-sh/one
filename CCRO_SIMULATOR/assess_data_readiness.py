"""Range screening only on the previously used 13 Dataset 2 training files.

Instrument ranges are conditional on workbook-to-run identity. Excluded,
validation and consumed joint-pump files are not read. No parameter fitting.
"""
from pathlib import Path
import hashlib,json,zipfile
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1];O=Path(__file__).resolve().parent/'outputs'
manifest=pd.read_csv(R/'research/ccro_preparation/dataset2_split_manifest.csv').fillna('')
files=manifest[manifest['split']=='train_eda'];assert len(files)==13
archive=R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip';rows=[]
with zipfile.ZipFile(archive) as z:
 for item in files.to_dict('records'):
  n=item['member'];assert 'Subset1-3' not in n
  with z.open(n) as f:d=pd.read_csv(f,skiprows=1)
  qf=pd.to_numeric(d['Feed Flow (L/min)'],errors='coerce');qp=pd.to_numeric(d['Permeate Flow (L/min)'],errors='coerce');p=pd.to_numeric(d['Feed Pressure (psi)'],errors='coerce');reject=pd.to_numeric(d['Reject Pressure (psi)'],errors='coerce');valve=d['Brine Discharge Valve Position'];runtime=pd.to_numeric(d['Runtime (hr)'],errors='coerce');
  # These apply only if the sensor specifications map to the actual run.
  fvalid=qf.between(3.78,37.8);pvalid=qp.between(.5,15.);rvalid=reject.notna()&np.isfinite(reject); proxy=valve.eq('RECIRCULATE');timevalid=runtime.notna()&np.isfinite(runtime)
  rows.append({'member':n,'rows':len(d),'feed_in_stated_range':int(fvalid.sum()),'permeate_in_stated_range':int(pvalid.sum()),'both_in_stated_range':int((fvalid&pvalid).sum()),'recirculate_and_both_in_stated_range':int((proxy&fvalid&pvalid&timevalid).sum()),'reject_pressure_finite':int(rvalid.sum()),'feed_pressure_finite':int((p.notna()&np.isfinite(p)).sum())})
out=pd.DataFrame(rows);out.to_csv(O/'training_readiness_screen.csv',index=False)
s=out.drop(columns='member').sum().to_dict();s={k:int(v) for k,v in s.items()};s['files']=len(out);s['source_sha256']=hashlib.file_digest(open(archive,'rb'),'sha256').hexdigest();s['caveat']='Range screen, not calibration/verified physical state; full model requires missing concentration, volume, discharge, TMP and calibration.'
(O/'training_readiness_screen.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
