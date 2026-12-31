from core import *
ab=p/'e10-ma1';s2=p/'e10-st2';s1=p/'e10-st1';n1=p/'e10-n1'
order=[6,4,2,5,3]
cm=proj/'source/Lib/CommonLib'
qty={6:3,4:3,2:1,5:4,3:4}
letters={6:'FIAMP',4:'FOCTP',2:'SPMV',5:'SLPGA',3:'SFCP'}
titles={6:'合并模式与索引',4:'末非零系数位置',2:'跳过标志',5:'系数幅值',3:'残差存在性'}
branches={6:['合并标志','合并索引','高级合并','参考运动场','合并路径'],4:['邻域频率覆盖','频域方向','二维坐标关联','变换结构条件','前后缀进度'],2:['空间跳过相关性','划分路径','运动一致性','参考信号差异'],5:['局部稀疏度','局部幅值','扫描进度','多级阈值历史','概率与误差校准'],3:['空间残差活动','邻块频域','分量条件关联','编码路径']}
targets={6:['合并标志','合并索引','高级合并'],4:['X 前缀','Y 前缀','次前缀与后缀'],2:['跳过标志'],5:['gt1','gt2','gt3','gt4～gt7'],3:['亮度 CBF','色度 CBF','联合色度标志','根 CBF']}
def mx(g):return (1<<len(letters[g]))-1
def masks(g):return list(range(1,mx(g)+1))+[32]+([33,34]if g==3 else[])
def name(g,k):
 if k==32:return 'B'
 if k==33:return 'Root'
 if k==34:return 'SFCP+Root'
 return ''.join(x for j,x in enumerate(letters[g]) if k>>j&1)or'Current'
def tag(g,k):return 100*g+k if k else 0
def profile(g,k):return f'N{g}.'+name(g,k)
def identity(g,k):return 0x7000+tag(g,k) if k else 0
def eligible(g,k,f):
 if g==6 and not(k&((1<<f)|8|16|32)):return False
 if g==3 and f==3 and k!=15:return False
 return f<qty[g]
def refslot(g,k,f):
 if g==3 and f==3:return 15 if k in (33,34)else 0
 if k==33:return 0
 return 15 if k==34 else k
def by(a,*keys):
 out={tuple(q[j]for j in keys):q for q in a};assert len(out)==len(a);return out
cases=rd(meta/'inputs.json');cat={q['case']:q for q in rows(meta/'catalog.csv')}
def writebank(groups):
 rules=[];banks=[(0,0)]*(633*4);audit=[];fields=[];ident={};plan=[]
 for g in groups:
  for m in masks(g):
   plan.append(dict(group=g,mask=m,method=name(g,m),code=tag(g,m),identity=hex(identity(g,m)),standalone=bool(m<=mx(g)and m.bit_count()==1)))
   if m>32:continue
   for k in range(qty[g]):
    if not eligible(g,m,k):continue
    f=root/'models'/f'{g}_{m}_{k}.txt'
    ident[f.name]=sha(f)
    lines=f.read_text().splitlines()
    n,count=map(int,lines[0].split());a=[tuple(map(int,l.split()))for l in lines[1:]]
    assert count==len(a)
    uses=cc.Counter()
    def walk(i,depth):
     assert depth<=(3 if g==5 else 4)
     t,j,v=a[i];assert max(t,j,v)<256
     if j==255:
      assert 32<=v<=224
      return i+1
     key=j&127;col=(key-2)//12 if key>=2 else -1
     assert 0<=key<62 and (col<0 or (m>>col)&1)
     if g==6 and 0<=col<3:assert col==k
     uses[key]+=1
     mid=walk(i+1,depth+1);assert mid==i+v
     return walk(mid,depth+1)
    j=0
    for _ in range(n):
     end=walk(j+1,0);assert end==j+a[j][2];j=end
    assert count==j
    banks[4*tag(g,m)+k]=(len(rules),n);rules+=a
    audit.append(dict(group=g,mask=m,method=name(g,m),kind=k,target=targets[g][k],nodes=count,bytes=count*3,trees=n,conditions=sum(uses.values()),fields=len(uses)))
    for key,c in sorted(uses.items()):fields.append(dict(group=g,mask=m,kind=k,feature=key,source=0 if key<2 else 1<<((key-2)//12),count=c))
 text='// NX-R1. All masks fitted independently on the archived BVI-DVC fit set.\n'
 for t,nm,data in [('Bank','entries',banks),('Branch','nodes',rules)]:
  text+='static constexpr '+t+' '+nm+'[]={\n'+'\n'.join(''.join('{'+','.join(map(str,s))+'},' for s in data[i:i+12])for i in range(0,len(data),12))+'\n};\n'
 put(cm/'NXForest.inl',text);put(cm/'NXTables.inl','#include "NXScore.h"\n')
 if len(groups)==5:
  write(tables/'banks.csv',audit);write(tables/'fields.csv',fields);write(tables/'catalog_models.csv',plan)
  put(meta/'freeze.json',dict(sources=sha(tables/'bvi_sources.csv'),train=sha(lab/'fit.cpp'),binary=sha(root/'bin/fit'),models=ident,bank=sha(cm/'NXForest.inl'),engine=sha(cm/'NXEngine.inl')))
 log('model',groups,len(rules),len(ident),sha(cm/'NXForest.inl'))
if __name__=='__main__':writebank(order)
