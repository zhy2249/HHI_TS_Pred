from design import *
from generate import stages,assign,names0,fields,cm
pub=root/'release';report=root/'report';report.mkdir(exist_ok=True)
hasTime=(tables/'timing.csv').exists()
out=pub if hasTime else report
timing0=idx(read('timing'),'cfg','method')if hasTime else {}
cost=idx(read('summary'),'cfg','candidate','reference')
rsrc={q['method']:q for q in read('resources')}
tname={0:'完整模型',1:'划分',2:'跳过',3:'残差标志',4:'末位置',5:'幅值',6:'合并',7:'六项合开'}
tasks=[1,6,4,2,5,3]
def form(z,g,t):
 if z=='PRE':return 'pre_N'+str(t)
 return name(z,g,t)
def op(z,t=7):return form(z,dict(R2=2,R3=3,NT=4,PRE=0)[z],t)
def fixed(g,t=0,z='R0'):return form(z,g,t)
def old(g,t):return fixed(g,t)
def retrain(g,t):return fixed(g,t,'R1')
def val(c,k,base='Current',field='bd_611_pct'):return float(cost[c,k,base][field])
def clock(c,k,col='ratio'):
 a=timing0.get((c,k));return float(a[col])if a else None
def fmt(v,dig=4):return ('{:+.'+str(dig)+'f}%').format(float(v)).replace('-','−')
def pr(x):return '—'if x is None else f'{float(x):.2f}%'
def bd(k,base='Current'):return [fmt(val(c,k,base))for c in cfgs]
def times(k,key='ratio'):return [pr(clock(c,k,key))for c in cfgs]
def amount(x):return f'{int(x):,}'
def code(z,g,t):
 if z=='PRE':return t*100+(15 if t in (2,3)else 31)if t!=1 else 31
 if z in full_names0:return f'{g}/{["R0","H","R1"].index(z)}/{t}'
 return str(10*g+t)
full_names0=['R0','H','R1']
def md(h,t):
 assert all(len(r)==len(h)for r in t)
 return '\n'.join('| '+' | '.join(map(str,r))+' |'for r in [h,['---']+['---:']*(len(h)-1),*t])
def oldBest(t,c):return min(gs,key=lambda g:val(c,fixed(g,t)))
def roadmap():
 a=[]
 for c in cfgs:
  for t in tasks:
   g=oldBest(t,c)
   pre=op('PRE',t);r2=op('R2',t);r3=op('R3',t);nt=op('NT',t)
   u,h,w=[fixed(g,t,z)for z in full_names0]
   a.append(dict(task=t,scope=tname[t],cfg=c,g=g,original=val(c,u),hist=val(c,h),refit=val(c,w),previous=val(c,pre),wide=val(c,r2),nt=val(c,nt),lite=val(c,r3),H_vs_R0=val(c,h,u),R1_vs_H=val(c,w,h),pre_vs_R1=val(c,pre,w),R2_vs_pre=val(c,r2,pre),R2_vs_R0=val(c,r2,u),R2_vs_R1=val(c,r2,w),R2_vs_NT=val(c,r2,nt),R3_vs_R2=val(c,r3,r2),R3_vs_R0=val(c,r3,u)))
 write(tables/'bridge.csv',a)
 scope0=idx(read('points'),'method','case')
 summary=[]
 for z,g,t in [(s,g,i)for s in full_names0 for g in gs for i in range(8)]+[(s,j,i)for s,j in stages for i in range(1,8)]+[('PRE',0,i)for i in tasks]:
  k=form(z,g,t)
  r=dict(stage=z,group=g,task=t,target=tname[t],method=k,profile=code(z,g,t),key=scope0[k,next(iter(cat))]['code'])
  for c in cfgs:
   q=cost[c,k,'Current']
   r.update({c:q['bd_611_pct'],c+'_time':clock(c,k),c+'_wins':q['wins'],c+'_worst':clock(c,k,'peak')})
  summary.append(r)
 if hasTime:write(tables/'overview.csv',summary)
 return summary
def signalstats():
 raw=read('capture');meta0=[]
 for role in ['train','dev','all']:
  for c in ['LB','RA','all']:
   a=[q for q in raw if (q['role']==role or role=='all')and(q['cfg']==c or c=='all')]
   items={q['case']:int(q['frames'])for q in a}
   meta0.append(dict(split=role,cfg=c,contents=len(set(v[:2]for v in items)),streams=len(items),frames=sum(items.values()),events=sum(int(q['events'])for q in a),sample=sum(int(q['sample'])for q in a)))
 write(tables/'roles.csv',meta0)
def screen():
 a=idx(read('banks'),'stage','bank')
 v=idx(read('open_validation'),'version','bank')
 trade=read('selection')
 out=[]
 for j in range(14):
  s=rd(root/f'study/{j}/select.json');t=[v[x,str(j)] for x in ('R2','NT')]
  top=max(float(q['dev_gain'])for q in trade if int(q['bank'])==j)
  out.append(dict(task=assign[j],bank=j,target=names0[j],samples=a['R2',str(j)]['trained'],R2_k=t[0]['chosen'],R2_dev=t[0]['dev_gain'],NT_k=t[1]['chosen'],NT_dev=t[1]['dev_gain'],R3_src=s['source'],R3_k=s['rounds'],R3_dev=s['dev_gain'],best_small=top,share_pct=s['dev_gain']/top*100 if top>0 else'',R3_inputs=a['R3',str(j)]['inputs']))
 write(tables/'screen.csv',out)
if __name__=='__main__':
 roadmap();signalstats();screen()
 for q in read('bridge'):print(q['cfg'],q['task'],q['g'],*[fmt(q[k])for k in ['original','refit','previous','wide','nt','lite','R2_vs_R0']])
