from data import *
r=load('survey')
md={x['i']:x for x in load('cohort')if x['part']=='train'};assert len(r)==77*38*37
def stats():
 z=[]
 for tag,records in by(r,lambda x:x['name']).items():
  n0=records[0];q=dict(feature=tag,bins=int(n0['rows'])*int(n0['cols']))
  a=by(records,lambda x:x['i'])
  pts=[]
  for i,data in a.items():
   g=md[i];assert sum(int(x['n'])for x in data)==int(g['regular'])+int(g['ep'])and len(data)==38
   amounts=[100*float(x['bits'])/int(g['bits'])for x in data]
   sw=sum(int(x['acts'])for x in data)/sum(int(x['n'])for x in data)
   pts.append(dict(i=i,seq=g['seq'],cfg=g['cfg'],total=sum(amounts),reg=sum(amounts[:37]),ep=amounts[37],sw=sw,**{f'r{k}':v for k,v in enumerate(amounts)}))
  for cfg in ['LB','RA']:
   y=by([x for x in pts if x['cfg']==cfg],lambda x:x['seq'])
   tmp={k:mean(mean(x[k]for x in v)for v in y.values())for k in list(pts[0])[3:]}
   z.append(dict(**q,cfg=cfg,**tmp,win=sum(mean(x['total']for x in v)>0 for v in y.values()),n=len(y)))
 save('survey_summary',z)
 for k in sorted(by(z,lambda x:x['feature']).values(),key=lambda z:-mean(x['total']for x in z)):
  print(f"{k[0]['feature']:16} {k[0]['bins']:7}",*[f"{x['total']:+.5f}/{x['reg']:+.5f}"for x in k])
if __name__=='__main__':stats()
