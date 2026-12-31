from joint import *
import ctypes
engine=ctypes.CDLL(str(F8/'scalar.so')).score
engine.restype=None;engine.argtypes=[ctypes.c_int]*2+[ctypes.c_void_p]*4
def prepare_cost2(a,template='contrast'):
 N=len(a);bank=gridset(a)
 y=np.stack([a['y'+str(i)]for i in range(3)],1)
 f=dict(contrast='p',pair='b',detail='d')[template]
 v=np.stack([a[f+str(i)]for i in range(3)],1)
 if f=='b':v[a['paired']!=1]=0
 d={'p':1/32,'b':1/8,'d':1/4}[f]
 direction=np.clip(v*d,-.5,.5)
 x=y[:,None,:]-direction[:,None,:]*ACTIONS[None,:,0,None]
 co=np.cos(ACTIONS[:,1]*np.pi/8);si=np.sin(ACTIONS[:,1]*np.pi/8)
 x[:,:,1],x[:,:,2]=co*x[:,:,1]+si*x[:,:,2],co*x[:,:,2]-si*x[:,:,1]
 x=np.abs(x)
 cost=np.full((N,len(ACTIONS),3,2,10),1e40)
 for j in range(3):
    u=x[:,:,j]
    for s in (0,1):
        C=cost[:,:,j,s,:]
        C[:,:,0]=u**2;C[:,:,1]=(u-bank[:,2-s,None]-.25*ACTIONS[:,2])**2
        for m in range(2,1024):
            r=bank[:,2*m-s,None]-u
            v=min(m,8+m%2)
            C[:,:,v]=np.minimum(C[:,:,v],r*r+2*((m-1).bit_length()-1)+1)
            if m>=9 and np.all((bank[:,2*m-s-2,None]>=u)|(bank[:,2*m-s-2,None]==bank[:,2046,None])):break
        if j==0:C[:,:,2]=C[:,:,2:].min(2)
 return cost
def rolled(s,m):return ((s&1)<<1)^((s>>1)^(m&1))
def ranks(a):
 return np.abs(np.stack([a['q'+str(i)]for i in [2,1,0]],1)).astype(int)
def ctx(a):
 st=a['st'].astype(int)[:,None]
 X=np.repeat(np.arange(10),10);Y=np.tile(np.arange(10),10)
 n=len(a)
 m=np.column_stack((a['mi']+a['mc'],*[a['mj']+a['mc']]*2,a['dcm'][:,None]+(X+Y)[None,:]))
 o=np.column_stack((a['oi']+a['oc'],*[a['oj']+a['oc']]*2,a['dco'][:,None]+((X>0)*1+(Y>0))[None,:]))
 state=np.column_stack((st,rolled(st,np.arange(2)),rolled(rolled(st,X),Y)))
 return np.minimum(5,(m.astype(int)+1)//2)*4+state,np.minimum(6,(m-o).astype(int))
def current(a):
 y=ranks(a);x=convert(y[:,0]);v=convert(y[:,1])
 return np.column_stack([x*0,1+(x%2),3+10*x+v])
def get(a,b):
 def dataset(a):
    v=layout(a);idx=current(a);Y=ranks(a);m,n=ctx(a)
    return v,idx,Y,m,n
 x,idx,Y,m,n=dataset(a);xt,it,Yt,mt,nt=dataset(b)
 ar=np.arange(len(a));br=np.arange(len(b))
 aa=np.zeros((len(a),103,2));bb=np.zeros((len(b),103,2))
 for j,interval in enumerate([slice(0,1),slice(1,3),slice(3,103)]):
    for g in range(2):
        sel=Y[:,j]>=g;truth=(Y[:,j]>g).astype(float)
        cat=(m,n)[g];cate=(mt,nt)[g];ncat=(24,7)[g];which=cat[ar,idx[:,j]];w=(np.arange(ncat)[None,:]==which[:,None])*1.
        X=np.column_stack([x,w]);params=lr(X[sel],truth[sel],tau=5.)
        aa[:,interval,g]=(x@params[:-ncat])[:,None]+params[-ncat:][cat[:,interval]]
        bb[:,interval,g]=(xt@params[:-ncat])[:,None]+params[-ncat:][cate[:,interval]]
 return aa,bb
def more(a,b,aa,bb,za,zb):
 outa=aa.copy();outb=bb.copy()
 ar=current(a);Y=ranks(a)
 for j,sl in enumerate([slice(0,1),slice(1,3),slice(3,103)]):
    for g in range(2):
        sel=Y[:,j]>=g;truth=(Y[:,j]>g).astype(float)[sel]
        off=aa[np.arange(len(a)),ar[:,j],g][sel]
        lc=za[sel];K=max(max(za),max(zb))+1
        delta=np.zeros(K)
        for it in range(8):
            p=prob(off+delta[lc]);den=np.bincount(lc,p*(1-p),minlength=K)+16
            delta+=(np.bincount(lc,truth-p,minlength=K)-16*delta)/den
        delta-=np.mean(delta[lc]);outa[:,sl,g]+=delta[za,None];outb[:,sl,g]+=delta[zb,None]
 return outa,outb
def rates2(raw):
 w,v=raw[:,:,0],raw[:,:,1]
 l0=np.logaddexp(0,w);lnz=np.logaddexp(0,-w)
 return np.stack([l0,lnz+np.logaddexp(0,v),lnz+np.logaddexp(0,-v)],axis=2)/np.log(2)+np.array([0,1,1])
def labelprice2(a,R):
 i=np.arange(len(a))[:,None]
 return R[i,current(a),np.minimum(2,ranks(a))].sum(1)
def price2(a,cost,R,check=False):
 t=np.ascontiguousarray(a['st'],dtype=np.int32);ans=np.zeros(cost.shape[:2])
 assert cost.flags.c_contiguous and R.flags.c_contiguous and R.shape==(len(t),103,3)
 engine(len(t),cost.shape[1],t.ctypes.data,cost.ctypes.data,R.ctypes.data,ans.ctypes.data)
 if check:
    for l in [0,len(t)//2,len(t)-1]:
        for j in [0,8,27]:
            best=1e40
            for p,q,r in itertools.product(range(10),range(10),range(3)):
                s=int(t[l]);v=0
                for pos,m,f in [(2,p,0),(1,q,1+p%2),(0,r,3+p*10+q)]:
                    v+=cost[l,j,pos,s%2,m]+R[l,f,min(m,2)]
                    s=(587280912>>(8*s+4*(m%2)))&15
                best=min(best,v)
            assert abs(best-ans[l,j])<1.e-8
 return ans
def comparison(k,training,tag):
 a=np.concatenate([subset(t)for t in training]);b=subset(k)
 A,B=get(a,b);rA=rates2(A);rB=rates2(B)
 pa=alternate(a);pb=alternate(b);mul=100/lbl(k)['bits']
 Ca=prepare_cost2(a);Cb=prepare_cost2(b)
 tA=price2(a,Ca,rA,True);tB=price2(b,Cb,rB,True)
 orig=labelprice2(b,rB)
 results=[];streams=[];caps=[];factorial=[]
 for z in single:
    t,p=more(a,b,A,B,pa[z],pb[z]);R1,R2=rates2(t),rates2(p)
    tAi=price2(a,Ca,R1);tBi=price2(b,Cb,R2)
    direct=mul*(orig-labelprice2(b,R2)).sum()
    for f in factors:
        ia=masks[f];idx=ia[tA.sum(0)[ia].argmin()]
        ba=tB[:,idx];oa,ob=(tAi,tBi)if 'E'in f else(tA,tB)
        zz,w,fit=lookup_policy(oa,ob,pa[z],pb[z],f)
        gan=mul*(ba-zz)
        best=mul*sum((ba[pb[z]==c].sum()-ob[pb[z]==c].sum(0)[ia].min())for c in np.unique(pb[z]))
        opportunity=mul*(ba-ob[:,ia].min(1)).sum()
        row=dict(**lbl(k),training=tag,task=f,source=z,n=len(b),classes=len(w),control=int(idx),observed=direct,change=gan.sum(),vs_zero=mul*(tB[:,0]-zz).sum(),ideal_class=best,ideal_block=opportunity,switched=sum(w[pb[z]]!=idx))
        results.append(row)
        if z in ['wire','mass','density','prior','axis','Ldir','dq','total','count']:
            caps.append(dict(**lbl(k),training=tag,task=f,source=z,constant=str(tuple(map(int,ACTIONS[idx]))),choices=' | '.join(','.join(map(str,ACTIONS[v]))for v in w)))
            for poc in sorted(set(b['poc'])):
                bit=b['poc']==poc;streams.append(dict(**lbl(k),training=tag,task=f,source=z,poc=int(poc),n=bit.sum(),value=gan[bit].sum()))
    if z in ['wire','mass','density','prior','dq','axis']:
        optimal,choices,_=lookup_policy(tAi,tBi,pa[z],pb[z],'PTQE')
        e=ACTIONS[choices[pb[z]]]
        for f in range(16):
            mask=np.array([(f>>j)&1 for j in range(3)])
            a0=(e*mask)[:,None,:]
            j=np.all(ACTIONS[None,:,:]==a0,axis=2).argmax(1)
            price=(tBi if f&8 else tB)[np.arange(len(b)),j]
            factorial.append(dict(**lbl(k),training=tag,source=z,mask=f,labels=''.join(c for j,c in enumerate('PTQE') if (f>>j)&1)or'none',net=mul*(tB[:,0]-price).sum()))
 return results,caps,streams,factorial
if __name__=='__main__':
 jobs=[(k,[z for z in lb if z!=k],'cross'if k in lb else'LBjoint')for k in paths]+[(ra,[lb[0]],'noParty')]
 data=[]
 for j in jobs:
    rs=comparison(*j);data.append(rs)
    for z in ['wire','prior','mass','total','axis','density','dq','extent','dummy']:
        q=[v for v in rs[0]if v['source']==z];print(j[0][:9],j[2],z,' '.join('%+.5f'%v['change']for v in q),*[round(q[-1][k],5)for k in ['observed','ideal_class','ideal_block']],flush=True)
 for j,name in enumerate(['scores','actions','frame','ablation']):write(name+'.csv',[v for seq in data for v in seq[j]])
