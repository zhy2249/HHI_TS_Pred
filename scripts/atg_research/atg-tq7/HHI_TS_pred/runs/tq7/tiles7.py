from patcher7 import *
from functools import lru_cache
@lru_cache(None)
def read(k):
 d=cd(k);t=d/'terms.bin';assert sha(t)==load(d/'terms.json')['sha'];a=np.fromfile(t,'i4').reshape(-1,24)
 assert a[:,13].max()==0
 return a
def blocks(a):
 return a[:,2],a[:,3]
def key(a,tags):
 _,fr,w,h,c,x,y,I,ib,M,q,Q,sl,rev,sbt,skip,aff,dr,mip,di,ti,mode,ox,oy=a.T
 ans=np.zeros(len(a),'i4')
 for ch in tags:
    t={'i':I,'m':M,'s':sbt>0,'x':sl==2,'d':di|ti,'A':mip,'b':ib,'e':aff,'u':(q<30),'v':q<36,'w':q<26,'h':q<32,'k':q<40,'j':q<28,'n':ox==0,'t':oy==0,'f':fr==0,'l':c!=0,'a':c==2,'V':w>=h}[ch]
    ans=2*ans+t
 return ans
def wire(W,H,c,t):return (((c*256+W)*256+H)<<10)+t
def code(a,tags,chr=1):
 w,h=blocks(a);return wire(w,h,((a[:,4]>0)*chr).astype('i4'),key(a,tags))
def prior(a,keys,cls,scale=1.):
 a=a[(a[:,2]<=32)&(a[:,3]<=32)]
 w,h=blocks(a);tags=code(a,keys,cls);b=np.stack([w,h,(a[:,4]>0)*cls,tags],axis=1)[np.unique(tags,return_index=True)[1]]
 out={}
 for entry in b:
    W,H,C,t=map(int,entry);idx=tags==t
    vals=a[idx,5]+a[idx,6]*W
    A=np.bincount(vals,minlength=W*H).reshape(H,W).astype(float)
    out[t]=[A,W,H,C]
 return out
def pn(A):
 return A/np.sum(A)
def xyprice(t):
 return pn(t.sum(0))[None,:]*pn(t.sum(1))[:,None]
def match(p,q,kind):
 iq=np.arange(q.size);v=iq.copy()
 if kind=='j':
    v[np.argsort(-p.ravel(),kind='stable')]=np.argsort(-q.ravel(),kind='stable')
 elif kind=='c':
    u=np.empty_like(p,dtype=int)
    for i in range(len(p)):u[i,np.argsort(-p[i],kind='stable')]=np.argsort(-q[i],kind='stable')+i*p.shape[1]
    v=u.ravel()
 elif kind=='r':
    s=match(p.T,q.T,'c');v=iq.reshape(p.shape).T.ravel()[s].reshape(p.T.shape).T.ravel()
 elif kind=='z':v=np.argsort(-p.ravel(),kind='stable').argsort()
 return v
def learnmap(tags,kind,ref,reg,cls=1,ts=None):
 a=np.vstack([read(k)for k in learn])if ts is None else ts
 t=prior(a,tags,cls);p=prior(a,'',cls)
 mp={}
 for k,(A,W,H,C)in t.items():
    if W<4 or H<4 or max(W,H)>32:continue
    T=p[wire(W,H,C,0)][0]
    S=A+reg*pn(T+.15)+.1
    if ref=='cond':q=xyprice(S)
    elif ref=='fixed':q=xyprice(T+.15)
    elif ref=='mix':q=xyprice(pn(S)+pn(T+.15))
    elif ref=='exp':q=np.exp(-(np.arange(W)[None,:]/W+np.arange(H)[:,None]/H)*3)
    elif ref=='axis':
        q=xyprice(S)
        for _ in range(6):
            v=match(S,q,kind)
            raw=np.zeros(W*H);raw[v]=S.ravel();q=xyprice(raw.reshape(H,W))
    else:raise ValueError(ref)
    v=match(S,q,kind)
    assert np.array_equal(np.sort(v),np.arange(W*H))
    mp[k]=v
 return tags,cls,mp
def apply(a,model):
 w,h=blocks(a);tags,cls,mp=model;t=code(a,tags,cls);loc=a[:,5]+w*a[:,6];v=loc.copy()
 for z in np.unique(t):
    if z not in mp:continue
    ii=t==z;v[ii]=mp[z][loc[ii]]
 return v%w+256*(v//w)
def mirror(k,C,details=None):
 a,md,s,src=rawinfo(k,True);pr=Z/'Read';d=cd(k);base=s.read_bytes();m=read(k);L=list(C)
 assert C and len(C)<=32
 with tempfile.TemporaryDirectory(dir=d)as wd:
    wd=P(wd);y=wd/'s.yuv'
    for i in range(len(L)):(wd/f'alt{i+1}').mkdir()
    maps=np.stack([C[n]for n in L],axis=1).astype('<u2')
    with (wd/'maps.bin').open('wb')as f0:
        np.array([len(L)],'i4').tofile(f0);maps.tofile(f0)
    codec.decoded(pr,s,wd,md,'check',y);assert sha(y)==a['reference']
    assert old.rewrite(base,wd,wd,a['n'])[0]==base
    assert sha(wd/'terms.bin')==sha(d/'terms.bin')
    ans=[]
    for i,name in enumerate(L):
        path=wd/f'alt{i+1}'
        data,parts=old.rewrite(base,wd,path,a['n'])
        nb=old.count(data);npic=parts[0];assert a['bits']-nb==sum(parts)
        if details:details(name,data,parts,a,md,d)
        ans.append(dict(k=k,name=name,bits=a['bits'],body=nb,saved=a['bits']-nb,gain=100*(a['bits']-nb)/a['bits'],intra=100*parts[0]/a['bits'],num=np.count_nonzero(C[name]!=m[:,5]+m[:,6]*256),total=len(m)))
 print(k,*[round(t['gain'],3)for t in ans],flush=True)
 return ans
def compare(k):return mirror(k,{name:apply(read(k),v)for name,v in fits.items()})
def show(out,path):
 write(path,sum(out,[]))
 for z in zip(*out):
    print(z[0]['name'],round(np.mean([x['gain']for x in z]),4),round(np.mean([x['intra']for x in z]),4),flush=True)
if __name__=='__main__':
 fits={}
 for tags in ['','i','ih','imh','imhuv']:
    for ref in ['cond','mix','fixed','axis']:
        fits[tags+'_'+ref]=learnmap(tags,'j',ref,50)
 for k in ['c','r']:
    for t in ['','i','ih','imh']:
        fits[k+'_'+t]=learnmap(t,k,'cond',40)
 with cf.ProcessPoolExecutor(4)as pool:out=list(pool.map(compare,dev7))
 show(out,'perms.csv')
