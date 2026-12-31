from fourteen import *
from port12 import sub
def src(k):return (lab14/k).read_text()
def gen():
 z=sub(src('base14.hpp'),('#include "shared11.hpp"','#include "shared11.hpp"\n#include "addr14.hpp"'),
 ('template<bool Tiny,bool Pair>struct PackedWeights{','template<bool Tiny,bool Pair,int Flags=0>struct PackedWeights:addr14::Map<((Flags>>16)&3)>{\n using M=addr14::Map<((Flags>>16)&3)>;'),
 ('U terms[baseWrite*','U terms[M::nx*'),('U stateCode[(Pair?8:16)*Keep]', 'U stateCode[(Pair?8:16)*M::nw]'),('terms+16*i','terms+16*M::coeff(i)'),('stateCode+id*16','stateCode+M::write(id)*16'),('PackedWeights<Tiny,Pair> net;','PackedWeights<Tiny,Pair,Flags> net;'),
 ('if constexpr(KeepBank)last=fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);','if constexpr(KeepBank)last=(Flags&8192)?addr14::project(bank.target(role),correction,tick):fix3::project(bank.target(role),role==37?512:e.u,word.r,tick);'),
 ('if constexpr(KeepBank)fix3::observe(bank.target(role),last,row,y);','if constexpr(KeepBank){if constexpr(Flags&8192)addr14::observe(bank.target(role),last,row,y);else fix3::observe(bank.target(role),last,row,y);}'),
 ('string tag=Tiny?"V2":"V8";','string tag=Tiny?"V2":"V8";'),
 ('this->net.read9(root+"/path10/work/"+tag+".dat",datahash);','''if constexpr(((Flags>>16)&3)!=0)this->net.read9(root+"/path14/work/exact"+to_string((Flags>>16)&3)+".dat",datahash);
  else this->net.read9(root+"/path10/work/"+tag+".dat",datahash);'''))
 z=z.replace('  return clamp(fix3::roundi(355*stage,7)', '  return clamp(((Flags&8192)?addr14::rd(355*stage,7):fix3::roundi(355*stage,7))')
 z=z.replace('r=q-clamp(fix3::roundi(w,9+max(0,7-len(k))),-cap,cap);','r=q-clamp((Flags&8192)?addr14::rd(w,9+max(0,7-len(k))):fix3::roundi(w,9+max(0,7-len(k))),-cap,cap);')
 z=z.replace('w+fix3::roundi((r-e.u)*1024-w,10)','w+((Flags&8192)?addr14::rd((r-e.u)*1024-w,10):fix3::roundi((r-e.u)*1024-w,10))')
 put(lab14/'packed14.hpp',z)
 put(lab14/'reader14.hpp',src('history14.hpp').replace('base14.hpp','packed14.hpp'))
 put(lab14/'direct14.hpp',src('historysign14.hpp').replace('history14.hpp','reader14.hpp'))
 z=sub(src('cost14.hpp'),('historysign14.hpp','direct14.hpp'),('  return mixer.query(','''  if constexpr(Flags&16384)return addr14::direct(mixer.model.atom[mixer.model.map[e.c]],e.u,e.r,this->row,this->record,q,this->stage,this->filter.shift,blend13::inv[std::min(int(e.u),511-int(e.u))],fix3::scaleof(e.u));
  return mixer.query('''))
 put(lab14/'shape14.hpp',z)
 z=src('cost14.cpp').replace('cost14.hpp','shape14.hpp')
 z=z[:z.index(' constexpr int core=')]+''' constexpr int B=8192,S=16384,A=65536;
 static_assert(sizeof(PackedWeights<false,false,A>)==76870&&sizeof(PackedWeights<false,false,2*A>)==86516);
 vector<Fn>f={run<0>,run<B>,run<S>,run<B+S>,run<A>,run<A+B+S>,run<2*A>,run<2*A+B+S>};
 '''+z[z.index('ostringstream out;'):]
 z=sub(z,('(s-1)*4','(s-1)*2'),('+16-k)%16','+8-k)%8'),('drop.csv','shape.csv'))
 put(lab14/'shape14.cpp',z)
if __name__=='__main__':gen()
