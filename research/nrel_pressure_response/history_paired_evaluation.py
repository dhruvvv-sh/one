"""Compare four histories by event and against known-period baseline on matched origins."""
from pathlib import Path
import pandas as pd
out=Path(__file__).resolve().parent
p=pd.read_csv(out/'separate_history_predictions.csv.gz'); periodic=pd.read_csv(out/'periodic_predictions.csv.gz');keys=['file','horizon_s','origin_row','target_row']
c=p.merge(periodic[keys+['periodic_prediction_l_min']],on=keys,how='inner',validate='many_to_one');c['abs_error']=(c.actual-c.prediction).abs(); per=periodic.merge(p.query("model=='persistence'")[keys+['actual']],on=keys,how='inner',validate='one_to_one');per['abs_error']=(per.actual-per.periodic_prediction_l_min).abs();per['model']='periodic';per['features']='known_period'
cols=['file','horizon_s','model','features'];a=c.groupby(cols).agg(n=('abs_error','size'),mae=('abs_error','mean')).reset_index();b=per.groupby(cols).agg(n=('abs_error','size'),mae=('abs_error','mean')).reset_index();pd.concat([a,b]).to_csv(out/'separate_history_periodic_matched.csv',index=False)
e=pd.read_csv(out/'transition_event_details.csv');events=e.query("horizon_s==10 and model=='persistence'")[['file','event_row','transition','duration_s']].drop_duplicates();pred=p[p.horizon_s==10];rows=[]
for ev in events.itertuples(index=False):
 q=pred[(pred.file==ev.file)&(pred.origin_row<ev.event_row)&(pred.target_row>=ev.event_row)]
 for (model,features),g in q.groupby(['model','features']):rows.append({'file':ev.file,'event_row':ev.event_row,'transition':ev.transition,'duration_s':ev.duration_s,'model':model,'features':features,'n':len(g),'mae':(g.actual-g.prediction).abs().mean()})
pd.DataFrame(rows).to_csv(out/'separate_history_events.csv',index=False)
print('periodic comparison');print(pd.concat([a,b]).groupby(['horizon_s','model','features']).mae.mean().round(3).to_string());print('10s event mean');print(pd.DataFrame(rows).groupby(['transition','model','features']).mae.mean().round(3).to_string())
