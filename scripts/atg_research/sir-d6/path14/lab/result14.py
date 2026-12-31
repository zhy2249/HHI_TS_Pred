from fourteen import *
def aggregate(write=True):
 def emit(k,v):
  if write:save14(k,v)
  else:assert tab14(k)==[{a:str(b)for a,b in r.items()}for r in v],k
 src=tab14('native');a=tab13('ctc');pt={(r['cid'],r['label']):r for r in a}
 plan=json.loads((pub14/'fixed.json').read_text())
 assert sha(pub14/'fixed.json')=='2cd3792d87895bbf1429010bb80eddc62c4e4af6538c729b7055cffee77ee1df'
 assert len(src)==len({(r['cid'],r['cycle'],r['name'])for r in src})==180
 assert sum(int(v['checked'])for v in src)==5850
 ids={r['cid']for r in tab13('panel')if r['time']=='1'}
 assert ids=={r['cid']for r in src}
 q=[];methods=['Current','567','PrismS','Index','Rank']
 for cid,rows in by(src,lambda x:x['cid']).items():
  for v in rows:
   lab=v['label'];k=v['name'];x=pt[cid,lab]
   assert lab==methods[min(methods.index(k),2)]
   assert all(x[j]==v[j]for j in ['seq','cfg','stream','checked','qp'])
   assert v['core']==('2'if v['cfg']=='LB'else'6')
   assert v['app']==(x['decoder']if k==lab else plan['files']['path14/work/Read14'+k])
   if write:
    p=work14/'cpu'/cid.zfill(3)/(v['cycle']+k+'.log')
    assert sha(p)==v['log']
  y=[v for v in rows if int(v['cycle'])]
  z={(r['name'],int(r['cycle'])):float(r['cpu'])for r in y}
  def med(k,drop=0):return median(z[k,l]for l in range(1,6)if l!=drop)
  for k in methods:
   b=[v for v in y if v['name']==k];x=b[0]
   assert sorted(int(v['slot'])for v in b)==list(range(5))
   val=[100*med(k,t)/med('PrismS',t)for t in range(1,6)]
   q.append(dict(cid=cid,seq=x['seq'],cfg=x['cfg'],qp=x['qp'],name=k,core=x['core'],seconds=med(k),min_s=min(float(v['cpu'])for v in b),max_s=max(float(v['cpu'])for v in b),pct=100*med(k)/med('Current'),vs567=100*med(k)/med('567'),vsPrismS=100*med(k)/med('PrismS'),lo=min(val),hi=max(val),peak=max(int(v['kib'])for v in b),wins=sum(z[k,t]<z['PrismS',t]for t in range(1,6))))
 emit('measured',q)
 summary=[]
 for cfg in ['LB','RA','all']:
  for k in methods:
   u=[v for v in q if v['name']==k and cfg in (v['cfg'],'all')]
   r=dict(cfg=cfg,name=k,n=len(u),**{prop:mean(x[prop]for x in u)for prop in ('pct','vs567','vsPrismS','lo','hi')},worst=max(x['pct']for x in u),wins=sum(v['wins']for v in u))
   summary.append(r);print(cfg,k,*[round(r[k],4)for k in ['pct','vsPrismS','lo','hi','worst','wins']])
 emit('cpu_summary',summary)
 rate={(x['label'],x['cfg']):-float(x['bd_611_pct'])for x in tab13('bd_summary')if x['ref']=='Current'and x['scope']in ('LB7','RAC')}
 costs={(x['name'],x['cfg']):x['pct']-100 for x in summary}
 sizes=dict(zip(methods[1:],[22235,124686,116250,106604]))
 v=[]
 for cfg in ['LB','RA']:
  g0=rate['567',cfg];t0=costs['567',cfg];s0=sizes['567']
  for k in methods[1:]:
   g=rate['567' if k=='567'else'PrismS',cfg];cpu=costs[k,cfg];b=sizes[k]
   v.append(dict(name=k,cfg=cfg,bd_ref=-g,cpu=100+cpu,fixed=b,cpu_eff=100*g*t0/(g0*cpu),size_eff=100*g*s0/(g0*b),cpu_cap=100+g*t0/g0,size_cap=g*s0/g0))
 emit('relative',v)
if __name__=='__main__':aggregate()
