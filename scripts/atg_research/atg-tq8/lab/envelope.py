"""Finite squared-distance envelopes on archived numerical vectors, NumPy only.
Dynamic minimization with a fixed nonzero terminal index and a free DC.
No codec calls, CABAC simulations or picture production.
"""
from pairs import *
from geometry import rr
BIG=1.e24
tr=np.array([[0,1],[2,3],[1,0],[3,2]])
def sample(k):
 rec=anchors(k);lams={int(t['id']):float(t['lam'])for t in read(Q/'materials/detail'/k/'audit.csv')}
 h=np.stack([t[0]for t in rec]);sc,sh=unitcost(h);size=h[:,3]*h[:,4];weight=size/1024./np.array([lams[i]for i in range(len(h))]);tail=h[:,6].astype(int)
 X=np.concatenate([b[b[:z+1,6],5]for (_,b),z in zip(rec,tail)]).astype(float)
 O=np.concatenate([b[b[:z+1,6],3]for (_,b),z in zip(rec,tail)]).astype(int)
 return X,O,tail,weight,sc,sh,h[:,0],h[:,8],h[:,15],size
def positions(X,O,L,w,sc,sh,M=15,tax=1.):
 length=L+1;who=np.repeat(np.arange(len(L)),length);st=np.cumsum(length)-length
 j=np.arange(len(X))-st[who]
 # min costs above zero for each low bit and each positive magnitude class.
 P=np.full((len(X),2,3),BIG)
 for a in list(range(1,M+1))+[np.abs(O)]:
    for low in [0,1]:
        z=cent(a,low,sc[who],sh[who]) if np.ndim(a) else cent(a,low,sc,sh)[who]
        r=tax*(2+2*np.floor(np.log2(np.maximum(a,1))))
        cost=w[who]*(z*z.astype(float)-2*z*abs(X))+r
        if np.ndim(a)==0:
            code=0 if a==1 else 1 if a%2==0 else 2
            P[:,low,code]=np.minimum(P[:,low,code],cost)
        else:
            ii=np.flatnonzero(a>M);z0=1+a[ii]%2
            P[ii,low,z0]=np.minimum(P[ii,low,z0],cost[ii])
 return P,st
def scalar(p):
 # row = entering four-state DQ memory, column = exit
 a=np.full((len(p),4,4),BIG)
 for i in range(4):
    v=p[:,i%2];a[:,i,tr[i,0]]=np.minimum(0,v[:,1]);a[:,i,tr[i,1]]=np.minimum(v[:,0],v[:,2])
 return a
def group(p,K):
 # disjoint alternatives. Z zero, H one admissible pulse, R all others.
 n=len(p);Z0=np.full((n,4,4),BIG);Z0[:,range(4),range(4)]=0
 H=np.full_like(Z0,BIG);R=H.copy()
 for i in range(2*K-1):
    h=np.full_like(Z0,BIG);r=h.copy();z=h.copy()
    for s in range(4):
        d,e=tr[s];v=p[:,i,s%2]
        r[:,:,d]=np.minimum(r[:,:,d],np.minimum(R[:,:,s],np.minimum(np.minimum(H[:,:,s],Z0[:,:,s]),R[:,:,s])+v[:,1,None]))
        r[:,:,e]=np.minimum(r[:,:,e],np.minimum(np.minimum(H[:,:,s],R[:,:,s])+np.minimum(v[:,0,None],v[:,2,None]),Z0[:,:,s]+(v[:,2,None]if i%2==0 else np.minimum(v[:,0,None],v[:,2,None]))))
        h[:,:,d]=np.minimum(h[:,:,d],H[:,:,s]);z[:,:,d]=Z0[:,:,s]
        if i%2==0:h[:,:,e]=np.minimum(h[:,:,e],Z0[:,:,s]+v[:,0,None])
    R,H,Z0=r,h,z
 return np.minimum(R,Z0),H
def menus(K):
 opts=[('old',16,16)]
 for a in [12,14,15,17,18,20]:
    opts.extend([('c'+str(a),a,16),('r'+str(a),a,a),('m'+str(a),16,a)])
 for a,b in [(12,14),(14,12),(14,18),(18,14),(18,20),(20,18)]:opts.append(('j'+str(a)+'_'+str(b),a,b))
 # one common-mode reflection vs sparse old axes
 if K==4:opts.append(('reflect',-16,16))
 if K==2:opts+=[('turn'+str(k),0,k)for k in [-2,-1,1,2]]
 return opts
def codes(r,K,opts):
 # output one diagonal and one common off-axis, except two-point rotation.
 a=np.array([q[1]for q in opts]);b=np.array([q[2]for q in opts])
 off=rr(r[...,None]*(b-a)/(16*K));diag=rr(r[...,None]*b/16)-(K-1)*off
 for j,(name,v,g)in enumerate(opts):
    if name.startswith('turn'):
        diag[...,j]=rr(r*(256-g*g)/(256+g*g))
        off[...,j]=rr(r*(32*g)/(256+g*g))
 return diag,off
def costP(X,r,K,w,opts,tax):
 # extrema give the best index, sign by absolute value
 v=np.unique(r);diag,off=codes(v,K,opts);ix=np.searchsorted(v,r)
 s=X.sum(1);p=X.max(1);q=X.min(1)
 out=np.zeros((len(X),2,len(opts)))
 for j,opt in enumerate(opts):
    a=diag[ix,j];b=off[ix,j]
    if opt[0].startswith('turn'):
        h=np.maximum(abs(a*X[:,0,None]+b*X[:,1,None]),abs(a*X[:,1,None]-b*X[:,0,None]))
    else:
        h=np.maximum(abs((a-b)*p[:,None]+b*s[:,None]),abs((a-b)*q[:,None]+b*s[:,None]))
    out[:,:,j]=w[:,None]*(a*a+(K-1)*b*b-2*h)+tax*2
 return out
def compose(x,b):
 return np.minimum.reduce([x[:,i,None]+b[:,i,:,None]for i in range(4)])
def evaldata(data,K,opts,tax=1.,M=15):
 X,O,L,w,sc,sh,po,It,ty,size=data
 P,S=positions(X,O,L,w,sc,sh,M,tax)
 J=len(opts);N=len(L);G=2*K-1
 stride=np.maximum(0,(L-1)//G);base=S+L;first=P[base,0]
 d=np.full((N,4,1),BIG);d[:,0,0]=first[:,1];d[:,1,0]=np.minimum(first[:,0],first[:,2])
 for j in range(1,G):
    i=np.flatnonzero(L-stride*G>j);d[i]=compose(d[i],scalar(P[base[i]-j]))
 d=np.repeat(d,J,2)
 kk=np.repeat(np.arange(N),stride)
 low=1+G*(np.arange(len(kk))-(np.cumsum(stride)-stride)[kk])
 hi=S[kk]+low+G-1
 E=hi[:,None]-np.arange(G)
 r=np.column_stack([cent(1,o,sc,sh) for o in [0,1]])
 # Alternative active rules use exactly the same exit as any active original pulse.
 ex=tr[:,1]
 if len(kk)>0:
    R,H=group(P[E],K)
    act=costP(X[E[:,::2]],r[kk],K,w[kk],opts,tax)
    assert np.allclose(H[:,np.arange(4),ex],act[:,[0,1,0,1],0],atol=2e-7)
    H[:,range(4),ex]=BIG
    assert H.min()>1e15
    offsets=np.cumsum(stride)
    for j in range(1,stride.max()+1):
        i=np.flatnonzero(stride>=j);p=offsets[i]-j
        q=d[i];y=compose(q,R[p])
        for z in range(4):y[:,ex[z]]=np.minimum(y[:,ex[z]],q[:,z]+act[p,z%2])
        d[i]=y
 i=np.flatnonzero(L>0);d[i]=compose(d[i],scalar(P[S[i]]))
 val=d.min(1)
 # independent scalar reference check, no group logic
 q=np.full((N,4,1),BIG);q[:,0,0]=first[:,1];q[:,1,0]=np.minimum(first[:,0],first[:,2])
 for j in range(1,L.max()+1):
    i=np.flatnonzero(L>=j);q[i]=compose(q[i],scalar(P[base[i]-j]))
 assert np.max(abs(q.min(1)[:,0]-val[:,0]))<1e-6
 return val[:,0,None]-val,len(kk)
def one(k,K,tax=1.,M=15):
 opts=menus(K);a=sample(k)
 gain,edges=evaldata(a,K,opts,tax,M)
 B=bits(k);I=a[6];mode=a[8]
 def per(v):return float(v.sum())*100/B
 rows=[]
 for j,(n,alpha,beta) in enumerate(opts):
    x=gain[:,j];rows.append(dict(case=k,K=K,tax=tax,cap=M,mode=n,a=alpha,b=beta,n=len(I),segments=edges,eq=per(x),positive=per(x.clip(min=0)),negative=per(x.clip(max=0)),first=per(x[I==0]),other=per(x[I>0]),ordinary=per(x[mode==0]),changed=int(sum(abs(x)>1.e-8)),wins=int(sum(x>1.e-8)),net24=per(x)-2400/B))
 rows.append(dict(rows[0],mode='choose',eq=per(gain.max(1)),positive=per(gain.max(1)),first=per(gain[I==0].max(1)),other=per(gain[I>0].max(1)),ordinary=per(gain[mode==0].max(1)),wins=int(sum(gain.max(1)>1e-8)),changed=int(sum(gain.max(1)>1e-8)),net24=per(gain.max(1))-2400/B))
 return rows
def suite(task):
 k,K,t,M=task
 a=one(k,K,t,M);print(k,K,t,M,'best',max(((round(r['eq'],4),r['mode'])for r in a[:-1])),'oracle',round(a[-1]['eq'],3),flush=True)
 return a
if __name__=='__main__':
 import sys
 ks=main()[:4] if 'fit'in sys.argv else main()
 inp=[(k,n,b,m)for k in ks for n in [2,4] for b,m in ([(1.,15)] if 'fit'in sys.argv else [(1.,15),(.75,15),(1.25,15),(1.,7)])]
 with ProcessPoolExecutor(4)as pool:rec=list(pool.map(suite,inp))
 write('short_fit' if 'fit'in sys.argv else 'short_envelope',sum(rec,[]))
