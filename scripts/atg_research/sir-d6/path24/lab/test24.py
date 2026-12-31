from supply24 import *
def gen():
 h=(lab24/'flat24.hpp').read_text()
 h=h.replace('namespace flat24{','#include "carrier24.hpp"\nnamespace post24{\n')
 h=h.replace(' int secondary=0;', ' carry24::Run path;\n int secondary=0;')
 h=h.replace('int exact=_mm_cvtsi128_si32(a);int tick=', 'int exact=path.combine(e,s,_mm_cvtsi128_si32(a),amount,s.val[12],repeat);int tick=')
 put(lab24/'post24.hpp',h)
 a,w=deploy(False)
 ptr=[]
 for kw in [42,43,48,49]:
  col=np.array(list(map(int,a[kw]['fields'].split())),int);x=np.array(w[kw],'<f4').astype(float)
  den=np.array([1,6,4,3,4,1,1,1]if len(col)==8 else[1,6,1,8,12,3,4,4,16,4,1,1,1,1,1,1])
  assert len(col)==len(den)
  q=np.r_[x[col]/den,np.zeros(16-len(col)),x[128:135],0.]
  z=np.rint(q*(4096/np.log(2.)))
  assert abs(z).max()<32768
  ptr.append(z.astype('<i2'))
  print(kw,col,z.astype(int))
 path=work24/'carrier.i16'
 with path.open('wb')as f:f.write(np.array(ptr).tobytes());f.flush();os.fsync(f.fileno())
 s=(lab24/'flat24.cpp').read_text().replace('flat24.hpp','post24.hpp').replace('flat24::','post24::').replace('int f,rule,w,r,form;','int f,rule,w,r,form;int idx=-1,off=0;')
 i=s.index(' if(part=="flat")');j=s.index(' auto meta=',i)
 s=s[:i]+''' assert(part=="post");
 for(int m:{-1,2,7,10,14,18}){
  int rule=m<0?8:1;int f=m<0?0:1;
  if(m>=0)tasks.push_back({m,rule,0,f,0});
  for(int idx=0;idx<4;idx++)tasks.push_back({m,rule,0,f,0,idx,0});
  if(m==18||m<0)for(int off:{1,2})tasks.push_back({m,rule,0,f,0,0,off});
 }
 carry24::Program data[4];
 ifstream w0("path24/work/carrier.i16",ios::binary);w0.read((char*)data,sizeof data);assert(w0&&w0.peek()==EOF);
'''+s[j:]
 s=s.replace('   Measure w;', '''   if(z.idx>=0){
    p.path.code=data+z.idx;p.path.width=z.idx<2?8:16;p.path.shift=4+(z.idx&1);p.path.ablate=z.off;
   }
   Measure w;''')
 s=s.replace("<<z.r<<','<<digest","<<z.r<<','<<z.idx<<','<<z.off<<','<<digest").replace('f,rule,w,r,digest','f,rule,w,r,idx,off,digest')
 put(lab24/'post24.cpp',s)
if __name__=='__main__':gen()
