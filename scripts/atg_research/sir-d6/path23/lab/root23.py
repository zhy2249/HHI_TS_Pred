from train23 import *
def generate():
 s=(lab23/'screen23.cpp').read_text().replace('#include "cell23.hpp"','#include "root23.hpp"').replace('using namespace joint23;','using namespace root23;').replace('sizeof(Config)','sizeof(Actual)').replace('vector<Config>','vector<Actual>').replace('Run<R,Type>','Single<R,Type&1,(Type>=2)>').replace('c,h,y);','narrow(c),narrow(h),y);')
 i=s.index(' if(argc==3)')
 s=s[:i]+''' if(argc==3)evaluate<1,0>(prefix,part);
 else if(string(argv[3])=="4")evaluate<4,0>(prefix,part);
 else if(string(argv[3])=="2")evaluate<2,0>(prefix,part);
 else if(string(argv[3])=="one")evaluate<1,1>(prefix,part);
 else if(string(argv[3])=="four")evaluate<4,1>(prefix,part);
 else if(string(argv[3])=="early")evaluate<1,2>(prefix,part);
 else return 2;
}
'''
 put(lab23/'root23.cpp',s)
def maps(idx):
 k=np.fromfile(work23/'routing.keys','u1').reshape(8,47,16)[idx].astype(int)
 # eight-state carrier has four fast followed by four slow channels
 if idx//2==2:k[:,8:12],k[:,4:8]=k[:,4:8].copy(),255
 return k
def formulas(idx,e=0):
 if e==0:row=np.fromfile(work23/'sparse.f32','<f4').reshape(8,2640)[idx]
 else:row=trace2(idx)[e]
 mat=row[:-384].reshape(47,3,16).astype(float)
 if idx//2==2:mat[:,:,8:12],mat[:,:,4:8]=mat[:,:,4:8].copy(),0.
 return mat,row[-384:].astype(float)
def trace2(idx):return np.fromfile(work23/f'pulse_{idx}_{idx%2}.f32','<f4').reshape(-1,2640)
def emit(idx,ep,off=1,mode=0):
 mat,d=formulas(idx,ep)
 axes=maps(idx);used=axes!=255;slow=(axes//32==1)
 active=np.where(slow,mat[:,2],mat[:,1]);assert (active>=0).all()
 if idx//2!=3:assert np.all((slow==np.tile(np.arange(16)>=8,(47,1)))|~used)
 # amplitudes quantized on 1/16 grid, origin on 64 grid
 desired=np.sqrt(active/(512*UG));scale=np.rint(16*desired).clip(0,127)
 b=mat[:,0]/U0
 cc=np.zeros((47,16))
 for i,row in enumerate(axes):
  for a in set(row[used[i]]%32):
   ids=np.where((row%32==a)&used[i])[0];s=scale[i,ids].copy();v=b[i,ids].sum()
   # force a minimal positive observation if a selected dimension is used only by the origin
   if mode!=1 and sum(s)<abs(v)/508:
    pos=np.argmax(s)
    if len(ids)>1 and sum(s)==0:pos=0
    s[pos]+=np.ceil(abs(v)/508-sum(s))
   if mode==2 and sum(s)<4:s[0]+=4-sum(s)
   s=s.clip(0,127);scale[i,ids]=s
   if sum(s):
    code=np.rint((v/4)*s/(s@s)).clip(-127,127)
    for j in np.argsort(-s):
     if s[j]:code[j]=np.rint(code[j]+(v/4-code@s)/s[j]).clip(-127,127)
    cc[i,ids]=code
 if mode==3:cc[:]=0
 if mode==4:scale[:]=0;cc[:]=0
 key=(axes&15)+128*((axes>>4)&1)
 g=scale.astype(int)+128*slow*(idx//2==3)
 bias=np.zeros(384)if off==0 else off*np.rint(d/(256.*U0*off)).clip(-8,7)
 block=np.c_[key,g,cc.astype('i1').view('u1')].astype('u1')
 assert block.shape==(47,48)
 return block.tobytes()+bias.astype('i1').tobytes()
def batch():
 from quant23 import write
 records=[];jobs=[]
 for i in (1,3,5,7,0):
  for e in [0,3,7]:
   for scale,mode in [(1,0),(1,1),(1,2),(1,3),(0,0),(2,0)]if i==1 else [(1,0),(1,1),(0,0)]:
    if i==0 and not scale:continue
    z=emit(i,e,scale,mode)
    records.append(dict(id=len(jobs),plan=designs[i//2],source=i,epoch=e,bias=scale,mode=mode,sha=hashlib.sha256(z).hexdigest()));jobs.append(z)
 write('root',jobs);save23('root_choices',records)
if __name__=='__main__':
 for a in sys.argv[1:]:globals()[a]()
