from scope6 import *
import math
def summary(p='',a=''):
 rows0=read(p+'points')
 modes=list(dict.fromkeys(int(t['mode'])for t in rows0 if int(t['mode'])))
 data=ix(read(p+'summary'),'cfg','candidate','reference')
 def score(c,i,j=0):return 0. if i==j else float(data[c,name(i),name(j)]['bd_611_pct'])
 def wins(c,i,j=0):return int(data[c,name(i),name(j)]['wins'])if i!=j else 0
 def both(c,i,j):
  t=data[c,name(i),name(j)]
  return {k:t[k]for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','seq1','bd1','seq2','bd2','wins','worst']}
 live=(tables/'timing.csv').exists()and p!='hold_'
 tm=ix(read('timing'),'cfg','mode')if live else{}
 def clk(c,i,f='ratio'):return float(tm[c,str(i)][f])if live else''
 def rel(c,i,j):return clk(c,i)/clk(c,j)*100 if live else''
 def base(c,i):return dict(cfg=c,mode=i,method=name(i),mask=mask(i),width=width(i))
 def head(c,i,j):return dict(**base(c,i),ref=j,reference=name(j),**both(c,i,j),time=clk(c,i),control_time=clk(c,j),time_ratio=rel(c,i,j))
 display=[];inc=[];single=[];con=[];effects=[];twos=[];high=[]
 comparisons=[(23,19,'有结构图，无纹理运动'),(27,19,'无图，有纹理运动'),(31,19,'两项合用'),(31,23,'有结构后加纹理运动'),(31,27,'有纹理运动后加结构'),(35,27,'已有纹理运动后加四位图'),(38,27,'已有纹理运动后加二位图'),(35,31,'完整八位改四位'),(38,31,'完整八位改二位'),(27,31,'完整八位取消图'),(38,35,'完整四位改二位'),(34,23,'仅结构八位改四位'),(37,23,'仅结构八位改二位'),(19,23,'仅结构八位取消图'),(34,19,'非时域加四位结构'),(37,19,'非时域加二位结构'),(33,4,'结构单开八位改四位'),(36,4,'结构单开八位改二位'),(35,34,'四位结构再加纹理运动'),(38,37,'二位结构再加纹理运动'),(23,27,'结构对纹理运动'),(4,8,'结构与纹理各自独立')]
 for c in cfgs:
  for i in modes:
   r=base(c,i)
   display.append(dict(**r,**both(c,i,0),vs_full=score(c,i,31),vs_local=score(c,i,19),vs_T=score(c,i,27),vs_R=score(c,i,23),time=clk(c,i),vs_V5_time=clk(c,i,'vs_v5'),peak=clk(c,i,'peak')))
  for i,j,desc in comparisons:
   if i in modes and j in modes:con.append(dict(change=desc,**head(c,i,j)))
  if p=='hold_':continue
  for b in switches:
   z=31-b;v=sym(b)
   for offset in [0,100]:
    if z+offset not in modes:continue
    i=b+offset;j=z+offset
    single.append(dict(cfg=c,source=v,teacher='independent'if offset else'common',solo=i,without=j,bd_single=score(c,i),vs_none=score(c,i,32),bd_without=score(c,j),drop=score(c,j,31),add_last=score(c,31,j),points_lost=wins(c,31,j),single_time=clk(c,i),without_time=clk(c,j),drop_time=rel(c,j,31),vs_common=score(c,i,b)))
   values=[];dists=[]
   for h in range(32):
    if b&h:continue
    i=h+b;j=num(h)
    u=head(c,i,j)
    w=1/(5*math.comb(4,h.bit_count()))
    contr=w*(score(c,i)-score(c,j))
    inc.append(dict(**u,add=v,before=sym(h),count=h.bit_count(),weight=w,share_pp=contr))
    values.append(score(c,i,j));dists.append(contr)
   effects.append(dict(cfg=c,source=v,standalone=score(c,b),first=score(c,b,32),last=score(c,31,z),drop=score(c,z,31),shapley_pp=sum(dists),better=sum(v<0 for v in values),median=stats.median(values),best=min(values),worst=max(values)))
  assert abs(sum(t['shapley_pp']for t in effects if t['cfg']==c)-score(c,31)+score(c,32))<1e-8
  for x,y in itertools.combinations(switches,2):
   val=[]
   for j in range(32):
    if j&(x|y):continue
    t0=score(c,num(j));a0=score(c,j+x);b0=score(c,j+y);d0=score(c,j+x+y)
    term=d0-a0-b0+t0
    twos.append(dict(cfg=c,pair=sym(x+y),background=sym(j),start=t0,a=a0,b=b0,both=d0,first_after_second=score(c,j+x+y,j+y),second_after_first=score(c,j+x+y,j+x),interaction_pp=term))
    val.append(term)
   high.append(dict(cfg=c,pair=sym(x+y),mean_pp=stats.mean(val),min_pp=min(val),max_pp=max(val),positive=sum(v>0 for v in val)))
 for k,v in [('display',display),('contrasts',con),('margins',inc),('branches',single),('effects',effects),('pairs',twos),('interaction',high)]:
  if v:write(tables/(a+k+'.csv'),v)
def joined():
 out=[];om=[]
 for c in cfgs:
  p=ix(read('summary'),'cfg','candidate','reference')
  h=ix(read('hold_summary'),'cfg','candidate','reference')
  all0=read('curves')+read('hold_curves')
  for (cfg,cand,ref),v in h.items():
   if cfg!=c:continue
   k=cfg,cand,ref
   v0=p[k];a=[t for t in all0 if(t['cfg'],t['candidate'],t['reference'])==k]
   assert len(a)==4 and len(set(q['title']for q in a))==4
   z=dict(cfg=c,candidate=cand,reference=ref)
   for t in a:
    slack=[float(x['bd_611_pct'])for x in a if x!=t]
    om.append(dict(**z,removed=t['title'],bd_611_pct=stats.mean(slack)))
   out.append(dict(**z,main=v0['bd_611_pct'],hold=v['bd_611_pct'],**{j:stats.mean(float(q[j])for q in a)for j in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']},wins=sum(int(t['wins'])for t in a),low=min(t['bd_611_pct']for t in om[-4:]),high=max(t['bd_611_pct']for t in om[-4:])))
 write(tables/'combined.csv',out);write(tables/'omit.csv',om)
if __name__=='__main__':
 if 'early'in sys.argv:summary('phase_','early_');summary('hold_','hold_')
 else:summary();summary('hold_','hold_');joined()

