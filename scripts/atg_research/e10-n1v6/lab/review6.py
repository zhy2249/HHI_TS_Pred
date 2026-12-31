from scope6 import *
def verify_calls():
 stamps=[];rows0=[]
 for r in read('timings'):
  base=root/'clock'/r['case'];s=r['ord'].zfill(3)+'_'+r['method']
  f=base/(s+'.ok');z=rd(f)
  assert all(str(z[k])==v for k,v in r.items()) and sha(base/(s+'.log'))==r['log']
  stamps.append((f.stat().st_mtime,r))
 stamps.sort(key=lambda x:x[0]);delta=[stamps[j][0]-stamps[j-1][0] for j in range(1,len(stamps))]
 gap=delta.index(max(delta))+1
 assert gap==2309,gap
 print('before',gap,'resumed',len(stamps)-gap,'gap seconds',round(max(delta),1))
 for j,(ts,q)in enumerate(stamps):
  rows0.append(dict(case=q['case'],ord=q['ord'],core=q['core'],method=q['method'],round=q['round'],batch=1+int(j>=gap)))
 write(tables/'segments.csv',rows0)
def sensitivity():
 rows0=read('segments');by=ix(read('timings'),'case','ord')
 edges=cc.defaultdict(dict);groups=cc.defaultdict(list);trans=cc.defaultdict(list)
 for r in rows0:
  v=by[r['case'],r['ord']];k=v['case'];j=v['round'];i=int(v['mode'])
  if j=='W':continue
  edges[k,j][int(r['ord'])]=int(r['batch'])
  groups[k,i].append(float(v['cpu']))
  trans[k,int(r['batch']),i].append(float(v['cpu']))
 mix={(k,j)for (k,j),u in edges.items()if len(set(u.values()))>1}
 out=[]
 for c in cfgs:
  ks=[k for k,v in cat.items()if v['config']==c]
  for i in selected():
   for ref in [0,-1]:
    vals=[];nc=0;raw=0.;den=0.;diff=0
    for k in ks:
     obs=[]
     for s in (1,2):
      control=trans[k,s,ref]
      if not control:continue
      obs.extend(q/stats.median(control)for q in trans[k,s,i])
     target=stats.median(groups[k,i]);v=stats.median(groups[k,ref]);raw+=target;den+=v
     if obs:vals.append(v*stats.median(obs));nc+=1
     else:vals.append(target)
     diff+=sum((k,h) in mix for h in ('1','2','3','4'))
    out.append(dict(cfg=c,mode=i,method=name(i),ref=name(ref),samples=nc,mixed_rounds=diff,total=100*raw/den,by_batch=100*sum(vals)/den,delta_pp=100*(sum(vals)-raw)/den))
 return out
if __name__=='__main__':
 verify_calls();write(tables/'sensitivity.csv',sensitivity())

