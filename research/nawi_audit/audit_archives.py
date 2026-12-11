#!/usr/bin/env python3
"""Read NAWI ZIPs without extraction; inventory all CSV entries and per-field quality."""
import csv, glob, hashlib, io, json, math, os, statistics, zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
EMPTY={'','nan','na','n/a','null','none'}
def num(x):
 try:
  v=float(x); return v if math.isfinite(v) else None
 except (ValueError,TypeError):return None
def stamp(x):
 for fmt in ('%m/%d/%Y %I:%M:%S %p','%m/%d/%y %I:%M:%S %p','%m/%d/%Y %H:%M:%S','%m/%d/%y %H:%M:%S'):
  try:return datetime.strptime(x,fmt)
  except ValueError:pass
 return None
runs=[];fields=[];archive=[]
for path in sorted(glob.glob(str(ROOT/'data/external/nawi/*.zip'))):
 with open(path,'rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
 with zipfile.ZipFile(path) as z:
  inf=[i for i in z.infolist() if not i.is_dir()]
  archive.append(dict(archive=os.path.basename(path),sha256=digest,entries=len(inf),csv=sum(i.filename.lower().endswith('.csv') for i in inf),other=json.dumps(Counter(Path(i.filename).suffix.lower() for i in inf if not i.filename.lower().endswith('.csv')))))
  for info in inf:
   if not info.filename.lower().endswith('.csv'):continue
   rec=dict(archive=os.path.basename(path),member=info.filename,bytes=info.file_size,status='ok',rows=0,columns=0,header='',first_date_time='',last_date_time='',runtime_first_h='',runtime_last_h='',runtime_median_step_s='',runtime_min_step_s='',runtime_max_step_s='',runtime_nonpositive=0,runtime_gaps_over_2s=0,wall_duplicates=0,wall_backward=0,wall_parse_fail=0,state_values='',state_transitions=0,malformed_rows=0)
   try:
    with io.TextIOWrapper(z.open(info),encoding='utf-8-sig',errors='replace',newline='') as f:
     reader=csv.reader(f); first=next(reader,[])
     if not first or not any(first):rec['status']='empty';runs.append(rec);continue
     head=next(reader,[]) if first[0].strip().lower().startswith('date:') else first
     if not head or 'Date' not in head:rec['status']='unrecognized header';runs.append(rec);continue
     rec['columns']=len(head); rec['header']=json.dumps(head,ensure_ascii=False)
     count=[0]*len(head); missing=[0]*len(head); nonfinite=[0]*len(head); neg=[0]*len(head); low=[None]*len(head); high=[None]*len(head)
     idx={s:i for i,s in enumerate(head)}; rt=idx.get('Runtime (hr)'); di=idx.get('Date'); ti=idx.get('Time'); states=[idx[x] for x in ('CCD STATE','STATE','Exp_state','Drain Valve Position','Brine Discharge Valve Position') if x in idx]
     stateset=Counter(); laststate=None; last_rt=None; ds=[]; seen=set(); last_wall=None; first_rt=None; last_wall_string=None; cache={}
     for row in reader:
      if not row or not any(row):continue
      rec['rows']+=1
      if len(row)!=len(head):rec['malformed_rows']+=1
      if len(row)<len(head):row+=['']*(len(head)-len(row))
      for j,x in enumerate(row[:len(head)]):
       x=x.strip()
       if x.lower() in EMPTY:missing[j]+=1;continue
       try:v=float(x)
       except ValueError:count[j]+=1;continue
       if not math.isfinite(v):nonfinite[j]+=1;continue
       count[j]+=1;neg[j]+= v<0
       if low[j] is None or v<low[j]:low[j]=v
       if high[j] is None or v>high[j]:high[j]=v
      v=num(row[rt]) if rt is not None else None
      if v is not None:
       if first_rt is None:first_rt=v
       if last_rt is not None:
        d=(v-last_rt)*3600;ds.append(d);rec['runtime_nonpositive']+=d<=0;rec['runtime_gaps_over_2s']+=d>2
       last_rt=v
      wall=(row[di].strip()+' '+row[ti].strip()) if di is not None and ti is not None else ''
      if wall:
       if not rec['first_date_time']:rec['first_date_time']=wall
       rec['last_date_time']=wall
       if wall in seen:rec['wall_duplicates']+=1
       seen.add(wall)
       if wall!=last_wall_string:
        dt=cache.get(wall)
        if dt is None:dt=stamp(wall);cache[wall]=dt
        if dt is None:rec['wall_parse_fail']+=1
        elif last_wall is not None and dt<last_wall:rec['wall_backward']+=1
        if dt is not None:last_wall=dt
        last_wall_string=wall
      sv=';'.join(head[i]+'='+row[i] for i in states)
      if states:
       stateset[sv]+=1
       if laststate is not None and sv!=laststate:rec['state_transitions']+=1
       laststate=sv
     rec['runtime_first_h']=first_rt if first_rt is not None else '';rec['runtime_last_h']=last_rt if last_rt is not None else ''
     if ds:rec.update(runtime_median_step_s=statistics.median(ds),runtime_min_step_s=min(ds),runtime_max_step_s=max(ds))
     rec['state_values']=json.dumps(stateset.most_common(),ensure_ascii=False)
     for j,h in enumerate(head):fields.append(dict(archive=rec['archive'],member=info.filename,column=h,rows=rec['rows'],valid=count[j],missing=missing[j],nonfinite=nonfinite[j],negative=neg[j],minimum=low[j],maximum=high[j]))
   except Exception as e:rec['status']='error: '+repr(e)
   runs.append(rec)
 print(os.path.basename(path),'complete',flush=True)
for name,items in [('archive_manifest.csv',archive),('run_inventory.csv',runs),('run_field_quality.csv',fields)]:
 with open(OUT/name,'w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
print('archives',len(archive),'csv entries',len(runs),'rows',sum(x['rows'] for x in runs),'statuses',Counter(x['status'] for x in runs))
