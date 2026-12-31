from twentytwo import *
def life(save=True):
 a=tab22("life")
 assert len(a)==125
 for i,v in by(a,lambda r:r['i']).items():
  assert co[i]['part']=='select' and len(set(q['digest']for q in v))==1 and set(q['category']for q in v)==set(str(t)for t in range(5))
  for q in tab22('reference'):
   if q['i']==i:assert v[0]['digest']==q['digest'] and sum(int(x['events'])for x in v)==int(q['events']) and sum(int(x['starts'])for x in v)==int(q['paths'])
 zz=[]
 for cfg in ('all','LB','RA'):
  for tag in ('all','0','1','2','3','4'):
   z=[u for u in a if tag in ('all',u['category'])and cfg in ('all',u['cfg'])]
   cnt=lambda k:sum(int(q[k])for q in z)
   ratio=lambda k,l:100*cnt(k)/max(cnt(l),1)
   data={k:cnt(k)for k in list(z[0])[3:-1]}
   row=dict(cfg=cfg,kind=tag,**data,hit=ratio('same5','starts'),allhit=ratio('same11','starts'),direction=ratio('sameDir','starts'),omit=ratio('first5','units'),std=ratio('pow2','starts'))
   zz.append(row)
   if tag=='all'or cfg=='all':print(cfg,tag,*[round(row[k],3)for k in ['events','starts','hit','allhit','direction','omit','std']])
 if save:save22('life_summary',zz)
 else:assert tab22('life_summary')==[{k:str(v)for k,v in r.items()}for r in zz]
if __name__=='__main__':life()
