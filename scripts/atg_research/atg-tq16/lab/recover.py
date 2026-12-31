from compare import *
# A partition of the available transforms conditioned on the terminal syndrome
def loss(v,t,b,code):
 u=v[:,:,7];s=np.arange(4)[None,:]
 tail=np.where((u<=6)&(b==1),0,np.where((u>32)&(b==1)&(t>=2),3,2))
 if code=='coded':return np.zeros_like(tail)
 if code=='none':return -tail
 tag=t%4
 if code[0]=='s':
  mask=(s==tag)if t<4 else ((s&1)==(t&1))
  rem=np.where((u>32)&(b==1),1,0)
  good=mask|(tail==0)
 else:
  axis=int(code[-1]);a=[s%2,s//2,(s%2)^(s//2)][axis]
  ok=a==([tag%2,tag//2,(tag%2)^(tag//2)][axis])
  if t>=4:ok=a==t-4
  good=ok|(tail==0)
  rem=np.where((u>32)&(b==1),np.where(t<4,2,1),1)
 return np.where(good,np.where(tail==0,0,rem-tail),1.e16)
def calc(i,rule,tag,b,alts=None):
 result=[]
 B=get(tag)if tag!='anchor'else None
 for s in observations(i,b):
  a=s[0];_,h,w=s[1].shape;vs=[]
  for t in range(6 if b else 4):
   p=operands(h,w,B,t,b) if B is not None else oldpair(t,w,h)
   if alts:p=alts(h,w,t)
   v=feature(s,p,code=rule)
   z0=vectors(v,chargeflag(a,v,b,t),t)
   vs.append(np.stack([alter(z0,loss(v,t,b,c))for c in ['coded','s','pair0','pair1','pair2','none']],axis=1))
  result.append(np.stack(vs,2))
 return np.concatenate(result)
def fast(i,rule,tag='anchor',b=0,save=False):
 r=baseline(i,b);names=['coded','s','pair0','pair1','pair2','none']
 y=calc(i,rule,tag,b);d=r['d'];rel=[]
 for j,mode in enumerate(names):
  q=select(d,pick(y[:,j]));v=output(i,b,r,q,tag,f'{rule}{mode}')
  rel.append(v)
 return rel
def loop(i):return sum([fast(i,rule)for rule in [1,2,3,4]],[])
if __name__=='__main__':
 with ProcessPoolExecutor(6)as ex:z=sum(ex.map(loop,ids('learn')+ids('select')),[])
 write('phase',z);y=agg(z,'phase_mean')
 for x in y:
  if x['rule'][-1] in 'ds0':print(x['split'],x['rule'],np.round([x[k]for k in ['raw','local','post','coef','alt','rate','dist']],5))
