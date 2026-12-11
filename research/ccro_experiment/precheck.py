import csv, hashlib, io, json, zipfile
from datetime import datetime
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
M=pd.read_csv(R/'research/ccro_preparation/dataset2_split_manifest.csv').fillna('')
D=M[M['split'].isin(['train_eda','validation_later_runs'])].copy()
archive=R/'data/external/nawi/Dataset2_2021_06_OpenLoopExperiments.zip'; info=[]; hashes={}; overlap=[]
with zipfile.ZipFile(archive) as z:
 for rec in D.to_dict('records'):
  with z.open(rec['member']) as raw:
   rawbytes=raw.read()
  rawtext=io.StringIO(rawbytes.decode('utf-8-sig')); next(rawtext)
  reader=csv.DictReader(rawtext); names=reader.fieldnames
  first=None;last=None; count=0; digests=set()
  for row in reader:
   if not row:continue
   count+=1;first=first or row;last=row
   canonical='\x1f'.join((row.get(k) or '') for k in names)
   digests.add(hashlib.sha256(canonical.encode()).digest())
  hashes[rec['member']]=digests
  def dt(x):return datetime.strptime(x['Date']+' '+x['Time'],'%m/%d/%Y %I:%M:%S %p')
  info.append({**rec,'start_dt':dt(first),'end_dt':dt(last),'actual_rows':count,'file_sha256':hashlib.sha256(rawbytes).hexdigest(),'first_runtime_h':first.get('Runtime (hr)'), 'last_runtime_h':last.get('Runtime (hr)'), 'first_valve':first.get('Brine Discharge Valve Position'), 'last_valve':last.get('Brine Discharge Valve Position')})
for a in info:
 for b in info:
  if a['split']!='train_eda' or b['split']!='validation_later_runs':continue
  shared=len(hashes[a['member']] & hashes[b['member']]); intersects=a['start_dt']<=b['end_dt'] and b['start_dt']<=a['end_dt']
  if shared or intersects:overlap.append({'train':a['member'],'validation':b['member'],'matching_full_rows':shared,'wall_clock_interval_overlap':intersects})
info.sort(key=lambda x:x['start_dt']);pd.DataFrame(info).to_csv(O/'group_boundary_check.csv',index=False)
summary={'train_files':sum(x['split']=='train_eda' for x in info),'validation_files':sum(x['split']=='validation_later_runs' for x in info),'cross_split_overlap_pairs':overlap,'limitations':'Full-row exact hashes and whole-second naive clock intervals cannot detect controller carryover, reordered or transformed duplicates, clock offsets, shared feed or membrane state. No controller internal history is available in these files.'}
(O/'precheck_summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
