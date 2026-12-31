from seventeen import *
from port12 import sub
import numpy as np
variants={'Pair17':('17a16',19,2,True,0xd691),'Lean17':('19a16',10,2,False,0xd692),'One17':('19aL',16,1,False,0xd693)}
def pack17(name,folder=work17):
 key,arm,c,use,mark=variants[name]
 data=(folder/f'{key}.params').read_bytes()[7840*arm:7840*arm+7840]
 assert hashlib.sha256(data).hexdigest()==tab17('spec_'+key)[arm]['sha']
 alpha=np.frombuffer(data,dtype='<i2',count=49*48).reshape(49,3,16).astype(int)
 rho=np.frombuffer(data,dtype='<i2',offset=2*49*48).reshape(49,2,16).astype(int)
 prior=np.frombuffer((work11/'S00_8.dat').read_bytes(),dtype='<u2',offset=1617)
 idx0=np.array([0,1,2,3,4,35,6,39,*range(8,16)]);idx1=np.arange(16,32)
 out=[]
 for i in range(49):
  if i in (37,38):continue
  idx=alpha[i,0];assert ((idx==idx0)|(idx==idx1)).all()
  mask=sum(int(v)<<k for k,v in enumerate(idx==idx1))
  sh=0;x=[]
  for j in range(c):
   a=alpha[i,j+1]
   exp=min(e for e in range(12)if (a<=15<<e).all())
   assert np.all(((a>>exp)<<exp)==a)and a.min()>=0
   h=np.rint(np.log2(rho[i,j])).astype(int)
   assert h.min()>=0 and h.max()<=13 and ((1<<h)==rho[i,j]).all()
   x.extend(((h<<4)|(a>>exp)).tolist());sh|=exp<<(j*4)
  if c==1:assert not alpha[i,2].any()
  out.extend([mask&255,mask>>8,int(prior[i])>>8,sh,*x])
 path=folder/(name+'.bin')
 if path.exists():assert path.read_bytes()==bytes(out)
 else:
  with path.open('wb')as f:f.write(bytes(out));f.flush();os.fsync(f.fileno())
 return dict(name=name,code=key,arm=arm,clocks=c,mean=int(use),signal=hex(mark),fixed=len(out),hash=sha(path))
def gen():
 z=(lab16/'sum16.hpp').read_text().replace('namespace fold16','namespace live17').replace('#include "shared11.hpp"','#include "controls17.hpp"')
 z=sub(z,(' fix3::Bank<38> bank;',''),(' fix3::Read last{};',''),('state.reset();bank.reset();role=0;row=512;reg=0;last={};','state.reset();role=0;row=512;reg=0;'),('  last=addr14::project(bank.target(role),correction,tick);\n',''),('last.step','tick'),('hist.finish(row,y);addr14::observe(bank.target(role),last,row,y);','hist.finish(row,y);'),('template<bool Lite>struct Arc:ArcCore<Lite>{','template<int M,bool Mean>struct Engine:ArcCore<true>{\n static constexpr bool Lite=true;'),('forecast11::Learner11<1,2> adapt;','feedback17::Bank17<M> adapt;'),('int16_t sums[1362]{};', 'std::array<int16_t,Mean?1362:0> sums{};'),('fill_n(sums,1362,0);','sums.fill(0);'),('adapt.load(root+"/path11/work/S00_8.dat",online);', 'adapt.load(root+"/path17/work/"+(M==1?"One17.bin":Mean?"Pair17.bin":"Lean17.bin"),online);'),('8*(Base::tick-k),inc*8,0','0,inc*8,clamp(8*(q-row),-96,96)'),('  if(e.role!=37){','  if(Mean&&e.role!=37){'),('  if(!writing)return project(r,e.role==37?0:fix3::scaleof(e.u),inc);','  if(!writing)return adapt.pending=project(r,e.role==37?0:fix3::scaleof(e.u),inc);'),('adapt.observe(t,record,y);','adapt.observe(t,y);'),('using Large15=Arc<false>;\nusing Small15=Arc<true>;','using Pair=Engine<2,true>;\nusing Lean=Engine<2,false>;\nusing One=Engine<1,false>;'))
 z=z[:z.index('  auto query=')]+'''  __m256i X;
  int score=role==37?0:Base::amount;
  auto w=adapt.read(t,v,h,X,score+4*k);
'''.replace('score=role','score=Base::role')+z[z.index('  auto table=_mm_loadu_si128((const __m128i*)Base::slot()'):]
 put(lab17/'engine17.hpp',z)
if __name__=='__main__':
 gen()
 cards=[pack17(k)for k in variants]
 for v in cards:print(v)
 save17('cards',cards)
