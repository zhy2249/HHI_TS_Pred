from qbase import *
from metrics import led,sets
from functools import lru_cache
def summarize():
 v=get('cpu');assert len(v)==2480;rec=idx(get('schedule'),'case','trial')
 db=cc.defaultdict(list);program=cc.defaultdict(set);core=cc.defaultdict(set)
 pts=idx(get('points'),'name','case')
 for q in v:
  k=q['case'];z=rec[k,q['trial']]
  assert all(q[t]==z[t]for t in ['core','name','round'])and q['status']=='0'and q['frames']==cases[k]['frames']
  u=q['name'];h={'Internal':'Current','Previous':'Full'}.get(u,u)
  assert q['stream']==pts[h,k]['digest']
  program[u].add(q['app']);core[k].add(q['core'])
  if q['round']!='0':db[k,u,int(q['round'])].append(float(q['cpu']))
 assert all(len(x)==1 for x in core.values())and len(core)==16
 assert len(set(next(iter(x))for x in program.values()))==3
 assert all(len(x)==1 for x in program.values())
 for u in program:
  assert all(len(db[k,u,j])==(2 if u in ('Current','Full','Empty')else 1)for j in range(1,5) for k in main)
 @lru_cache(None)
 def sec(k,n,r=0):
  return stats.median(db[k,n,r]if r else sum((db[k,n,j]for j in range(1,5)),[]))
 anchor='Current'
 tests=[(n,anchor)for n in program]+[('Empty','Internal'),('Full','N'),('Full','Q'),('Full','Previous'),('Q','Empty'),('N','Empty')]
 for f in active:
  n=qlabel(f);tests.extend([(n,'Empty'),('Full','Full-'+n),('Full-'+n,'Full')])
 for i in 'ABCD':
  n='Set'+i;tests.extend([(n,'Empty'),(n,'Q'),('N+'+n,'N'),('N+'+n,'Full'),('Full','N+'+n)])
 intervals=[];samples=[];agg=[];noise=[]
 for cfg in cfgs:
  ks=sorted(k for k in main if cases[k]['cfg']==cfg)
  assert len(ks)==8
  for u in ['Current','Empty','Full']:
   diffs=[100*(x/sec(k,u)-1) for k in ks for j in range(1,5) for x in db[k,u,j]]
   q=stats.quantiles(diffs,n=10,method='inclusive')
   noise.append(dict(cfg=cfg,name=u,low=q[0],high=q[8],mad=stats.median(map(abs,diffs))))
  for u,ref in dict.fromkeys(tests):
   head=dict(trial=u,ref=ref,cfg=cfg)
   def calc(keys,j):
    y,x,cur=[sum(sec(k,n,j)for k in keys)for n in (u,ref,anchor)]
    return dict(seconds=y,anchor_s=x,current_s=cur,ratio=100*y/x,delta_pp=100*(y-x)/cur)
   a=calc(ks,0)
   r=[dict(**head,round=j,**calc(ks,j))for j in range(1,5)]
   rp=[dict(**head,case=k,core=next(iter(core[k])),**calc([k],0))for k in ks]
   leave=[calc([s for s in ks if s!=k],0)['delta_pp']for k in ks]
   p=max(rp,key=lambda t:t['ratio'])
   agg.append(dict(**head,**a,round_low=min(q['delta_pp']for q in r),round_high=max(q['delta_pp']for q in r),jack_low=min(leave),jack_high=max(leave),slower=sum(t['delta_pp']>0 for t in rp),peak=p['ratio'],worst=p['case']))
   samples+=rp;intervals+=r
 for name,tab in [('timing',agg),('rounds',intervals),('elapsed',samples),('jitter',noise)]:write(tables/(name+'.csv'),tab)
def combined():
 a=idx(get('access'),'f','cfg');t=idx(get('timing'),'trial','ref','cfg')
 d=idx(get('decomp'),'name','scope','cfg')
 records=[]
 for k in F:
  n=qlabel(k)
  for c in cfgs:
   h=byname[real(n)];r=d[n,'main',c]
   only=t[real(n),'Current',c];bare=t[n,'Empty',c]if k!=12 else{}
   z=t['Full','Full-'+n,c] if k!=12 else {}
   def w(scope):return d[n,scope,c]
   e=w('LB7'if c=='LB'else'RAC')
   row=dict(f=k,name=n,title=tags[k],cfg=c,id=h['id'],off=byname[real('Full-'+n)]['id'],tables=h['n'],weight_B=h['weight_B'])
   row.update({key:r[key]for key in ['solo','same_header','add_N','last_Q','last_Full','remove','wins','ties']})
   v=a[str(k),c]
   row.update(hold_solo=w('hold')['solo'],hold_last=w('hold')['last_Full'],expanded_solo=e['solo'],expanded_last=e['last_Full'],expanded_wins=e['wins'],expanded_ties=e['ties'],expanded_points=e['points'],time_pct=only['ratio'],solo_pp=bare.get('delta_pp',0),last_pp=z.get('delta_pp',0),min_pp=z.get('round_low',0),max_pp=z.get('round_high',0),leave_min=z.get('jack_low',0),leave_max=z.get('jack_high',0),slower=z.get('slower',0),events=v['n'],active=v['call'],freq=v['pc'],mean=v['avg'],peak=v['hi'],reads=v['loads'],per_bin=v['lookup'],load_share=v['share'],nominal_saved=v['gain'])
   records.append(row)
 write(tables/'key.csv',records)
def statics():
 a=idx(get('access'),'f','cfg')
 tot=idx(rows(T/'supplement386/access.csv'),'cfg')
 modes=[];pos=[]
 for mode in menu:
  for c in cfgs:
   sel=[f for f in active if mode['mask']>>f&1]
   q=sum(int(a[str(f),c]['loads'])for f in sel)
   z=tot[c,];n=int(z['loads'])-int(z['Q']);reg=int(z['regular'])
   assert sum(int(a[str(f),c]['loads'])for f in active)==int(z['Q'])
   modes.append(dict(name=mode['name'],id=mode['id'],cfg=c,nQ=mode['nQ'],tables=mode['n'],bytesQ=mode['bytesQ'],weight_B=mode['weight_B'],regular=reg,q_reads=q,q_per_regular=q/reg,all_reads=q+n*mode['base'],per_regular=(q+n*mode['base'])/reg,peak=max([30*mode['base']]+[int(a[str(f),c]['hi'])for f in sel]),q_access_pct=100*q/int(z['Q'])))
 write(tables/'resources.csv',modes)
 q0=cc.defaultdict(list)
 for r in get('qp'):
  q0[r['trial'],r['ref'],r['scope'],r['cfg'],r['qp']].append(r)
 for (n,r,w,c,k),d in q0.items():
  pos.append(dict(trial=n,ref=r,scope=w,cfg=c,qp=k,n=len(d),**{s:stats.mean(float(z[s])for z in d)for s in led.BD}))
 write(tables/'qp_mean.csv',pos)
if __name__=='__main__':
 statics()
 if (tables/'cpu.csv').is_file():summarize();combined()
