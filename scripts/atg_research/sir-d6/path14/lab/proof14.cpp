#include "shape14.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
template<int P>void exhaustive(){
 using A=PackedWeights<false,false,0>;using B=PackedWeights<false,false,P>;
 A a;B b;a.read9("path10/work/V8.dat",0);b.read9("path14/work/exact"+to_string(P>>16)+".dat",0);
 for(int i=0;i<3056;i++){
  auto v=_mm256_xor_si256(a.expand(i),b.expand(i));assert(_mm256_testz_si256(v,v));
 }
 for(int i=0;i<2182;i++)assert(!memcmp(a.stateCode+16*i,b.stateCode+16*static_cast<const addr14::Map<(P>>16)>&>(b).write(i),16));
 assert(!memcmp(a.alphabet,b.alphabet,sizeof a.alphabet)&&!memcmp(a.move,b.move,sizeof a.move));
 assert(!memcmp(&a.lift,&b.lift,sizeof a.lift)&&!memcmp(a.code,b.code,sizeof a.code));
 cout<<"layout "<<(P>>16)<<' '<<sizeof(b)<<endl;
}
int main(){
 setup();exhaustive<65536>();exhaustive<131072>();
 for(int i=-128;i<=128;i++)assert(addr14::soft(i)==fix3::quant(i));
 auto l=files("select");size_t n=0;
 for(auto&m:l){
  Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));
  ostringstream p;p<<"path4/work/signs/"<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";Prepared sign;sign.load12(p.str(),x,s);
  prism13::Compact r;prism13::Engine<false,65536+24576>a;prism13::Engine<false,131072+24576>b;
  r.prepare(".");a.prepare(".");b.prepare(".");
  size_t k=0,c=0;
  for(size_t j=0;j<x.n;j++){
   auto e=x[j];auto&z=s[j];int y=e.y;e.y^=1;
   if(z.flag&32){r.reset();a.reset();b.reset();}
   if(k<nodes.size()&&j==nodes[k].at){r.begin(nodes[k]);a.begin(nodes[k]);b.begin(nodes[k++]);}
   if(e.role==37&&(z.line==4160||z.line==4648)){auto&v=sign.v.at(c++);v.feed(r);v.feed(a);v.feed(b);}
   int q=r.query(e,z);assert(a.query(e,z)==q&&b.query(e,z)==q);
   r.commit(y);a.commit(y);b.commit(y);n++;
  }
  assert(k==nodes.size()&&c==sign.v.size());
 }
 cout<<"agree "<<n<<endl;assert(n==31765801);
}
