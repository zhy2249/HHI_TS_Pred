from sixteen import *
def run(write=True):
 rows=[]
 for kind,name in [('keys','check'),('ctckeys','ctc')]:
  v=read(work16/(kind+'_seen.csv'))
  org=co if name=='check'else{t['cid']:t for t in tab16('panel')}
  for i,rc in by(v,lambda x:x['i']).items():
   p=org[i];n=int(p['regular']);all0=n+int(p['ep'])
   for k,l in [('ref','567'),('Z1','Sum512'),('Z4','Sum384')]:
    data=[r for r in tab16('mixed_layout')if r['key']==k]
    assert len(rc)==354 and (not data or all((u['g'],u['j'])==(z['g'],z['j'])for u,z in zip(data,rc,strict=True)))
    amps=[int(q['conditions'])for q in data]if data else [6]*354
    seen=[int(r['seen'])for r in rc];tests=sum(a*b for a,b in zip(amps,seen));load=sum(b for a,b in zip(amps,seen)if a>1)
    rows.append(dict(sample=name,i=i,cfg=p['cfg'],seq=p['seq'],qp=p['qp'],label=l,n=n,events=all0,reads=load,tests=tests,per=load/n,branches=tests/n))
 stats=[]
 for (name,cfg,label),r in by(rows,lambda x:(x['sample'],x['cfg'],x['label'])).items():
  f=lambda k:sum(v[k]for v in r);d=next((q for q in stats if q['cfg']==cfg and q['sample']==name and q['label']=='567'),None)
  stats.append(dict(sample=name,cfg=cfg,label=label,n=f('n'),reads=f('reads'),tests=f('tests'),per=f('reads')/f('n'),branches=f('tests')/f('n'),per_all=f('reads')/f('events'),drop_reads=100*(1-f('reads')/d['reads'])if d else 0.,drop_tests=100*(1-f('tests')/d['tests'])if d else 0.))
 if write:save16('access',stats);save16('access_points',rows)
if __name__=='__main__':run()
