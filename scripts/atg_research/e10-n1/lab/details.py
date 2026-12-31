from extra import *
from pathlib import Path
ab=root.parent/'e10-ma1'
def tab(n):return rows(tables/(n+'.csv'))
dcfg=tuple(cfs)
a0=index(tab('summary'),'cfg','kind','candidate','reference')
s0=index(tab('symbols'),'cfg','mask','target')
r0=index(tab('resources'),'cfg','mask')
ran=index(tab('range'),'cfg','branch')
labels={1:'空间结构 S',2:'划分路径 P',4:'参考结构 R',8:'纹理与运动 V',16:'时空一致性 J',3:'空间＋路径',12:'参考结构＋纹理运动',11:'无参考标签的 SPV',15:'前四项 SPRV',31:'五项 SPRVJ',32:'公共对照 B'}
clocks=(tables/'clock_summary.csv').exists()
clockrefs=index(tab('clock_summary'),'cfg','mask') if clocks else {}
full_order=[1,2,4,8,16,3,5,6,9,10,12,17,18,20,24,7,11,13,14,19,21,22,25,26,28,15,23,27,29,30,31,32]
assert sorted(full_order)==list(range(1,33))
def prof(mask):return 'bvi'+str(mask)
def cell(cfg,i,v='bd_611_pct'):return a0[cfg,'single_or_joint',prof(i),'bvi0'][v]
def mainrate(cfg,i):return float(cell(cfg,i))
def ratio(cfg,i,k='ratio'):return float(clockrefs[cfg,str(i)][k])if clocks else None
def rfmt(q):return '—' if q is None else f'{q:.2f}%'
def nfields(m):return int(r0['LB',str(m)]['logical_B'])
def show(i):return [pct(mainrate(c,i))for c in cfs]
def times(i):return [rfmt(ratio(c,i))for c in cfs]
def result(c,t,i,j):return a0[c,t,prof(i),prof(j)]['bd_611_pct']
def tr(c,i):return a0[c,'train_transfer',prof(i),'prior'+str(i)]
def basefit(c,i):return a0[c,'prior_same_scope','prior'+str(i),'prior0']
def rel(c,i,j):
 if not clocks:return None
 return 100*ratio(c,i)/ratio(c,j)
def primary():
 return [[i,name(i),labels.get(i,'组合'),nfields(i),*[mainrate(c,i)for c in cfs],*[ratio(c,i)for c in cfs],*[int(cell(c,i,'wins'))for c in cfs]]for i in full_order]
def deps(i):
 return '空间与路径' if i==3 else '参考标签＋像素和运动' if i&16 or i&12==12 else '参考标签' if i&4 else '参考像素与运动' if i&8 else '无新增参考'
def extra_rows():
 for j in methods:
  for c in cfs:
   v=ran[c,name(j)]
   yield [name(j),c,v['solo'],v['last_in'],v['median'],v['best'],v['worst'],int(v['better']),int(v['both_better'])]
def fmtqr(x):return f'{float(x):.2f}'.replace('-','−')
def mdtable(h,ar):
 assert all(len(t)==len(h)for t in ar)
 return '\n'.join('| '+' | '.join(map(str,r))+' |'for r in [h,['---']+['---:']*(len(h)-1),*ar])
def pkgdir():
 f=root/'release';f.mkdir(exist_ok=True);return f
pub=pkgdir()
