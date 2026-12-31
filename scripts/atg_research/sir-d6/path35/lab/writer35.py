from build35 import *
def emit(save=True):
 block=r'''#include "tail35.hpp"
struct Coupled{
 test35::Run<4> p;
 gradient35::Learning state;
 special35::Fields path;
 int amount=0,secondary=0,method=0,row=0;
 int16_t kernel[6][34]{};
 void reset(){p.reset();state=gradient35::Learning();}
 void init(int n,const string&root){
  method=n;p.settings=batch35::plans[n?16:0];
  if(!n)p.weights.load(root+"/path34/work/R2p0.bin",11419222111338631622ULL);
  else p.weights.load(root+"/path35/work/P16e1.bin",59415038065638115ULL);
  if(n==2){
   ifstream f(root+"/path35/work/fit.i16",ios::binary);f.seekg(21*sizeof(kernel));f.read((char*)kernel,sizeof kernel);assert(f);
  }
 }
 int query(const Event&e,const Side&s){
  p.amount=amount;p.secondary=secondary;
  int q=p.query(e,s);
  if(which(e)<0)return q;
  int k=p.k,score=p.memory.partial;
  if(method==2){
   if(k==1)path.get(e,s,p);
   if(k>=2){
    path.set(e.u);score=0;
    for(int j=0;j<34;j++)score+=kernel[k-2][j]*path.feat[j];
   }
  }
  return row=state.prepare(special35::one,k,score,e.u,p.memory.current,p.weights.rates);
 }
 void commit(int y){
  p.commit(y);
  if(p.id>=0&&p.k>=0)state.post(special35::one,p.k,y,row);
 }
};
'''
 for name,path in [('write35','write34'),('panel35','panel34')]:
  a=(lab34/(path+'.cpp')).read_text()
  a=a.replace('namespace replay23{',block+'namespace replay23{')
  i=a.index(' fieldwire::Wrapper');j=a.index('int main(int',i)
  a=a[:i]+r''' fieldwire::Wrapper<4,4,false> ref;
 Coupled v[3];
 Machine(const string&path){
  ref.mode=2;ref.weights.load(path+"/path34/work/R2p0.bin",11419222111338631622ULL);
  for(int i=0;i<3;i++)v[i].init(i,path);
 }
 void reset(unsigned,int){ref.reset();for(auto&p:v)p.reset();}
 void enter(unsigned index,int){scan=index;}
 int next(int method,const Event&e,const Side&z){
  if(method==65535)return e.role==37?512:e.u;
  if(method==567)return e.role==37?512:e.r;
  if(method==0xd752)return tape.score23<1>(ref,e,z,scan);
  assert(method>=0xd761&&method<=0xd763);
  return tape.score23<1>(v[method-0xd761],e,z,scan);
 }
 void update(int method,int y){if(method==0xd752)ref.commit(y);else if(method!=65535&&method!=567)v[method-0xd761].commit(y);}
};
'''+a[j:]
  a=a.replace('0xd721,0xd751,0xd752,0xd753','0xd752,0xd761,0xd762,0xd763')
  assert a.count('0xd763')==2
  if save:put(lab35/(name+'.cpp'),a)
  assert (lab35/(name+'.cpp')).read_text()==a
if __name__=='__main__':emit()
