from scope6 import *
live=(tables/'timing.csv').is_file()
out=pub if live else report
mode_order=selected()
pre='phase_'if not(tables/'summary.csv').exists()else''
S=ix(read(pre+'summary'),'cfg','candidate','reference')
S2=ix(read('hold_summary'),'cfg','candidate','reference')
def row(c,i,j=0,hold=False):return (S2 if hold else S)[c,name(i),name(j)]
def bd(c,i,j=0,hold=False):return float(row(c,i,j,hold)['bd_611_pct'])if i!=j else 0.
def both(i,j=0,hold=False):return [pct(bd(c,i,j,hold))for c in cfgs]
def pct(x,d=4):return '—'if x in ('',None)else ('{:+.'+str(d)+'f}%').format(float(x)).replace('-','−')
def tr(x):return '—'if x in ('',None)else f'{float(x):.2f}%'
def amount(v):return f'{int(v):,}'
def md(h,x):
 assert all(len(t)==len(h)for t in x)
 return '\n'.join('| '+' | '.join(map(str,t))+' |' for t in [h,['---']+['---:']*(len(h)-1),*x])
cpus=ix(read('timing'),'cfg','mode')if live else {}
def clk(c,i,f='ratio'):return float(cpus[c,str(i)][f])if live else None
def times(i,f='ratio'):return [tr(clk(c,i,f))for c in cfgs]
def td(c,i,j):return 100*clk(c,i)/clk(c,j) if live else None
def cross():
 ar=[];qa=[];qsrc=read(pre+'qp_mean')
 cur=ix(read('timing'),'cfg','mode') if live else {}
 for c in cfgs:
  for g in [[19,23,27,31],[19,34,27,35],[19,37,27,38]]:
   a,r,t,b=g;z=width(r)
   for hold in (False,True):
    v=lambda i,j=0:bd(c,i,j,hold)
    d0=v(b)-v(r)-v(t)+v(a)
    ar.append(dict(cfg=c,scope='hold'if hold else'main',width=z,local=v(a),map=v(r),texture=v(t),both=v(b),R=v(r,a),T=v(t,a),R_after_T=v(b,t),T_after_R=v(b,r),overlap_pp=d0,omit_R=v(t,b),omit_T=v(r,b)))
  for i in [19,23,27,31,34,35,37,38,4,8,33,36]:
   for j in [0,19,23,31,27]:
    if i==j:continue
    q=row(c,i,j)
    for t0 in qsrc:
     if t0['cfg']==c and t0['candidate']==name(i) and t0['reference']==name(j):qa.append(dict(mode=i,ref=j,**t0))
 write(tables/'architecture.csv',ar);write(tables/'architecture_qp.csv',qa)
def measure_work():
 for prefix in ('','hold_'):
  groups=cc.defaultdict(list);lst=read(prefix+'cost')
  names0={int(t['mask'])for t in lst}
  for t in lst:groups[t['cfg'],int(t['mask']),int(t['kind'])].append(t)
  rr=[];whole=[]
  for c in cfgs:
   for i in sorted(names0):
    def total(m,j,k):return sum(float(t[k])for t in groups[c,m,j])
    for j in range(4):
     g=lambda x:total(i,j,x);assert len(groups[c,i,j])==8
     base=total(0,j,'range_cost');old=total(31,j,'range_cost')
     assert int(g('score_reads'))==int(g('regular'))*([30,26,26,26][j]if i else 0)
     assert int(g('tests'))==int(g('score_reads'))*6
     rr.append(dict(cfg=c,mode=i,version=name(i),axis=['SF','QT','HV','BT_TT'][j],bins=int(g('regular')),changed=int(g('change')),tests=int(g('tests')),reads=int(g('score_reads')),ref=base,cost=g('range_cost'),saving=base-g('range_cost'),vs_V5=old-g('range_cost')))
    arms=rr[-4:];sum0=lambda key:sum(t[key]for t in arms);regs=int(total(0,0,'reg_total'));n=sum0('bins')
    whole.append(dict(cfg=c,mode=i,version=name(i),regular=regs,split=n,sf=arms[0]['bins'],share=100*n/regs,reads=sum0('reads')/n,comparisons=sum0('tests')/n,per_reg_read=sum0('reads')/regs,per_reg_compare=sum0('tests')/regs,save=sum0('saving'),SF_save=arms[0]['saving'],type_save=sum0('saving')-arms[0]['saving'],vs_V5=sum0('vs_V5')))
  write(tables/(prefix+'stages.csv'),rr);write(tables/(prefix+'work.csv'),whole)
def train_data():
 ar=[];ch=read('shards')
 for c in [*cfgs,'all']:
  for role0 in ['fit','dev','total']:
   a=[q for q in ch if (c=='all'or c==q['cfg'])and(role0=='total'or role0==q['role'])]
   ar.append(dict(cfg=c,role=role0,source=len(set(q['case'][:2]for q in a)),streams=len(a)//2,frames=sum(int(bvi[q['case']]['frames'])for q in a if q['bank']=='0'),events=sum(int(q['total'])for q in a),sf=sum(int(q['n'])for q in a if q['bank']=='0'),other=sum(int(q['n'])for q in a if q['bank']=='1'),kept=sum(int(q['n'])for q in a)))
 write(tables/'data.csv',ar)
if __name__=='__main__':train_data();cross();measure_work()
