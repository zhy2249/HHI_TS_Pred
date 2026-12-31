from table29 import *
def gains29(src='coupled',save=True):
 layout=setup29();original=np.fromfile(work16/'Z4.data','i1').reshape(354,64)
 prev={q['i']:q for q in tab28('packed')if q['label']=='Lite28'}
 co0=tab29(src)
 a={(r['i'],r['name']):r for r in co0};assert len(a)==len(co0)
 cpu=sorted(set(z['name']for z in co0))
 for i,s in prev.items():
  ref=a[i,'Lite28'];assert s['digest']==ref['digest']and s['payload']==ref['payload']and abs(float(s['cost'])-float(ref['nominal']))<.001
 meta=[]
 for name in cpu:
  if name=='Lite28':continue
  p=work29/(name+'.values');data=np.fromfile(p,'i1').reshape(354,64)
  moved=[]
  for j,t in enumerate(layout):
   m=t['mask'];y=np.arange(64);z=data[j].astype(int)
   assert (z[y&m]==z).all()and np.all((z-t['lo'])%t['scale']==0)and z.min()>=t['lo']and z.max()<=t['hi']
   moved.append(np.count_nonzero((z!=original[j])&(y&m==y)))
  new=work29/(name+'.model');q=np.fromfile(new,'u1');s=np.fromfile(work28/'Lite28.bin','u1')
  assert len(q)==len(s)==9042 and (q[:1362]==s[:1362]).all()
  if name[1]=='0':assert sum(moved)==0
  if name[1]=='1':assert (q==s).all()
  meta.append(dict(name=name,matrix=sha(p),lite=sha(new),tables=sum(v>0 for v in moved),cells=sum(moved),decoder=np.count_nonzero(q!=s)))
 items=[]
 for i,q in prev.items():
  r=co[i];assert r['part']=='select';u=a[i,'Lite28'];scale=100/int(r['bits'])
  for name in cpu:
   if name=='Lite28':continue
   z=a[i,name]
   dx=lambda t,k:scale*(float(a[i,k][t])-float(z[t]))
   total=dx('payload','Lite28');first=dx('first','Lite28')
   items.append(dict(i=i,seq=r['seq'],cfg=r['cfg'],qp=r['qp'],name=name,continuous=dx('continuum','Lite28'),nominal=dx('nominal','Lite28'),net=total,first=first,following=total-first,vs0=dx('payload','P0e4'),vs2=dx('payload','P2e4')))
 v=report(items,'continuous nominal net first following vs0 vs2'.split(),['name'])
 for r in v:
  d=[x for x in items if all(x[k]==r[k]for k in ('cfg','name'))]
  r.update(wins=sum(x['net']>0 for x in d),wins2=sum(x['vs2']>0 for x in d),low=min(x['net']for x in d),high=max(x['net']for x in d))
 for k,q in [('_points',items),('_summary',v),('_identity',meta)]:
  if save:save29(src+k,q)
  else:assert tab29(src+k)==[{k:str(v)for k,v in x.items()}for x in q]
 return v,meta
if __name__=='__main__':
 v,m=gains29()
 for q,z in by(v,lambda u:u['name']).items():
  print(q,' '.join('%+.5f'%s[x] for x in ['continuous','nominal','net']for s in z),*[s['wins']for s in z],next(h['cells']for h in m if h['name']==q))
