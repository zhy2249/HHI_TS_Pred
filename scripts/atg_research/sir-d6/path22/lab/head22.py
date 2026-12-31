from twentytwo import *
def analyze(save=True):
 pts=[];periods=[];shift=[]
 for part in ['train','select']:
  r=by(tab22('frames_'+part),lambda u:u['i'])
  for i,a in r.items():
   v=co[i]
   if v['cfg']!='RA':continue
   tids=[int(w['tid']) for w in a]
   assert tids[:2]==[0,0]and sorted(tids[2:])==[j for j in range(1,6)for _ in range(1<<(j-1))]
   assert all(w['prefix']==w['zeros']for w in a)
   for j,s in [('first',a[:1]),('second',a[1:2]),('both',a[:2]),('upper',a[2:]),('all',a)]:
    c=lambda field:sum(int(x[field])for x in s)
    tot=int(v['bits']);b=c('currentBits');base=c('priorBits');before=c('beforeBits');split=c('splitBits')
    pts.append(dict(part=part,seq=v['seq'],i=i,qp=v['qp'],period=j,frames=len(s),mass=100*b/tot,freq=100*c('events')/sum(int(t['events'])for t in a),base=100*(b-base)/b,late=100*(base-split)/b,gain=100*(b-split)/b,normalized=100*(b-split)/tot,terminal=100*(before-split)/tot,perEvent=1000*(b-split)/c('events')))
  for period in ('first','second','both','upper','all'):
   g=by([v for v in pts if v['part']==part and v['period']==period],lambda r:r['seq'])
   m=lambda a,key:mean(mean(v[key]for v in r)for s,r in g.items()if s!=a)
   fields=list(pts[0])[6:]
   out=dict(part=part,period=period,n=sum(len(t)for t in g.values()),clips=len(g),**{k:m(None,k)for k in fields})
   out['low']=min(m(j,'gain')for j in g);out['high']=max(m(j,'gain')for j in g)
   out['for01']=10/out['mass']
   periods.append(out)
  for i,p in by([v for v in pts if v['part']==part],lambda r:r['i']).items():
   z={q['period']:q for q in p}
   a,b,c=z['both'],z['upper'],z['all']
   assert abs(a['normalized']+b['normalized']-c['normalized'])<1e-9
   shift.append(dict(part=part,i=i,seq=a['seq'],qp=a['qp'],early=a['gain'],upper=b['gain'],gap=b['gain']-a['gain'],mass=a['mass'],epCost=a['perEvent'],upperCost=b['perEvent']))
  q=[v for v in shift if v['part']==part]
  print(part,len(q),sum(v['gap']>0 for v in q),min(v['gap']for v in q),max(v['gap']for v in q))
 for key,z in [('head_summary',periods),('head_points',pts),('head_pairs',shift)]:
  if save:save22(key,z)
  else:assert tab22(key)==[{k:str(v)for k,v in r.items()}for r in z]
if __name__=='__main__':analyze()
