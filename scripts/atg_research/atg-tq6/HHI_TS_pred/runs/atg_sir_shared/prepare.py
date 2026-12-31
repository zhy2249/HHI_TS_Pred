from matched import *
import hashlib,collections,itertools,sys
F8=P(__file__).resolve().parent
cohorts=dev+test+paths
legacy=here.parents[1]/'docs/experiments/results/atg_tq6_pd'
def lbl(k):
 v=label(k)
 return dict(title=v['title'],start=v['start'],frames=v['frames'],qp=v['qp'],bits=v['bits'],channel='RA'if k.startswith('RA_')else'LB')
def convert(q):
 v=np.abs(q).astype(int);return np.minimum(v,8+(v&1))
idx=[[2,3],[8,12],[5,6,9]]
def descriptor(local):
 v=convert(local.ravel())
 x=[v[t]for t in idx];m,n,c=[int(sum(w))for w in x]
 o,a,b=[int(np.count_nonzero(w)) for w in x]
 co=int(v[5]);r0=int(v[8]+v[2]+co)
 return (m,n,c,o,a,b,r0,int(v[8]>0)+int(v[2]>0)+int(co>0),int(v[1]),int(v[4]))
def lookup(t,j):
 m,n,c,o,a,b,r,count,x,y=t
 if j==2:return m+c,o+b
 if j==1:return n+c,a+b
 if j==0:return r+x+y,count+(x>0)+(y>0)
 raise AssertionError
def history(k,n,top,a,b,w,h):pass
def build(k):
 z=load(here/'capture'/k/'record.json')
 prior=next(r for r in csvread(legacy/'catalog.csv')if r['stream']==z['p'])
 assert z['n']==int(prior['md5'])and z['r']==prior['output']and z['conf']==prior['configuration_sha'] and z['sign']==prior['cost_digest'] and z['tu']==prior['tu_digest']
 g=collections.defaultdict(int);sample=[];events=[];unused=0
 prev=np.full((128//4,128//4),-1,int)
 seen=None;tile=set()
 var=[];neighbors=[];touch=[];order={};lookup0={}
 for num,(q,b,sp,cos) in enumerate(blocks(k,True)):
    p,x,y,w,h,Q,L,Qcu,I,_,_,sb,ibc,mrg,aff,mt,ns=q[:17]
    N=w*h;seq=scan(h,w);u=b[:,3].reshape(h,w);s0=convert(u[:4,:4])
    assert L==np.where(u.ravel()[seq])[0][-1] and (w%4,h%4,x%4,y%4)==(0,0,0,0)
    token=(p,x//128,y//128)
    if token!=seen:
        assert token not in tile
        tile.add(token);prev.fill(-1);seen=token
    a=(x%128)//4;c=(y%128)//4
    l=int(prev[c,a-1]) if a>0 else -1
    t=int(prev[c-1,a]) if c>0 else -1
    key=(p,x,y);assert key not in order;order[key]=(num,q,u)
    lval=0 if l==-1 else neighbors[l]
    tval=0 if t==-1 else neighbors[t]
    neighbors.append(1+int(4*np.count_nonzero(u)>=N)+int(np.count_nonzero(u)>1))
    prev[c:c+h//4,a:a+w//4]=num
    if ibc:continue
    m,n,com,o,aa,bb,_,__,xx,yy=descriptor(u[:4,:4])
    y0,x0=divmod(int(seq[L]),w)
    st=0
    for r in u.ravel()[seq[:2:-1]]:
        st=((st&1)<<1)^((st>>1)^(int(r)&1))
    header=dict(num=num,poc=p,x=x,y=y,w=w,h=h,Q=Q,Qcu=Qcu,L=L,Lx=x0,Ly=y0,I=I,merge=mrg,sbt=int(bool(sb)),nst=ns,mt=mt,st=st,left=lval,up=tval,mi=m,mj=n,mc=com,oi=o,oj=aa,oc=bb,dcm=_,dco=__,preK=int(np.count_nonzero(u))-int(np.count_nonzero(u.ravel()[seq[:3]])))
    if not I and kind(q)!=None:
        hor,ver=kind(q)
        H=mat(h,ver);W=mat(w,hor);id0=seq[:3]
        trans=lambda v:(H@v.reshape(h,w).astype(float)@W.T).reshape(-1)[id0]
        lam=lam0(q);sd=math.sqrt(lam)
        p0=b[:,1].reshape(h,w).astype(float);m0=p0-p0.mean()
        # Quadratic predictor functions of legal prediction samples, never entropy features.
        g0=np.pad(p0,1,mode='edge')
        detail=p0-(g0[1:-1,:-2]+g0[1:-1,2:]+g0[:-2,1:-1]+g0[2:,1:-1])/4
        tar=trans(b[:,0]-b[:,1])/sd;z=trans(b[:,2])/sd
        pred=trans(m0)/sd;lap=trans(detail)/sd
        state=u.ravel()[id0]
        grid0=grid(N,Q)/sd*math.sqrt(N)/32;cost=[];ss=st
        for j in [2,1,0]:
            r=int(state[j]);cost.append(0. if not r else grid0[2*abs(r)-ss%2]*np.sign(r));ss=((ss&1)<<1)^((ss>>1)^(r&1))
        f=lambda s,t:{s+str(i):float(v) for i,v in enumerate(t)}
        dv=trans(b[:,4]-b[:,5])/(16*sd)
        sample.append(dict(**header,lam=lam,dct=int(mt==0 and not sb),paired=q[18],**f('y',tar),**f('p',pred),**f('d',lap),**f('r',cost[::-1]),**f('z',z),**f('q',state),**f('b',dv)))
    if num>=0:var.append(header)
 write(F8/(k+'-all.csv'),var)
 write(F8/(k+'-core.csv'),sample)
 if k in dev+test:
    checks={}
    for w1 in [2,3]:
        path=wdir(k,w1);assert sha(path/'rows.bin')==load(path/'rows.json')['sha']
        assert sha(path/'stream.bin')==load(path/'meta.json')['stream']and load(path/'meta.json')['rec']==prior['output']
    for cat,cols in [('sig',15),('rows',20)]:
        A,B=[np.fromfile(wdir(k,w)/(cat+'.bin'),'<i4').reshape(-1,cols)for w in (2,3)]
        assert np.array_equal(A[:,:11]if cat=='sig'else A[:,:10],B[:,:11]if cat=='sig'else B[:,:10])
        if cat=='rows':
            t=B[:,13]==1;A=A[t];B=B[t]
        for r,s in zip(A,B):
            j=int(r[6]);l=j%16
            if l>2:continue
            x=order.get(tuple(r[:3]))
            if not x:continue
            num,q,U=x
            if q[12]or q[16]:continue
            w,h=q[3:5];sp=int(r[7]);v=abs(int(U.flat[sp]))
            assert q[6]==r[5] and int(scan(h,w)[j])==sp
            yy,xx=divmod(sp,w);assert (xx%4,yy%4)==[(0,0),(0,1),(1,0)][l]
            local=U[yy//4*4:yy//4*4+4,xx//4*4:xx//4*4+4]
            t=descriptor(local)
            if cat=='sig':ct,raw,w1,p3,truth,m,o=r[9],r[10],r[11],s[11],r[12],s[13],s[14]
            else:ct,raw,w1,p3,truth,m,o=r[14],r[15],r[16],s[16],r[17],s[18],s[19]
            assert truth==(v>int(cat=='rows'))and truth==s[12 if cat=='sig'else 17]
            if j!=q[6]:
                assert lookup(t,l)==(m,o),(k,q,l,t,m,o,lookup(t,l))
                checks[num,j]=(m,o)
            events.append(dict(num=num,j=j,g=j//16,l=l,gt=int(cat=='rows'),state=r[8],ctx=ct,truth=truth,raw=raw,w1=w1,p3=p3,m=m,o=o,mi=t[0],mj=t[1],mc=t[2],oi=t[3],oj=t[4],oc=t[5]))
    write(F8/(k+'-regular.csv'),events)
    groups=collections.defaultdict(set)
    for (n,j)in checks:groups[n,j//16].add(j%16)
    total=same=all3=sig=g1=0
    for group,positions in groups.items():
        nbr=[{1,2,4,5,8},{5,6,9,8,12},{2,3,5,6,9}]
        total+=5*len(positions);same+=len(set.union(*(nbr[i]for i in positions)))
        all3+=len(positions)==3
    sig=sum(int(v['gt']==0)for v in events);g1=len(events)-sig
    g=dict(checks=len(checks),groups=len(groups),complete=all3,prior=total,unique=same,sig=sig,gt=g1,all_events=len(events),first_events=sum(r['g']==0 for r in events))
 return dict(**lbl(k),tu=len(var),joint=len(sample),ready=sum(q['L']>=3 for q in sample),has_taps=sum(q['mi']+q['mj']+q['mc']>0 for q in sample),**g)
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as p:r=list(p.map(build,cohorts))
 write(F8/'roster.csv',r);print(*r,sep='\n')
