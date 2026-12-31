from twentynine import *
import numpy as np
def analyze29(save=True):
 syn={int(z['family']):z['syntax']for z in read(d5/'meta/syntax.csv')}
 mapping=[0,1,1,1,2,2,2,9,9,9,10,10,10,13,13,13,13,3,4,5,6,6,6,6,14,14,14,14,7,8,11,12,15,16,17,18,19]
 a=np.fromstring((d5/'meta/family.h').read_text().split('={')[1].split('}')[0],dtype='u2',sep=',')
 ok={g*100+v for g,v in enumerate(mapping)}
 ref={q['i']:q for q in tab28('packed')if q['label']=='Lite28'}
 metrics=[];active=[]
 for part in ('train','select'):
  source=tab29('probe_'+part)
  names=list(source[0])[11:];assert len(names)==38
  teacher={r['i']:r for r in tab28('latent_'+part)}
  for i,rows in by(source,lambda r:r['i']).items():
   u=co[i];assert u['part']==part and len(rows)==38 and all(r['teacher']==teacher[i]['digest']for r in rows)
   assert abs(sum(float(z['goal'])for z in rows[:-1])-float(teacher[i]['teacher']))<.002
   assert abs(sum(float(z['rawrate'])for z in rows[:-1])-float(teacher[i]['current']))<.002
   assert rows[-1]['role']=='37'and abs(float(rows[-1]['rawrate'])-float(rows[-1]['goal'])-float(teacher[i]['extra_ep']))<.002
   assert sum(int(z['events'])for z in rows)==int(u['regular'])+int(u['ep'])
   if part=='select':
    assert all(z['digest']==ref[i]['digest']for z in rows)and abs(sum(float(z['lite'])for z in rows)-float(ref[i]['cost']))<.002
    x=np.memmap(d5/('bvi/'+i.zfill(3)+'/sample.rich'),mode='r',dtype=np.dtype([('c','u2'),('pad','V7'),('role','u1'),('extra','V32')]))
    q=x[x['role']!=37];assert set(np.unique(q['role'].astype(int)*100+a[q['c']]))<=ok
   rate=100/int(u['bits'])
   for z in rows:
    g=int(z['role']);cur=float(z['rawrate']);lite=float(z['lite']);target=float(z['goal'])
    r=dict(i=i,seq=u['seq'],cfg=u['cfg'],qp=u['qp'],part=part,g=g,syntax=syn[mapping[g]]if g<37 else 'bypass',count=int(z['events']),fee=cur*rate,active=(cur-lite)*rate,teacher=(cur-target)*rate,gap=(lite-target)*rate,first=float(z['first'])*rate,kl=float(z['kl'])*rate)
    metrics.append(r)
    if part=='select':
     k=dict(r);k.update({f:float(z[f])*rate for f in names});active.append(k)
 split=report(metrics,'count fee active teacher gap first kl'.split(),['part','g','syntax'])
 signals=report(active,names,['g','syntax']);totals=[]
 for cfg in ['LB','RA']:
  use=[r for r in signals if r['cfg']==cfg]
  for i,k in enumerate(names):
   total=sum(r[k]for r in use)
   v=max(use,key=lambda z:z[k])
   totals.append(dict(cfg=cfg,id=i,field=k,net=total,top=v['g'],syntax=v['syntax'],peak=v[k],coef=sum(r[k]for r in use if r['g']in [31,13,14,15,16])))
 for k,r in [('role',split),('signals',signals),('conditional',totals)]:
  if save:save29(k,r)
  else:assert tab29(k)==[{a:str(b)for a,b in z.items()}for z in r]
 return split,signals,totals,names
if __name__=='__main__':
 a,b,r,names=analyze29()
 for cfg in ('LB','RA'):
  x=[z for z in a if z['part']=='select'and z['cfg']==cfg];print(cfg,'total',sum(z['gap']for z in x))
  print('top',[(z['field'],round(z['net'],4))for z in sorted([z for z in r if z['cfg']==cfg],key=lambda z:-z['net'])[:8]])
  for s in sorted(x,key=lambda z:-z['gap'])[:10]:
   v,=[q for q in b if q['cfg']==cfg and q['g']==s['g']]
   print(s['g'],s['syntax'],round(s['gap'],4),round(s['first'],4),round(s['kl'],4),*[f"{k}={v[k]:.4f}"for k in sorted(names,key=lambda k:-v[k])[:3]])
