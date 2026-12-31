from predict import *
from gen import root6
import feedback4 as hist
import loop as lp
lp.case=hist.info
ledger=codec.ledger
def lock():
 assert sha(F/'freeze.md')=='fa30e6c0e96899587141c24f31ebcd18e9238acd153958f0dd23af974baa01b2'
def shr(z):return np.sign(z)*((np.abs(z)+4)//8)
def pattern(z,k):
 h=z['h'];ix=z['i'];L=h[:,6];K=h[:,7];n=h[:,3]*h[:,4]
 v=f6(k);disp=v['j'];col=np.arange(len(ix))-v['start'][ix];p=h[ix,3]
 assert ((disp<13)==((col%p+col//p<5)&(disp<16))).all()
 for j in range(13):
    a=(disp==j);assert (col[a]%p[a]+4*(col[a]//p[a])==[0,4,1,8,5,2,12,9,6,3,13,10,7][j]).all()
 return L<4
def oracle(k):
 x=rawbank(k);z=f6(k);h=x['h'];B=x['i'];L=h[:,6];Q=z['q']
 sparse=pattern(x,k);low=sparse[B];e=x['target']-x['v'];v=x['v'];D=x['d'];N=h[:,3]*h[:,4];W=N*(np.log2(N)+1)
 wide=shr(x['b'].astype(np.int64));support=x['f5'];guide=x['r'];ind=x['v']+D
 s1=project(x,guide,'pow');s2=project(x,ind,'pow');sq=project(x,guide,'q8')
 alts={1:np.where(low,s1,wide),2:np.where(low,s2,wide),
       'S0':wide,'F5':support,'F3':x['f3'],'drop':np.where(low,0,wide),'exact':np.where(low,sq,wide),
       'prefix-only':np.where(low,support,wide),'axis-only':np.where(low,s1,support),'simple':np.where(low,project(x,guide*0,'pow'),wide)}
 dims=case(k);img=plane(k,wdir(k,0)/'rec.yuv');org=raw(k);assert np.array_equal(np.array(meta(k)['sse']),((img-org)**2).sum((1,2)))
 out=[];d=F/'shadow'/k;d.mkdir(exist_ok=True,parents=True)
 for tag,xp in alts.items():
    cp=np.clip(v+xp,0,1023)-v
    gain=cp*(2*e-cp);cost=np.bincount(B,x['w']*gain)
    hist0=np.bincount(h[:,0],cost)
    scan=np.zeros_like(img);cursor=0
    for (a,s)in word(k):
        p,u,y,w,r=a[:5];end=cursor+w*r
        scan[p,y:y+r,u:u+w]=cp[cursor:end].reshape(r,w);cursor=end
    assert cursor==len(cp)
    picture=img+scan;pre=((img-org)**2).sum((1,2));post=((picture-org)**2).sum((1,2))
    assert pre.sum()-post.sum()==gain.sum()
    yhash=hashlib.sha256(picture.astype('<i2').tobytes()).hexdigest()
    if tag in (1,2):synced(d/f'Y{tag}.i16',picture.astype('<i2').tobytes())
    out.append(dict(case=k,role='dev'if k in dev else'hold',arm='S'+str(tag) if type(tag)==int else tag,N=len(h),pixels=len(v),low=int(sparse.sum()),sparse_pixels=int(low.sum()),sparse_share=100*low.mean(),estimated_pair_weight_pct=100*W[sparse].sum()/W.sum(),SSE0=pre.sum(),SSE1=post.sum(),gain_pixels=int((gain>0).sum()),loss_pixels=int((gain<0).sum()),eq=cost.sum(),eq_bits=bits(k)*cost.sum()/100,den=bits(k),sparse_eq=cost[sparse].sum(),wide_eq=cost[~sparse].sum(),initial=hist0[0],following=hist0[1:].sum(),dY=np.mean(10*np.log10(pre/post)),yhash=yhash))
 data=[]
 for tag,r in [('S1',guide),('S2',ind)]:
    num,den,H,G,c=project(x,r,'pow',True)
    for it in range(len(h)):
        if not sparse[it]:continue
        n=N[it];ind0=z['start'][it];ind1=ind0+n;sl=slice(ind0,ind1)
        data.append(dict(key=k,unit=it,arm=tag,n=n,L=L[it],K=h[it,7],H=H[it],G=G[it],slope=c[it],maxnum=int(abs(num[sl]).max()),r_sum=int(r[sl].sum()),d_sum=int(D[sl].sum())))
 write(d/'moments.csv',data)
 if k in test:
    trial=t(k)
    assert len(trial['K'])==len(h)
 return out
def summarize():
 lock();rows=[]
 for k in dev+test:
    z=oracle(k);rows+=z;print(k,*['%s %.5f'%(q['arm'],q['eq'])for q in z[:6]],flush=True)
 write(F/'shadow.csv',rows)
 for label in ('dev','hold'):
    for a in dict.fromkeys(q['arm']for q in rows):
        z=[r for r in rows if r['role']==label and r['arm']==a]
        print(label,a,'%.6f'%st.mean(s['eq']for s in z),round(st.mean(s['sparse_share']for s in z),3),round(st.mean(s['dY']for s in z),6))
if __name__=='__main__':summarize()
