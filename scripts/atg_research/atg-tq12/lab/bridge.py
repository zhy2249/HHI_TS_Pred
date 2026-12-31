from report import *
def calc():
 ls=read(out/'long.csv')
 z=[];short=[];transfer=[]
 for p in ['B','D','P4','P8']:
  a=group(T,p)
  for split,ids0 in [('dev',range(4)),('other',[4,5]),('six',range(6))]:
   joint=[r for r in a if r['i']in ids0];r0=sum(r['gross']for r in joint);prod=sum(r['charge']for r in joint)/r0
   head=[]
   for k in ('first','later'):
    v=[r for r in group(F,p)if r['i']in ids0 and (r['fr']==0)==(k=='first')]
    hit=sum(x['gross']for x in v);head.append(sum(x['charge']for x in v)/hit)
    short.append(dict(pool=p,part=split,window=k,covered=sum(x['n']for x in v),opportunities=hit,per_active=head[-1],total_cost=prod,savings=sum(x['save']for x in v),switch=sum(x['changed']for x in v)))
   for name,idx in groups().items():
    v=[r for r in ls if int(r['i'])in idx]
    w=lambda k:np.mean([float(r[k])for r in v])
    cap=w('cap');fees=cap-w('expected')
    label=(w('expected')-.20)/cap
    z.append(dict(pool=p,base=split,window=name,gross=cap,fee=fees,cost=prod,maximum_per_output=label,project=cap*(1-prod)-fees,bytime=w('first')*(1-head[0])+w('later')*(1-head[1])-fees))
   for t in ls:
    if split!='dev':continue
    req=(float(t['expected'])-.2)/float(t['cap'])
    transfer.append(dict(pool=p,i=t['i'],title=t['title'],qp=t['qp'],cfg=t['cfg'],cap=t['cap'],cost=prod,required=req,transferred=float(t['expected'])-prod*float(t['cap']),two=float(t['expected'])-head[0]*float(t['first'])-head[1]*float(t['later'])))
 write('horizon',z);write('perbit',short);write('linked',transfer)
 for r in z:
  if r['window']in ['LB21','RA5','LB8']and r['base']=='dev':print(r['pool'],r['window'],*[round(v,5)for v in list(r.values())[3:]])
 extra=read(out/'cohort.csv')
 for v in [extra[:28],extra[28:]]:
  print('40',sum(int(t['tu'])for t in v),np.mean([float(t['pct'])for t in v]),np.mean([float(t['first'])for t in v]))
 print('budget',min(float(r['us'])for r in extra[:28]),max(float(r['us'])for r in extra[:28]))
 print('mean by title')
 for j in ['B','D','P4']:
  a=group(T,j);g=np.array([avg(a[:2],'savePct'),avg(a[2:4],'savePct'),a[4]['savePct'],a[5]['savePct']]);print(j,g,g.mean(),(g.sum()-g)/3)
if __name__=='__main__':calc()
