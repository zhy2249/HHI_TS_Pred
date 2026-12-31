from rates import *
from base import *
def measure():
 plans=[r['plan']for r in get('footprint')]
 events=by((r for r in get('counts') if r['set']=='v'),lambda q:cases0[int(q['case_id'])]['case'])
 totals=by(get('baseline'),lambda r:r['case'])
 paths=idx(get('gate_ops'),'plan','group','role','pattern')
 seq=[];gen=[];aux=[];tab=[]
 marks=['raw','checks','fields','rank','lookup','indirect','reads','slopes','acc','xor','fused_acc','fused_xor']
 components=by(get('components'),lambda q:(q['plan'],q['task']))
 for plan in plans:
  groups0=co.defaultdict(list);omni=co.defaultdict(list)
  for case,s in events.items():
   if av[case,]['full']!='1':continue
   r=ct[case];cfg=r['cfg']
   den=sum(int(t['n'])for t in totals[case]);base=sum(int(t['queries'])for t in totals[case])
   assert sum(int(t['loaded'])for t in totals[case])==sum(int(q['count']) for q in s)
   z=co.Counter();lut=co.defaultdict(co.Counter)
   for row in s:
    f=int(row['group']);d=paths[plan,row['group'],row['task'],row['pattern']];n=int(row['count'])
    for name in marks:
     value=n*int(d[name]);z[name]+=value;lut[families[f]][name]+=value
    lut[families[f]]['active']+=n
   if plan=='tI_F8':assert base==z['lookup'] and base*6==z['raw'],case
   x=dict(plan=plan,case=case,cfg=cfg,sample=r['window'],n=den,old=base,**z)
   seq.append(x)
   for part in pools(r,'full'):
    groups0[part,cfg].append(x)
    for nm,sub in lut.items():omni[part,cfg,nm].append(dict(**sub,n=den))
  for (part,cfg),vv in groups0.items():
   n=sum(v['n']for v in vv)
   q=dict(plan=plan,sample=part,cfg=cfg,regular=n,old=sum(v['old']for v in vv)/n)
   for f in marks:q[f]=sum(v[f]for v in vv)/n
   for f,k in [('lookup','old'),('checks','old'),('reads','old'),('acc','old')]:
    q['drop_'+f]=100*(1-q[f]/(q[k]*(6 if f=='checks'else 1)))
   gen.append(q)
  for (part,cfg,name),vv in sorted(omni.items()):
   n=sum(v['n']for v in vv);h=sum(v['active']for v in vv);li=components[plan,name]
   ax=dict(plan=plan,sample=part,cfg=cfg,id=name,regular=n,active=h,terms=len(li),query=sum(x['kind']in['direct','shared'] for x in li),linear=sum(x['kind']in['linear','character'] for x in li),fixed=sum(x['kind']=='fixed'for x in li),local_B=sum(int(x['payload_bits'])for x in li)/8)
   for f in marks:ax[f]=sum(v[f]for v in vv)/n
   aux.append(ax)
 save('usage',gen);save('usage_task',aux);save('traffic',seq)
 rt=idx(gen,'plan','sample','cfg')
 result=[]
 for plan in plans:
  for part in ('main','extra','both'):
   d=idx([z for z in get('efficiency')if z['scope']=='full'and z['method']==plan and z['sample']==part],'cfg')
   for cfg in ('LB','RA'):
    a=rt[plan,part,cfg];b=rt['tI_F8',part,cfg];v=d[cfg,];w=next(z for z in get('footprint')if z['plan']==plan)
    k=dict(plan=plan,sample=part,cfg=cfg,**{i:float(v[i])for i in ('parent','saving','change','retained','kl')},**{i:float(w[i])for i in ('query','linear','fixed','responses','packed','payload_drop','packed_drop')},**{i:a[i]for i in ('raw','checks','rank','lookup','slopes','reads','acc','drop_lookup','drop_reads','drop_acc','xor','fused_acc','fused_xor')},drop_union=100*(1-a['checks']/b['checks']))
    result.append(k)
    if part=='main' and (cfg=='LB' or plan in ['tI_F8','uH25_28','rH25_18','rR12_18']):print(plan,cfg,*(round(k[key],3)for key in ['saving','raw','checks','rank','lookup','slopes','reads','acc','drop_union']))
 save('main',result)
if __name__=='__main__':measure()
