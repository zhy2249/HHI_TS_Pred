from short import *
def syndromes():
 # upper relaxation. Column [two DQ parity bits | two transmitted bits] repeats after six.
 ret=np.full((6,7,16),10000,'i4');ret[:,:,0]=0
 for a in range(6):
  for n in range(1,7):
   j=a+n-1;c=(1+j%2)+4*(1+j%3)
   ret[a,n]=np.minimum(ret[a,n-1],ret[a,n-1,np.arange(16)^c]+1)
 return ret
M=syndromes()
def run(i):
 z=np.load(data/f'real{i}.npz');mode,end,L,K,dnz,H,D,R,lo,hi=z['x'].astype('i8')
 q=z['u'];w=z['w'];n=z['n']
 refS,refH,I,idx,fr,U,oldK=q.T
 T=code(idx-5)
 o=np.repeat(np.arange(len(n)),n);off=n.cumsum()-n
 assert (mode[off]==0).all() and (H[off]==0).all()
 end[off]=refS
 assert np.all((H>0)|(end==refS[o]))
 length=np.minimum(6,np.where(H==0,0,hi-lo+1))
 assert np.all((H==0)|((H<=hi-lo+1)&(lo>=0)))
 J=D/z['lam'][o]+R/32768
 reach=np.zeros(len(o),int)
 for h in range(4):
  bit=end^refS[o]^((refH[o]^h)<<2)
  reach+=(M[lo%6,length,bit]<=H)<<h
 assert np.all(reach>0)
 exact=(reach&(reach-1))==0
 p=read(data/'inputs_q.csv')[i];fb=int(next(t['bits']for t in read(data/'short_frames.csv')if t['i']==str(i)and t['poc']=='0'))
 pc=lambda t:100*(w@t)/float(p['totalBits'])
 fp=lambda t:100*((w*(fr==0))@t)/fb
 out1=[]
 for label,cond in [('all',np.ones(len(J),bool)),('four',mode<=1)]:
  mn=lambda x:np.minimum.reduceat(np.where(cond,x,1e15),off)
  ref=mn(J)
  due=np.where(I[o],end^T[o],((T[o]&1)<<1)+(T[o]>>1))
  feasible=(reach&(1<<due))!=0
  same=jbest=cond&(abs(J-ref[o])<1e-9)
  for k in [7,12,16,24]:
   gate=K>=np.where(I[o],k,7)
   for ex in ['hard','soft','one']:
    max0=np.full(len(J),-1e12);min0=-max0
    for h in range(4):
     ok=(reach&(1<<h))!=0
     u=np.where(I[o],end^h,((h&1)*2+h//2))
     value=np.where(gate,change(u,T[o],'short' if ex=='soft'else ex),0.)
     max0=np.maximum(max0,np.where(ok,value,-1e12));min0=np.minimum(min0,np.where(ok,value,1e12))
    upper=ref-mn(J-max0);lower=ref-mn(J-min0)
    assert np.all(lower<=upper+1.e-6)
    cert=(upper>-1.e6);sure=(lower>-1.e6)
    ub=np.maximum(0,upper);lb=np.maximum(0,lower)
    out1.append(dict(i=i,pool=label,K=k,method=ex,entries=len(ref),yes=int(cert.sum()),proved=int(sure.sum()),equality=int(np.sum(cert&sure&(abs(upper-lower)<1.e-6))),anyGood=int(sum(upper>1e-8)),fixed=int(sum(gate&same&exact)),active=int(sum(same&gate)),possible=pc(ub),definite=pc(lb),firstPossible=fp(ub),firstDefinite=fp(lb),noFallbackUpper=pc(upper)if cert.all()else '',noFallbackLower=pc(lower)if sure.all()else '',positiveCostUpper=pc(np.where(cert,upper,0)),fixedGainUpper=pc(np.maximum(0,-mn(np.where(same,-max0,1e12)))),overlap=pc(np.maximum(0,upper)-np.maximum(0,-mn(np.where(same,-max0,1e12))))))
 return out1
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:r=sum(ex.map(run,range(6)),[])
 write('qbound',r)
 for m in ['hard','one','soft']:
  for k in [7,12,16,24]:
   t=[q for q in r if (q['pool'],q['K'],q['method'])==('all',k,m)]
   print(m,k,[sum(v[key] for v in t) for key in ['entries','yes','proved','equality']],np.round([np.mean([v[key]for v in t])for key in ['definite','possible','fixedGainUpper','overlap','positiveCostUpper','firstPossible']],4))
