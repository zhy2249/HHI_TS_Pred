from twentytwo import *
def load22(part):
 outs=by(tab22('outlet_'+part),lambda r:r['i'])
 terms=by(tab22('roles_'+part),lambda r:r['i'])
 ax=by(tab22('axes_'+part),lambda r:r['i'])
 axr=by(tab22('axes_roles_'+part),lambda r:r['i'])
 assert outs.keys()==terms.keys()==ax.keys()==axr.keys()
 out={}
 for i,rows in outs.items():
  z=co[i];d={r['name']:r for r in rows}
  for r in ax[i]:d[r['use']]=r
  for col in 'cost first bypass payload digest'.split():assert d['3'][col]==d['Split21'][col]
  r=[dict(q)for q in terms[i]]
  for q in axr[i]:
   j=int(q['t']);assert r[j]['t']==q['t']
   r[j][q['use']]=q['cost']
   if q['use']=='3':assert q['cost']==r[j]['Split21']
  assert z['part']==part
  out[i]=z,d,r
 return out
comp=dict(prior=('CurrentRow','Prior'),late=('Prior','3'),tail=('Before','3'),whole=('CurrentRow','3'),bothLast=('0','3'),totalLast=('2','3'),contrastLast=('1','3'),totalOnly=('0','1'),contrastOnly=('0','2'),otherOnly=('CurrentRow','0'))
def paired(save=True):
 data=[];joint=[];task=[]
 for part in ('train','select'):
  out=load22(part)
  for i,(z,d,r)in out.items():
   for col in ['payload','cost','first']:
    rec=dict(part=part,i=i,cfg=z['cfg'],seq=z['seq'],qp=z['qp'],metric=col)
    for k,(a,b)in comp.items():rec[k]=100*(float(d[a][col])-float(d[b][col]))/int(z['bits'])
    rec['interact']=rec['totalLast']-rec['totalOnly']
    assert abs(rec['interact']-rec['contrastLast']+rec['contrastOnly'])<1e-9
    data.append(rec)
  index=by([r for r in data if r['part']==part],lambda q:(q['seq'],q['qp'],q['metric']))
  for (seq,qp,metric),pair in index.items():
   if len(pair)!=2:continue
   lb,ra=sorted(pair,key=lambda x:x['cfg'])
   assert lb['cfg']=='LB' and ra['cfg']=='RA'
   x,y=lb['i'],ra['i']
   meta=dict(part=part,seq=seq,qp=qp,lb=x,ra=y)
   joint.append(dict(**meta,metric=metric,**{k:lb[k]-ra[k]for k in [*comp,'interact']}))
   if metric!='cost':continue
   for l,r in zip(out[x][2],out[y][2]):
    assert l['t']==r['t']
    def amount(q,i,k):return float(q[k])*100/int(co[i]['bits'])
    u,v=amount(l,x,'CurrentRow'),amount(r,y,'CurrentRow')
    rec=dict(**meta,t=l['t'],wLB=u,wRA=v)
    for k in ['prior','late','whole','bothLast','tail']:
     a,b=comp[k]
     ca=amount(l,x,a)-amount(l,x,b);cb=amount(r,y,a)-amount(r,y,b)
     rateA=ca/u if u else cb/v if v else 0.
     rateB=cb/v if v else rateA
     rec[k+'Mass']=.5*(u-v)*(rateA+rateB)
     rec[k+'Rate']=.5*(u+v)*(rateA-rateB)
     rec[k+'Gap']=ca-cb
     assert abs(rec[k+'Mass']+rec[k+'Rate']-rec[k+'Gap'])<1e-10
    task.append(rec)
 return data,joint,task
def summary(save=True):
 data,jo,t=paired()
 def agg(a,keys,metrics):
  out=[]
  for k,v in by(a,lambda q:tuple(q[u]for u in keys)).items():
   s=by(v,lambda q:q['seq'])
   out.append(dict(zip(keys,k),points=len(v),clips=len(s),**{m:mean(mean(float(z[m])for z in g)for g in s.values())for m in metrics}))
  return out
 ms=[*comp,'interact']
 ax=agg(data,['part','cfg','metric'],ms)
 mix=agg(jo,['part','metric'],ms);clips=agg(jo,['part','seq','metric'],ms)
 roles=agg(t,['part','t'],list(t[0])[6:])
 for name,a in [('axes_summary',ax),('axes_points',data),('pair_summary',mix),('pair_sources',clips),('pair_points',jo),('pair_tasks',roles)]:
  if save:save22(name,a)
  else:assert tab22(name)==[{k:str(y)for k,y in v.items()}for v in a]
 for w in mix:
  print(w['part'],w['metric'],w['points'],w['clips'],*[round(w[k],4)for k in ms])
  if w['metric']=='cost':
   sub=[r for r in roles if r['part']==w['part']]
   for k in ('prior','late','whole','bothLast','tail'):
    x=sum(r[k+'Mass']for r in sub);y=sum(r[k+'Rate']for r in sub)
    assert abs(x+y-w[k])<1.e-7
    print(k,round(x,4),round(y,4),[(r['t'],round(r[k+'Gap'],3))for r in sorted(sub,key=lambda z:-abs(z[k+'Gap']))[:3]])
if __name__=='__main__':summary()
