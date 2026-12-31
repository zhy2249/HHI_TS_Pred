from net7 import *
import proxy7,struct
P2=f/'pair';P2.mkdir(exist_ok=True)
def buildpair():
 d=(proxy7.B/'DecCu.cpp').read_text()
 h=(f/'proxy7.h').read_text()
 h=h.replace('  pr.copyFrom(pred);rr.copyFrom(res);','''  static int reps=0;
  static FILE*f=std::fopen("try.bin","rb");
  if(!f)std::abort();
  if(!reps && std::fread(&reps,4,1,f)!=1)std::abort();
  Pel delta[1024];
  for(int m=0;m<reps;m++){
  pr.copyFrom(pred);rr.copyFrom(res);
  if(m>0){
    if(std::fread(delta,2,n,f)!=size_t(n))std::abort();
    for(int i=0;i<n;i++)r[i]+=delta[i];
  }''').replace('std::fwrite(r,2,n,h.fp);','std::fwrite(r,2,n,h.fp);\n  }')
 synced(P2/'DecCu.cpp',d);synced(P2/'proxy7.h',h);shutil.copy(f/'pass7.h',P2/'pass7.h')
 codec.compile_src(e_base,P2/'DecCu.cpp','DecoderLib',P2/'p.o');codec.link(e_base,'DecoderApp',[P2/'p.o'],P2/'Read')
def pair(k,inputs):
 a=load(cd(k)/'fields.json')
 if k in test:
    x=case(k);s=x['stream'];md=x['hashes'];r=load(wdir(k,0)/'meta.json')['rec']
 else:
    av,md,s,_=rawinfo(k,True);r=av['reference']
 H=[];N=[];base=[]
 for h,u in block7(k):H.append(h);N.append(len(u));base.append(u[:,0]-u[:,1])
 base=np.concatenate(base);lens=np.array(N);hdr=np.array(H)
 q=hdr[:,7];lam=.57*2**((q+.25)/3)
 out=np.zeros((len(inputs)+1,len(base)),'i2')
 with tempfile.TemporaryDirectory(dir=P2)as tmp:
    z=P(tmp);u=z/'o.yuv';J=len(inputs)+1
    C=np.stack(list(inputs.values())).astype('<i2')
    with (z/'try.bin').open('wb')as fp:
        fp.write(struct.pack('<i',J));i=0
        for n in N:fp.write(C[:,i:i+n].tobytes());i+=n
    assert i==len(base)
    codec.decoded(P2/'Read',s,z,md,'read',u);assert sha(u)==r
    raw=np.memmap(z/'rdo.bin',dtype='<i2',mode='r');j=i=0
    for h,n in zip(H,N):
        b=raw[i:i+(n+16)*J].reshape(J,16+n);i+=b.size
        assert h[:5]==tuple(b[0,:16].view('i4')[:5])
        out[:,j:j+n]=b[:,16:];j+=n
    assert i==len(raw)
 assert np.array_equal(base-out[0],np.load(cd(k)/'rdo.npz')['e'])
 e=base-out[0]
 rows=[];y=xy(k)[1]
 for j,name in enumerate(inputs):
    u=out[j+1].astype('i4')-out[0]
    g=np.add.reduceat((2*e-u)*u,np.cumsum(N)-N)/lam*(100/a['bits'])
    pp=C[j].astype('i4');post=np.add.reduceat((2*y[:,1]-pp)*pp,np.cumsum(N)-N)/lam*(100/a['bits'])
    rows.append(dict(k=k,version=name,eq=g.sum(),first=g[hdr[:,0]==0].sum(),inter=g[hdr[:,8]==0].sum(),frames=g[hdr[:,0]>0].sum(),post=post.sum(),bits=a['bits'],units=len(N),pixels=len(e),altered=np.count_nonzero(pp)))
 return rows
def calc(k,name):
 x,y=xy(k);c=features(name);w=fetch(name)
 v=np.array([1 if j>=51 else -1 for j in c],np.float32)
 p=[]
 for i in range(0,len(x),65536):
    u=x[i:i+65536].astype('f4')[:,c]/32.
    p.append((predict(w,u)-predict(w,u*v))/2)
 return np.concatenate(p)*y[:,2]
def assess(k):
 res={}
 for name in ('all','nosplit','lite','blend','deep'):
    g=calc(k,name)
    for a in [0.6,1,1.4]:
        res[name+'_'+str(a)]=np.round(g*a).astype('i2')
 t=pair(k,res)
 print(k,*[round(r['eq'],3)for r in t],flush=True)
 return t
if __name__=='__main__':
 if 'build'in sys.argv:buildpair()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:ds=list(pool.map(assess,test+dev7))
    write(f/'response.csv',sum(ds,[]))
    for z in zip(*ds):
        print(z[0]['version'],*[round(np.mean([q[g]for q in z[2:]]),4)for g in ['eq','first','inter','post']])
