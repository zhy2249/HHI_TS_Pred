from obs import *
import collections
def trace(k):
 d=here/'capture'/k
 c=np.loadtxt(d/'inter.csv',delimiter=',',dtype=int)
 meta=load(d/'record.json');assert sha(d/'inter.csv')==meta['inter']
 grid0={};record=[];pocs={};attr=[]
 for i,line in enumerate(c):
    p,x,y,w,h=map(int,line[:5]); assert (x%4,y%4,w%4,h%4)==(0,0,0,0)
    pocs.setdefault(p,len(pocs));key=(p,x//128,y//128)
    if key not in grid0:grid0[key]=np.full((32,32),-1,int)
    view=grid0[key];r=x%128//4;s=y%128//4;m=view[s:s+h//4,r:r+w//4]
    assert np.all(m==-1) and m.size==w*h//16
    l=view[s,r-1] if r>0 else -1
    u=view[s-1,r] if s>0 else -1
    m.fill(i);assert l<i and u<i
    record.append(dict(poc=p,order=pocs[p],x=x,y=y,w=w,h=h,left=int(l),up=int(u),bi=int(line[5]==3),N=0,nonzero=0,larger=0,other=0,error=0.,pixels=0,dc=0))
 for q,b,pos,co in blocks(k):
    if q[8] or q[12] or q[24]:continue
    p,x,y,w,h=q[:5];i=grid0[p,x//128,y//128][y%128//4,x%128//4]
    assert i>=0
    t=record[i];assert t['x']<=x and t['y']<=y and t['x']+t['w']>=x+w and t['y']+t['h']>=y+h
    nz=int((b[:,3]!=0).sum());t['N']+=1;t['nonzero']+=nz;t['larger']+=int((abs(b[:,3])>=2).sum());t['dc']+=int(q[6]==0)
    t['other']+=int(q[15]!=0 or q[11]!=0)
    t['error']+=float(((b[:,0]-b[:,1]).astype(float)**2).sum()/lam0(q));t['pixels']+=w*h
 rows=[]
 for i,v in enumerate(record):
    earlier=[record[u]for u in [v['left'],v['up']]if u>=0]
    B=[q for q in earlier if q['N']]
    count=len(B)
    geom=int(any(q['w']*q['h'] < v['w']*v['h'] for q in earlier))
    activity=int(any(q['larger']>0 for q in earlier))
    partial=int(any(q['nonzero']>1 for q in earlier))
    dens=sum(q['nonzero']/max(1,q['pixels']) for q in earlier)
    area=sum(math.log2(q['w']*q['h']/(v['w']*v['h']))for q in earlier)
    rows.append(dict(**v,area=v['w']*v['h'],valid=len(earlier),nprev=count,small=geom,hot=activity,ac=partial,
      density=dens,areaDiff=area,code=2*count+geom,energy=int(v['error']>v['pixels'])))
 return rows
def matrix(rows):
 vec=lambda t:np.array([x[t]for x in rows])
 n=len(rows);W,H,A=vec('w'),vec('h'),vec('area')
 u,v=vec('left'),vec('up')
 g=vec('code');x=vec('x')%128;y=vec('y')%128
 base=np.column_stack([np.ones(n),np.log2(W/H),np.log2(A)-7,abs(np.log2(W/H)),(x>0),(y>0),
                        *(np.log2(A)==i for i in range(4,14))])
 GE=np.column_stack([u>=0,v>=0,vec('small'),.5*vec('areaDiff')])
 F=np.column_stack([vec('nprev'),vec('hot'),vec('ac'),np.log2(1+16*vec('density'))])
 cmp=lambda z: (z[:,None]==np.arange(1,6)).astype(float)
 return dict(base=base,G=np.column_stack([base,GE]),F=np.column_stack([base,F]),GF=np.column_stack([base,GE,F]),packed=np.column_stack([base,cmp(g)]),dummy=np.column_stack([base,cmp(np.roll(g,1))]))
def tasks():
 units={k:trace(k)for k in paths};labels={'prediction':'bi','coded_subset':'N','transform':'other','level':'larger','energy':'energy'}
 rows=[];bands=[];rank=[]
 for k in paths:
    W=units[k]
    for part in ['chrono','outside']+(['noParty']if k==ra else[]):
        if part=='chrono':
            train=[r for r in W if r['order']<16];val=[r for r in W if r['order']>=16]
        else:
            train=[t for v in lb if v!=k and (part!='noParty' or v==lb[0])for t in units[v]];val=W
        X=matrix(train);Y=matrix(val)
        for label0,t in labels.items():
            def valid(v):return np.array([r['N']>0 or t in ('N','bi')for r in v])
            F=valid(train);G=valid(val)
            a=(np.array([r[t]for r in train])[F]>0)*1.
            b=(np.array([r[t]for r in val])[G]>0)*1.
            if not len(b):continue
            for name in X:
                w=lr(X[name][F],a,tau=4.)
                out=code(b,Y[name][G]@w)
                if name=='base':prior=out
                rows.append(dict(**lbl(k),evaluation=part,label=label0,features=name,n=len(b),positive=int(b.sum()),before=prior.mean(),after=out.mean(),bit_per_event=(prior-out).mean()))
    for state in range(6):
        v=[r for r in W if r['code']==state];m=[r for r in v if r['N']]
        bands.append(dict(**lbl(k),group=state,n=len(v),bi=sum(r['bi']for r in v),present=len(m),other=sum(int(r['other']>0)for r in m),higher=sum(int(r['larger']>0)for r in m),energy=sum(r['energy']for r in m)))
    write(F8/(k+'-early.csv'),W)
 write('early.csv',rows);write('early_counts.csv',bands)
 for phase in ['outside','chrono','noParty']:
    for name in ['G','F','GF','packed','dummy']:
        out=[]
        for l in labels:
            t=[v['bit_per_event']for v in rows if v['evaluation']==phase and v['features']==name and v['label']==l]
            out.append('%.5f/%d'%(np.mean(t),sum(c>0 for c in t)))
        print(phase,name,*out)
if __name__=='__main__':tasks()
