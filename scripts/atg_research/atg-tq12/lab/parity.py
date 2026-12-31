"""Price a constrained sign class with unchanged support and amplitude, fixed probabilities."""
from base import *
def stats(i):
 t,ac=old(i);v=np.unpackbits(np.load(data/f's{i}.npz')['pred'])[:len(ac)].astype(bool)
 tu=np.repeat(np.arange(len(t)),t[:,-1]);fr,w,h,l,QP,I,bT,mt,nt,sc,sh,n=t.T
 j,ix,s,A,db,df,sg=ac.T;D=np.ldexp(sc.astype(float),-sh)
 W=w.astype(float)*h/1024/(.57*2.**((QP+.25)/3))
 # D of negating a signed coordinate when the projection is y+e.
 c=4*W[tu]*A*(A.astype(float)+db);post=4*W[tu]*A*(A.astype(float)+df)
 a=np.where(~v)[0];bits=(sg[a]<0).astype(int)
 # same-sign fallback floor: old independent all sign choices in this metric
 flip=c[a]<0;original=bits^flip
 out0=[]
 for tag,ok in [('all',~v),('phase1',(~v)&(ix==1)),('unit',(~v)&(ix<=2)),('outer',(~v)&(j>=16)),('dct',(~v)&(mt[tu]==0)&(nt[tu]==0))]:
  act=np.where(ok)[0];mask=c[act]<0
  if len(act)==0:continue
  k=tu[act];nextsign=(sg[act]<0)^mask;loc=np.r_[0,np.where(np.diff(k)!=0)[0]+1];rank=np.arange(len(k))-loc[np.cumsum(np.r_[1,np.diff(k)!=0])-1]
  for width in [4,8,16,32,64,128,1024]:
   # non-overlapping groups, ignore incomplete tails
   if width==1024:
    idx=loc
   else:
    cnt=np.diff(np.r_[loc,len(k)]);idx=np.where((rank%width==0)&(rank+width<=np.repeat(cnt,cnt)))[0]
   if len(idx)==0: continue
   if width!=1024:
    slots=idx[:,None]+np.arange(width)
    choose=slots[np.arange(len(idx)),np.argmin(abs(c[act[slots]]),1)]
    odd=nextsign[slots].sum(1)%2
    ids1=k[choose]
   else:
    hits=np.minimum.reduceat(abs(c[act]),idx)
    cost0=abs(c[act]);G=np.cumsum(np.r_[1,np.diff(k)!=0])-1
    choose=np.minimum.reduceat(np.where(cost0==hits[G],np.arange(len(k)),len(k)),idx)
    odd=np.add.reduceat(nextsign.astype(int),idx)%2;ids1=k[choose]
   F=act[choose];diff=abs(c[F]);nextcost=post[F]*(1.-2*mask[choose])
   gain=1-odd*diff;rev=1-odd*nextcost
   def pct(y):return rate(i,np.sum(y))
   out0.append(dict(i=i,tag=tag,width=width,count=len(idx),flips=odd.sum(),perfect=rate(i,len(idx)),paid=pct(gain),retest=pct(rev),optimistic=pct(np.maximum(0,gain)),iid=pct(1-.5*diff),short=np.mean(diff<2),med=np.median(diff),first=pct(gain[fr[ids1]==0])))
 return out0,dict(i=i,tu=len(t),levels=len(v),ep=len(a),unstable=int(flip.sum()),sign=rate(i,len(a)),slack=rate(i,int(np.sum(abs(c[a])<2))),free=rate(i,-np.minimum(0,c[a]).sum()),med=np.median(abs(c[a])),max_nonempty=rate(i,len(np.unique(tu[a]))))
if __name__=='__main__':
 import sys
 ii=ids()if 'frozen'in sys.argv else ids('learn','select')
 with ProcessPoolExecutor(4)as ex:r=list(ex.map(stats,ii))
 xx=sum([a for a,b in r],[]);write('signbudget',[b for a,b in r]);write('parity',xx)
 for tag in ['learn','select']:
  for z in ['all','phase1','unit','outer']:
   print(tag,z)
   for w in [8,16,32,64,1024]:
    y=[q for q in xx if q['tag']==z and q['width']==w and q['i']in ids(tag)]
    if y:print(w,np.round([sum(a[d]for a in y)/len(ids(tag))for d in ['perfect','paid','retest','optimistic','iid']],4))
