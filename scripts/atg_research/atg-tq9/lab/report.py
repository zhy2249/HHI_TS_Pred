from run import *
from concurrent.futures import ProcessPoolExecutor
D0=dict(style=1)
RULE=dict(style=2,bias=.25,near=1.75,variant=9)
ENTRY=(0,-128)
A=dict(**RULE,launch=ENTRY)
MAIN=dict(**A,par=(32,-64))
def replace(d,**args):return {**d,**args}
def modes():
 return dict(current=D0,end=replace(D0,variant=9),gen=RULE,grid=dict(par=(32,-64),style=1,launch=ENTRY),inner=replace(MAIN,launch=()),launch=A,B=MAIN,I=replace(MAIN,par=(64,-32)),H=replace(MAIN,par=(64,-96)),
   remap=replace(MAIN,variant=4,alt='021320310213'),silent=replace(MAIN,variant=4,alt='02131320'),
   near=replace(MAIN,near=1.5),bias=replace(MAIN,bias=0),full=replace(MAIN,style=0))
def run(i):
 b=Batch(i);base=b.info;scale=100/b.B;pr=lambda v:float(np.sum(v)*scale)
 a=b.solve(rate='occ',**D0);assert np.array_equal(b.occ[:80],b.occ[160:240])
 o,m,s,y=b.solve(rate='occ',**MAIN,trace=True)
 oo,m0,s0,y0=b.solve(rate='occ',**D0,trace=True);assert np.allclose(a,oo)
 orig,mx,sx,yx=b.solve(rate='occ',style=3,trace=True)
 vals=modes();v={key:b.solve(rate='occ',**q)for key,q in vals.items()}
 assert np.allclose(v['end'][:,0],a[:,0])and np.allclose(v['silent'][:,0],o[:,0])
 cost=[dict(**base,**{key:b.gain(a,t)for key,t in v.items()},interaction=b.gain(a,o)-b.gain(a,v['gen'])-b.gain(a,v['grid']))]
 diff=a[:,0]-o[:,0];dr=a[:,1]-o[:,1];D=diff-dr
 occmask=(m0>0)!=(m>0);relab=m0!=m;nz=m>0
 altered=np.add.reduceat(relab.astype('i4'),b.e-b.l)>0;gate=b.p==0
 lock=b.solve(rate='occ',**replace(MAIN,style=3))
 assert np.allclose(orig[:,1],lock[:,1])
 f=b.gain(orig,lock)
 def delta_fixed(path,s,y):
  yy=center(path,s,b.d[b.u],table(MAIN['par']))
  yy[b.e]=center(path[b.e],s[b.e],b.d,table(ENTRY))
  return pr(b.w[b.u]*((abs(b.x)-y)**2-(abs(b.x)-yy)**2))
 fixed=delta_fixed(m0,s0,y0);assert abs(delta_fixed(mx,sx,yx)-f)<1e-6
 flag=24 if base['cfg']=='LB'else 48
 primary=[dict(**base,tu=len(a),slots=len(m),delta_bits=round(sum(diff),7),gain=pr(diff),rate=pr(dr),dist=pr(D),paid=pr(diff)-flag*scale,flag=flag,first=pr(diff[gate]),rest=pr(diff[~gate]),intra=pr(diff[b.I>0]),inter=pr(diff[b.I==0]),positive=pr(diff[diff>0]),negative=pr(diff[diff<0]),tuswitch=int(altered.sum()),slotswitch=int(relab.sum()),nzswitch=int(occmask.sum()),locked=f,oldfixed=fixed,research=pr(diff)-fixed,actual_rescore_gap=b.gain(orig,a),A=b.gain(a,v['launch']),Apaid=b.gain(a,v['launch'])-flag*scale)]
 sens=[]
 for p,r,trust,style in [('occ',1.,0.,1),('r',1.,0.,1),('flat',1.,0.,1),('smooth',1.,0.,1),('conditional',1.,0.,1),('occ',.75,0.,1),('occ',1.25,0.,1),('occ',1.,.5,1),('occ',1.,2.,1),('occ',1.,0.,0),('occ',1.,0.,4),('occ',1.,0.,3),('occ',1.,0.,6)]:
  opts=dict(rate=p,rho=r,trust=trust)
  g=b.solve(style=style,**opts)
  scores=[]
  for new in [MAIN,A]:
   res=b.solve(**replace(new,style=2 if style==1 else style),**opts);scores.append(b.gain(g,res))
  sens.append(dict(i=i,price=p,rho=r,trust=trust,style=style,B=scores[0],A=scores[1]))
 u=abs(b.x)*b.q[b.u];j=np.arange(len(u))-(b.e-b.l)[b.u]
 def ops(a):
  near=(u<a);p=near.sum();t=len(m)-p
  return int(2*p+4*t),int(8*p+12*t),int(p+2*t)
 v0=ops(1.5);v1=ops(1.75);nums=abs(b.o)
 opslog=[dict(i=i,oldcalc=v0[0],newcalc=v1[0],oldext=v0[1],newext=v1[1],oldseed=v0[2],newseed=v1[2],pos=len(m),changed=int(((u<1.75)&(u>=1.5)).sum()),dc=int((b.l>0).sum()),one=int((b.l==0).sum()),originalnz=int((nums>0).sum()),units=int((nums==1).sum()),firstunit=int((nums[b.e]==1).sum()),firstnonzero=int((b.e>=0).sum()),offsign=int(((b.x*b.o)<0).sum()))]
 return [primary,cost,sens,opslog]
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f: z=list(f.map(run,range(32)))
 for k,y in zip(['points','effects','sensitivity','budget'],zip(*z)):write(k,sum(y,[]))
 for g in [ids('learn'),ids('select'),ids('eval')[:-1],ids('eval')[-1:],ids('core','extra')]:
  print(np.round([[np.mean([z[i][0][0][t]for i in g])for t in ['gain','rate','dist','paid','locked','oldfixed','research','actual_rescore_gap','A']]],5))
