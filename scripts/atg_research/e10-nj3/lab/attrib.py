from play import *
# Ordered marginal allocation of on-path, header-free count changes. Not BD-rate.
def sh():
 points=idx(get('points'),'name','case');cases=get('cases')
 def at(g,v,mask,k):
  if not mask:return 0.
  s=key(g,v)
  if mask!=full(g):s+='.'+code(mask,g)
  t=points[real(s),k]
  return -100*math.log((int(t['bits'])-int(t['header']))/int(t['ref_bits']))
 def pool(w,c):
  return [q['case']for q in cases if q['cfg']==c and (q['window']==w or w in q['pools'].split())]
 profile=[];cost=[]
 for g in priority:
  n=ntag[g];end=full(g)
  for w,c in [(w,c)for w in ['main','hold','extra','later']for c in cfgs]+[('LB7','LB'),('RAC','RA')]:
   ks=pool(w,c)
   for v in ['R','S','M','K','P']:
    a=cc.defaultdict(list)
    for k in ks:
     gross=[at(g,v,mask,k)for mask in range(1<<n)]
     alloc=[]
     for t in range(n):
      val=sum((gross[j|1<<t]-gross[j])/(n*math.comb(n-1,j.bit_count())) for j in range(1<<n)if not j&1<<t)
      alloc.append(val);a[t].append(val)
     assert abs(sum(alloc)-gross[end])<1.e-12
     a['all'].append(gross[end])
    for t,z in a.items():
     profile.append(dict(f=g,variant=v,trial=real(key(g,v)),part='all' if t=='all' else t+1,label='合计'if t=='all'else parts[g][t],scope=w,cfg=c,n=len(z),benefit=stats.mean(z),positive=sum(x>0 for x in z),least=min(z),highest=max(z)))
 ix=idx(profile,'f','variant','part','scope','cfg')
 for q in profile:q['improvement']=q['benefit']-ix[q['f'],'R',q['part'],q['scope'],q['cfg']]['benefit']
 write(tables/'shares.csv',profile)
 # Access counters measured by integer replay. Include the unmodified N1, Q only in total weight counts.
 use=idx(get('uses'),'case','id','atom')
 act=[]
 for mode in plan:
  if mode['role']not in ['single','subset','aggregate','pair']:continue
  z=list(map(int,mode['route'].split()))
  for panel in ['main','hold','LB7','RAC']:
   for c in cfgs:
    ks=pool(panel,c)
    if not ks:continue
    events=[use[k,str(z[i]),str(i)] for k in ks for i in range(4,20) if z[i]]
    if any((k,str(z[i]),str(i))not in use for k in ks for i in range(4,20) if z[i]):continue
    ev=sum(int(q['events'])for q in events)
    reg=sum(int(use[k,'0',str(i)]['events'])for k in ks for i in range(21))
    n=sum(int(q['loads'])for q in events)
    act.append(dict(name=mode['name'],mode=mode['id'],scope=panel,cfg=c,tables=mode['n'],bytes=mode['weight_B'],all_regular=reg,relevant=ev,loads=n,per_active=n/ev if ev else 0,per_regular=n/reg,peak=max(int(q['peak'])for q in events)))
 write(tables/'activity.csv',act)
 patterns=[]
 for t in get('banks'):
  m=[r for r in get('params')if t['bank']==r['bank']];g=int(t['f'])
  weights=[list(map(int,[r['m'+str(i+1)]for i in range(ntag[g])])) for r in m]
  assert len({r['slot']for r in m})==int(t['n'])
  for i,j in itertools.combinations(range(ntag[g]),2):
   v=[r for r in weights if r[i]and r[j]]
   patterns.append(dict(f=g,variant=t['variant'],n=t['n'],bank=t['bank'],a=parts[g][i],b=parts[g][j],shared=len(v),equal=sum(x[i]==x[j]for x in v),opposite=sum(x[i]*x[j]<0 for x in v),size_diff=sum(abs(x[i])!=abs(x[j])for x in v)))
 write(tables/'directions.csv',patterns)
if __name__=='__main__':sh()
