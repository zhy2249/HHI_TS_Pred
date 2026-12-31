from pair7 import *
Z=f/'post';Z.mkdir(exist_ok=True)
def buildpost():
 src=(A/'DecoderLib/DecLib.cpp').read_text()
 i=src.index('  if (cs.sps->m_lmcsEnabled',src.index('void DecLib::executeLoopFilters'))
 j=src.index('  m_pic->m_cs->slice->stopProcessingTimer();',i)
 src='#include <unistd.h>\n#include <sys/wait.h>\n'+src[:i]+r'''
  int nr=0;
  FILE*fin=std::fopen("input.bin","rb");
  if(!fin||std::fread(&nr,4,1,fin)!=1||nr<1||nr>24)std::abort();
  std::fclose(fin);
  int run=0;
  for(;run<nr;run++){
    pid_t c=fork();
    if(c<0)std::abort();
    if(c==0){
      auto b=cs.getRecoBuf(COMP_Y);
      int w=b.width,h=b.height;
      FILE*g=std::fopen("input.bin","rb");
      if(!g||std::fseek(g,4+2L*w*h*(m_pic->m_poc*nr+run),SEEK_SET))_exit(10);
      std::vector<int16_t>d(w);
      for(int y=0;y<h;y++){
        if(std::fread(d.data(),2,w,g)!=size_t(w))_exit(11);
        for(int x=0;x<w;x++)if(d[x])b.at(x,y)=std::clamp(b.at(x,y)+int(d[x]),0,1023);
      }
      std::fclose(g);break;
    }
    int e=0;
    if(waitpid(c,&e,0)!=c||e!=0)std::abort();
  }
'''+src[i:j]+r'''
  if(run<nr){
    m_pic->copyAdaptedLumaClip();
    auto b=cs.getRecoBuf(COMP_Y);
    char fname[40];std::snprintf(fname,sizeof(fname),"out%d_%d.bin",m_pic->m_poc,run);
    FILE*u=std::fopen(fname,"wb");if(!u)_exit(12);
    for(unsigned y=0;y<b.height;y++)if(std::fwrite(&b.at(0,y),2,b.width,u)!=b.width)_exit(13);
    if(std::fclose(u))_exit(14);
    _exit(0);
  }
'''+src[j:]
 p=Z/'DecLib.cpp';synced(p,src)
 codec.compile_src(e_base,p,'DecoderLib',Z/'p.o',['-I'+str(A/'DecoderLib')]);codec.link(e_base,'DecoderApp',[Z/'p.o'],Z/'Read')
def post(k,inputs):
 a=load(cd(k)/'fields.json')
 if k in test:
    x=case(k);s=x['stream'];md=x['hashes'];r=load(wdir(k,0)/'meta.json')['rec']
 else:
    av,md,s,_=rawinfo(k,True);r=av['reference']
 n,h,w=a['n'],a['h'],a['w'];M=1+len(inputs)
 err=np.fromfile(cd(k)/'post.i16','<i2').reshape(n,h,w)
 with tempfile.TemporaryDirectory(dir=Z)as tmp:
    z=P(tmp);u=z/'o.yuv'
    p=z/'input.bin'
    with p.open('wb')as fp:fp.write(struct.pack('<i',M));fp.truncate(4+2*n*h*w*M)
    D=np.memmap(p,mode='r+',offset=4,dtype='<i2',shape=(n,M,h,w))
    dat=np.stack(list(inputs.values()));off=0
    for hh,v in block7(k):
        m,x,y,W,H=hh[:5]
        src=dat[:,off:off+len(v)].reshape(M-1,H,W)
        base=v[:,1].reshape(H,W)+v[:,2].reshape(H,W)
        D[m,1:,y:y+H,x:x+W]=np.clip(base+src,0,1023)-np.clip(base,0,1023)
        off+=len(v)
    assert off==dat.shape[1];D.flush();del D
    codec.decoded(Z/'Read',s,z,md,'read',u);assert sha(u)==r
    ref=np.fromfile(u,dtype='<i2').reshape(n,-1)[:,:h*w].reshape(n,h,w)
    costs=[]
    for j in range(M):
        q=np.array([np.fromfile(z/f'out{m}_{j}.bin','<i2') for m in range(n)]).reshape(n,h,w)
        diff=(q-ref).astype('i4')
        if j==0:assert not np.any(diff),(k,diff.min(),diff.max(),np.count_nonzero(diff))
        costs.append(((2*err-diff)*diff).sum((1,2)))
    den=(err.astype('i4')**2).sum((1,2))
    return {name:dict(postFixed=100*d.sum()/den.sum(),pI=100*d[0]/den[0],pP=100*d[1:].sum()/den[1:].sum(),pos=int(sum(d>0)),frac=100*np.mean(d/den))for name,d in zip(inputs,costs[1:])}
def see(k):
 res={}
 for name in ('deep','n1','n2','n3'):
    g=calc(k,name)
    for a in ([.75,1]if name=='n1'else[1]):
        res[name+'_'+str(a)]=np.round(g*a).astype('i2')
 t=pair(k,res);pp=post(k,res)
 for z in t:z.update(pp[z['version']])
 print(k,[(r['version'],round(r['eq'],3),round(r['postFixed'],3))for r in t],flush=True)
 return t
def show(ds,filename):
 write(f/filename,sum(ds,[]))
 for z in zip(*ds):
    print(z[0]['version'],*[round(np.mean([q[g]for q in z]),4)for g in ['eq','first','inter','post','postFixed','pI','pP','frac']])
if __name__=='__main__':
 if 'build'in sys.argv:buildpost()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:ds=list(pool.map(see,dev7))
    show(ds,'response2.csv')
