from eleven import *
import numpy as np
def compress(tag,prec):
 source=(work11/(tag+'.dat')).read_bytes();assert len(source)==3332
 w=np.frombuffer(source,'<i2',count=49*32).astype(int).reshape(49*2,16)
 m=np.frombuffer(source,'<u2',offset=49*64).reshape(49,2)
 assert (m[:,0]==m[:,1]).all()
 limit=(1<<(prec-1))-1
 hi=8 if prec==8 else 12
 scores=[];maps=[]
 for e in range(hi+1):
  v=np.clip(np.rint(w/(1<<e)),-limit,limit).astype(int)
  scores.append(np.square(w-(v<<e)).sum(1));maps.append(v)
 exp=np.argmin(np.array(scores),0)
 val=np.stack(maps)[exp,np.arange(98)]
 actual=val<<exp[:,None]
 assert abs(actual).max()<=32767
 meta=(exp[::2]+16*exp[1::2]).astype('u1').tobytes()
 if prec==8:data=val.astype('i1').tobytes()
 else:data=((val[:,::2]+7)+16*(val[:,1::2]+7)).astype('u1').tobytes()
 code=data+meta+m[:,0].astype('<u2').tobytes()
 target=tag+'_'+str(prec);f=work11/(target+'.dat')
 if f.exists():assert f.read_bytes()==code
 else:
  with f.open('wb')as out:out.write(code);out.flush();os.fsync(out.fileno())
 return dict(tag=target,weight=len(data),exp=len(meta),mask=len(code)-len(data)-len(meta),total=len(code),max_w=abs(actual).max(),error=np.square(actual-w).sum(),sha=sha(f))
def write():
 items=[compress(t,b)for t in ['S00','S10','B10']for b in (4,8)]
 save11('precision',items)
 for v in items:print(v['tag'],v['total'],v['max_w'],v['error'])
def gen():
 p=(lab11/'affinity11.hpp').read_text().replace('uint16_t masks[49][2]','uint16_t masks[49]')
 a=p.index(' void load(');b=p.index(' static inline __m256i choose',a)
 p=p[:a]+''' void load(const std::string&file,uint64_t key){
  static_assert(N==1);
  std::ifstream f(file,std::ios::binary|std::ios::ate);auto size=f.tellg();
  const bool small=size==931;
  if(size!=1715&&!small)throw std::runtime_error("wrong forecast table size");
  uint8_t buf[1715];f.seekg(0);f.read((char*)buf,size);if(!f)throw std::runtime_error("bad forecast table");
  uint64_t d=0;for(int i=0;i<int(size);i++)d=d*65599+buf[i];if(key&&d!=key)throw std::runtime_error("wrong forecast table fingerprint");
  int start=small?784:1568;
  for(int t=0;t<49;t++){
   masks[t]=uint16_t(buf[start+49+t*2]+256*buf[start+50+t*2]);
   for(int j=0;j<2;j++){
    int e=(buf[start+t]>>(4*j))&15;
    for(int k=0;k<16;k++){
     int ix=t*32+j*16+k;
     int v=small?int((buf[ix/2]>>((ix%2)*4))&15)-7:int(int8_t(buf[ix]));
     int a=v*(1<<e);if(a<-32767||a>32767)throw std::runtime_error("invalid forecast amplitude");
     table[t][0][j].u[k]=int16_t(a);
    }
   }
  }
 }
'''+p[b:]
 p=p.replace('auto query=choose(v,h,masks[t][1]);','auto query=choose(v,h,masks[t]);').replace('slots[0]=choose(v,h,masks[t][0]);','slots[0]=query;')
 put(lab11/'shared11.hpp',p)
 s=(lab11/'fused11.hpp').read_text().replace('affinity11.hpp','shared11.hpp')
 put(lab11/'fused_core.hpp',s)
 s=(lab11/'fused11.cpp').read_text().replace('fused11.hpp','fused_core.hpp').replace('Tiny?','Tiny?')
 s=s.replace('string name="S"+to_string(!Bank)+to_string(Mode);','string name=string(Mode<0?"B":"S")+to_string(!Bank)+"0_"+to_string(abs(Mode));')
 a=s.index('  P11(0');b=s.index('  lines[j]',a)
 s=s[:a]+'''  P11(0,1,4,1)P11(0,1,4,3)P11(0,1,8,1)P11(0,1,8,2)P11(0,1,8,3)
  P11(0,0,4,3)P11(0,0,8,3)
  P11(1,0,8,3)P11(1,0,-4,3)P11(1,0,-8,3)P11(1,0,-8,2)P11(1,0,-8,1)
'''+s[b:]
 put(lab11/'quick11.cpp',s.replace('tables/fused.csv','tables/quick.csv'))
if __name__=='__main__':gen();write()

