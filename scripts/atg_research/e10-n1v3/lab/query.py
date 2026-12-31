from params import *
import math
release=root/'release';report=root/'report';report.mkdir(exist_ok=True)
live=(tables/'timing.csv').exists()
out=release if live else report
summ=ix(read('summary'),'cfg','candidate','reference')
tm=ix(read('timing'),'cfg','method')if live else {}
dep=ix(read('resources'),'cfg','method')
bank={x['method']:x for x in read('catalog_models')}
eff=ix(read('effects'),'cfg','method')
bits=[1,2,4,8,16];join=[1,3,5,7,15,23,31]
def bd(c,key,b='Current',field='bd_611_pct'):return float(summ[c,key,b][field])
def e(v,m):return v+'_'+name(m)
def value(c,v,m,b=0):return bd(c,e(v,m),e(v,b)if b else'Current')
def clock(c,k,col='ratio'):return float(tm[c,k][col])if(c,k)in tm else None
def pct(a,n=4):
 if a is None:return '—'
 return ('{:+.'+str(n)+'f}%').format(float(a)).replace('-','−')
def tshow(x):return '—'if x==None else f'{float(x):.2f}%'
def times(k,col='ratio'):return [tshow(clock(c,k,col))for c in cfgs]
def both(k,b='Current',col='bd_611_pct'):return [pct(bd(c,k,b,col))for c in cfgs]
def amount(x):return f'{int(x):,}'
def md(h,v):
 assert all(len(r)==len(h)for r in v)
 return '\n'.join('| '+' | '.join(map(str,r))+' |'for r in [h,['---']+['---:']*(len(h)-1),*v])
def labels(k):
 if k in ('H_B','L_B'):return '公共条件'
 return e(k[0],int(bank[k]['mask'])).split('_')[1]
def tableau():
 rows1=[];bl=[]
 for i in range(1,65):
  k=prof(i);m=mask(i)
  for c in cfgs:
   t=summ[c,k,'Current']
   data=dict(cfg=c,mode=i,method=k,branch=name(m),weight=bank[k]['fixed_B'],**{f:t[f]for f in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','BQMall','Johnny','wins','header_free']})
   rows1.append(dict(**data,ratio=clock(c,k),peak=clock(c,k,'peak'),vs_prev=bd(c,k,'old_'+name(m)),vs_B=bd(c,k,prof(num(k[0],32)))if m!=32 else'',partial=bd(c,k,prof(num(k[0],31)))if m<31 else''))
 for c in cfgs:
  for v in variants:
   for k in [3,5,7,9,10,11,12,13,14,15,23,31]:
    q=e(v,k);out0=bd(c,q)
    bl.append(dict(cfg=c,variant=v,method=q,vs_current=out0,vs_old_all=bd(c,q,'old_SPRVJ')if k==31 else'',vs_same_prior=bd(c,q,'old_'+name(k)),vs_original=bd(c,q,'R0_G3_N1')if k!=0 else'',vs_W1=bd(c,q,'R0_G2_N1')if k!=0 else'',vs_joint=bd(c,q,e(v,31))if k!=31 else 0,relative=100*out0/bd(c,e(v,31)),ratio=clock(c,q)))
 write(tables/'display.csv',rows1);write(tables/'focus.csv',bl)
def neighbours():
 if not live:return
 by=cc.defaultdict(list)
 for r in read('timings'):
  if r['round']=='W':continue
  by[r['case'],r['round']].append(r)
 values=cc.defaultdict(list)
 for (k,j),group in by.items():
  ordered=sorted(group,key=lambda x:int(x['ord']))
  for x,r in enumerate(ordered):
   if r['mode']=='0':continue
   lo=next(v for v in reversed(ordered[:x]) if v['mode']=='0')
   hi=next(v for v in ordered[x+1:] if v['mode']=='0')
   values[r['method'],k].append(float(r['cpu'])*2/(float(lo['cpu'])+float(hi['cpu'])))
 out0=[]
 for (c,m),v in tm.items():
  if m=='Current':continue
  ref={q['case']:float(q['ref'])for q in read('clock_points') if q['cfg']==c and q['method']==m}
  ratio=100*sum(t*stats.median(values[m,k])for k,t in ref.items())/sum(ref.values())
  out0.append(dict(cfg=c,method=m,main_pct=v['ratio'],nearby_pct=ratio,difference_pp=ratio-float(v['ratio'])))
 write(tables/'nearby.csv',out0)
if __name__=='__main__':tableau();neighbours()
