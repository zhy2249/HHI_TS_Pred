from dataset import *
def inspect(i):
 x,o,l,w,d,p,I,ty,n=inp(i);u,e,j=coords(l)
 ep=np.load(data/f'epq{i}.npy')
 cap={};tally=np.zeros(len(l));emit=np.zeros((len(l),6));r0=[];hs=[]
 for t,v,c in visits(i):
  t0,fr,w0,h0,L,K,outer,negative,X,Y,beg,count,lam,weight=t
  k=int(t0);tally[k]+=weight
  assert p[k]==fr and l[k]==L and np.sign(o[e[k]])==1-2*negative
  if outer:assert ep[k,1]>0 and ep[k,2]%2==negative
  tri=v[:,1];sym=tri%2 ^ (tri>>1)
  for pool,live in [('B',v[:,0]==1),('D',v[:,0]>0)]:
   ii=np.flatnonzero(live);a=ii[c[ii].argmin()];f=c-c[a];set0=ii[(v[ii,9]<L)]
   flag=outer and v[a,9]<L
   other=np.sort(f[ii])
   mask=sym!=sym[a]
   low=f[mask&live].min(initial=1e6)
   opt=min(other[1],2.)if len(other)>1 else 2.
   if pool=='D':emit[k]+=weight*np.array([1.,1-opt/2,1-min(2.,low)/2,ep[k,1]>0,(ep[k,1]>0)*(1-opt/2),outer*(1-opt/2)])
   symq=sym[set0];z=f[set0];possible=[symq,tri[set0]%2,tri[set0]>>1,symq^(v[set0,4]%2)]
   arr=[z[(a0==int(negative))].min(initial=1e6)for a0 in possible]
   minimum=z.min();rr=[z[symq==b].min(initial=1e6)for b in [0,1]]
   r0.append([int(pool=='D'),k,fr,weight,L,K,outer,float(flag),minimum,*arr,*rr])
 assert np.allclose(tally,1)
 r=np.array(r0);frame,hits,s=e,p,l
 res=[]
 for a in ['B','D']:
  g=r[r[:,0]==(a=='D')];wt=g[:,3]
  for cut in [0,16,32,64,128,256]:
   mask=(g[:,4]>=cut)&(g[:,6]==1)
   def avg0(k):return pct(i,wt@(mask*k))
   t=dict(i=i,pool=a,L=cut,exposure=avg0(1),oldHeld=avg0(g[:,8]),two=avg0(np.maximum(0.,1-np.minimum(1e6,g[:,-2:].mean(1)))),low=avg0((g[:,-2:].mean(1)<1)),Kactive=avg0(g[:,5]>=5))
   for b,n0 in enumerate(('xor','a','b','K')):
    m=g[:,9+b];t[n0+'_unknown']=avg0(m>=1e5)
    t[n0+'_charge']=avg0(np.where(m<1e5,m,0))
    t[n0+'_optim']=avg0(np.maximum(1-m,0))
   res.append(t)
 return res,dict(i=i,case=row(i)['case'],n=len(l),first=int(sum(p==0)),all=pct(i,len(l)),**{tag:pct(i,x.sum())for tag,x in zip('head free xor raw rawFree outerFree'.split(),emit.T)})
if __name__=='__main__':
 import sys
 with ProcessPoolExecutor(3)as ex:ans=list(ex.map(inspect,range(6)if 'final'in sys.argv else range(4)))
 r=sum([x[0]for x in ans],[]);ca=[x[1]for x in ans]
 write('entrance',r);write('ceiling',ca)
 for a in ['B','D']:
  for l in [0,16,32,64,128,256]:
   print(a,l,np.round(np.mean([[v[k]for k in ['exposure','two','xor_unknown','xor_charge','xor_optim']]for v in r if v['pool']==a and v['L']==l],0),5))
 for q in ca:print(q['i'],np.round(list(q.values())[4:],4))
