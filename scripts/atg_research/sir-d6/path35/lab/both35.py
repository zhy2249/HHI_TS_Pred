from out35 import *
def compare(save=False):
 rec=read35('timing');rev=read35('reversed')
 assert len(rec)==len(rev)==252
 key=lambda r:(r['cid'],r['label'],r['cycle'])
 back={key(r):r for r in rev}
 for row in rec:
  z=back[key(row)]
  assert int(z['order'])+int(row['order'])==5
  assert all(z[k]==row[k]for k in ('app','stream','cfg','seq','qp','core','frames','checked'))
  assert z['frames']==z['checked']
 assert sum(int(u['checked'])for u in rec+rev)==16380
 points=[];summary=[];eff=[];cost=read35('resources')
 for series,source in [('A',[rec]),('B',[rev]),('AB',[rec,rev])]:
  d=by([dict(r,lap=j*6+int(r['cycle']))for j,rs in enumerate(source)for r in rs if int(r['cycle'])],lambda u:u['cid'])
  count=6*len(source)
  for cid,q in d.items():
   meta={k:q[0][k]for k in ['cfg','seq','qp','core']}
   g={k:sorted(z,key=lambda u:u['lap'])for k,z in by(q,lambda w:w['label']).items()}
   for n in labels:
    assert len(g[n])==count and sorted(int(r['order'])for r in g[n])==sorted(list(range(6))*len(source))
    def t(i,d=0,k='cpu'):return median(float(r[k])for r in g[i]if r['lap']!=d)
    def rel(b,d=0,k='cpu'):return 100*(t(n,d,k)/t(b,d,k))
    pairs=[100*(float(x['cpu'])/float(y['cpu']))for x,y in zip(g[n],g['Radius34'])]
    vals=[rel('Radius34',d)for d in range(1,count+1)]
    extra={f'drop{j}':rel('Current',j)if j<=count else ''for j in range(1,13)}
    points.append(dict(batch=series,cid=cid,**meta,label=n,seconds=t(n),time=rel('Current'),vsRadius=rel('Radius34'),vs567=rel('567'),vsPool=rel('Pool35'),wall=rel('Current',0,'wall'),paired=median(pairs),wins=sum(a<100 for a in pairs),trials=count,lo=min(vals),hi=max(vals),**extra))
  for cfg in ['LB','RA','all']:
   def subset(n):return [x for x in points if x['batch']==series and x['label']==n and cfg in ('all',x['cfg'])]
   def val(n,k='time'):return mean(r[k]for r in subset(n))
   def gain(n):
    x,=[u for u in read35('bd_summary')if u['scope']==('LB7'if cfg=='LB'else'RAC') and u['ref']=='Current'and u['label']==n]
    return -float(x['bd_611_pct'])
   for n in labels:
    z=subset(n)
    assert len(z)==(6 if cfg=='all'else 3)
    data={k:val(n,k)for k in ('time','vsRadius','vs567','vsPool','wall','paired')}
    vals=[val(n,'drop'+str(j))for j in range(1,count+1)]
    summary.append(dict(batch=series,cfg=cfg,label=n,**data,wins=sum(r['wins']for r in z),trials=count*len(z),faster=sum(r['vsRadius']<100 for r in z),worst=max(r['time']for r in z),lo=min(vals),hi=max(vals)))
    if cfg=='all'or n=='Current':continue
    rom=22235 if n=='567'else int(next(r['logical']for r in cost if r['label']==n))
    ratio=gain(n)/gain('567')
    def N(k):return 100*ratio*(val('567',k)-100)/(val(n,k)-100)
    leave=[N('drop'+str(j))for j in range(1,count+1)]
    eff.append(dict(batch=series,cfg=cfg,label=n,rom=rom,gain=gain(n),time=val(n),unitTime=N('time'),low=min(leave),high=max(leave),unitROM=100*ratio*22235/rom,goal=100+ratio*(val('567')-100)))
 for name,v in [('dual_points',points),('dual',summary),('efficiency',eff)]:send35(name,v,save)
 if save:
  for x in summary:
   if x['cfg']=='all':print(x['batch'],x['label'],*[round(x[k],4)for k in ('time','vsRadius','paired','wins')])
  for x in eff:
   if x['batch']=='AB':print(x['cfg'],x['label'],*[round(x[k],3)for k in ('time','unitTime','low','high','unitROM')])
if __name__=='__main__':compare(True)
