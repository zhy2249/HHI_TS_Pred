from dqmath import *
from space import cosine
@lru_cache(None)
def mat(n,k):
 if k=='D2':return cosine(n)
 y,x=np.meshgrid(np.arange(n),np.arange(n),indexing='ij')
 if k=='D8':w=2/math.sqrt(2*n+1)*np.cos(math.pi*(2*y+1)*(2*x+1)/(4*n+2))
 if k=='S7':w=2/math.sqrt(2*n+1)*np.sin(math.pi*(2*y+1)*(x+1)/(2*n+1))
 if k.startswith('K'):
    a=(root/'source/Lib/CommonLib/Rom.cpp').read_text()
    b=a.split(f'TMatrixCoeff KLT{n}[2][{n}][{n}]')[1].split(';')[0]
    t=np.asarray(list(map(int,re.findall('-?[0-9]+',b))),float).reshape(2,n,n)[int(k[1])]
    u,d,v=np.linalg.svd(t);w=u@v
 assert np.max(abs(w@w.T-np.eye(n)))<1.e-9
 return w
def kind(q):
 w,h,SB,M,N=q[3],q[4],q[11],q[15],q[16]
 if N!=0:return None
 if SB:
    j=SB&15;r=(SB>>4)&3
    if j in (5,6):return ('D8','S7')[r&1],('D8','S7')[r>>1]
    if j in (1,3):return ('D8','S7')[r],'S7'
    if j in (2,4):return 'S7',('D8','S7')[r]
    raise ValueError(q)
 if not M:return 'D2','D2'
 assert 5<=M<=8
 f=['K0','K1'] if max(h,w)<=16 else ['S7','D8']
 return f[(M-5)&1],f[(M-5)>>1]
def run(k):
 table=[];valid=collections.defaultdict(list)
 for n,(q,b,pos,cost)in enumerate(blocks(k)):
    if q[8] or q[12] or kind(q)==None:continue
    w,h=q[3:5];N=w*h;W=math.sqrt(lam0(q));to=lambda x:x.reshape(h,w).astype(float)
    typ=kind(q);a,basis=mat(w,typ[0]),mat(h,typ[1])
    trans=lambda v:(basis@v@a.T).ravel()
    idx=scan(h,w);qq=b[:,3]
    upper=grid(N,q[5]).astype(float)*math.sqrt(N)/32
    g0=upper/W
    Q=np.zeros(N);st=0
    for i in idx[::-1]:
        m=int(qq[i]);Q[i]=np.sign(m)*upper[2*abs(m)-(st&1)if m else 0]
        st=(587280912>>(8*st+4*(m&1)))&15
    r=trans(to(b[:,2]));v='SBT'if q[11]else'KLT/MTS'if q[15]else'DCT2'
    valid[v].append((1,N,Q@Q,(r-Q)@(r-Q)))
    p=to(b[:,1]);x=trans((to(b[:,0])-p)/W)
    d=to(b[:,4]-b[:,5])/(16*W)
    aa=np.arange(8)[:,None]*math.pi/4;C=np.cos(aa);S=np.sin(aa)
    assert idx[np.where(qq[idx])[0][-1]]==idx[q[6]]
    for tag,g in [('pair',d),('gradient',pc(p)/W)]:
        if np.ptp(g)<1e-9:continue
        for name,t0 in [('true',g),('mirror',g[:,::-1])]:
            orig=trans(t0-t0.mean());orig[0]=0
            if np.linalg.norm(orig)<1e-8:continue
            u=orig/np.linalg.norm(orig)
            if name=='true':mirror=orig.copy()
            # For an asymmetric basis fix all coefficient magnitudes; reverse antisymmetric horizontal modes.
            if name=='mirror':
                u=mirror*((-1.)**(np.arange(N)%w));u/=np.linalg.norm(u)
            i,c0,si,t,sg=sweep(u)
            if si<=1e-10:t=np.zeros_like(x);t[1 if i!=1 else w]=1
            aa0=x[i]*sg;r0=x@t
            z=x[None,:]+((C-1)*r0-S*aa0)*t
            z[:,i]=(sg*(aa0*C+r0*S)).flatten()
            out=evaluate(z,idx,(qq!=0),g0,1023)
            for m,G in enumerate(out):
                initial=G[0].min();free=initial-G.min();gain=initial-G.diagonal().min()
                table.append(dict(num=n,tag=tag,phase=name,poc=q[0],area=N,ref=q[6],basis=v,model=names[m],base=initial,oracle=free,net=gain,orientation=int(np.argmin(G.diagonal()))))
 write(here/'capture'/k/'matched.csv',table)
 rows=[]
 for tag,l in valid.items():
    z=np.sum(l,0);rows.append(dict(**label(k),basis=tag,n=int(z[0]),pixels=int(z[1]),energy=z[2],approx_error=z[3],rel=z[3]/z[2]))
 print(k,[(x['basis'],x['n'],round(x['rel'],5))for x in rows],flush=True)
 return rows
def summary():
 results=[];byframe=[]
 for k in paths:
    table=csvread(here/'capture'/k/'matched.csv');ref=csvread(here/'capture'/k/'trellis.csv')
    known={(z['num'],z['tag'],z['phase'],z['model']):float(z['net'])for z in ref if z['dct2']=='1'}
    for t in table:
        if t['basis']=='DCT2':
            p=known.pop((t['num'],t['tag'],t['phase'],t['model']))
            assert abs(p-float(t['net']))<1e-6
    assert not known
    s=100/label(k)['bits']
    for tag,phase,mod in itertools.product(['pair','gradient'],['true','mirror'],names):
        c=[z for z in table if z['tag']==tag and z['phase']==phase and z['model']==mod]
        for basis in ['all','DCT2','KLT/MTS','SBT']:
            a=[z for z in c if basis=='all'or z['basis']==basis]
            net=np.array([float(z['net'])for z in a]);free=np.array([float(z['oracle'])for z in a])
            results.append(dict(**label(k),guide=tag,phase=phase,model=mod,basis=basis,N=len(a),free=s*free.sum(),lost=s*(free-net).sum(),net=s*net.sum(),active=sum(int(z['orientation'])!=0 for z in a),positive=sum(net>1e-8),negative=sum(net<-1e-8)))
        for poc0 in sorted(set(int(z['poc'])for z in c)):
            a=[z for z in c if int(z['poc'])==poc0]
            byframe.append(dict(**label(k),guide=tag,phase=phase,model=mod,poc=poc0,n=len(a),net=s*sum(float(z['net'])for z in a)))
 write('matched_summary.csv',results);write('matched_frame.csv',byframe)
 for v in results:
    if v['basis']=='all' and v['phase']=='true':
        print(v['title'][:3],v['frames'],v['guide'][:2],v['model'],v['N'],round(v['net'],5))
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as p:write('basis.csv',[x for z in p.map(run,paths)for x in z])
 summary()
