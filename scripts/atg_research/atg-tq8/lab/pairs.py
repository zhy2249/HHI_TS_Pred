"""Build small, coefficient-space records by projecting saved data only.
Groups start at scan positions 1,4,... . Columns high, middle, low.
Eight-column prefix plus two vectors of prices/observations. No executable dependency.
"""
from cuts import anchors
from records import *
import collections
from concurrent.futures import ProcessPoolExecutor
def long_rows():return read(D/'train_obs.csv')+read(D/'hold_obs.csv')
def regions():
 out={}
 for k in main():
    for h,x in anchors(k):
        w,t=h[3:5];s=x[:,6];assert (w,t)not in out or np.array_equal(out[w,t],s)
        out[w,t]=s.copy()
 return out
def state(q):
 # q in ascending scan order. High->low. State is recorded BEFORE each level.
 a=np.abs(q)&1
 f=np.bitwise_xor.accumulate(a[:,::-2],axis=1)[:,::-1]
 g=np.bitwise_xor.accumulate(a[:,-2::-2],axis=1)[:,::-1]
 u=np.zeros((len(q),q.shape[1]+2),'i4');u[:,1:-1:2]=f;u[:,0:-2:2]=g
 return u[:,1:-1]+u[:,2:]*2
def cent(level,st,scale,sh):
 ix=np.where(level>0,level*2-(st%2),0)
 def z(v):return np.floor(np.ldexp(v*scale,-sh)+.5)
 a=z(ix);b=z(ix+1)
 t=np.where(ix==0,0,63//np.maximum(1,ix))
 return np.minimum(32767,np.floor((1024*a+t*(b-a))/1024)).astype('i4')
def unitcost(h):
 v=h[:,5]+1
 z=np.rint(np.log2(h[:,3]*h[:,4])).astype('i4')
 t=z%2
 return np.array([[40,45,51,57,64,72],[57,64,72,80,90,102]],'i4')[t,v%6],7-(5-z//2)+t-v//6
def dct(N):
 j=np.arange(N);a=np.cos(np.pi/N*j[:,None]*(j+.5))*(2/N)**.5;a[0]=1/np.sqrt(N)
 return a
def project(a,w,h,scan):
 x=a.reshape(-1,h,w).astype(float)
 return (dct(h)@x@dct(w).T).reshape(len(x),-1)[:,scan]*(32./np.sqrt(w*h))
def triples(q,w,h,J,cu,mode,frm,L,lam,scale,sh,obs1,obs2,family):
 s=state(q);k=np.abs(q)
 # block with no overlapping triples, DC and final nonzero protected
 ix=np.arange(1,q.shape[1]-2,3)
 p,r=np.where((ix[None,:]+2<L[:,None])&(np.abs(k[:,ix]-k[:,ix+2])==1)&(np.minimum(k[:,ix],k[:,ix+2])<=1))
 j=ix[r];ii=j[:,None]+np.arange(2,-1,-1)
 if not len(j):return np.empty((0,26))
 vals=q[p[:,None],ii];a=np.abs(vals)
 b=a[:,[2,1,0]]
 # common outer sign for 1/0, existing point signs for 2/1
 sg=np.sign(vals)
 sg[:,0]=np.where(sg[:,0]==0,sg[:,2],sg[:,0]);sg[:,2]=np.where(sg[:,2]==0,sg[:,0],sg[:,2])
 # share the sign frame for the middle; it never moves from zero here
 sg[:,1]=np.where(sg[:,1]==0,1,sg[:,1])
 sta=s[p[:,None],ii];stb=sta.copy();stb[:,1]^=1;stb[:,2]^=2
 y=cent(a,sta,scale[p,None],sh[p,None]);alt=cent(b,stb,scale[p,None],sh[p,None])
 eq=np.where(a[:,0]>a[:,2],1,-1)
 nxt=((sta[:,2]&1)<<1)^((sta[:,2]>>1)^(a[:,2]&1))
 nxt2=((stb[:,2]&1)<<1)^((stb[:,2]>>1)^(b[:,2]&1))
 assert np.array_equal(nxt,nxt2)
 u=np.minimum(a[:,0],a[:,2])
 factor=w*h/1024/lam[p]
 A=np.where(eq[:,None]>0,y,alt);B=np.where(eq[:,None]>0,alt,y)
 x1=(obs1[p[:,None],ii]*sg);x2=(obs2[p[:,None],ii]*sg)
 ixvalid=np.isfinite(x1).all(1)&np.isfinite(x2).all(1)
 v=np.column_stack((J[p],frm[p],cu[p],mode[p],L[p],j,u,a[:,1],sta[:,0],eq,factor,ixvalid,sg[:,0],sg[:,2],A,B,x1,x2))
 assert v.shape[1]==26
 return v
def short(k):
 a=anchors(k);at=read(Q/'materials/detail'/k/'audit.csv')
 lam={int(r['id']):float(r['lam'])for r in at}
 assert len(lam)==len(a)and all(abs(lam[int(r['id'])]-float(r['lam']))<1e-6 for r in at)
 g=collections.defaultdict(list);out=[]
 for j,(h,x)in enumerate(a):g[tuple(h[3:5])].append((j,h,x))
 for (w,H),lst in g.items():
    h=np.stack([t[1]for t in lst]);x=np.stack([t[2]for t in lst]);idx=np.array([t[0]for t in lst])
    scale,sh=unitcost(h);s=x[0,:,6]
    q=x[:,s,3];st=state(q);rec=cent(abs(q),st,scale[:,None],sh[:,None])*np.sign(q)
    assert np.array_equal(rec,x[:,s,4]),(k,w,H,np.count_nonzero(rec!=x[:,s,4]))
    src=x[:,s,5]
    out.append(triples(q,w,H,idx,h[:,8],h[:,15],h[:,0],h[:,6],np.array([lam[i]for i in idx]),scale,sh,src,src,'S'))
 v=np.vstack(out);np.save(C/(k+'.npy'),v)
 print(k,len(a),len(v),flush=True);return dict(k=k,set='short',tu=len(a),nz=sum(t[0][7]for t in a),pool=len(v),eligible=len(v),measured0=int(sum(v[:,6]==0)),measured1=int(sum(v[:,6]==1)),approx0=0,sha=sha(Q/'anchors'/k/'region.bin'))
def long(z):
 k=z['case'];d=D/'data'/k;m=js(d/'start.json')
 for tag in ['case','title','start','n','qp','cfg','w','h','bits','stream','raw','reference','config','seq']:assert str(m[tag])==z[tag],(tag,k)
 assert sha(d/'tu.bin')==m['hash'] and sha(d/'slope.bin')==js(d/'slope.json')['sha']
 assert (d/'post.i16').stat().st_size==2*m['w']*m['h']*m['n']
 Y=np.fromfile(d/'tu.bin','<i4');Z0=np.fromfile(d/'slope.bin','<i4');i=j=p=nc=nz=0;g=collections.defaultdict(list)
 er=np.load(d/'rdo.npz',allow_pickle=False)['e'];fn=np.memmap(d/'post.i16',dtype='<i2',mode='r').reshape(m['n'],m['h'],m['w'])
 while i<len(Y):
    h=Y[i:i+26];i+=26;w,H=map(int,h[3:5]);N=w*H;b=Y[i:i+N*6].reshape(N,6);i+=6*N
    if h[12]:continue
    r=Z0[j:j+9];j+=9;assert np.array_equal(h[:5],r[:5]);nn=int(r[-1]);tt=Z0[j:j+nn*10].reshape(nn,10);j+=nn*10
    assert tt[0,1]==h[6];nz+=nn
    g[w,H].append((nc,h,b[:,3],tt,p,r));nc+=1;p+=N
 assert (i,j,p)==(len(Y),len(Z0),len(er))
 rows=[];stats=[];hh=collections.Counter()
 for (w,H),lst in g.items():
    N=w*H;s=scan[w,H];batch=max(1,160000//N)
    for e in range(0,len(lst),batch):
        v=lst[e:e+batch]
        h=np.stack([t[1]for t in v]);q=np.stack([t[2]for t in v])[:,s]
        ii=np.array([t[0]for t in v]);st=state(q)
        tt=np.vstack([t[3]for t in v]);z0=np.stack([t[5]for t in v]);scale,sh=unitcost(h)
        assert np.array_equal(z0[:,5],scale)and np.array_equal(z0[:,6],sh)
        u=np.repeat(np.arange(len(v)),z0[:,8]);a=tt[:,1]
        assert np.all(s[a]==tt[:,0])and np.all(st[u,a]==tt[:,3])and np.count_nonzero(q)==len(a)
        assert np.all(abs(q[u,a])*2-(st[u,a]&1)==tt[:,2])and np.all(np.sign(q[u,a])==tt[:,9])
        y=cent(abs(q),st,scale[:,None],sh[:,None])*np.sign(q)
        assert np.all(y[u,a]*tt[:,9]==tt[:,4])
        ob=np.full(q.shape,np.nan);pb=ob.copy()
        ob[u,a]=(tt[:,4]+tt[:,5])*tt[:,9];pb[u,a]=(tt[:,4]+tt[:,6])*tt[:,9]
        # All coefficients including zero only under a separately labelled DCT-II approximation.
        c=np.flatnonzero((h[:,15]==0)&(h[:,16]==0)&(h[:,11]==0))
        if len(c):
            widx=np.array([t[4]for t in v])[c]
            cc=er[widx[:,None]+np.arange(N)]
            ee=np.stack([fn[a0,y0:y0+H,x0:x0+w].reshape(-1)for a0,x0,y0 in h[c,:3]])
            d1=project(cc,w,H,s);d2=project(ee,w,H,s)
            known=(q[c]!=0)
            dif=(ob[c]-y[c]-d1)[known]
            stats.append((len(dif),np.sum(dif*dif),np.sum(d1[known]**2)))
            dv=triples(q[c],w,H,ii[c],h[c,8],h[c,15],h[c,0],h[c,6],.57*2**((h[c,7]+.25)/3),scale[c],sh[c],y[c]+d1,y[c]+d2,'DCT')
            dv=dv[dv[:,6]==0];dv[:,11]=2;rows.append(dv)
        a0=triples(q,w,H,ii,h[:,8],h[:,15],h[:,0],h[:,6],.57*2**((h[:,7]+.25)/3),scale,sh,ob,pb,'measured')
        hh[0]+=np.count_nonzero(a0[:,6]==0);hh[1]+=np.count_nonzero(a0[:,6]==1)
        # Zero-middle absent in the archive. Its pair direction is identically zero.
        a0=a0[a0[:,6]==1];a0[a0[:,7]==0,21]=0;a0[a0[:,7]==0,24]=0
        a0[:,11]=1
        assert np.isfinite(a0).all()
        rows.append(a0)
 v=np.vstack(rows);np.save(C/(k+'.npy'),v)
 n1,v1,s1=np.sum(stats,axis=0)
 print(k,nc,len(v),hh[0],hh[1],flush=True)
 return dict(k=k,set=z['role'],tu=nc,nz=int(nz),pool=hh[0]+hh[1],eligible=len(v),measured0=0,measured1=hh[1],approx0=len(v)-hh[1],sha=sha(d/'slope.bin'),tu_sha=m['hash'],poc=m['n'],bits=m['bits'],qp=m['qp'],cfg=m['cfg'],title=m['title'],start=m['start'],checked=int(n1),error_norm_ratio=math.sqrt(v1/s1),projected_rms=math.sqrt(v1/n1))
if __name__=='__main__':
 scan=regions()
 assert len(scan)==16
 write('short_pairs',[short(k)for k in main()])
 with ProcessPoolExecutor(4)as pool:write('long_pairs',list(pool.map(long,long_rows())))
