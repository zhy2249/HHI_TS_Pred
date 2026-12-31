from meter import *
from measure import important
pub=root/'release';pub.mkdir(exist_ok=True)
report=root/'report';report.mkdir(exist_ok=True)
stage=pub if (tables/'clock_summary.csv').exists()else report
cn={6:'合并模式与候选索引',4:'末非零系数位置',2:'跳过标志',5:'变换系数幅值',3:'残差存在性'}
branches[3][2]='分量条件关联'
branch_en={6:['Merge flag','Merge index','Advanced merge syntax','Reference motion field','Merge syntax path'],4:['Neighbour frequency coverage','Spectral direction','Coordinate dependence','Transform geometry','Prefix and suffix progress'],2:['Spatial skip correlation','Coding tree path','Motion consistency','Reference differences'],5:['Local sparsity','Neighbour level statistics','Scan progress','Threshold history','Probability and error feedback'],3:['Spatial residual activity','Neighbour frequency','Cross-component conditioning','Coding path']}
def get(n):return table(n)
sums=by(get('summary'),'group','cfg','mask','base')
cmps=by(get('direct'),'group','cfg','mask','legacy')
ef=by(get('effects'),'group','cfg','mask')
res=by(get('resources'),'group','cfg','mask')
syms=by(get('symbols'),'group','cfg','mask','kind')
pop=by(get('training'),'group','cfg','kind')
def partial(n):return sum([get(n+str(g))for g in order if (tables/f'{n}{g}.csv').exists()],[])
clockset=partial('clock_summary');time0=by(clockset,'group','cfg','mask')
def core(g,c,m,j=0):return sums[str(g),c,str(m),str(j)]
def change(g,c,m,j=0):return float(core(g,c,m,j)['bd_611_pct'])
def amount(g,m):return int(res[str(g),'LB',str(m)]['model_B'])
def impacts(g,c,m):return ef[str(g),c,str(m)]
def timing(g,c,m,col='ratio'):
 r=time0.get((str(g),c,str(m)))
 if not r:return None
 return float(r[col])
def tshow(r):return '—' if r==None else f'{r:.2f}%'
def ms(g,m,key='ratio'):return [tshow(timing(g,c,m,key)) for c in cfs]
def earnings(g,m,j=0):return [fmt(change(g,c,m,j))for c in cfs]
def win(g,m):return [core(g,c,m)['wins']for c in cfs]
def delta(g,m):return [fmt(impacts(g,c,m)['last_in'])for c in cfs]
def rel(g,c,m,j):
 if timing(g,c,m) and timing(g,c,j):return 100*timing(g,c,m)/timing(g,c,j)
def best(g,c):return min(range(1,mx(g)+1),key=lambda i:change(g,c,i))
def legacy(g,c,num):return cmps[str(g),c,str(mx(g)),str(num)]
def label(g,m):
 if m in bits(g):return branches[g][m.bit_length()-1]
 if m==32:return '公共条件对照'
 if m==33:return '仅根标志'
 if m==34:return '四项含根标志'
 if m==mx(g):return '本项全开'
 return '＋'.join(branches[g][j] for j in range(len(letters[g]))if m>>j&1)
def old(g,c,which):return float(legacy(g,c,which)['existing'])
def depends(g,m):
 if m==32:return '仅公共条件'
 if g==6:
  return '参考运动场' if m&8 else '无新增参考'
 if g==2:
  return {0:'无新增参考',4:'参考运动场',8:'参考像素',12:'像素及运动场'}[m&12]
 if g==4:return '邻块末位置' if m&3 else '当前块'
 if g==3:return '邻域结构' if (m&3) else '当前块'
 if g==5:return '在线误差' if m&16 else '阈值历史' if m&8 else '当前系数邻域'
def all_order(g):return sorted(masks(g),key=lambda n:(n>31,n.bit_count(),n))
def short(g):return {6:[7,24,23,31],4:[3,7,15,31],2:[3,7,15],5:[3,7,22,31],3:[3,11,15,33,34]}[g]
def nameSet(g):return '  ·  '.join(letters[g][i]+' '+s for i,s in enumerate(branches[g]))
def pack(r):return f'{int(r):,}'
def md(h,v):
 assert all(len(a)==len(h)for a in v)
 return '\n'.join('| '+' | '.join(map(str,w))+' |'for w in [h,['---']+['---:']*(len(h)-1),*v])
def row(g,m):
 rv,lt=[core(g,c,m)for c in cfs]
 return dict(task=g,mask=m,name=name(g,m),label=label(g,m),branch=f'N{g}.{m.bit_length()}'if m in bits(g) else'',identity=f'{identity(g,m):04X}',symbol=tag(g,m),storage=amount(g,m),dependency=depends(g,m),rounds=4 if m in important(g)else 2,LB=change(g,'LB',m),RA=change(g,'RA',m),LB_time=timing(g,'LB',m),RA_time=timing(g,'RA',m),LB_wins=rv['wins'],RA_wins=lt['wins'])
def plain():
 ans=[row(g,m)for g in order for m in all_order(g)]
 if stage==pub:write(tables/'overview.csv',ans)
 return ans
if __name__=='__main__':
 for g in order:print(g,len(masks(g)),name(g,mx(g)),earnings(g,mx(g)),ms(g,mx(g)),amount(g,mx(g)))
 print('training kept',sum(int(v['fit']) for v in get('training')if v['cfg']=='all'and v['kind']=='-1'))
 print('denom',sum(int(v['cap768']) for v in get('training')if v['cfg']=='all' and v['kind']=='-1'))
