from seven import *
import numpy as np
def analyze(tag):
 heads=tab7('pooled_heads'+tag);v=tab7('record_select')
 a=np.loadtxt(db/('joint_raw'+tag+'.csv'),delimiter=',',skiprows=1).reshape(len(v),96,49,8)
 groups=read(d5/'tables/targets.csv')
 u={int(q['id']):q['unit']for q in groups}
 pt=[]
 for i,r in enumerate(v):
  cfg=co[r['i']];den=int(cfg['bits'])
  assert np.all(a[i,:,:,0]==int(r['i']))and np.all(a[i,:,:,1]==np.arange(96)[:,None])
  assert np.all(a[i,:,:,3].sum(-1)==int(r['assigned']))
  for j,h in enumerate(heads):
   q=dict(i=r['i'],cfg=cfg['cfg'],seq=cfg['seq'],qp=cfg['qp'],type=h['type'],k=h['k'],view=h['view'])
   q.update(gain=100*a[i,j,:,7].sum()/den,move=100*a[i,j,:,4].sum()/int(r['events']),clipped=100*a[i,j,:,5].sum()/int(r['events']),first=int(h['clamped']))
   for t,k in enumerate(a[i,j,:,7]):
    l=u.get(t,'EP');q[l]=q.get(l,0)+100*k/den
   pt.append(q)
 fields=['gain','move','clipped','first']+sorted(set(u.values()))+['EP']
 z=report(pt,fields,['type','k','view'])
 for r in z:
  b=[q for q in pt if all(q[k]==r[k]for k in ('type','k','view','cfg'))]
  r.update(win=sum(q['gain']>0 for q in b),low=min(q['gain']for q in b),high=max(q['gain']for q in b))
 save7('joint_stream'+tag,pt);save7('joint_summary'+tag,z)
 out=[]
 for x,ls in by(z,lambda q:(q['type'],q['k'],q['cfg'])).items():
  d={q['view']:q['gain']for q in ls}
  v=next(q for q in ls if q['view']=='both')
  out.append(dict(type=x[0],k=x[1],cfg=x[2],**d,interaction=d['both']-d['west']-d['north'],extra=d['both']-max(d['west'],d['north']),win=v['win'],n=v['n']))
 save7('joint'+tag,out)
 for t in ['presence','truth','surprise','all']:
  for c in ['LB','RA']:
   g=[r for r in out if r['type']==t and r['cfg']==c]
   print(t,c,*[round(r['both'],5)for r in g])
if __name__=='__main__':analyze('' if len(sys.argv)==1 else sys.argv[1])
