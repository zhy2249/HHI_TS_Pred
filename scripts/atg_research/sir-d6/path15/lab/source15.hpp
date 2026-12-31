#pragma once
#include "shape14.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
namespace read15 {
struct Input{
 Meta m;::Input x;Extra s;Prepared a;vector<Spot>nodes;
 Input(const Meta&l):m(l),x(l),s(l),nodes(node5::readnode(node5::nnfile(m.id))){
  ostringstream path;path<<"path4/work/signs/"<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";a.load12(path.str(),x,s);
 }
 template<class E,class T>uint64_t flow(E&u,T call){
  uint64_t hash=0;int frames=0;size_t k=0,j=0;
  for(size_t i=0;i<x.n;i++){
   auto e=x[i];auto&z=s[i];int y=e.y;e.y^=1;
   if(z.flag&32){u.reset();frames++;}
   if(k<nodes.size()&&nodes[k].at==i)u.begin(nodes[k++]);
   if(e.role==37&&(z.line==4160||z.line==4648))a.v.at(j++).feed(u);
   int q=u.query(e,z);
   call(u,e,z,q,y,i);
   hash=11400714819323198485ULL*hash+q;u.commit(y);
  }
  assert(j==a.v.size()&&k==nodes.size()&&frames==m.frames&&!u.hist.ongoing);return hash;
 }
};
template<int F>struct Engine:prism13::Engine<false,F|DropFinal|8192>{
 void load(string tag){
  this->prepare(".");
  if(tag!="orig")this->net.read9("path15/work/"+tag+".dat",0);
 }
};
template<class E>inline __m256i current(const E&p,const Event&e){
 int k=p.stage,t=p.t,local=p.last.step-k,path=p.filter.shift;
 int edge=(t==37||t==38||!p.edge.pos.w)?0:p.edge.head[t];
 int w=p.record-p.row;
 auto a=_mm_setr_epi16(32,e.role==37?0:fix3::scaleof(e.u)*2,p.correction*8,(8*k+(k>0)-(k<0))/3,16*path/3,8*local,edge*8,w*8);
 auto b=_mm256_srai_epi32(_mm256_add_epi32(p.ss,_mm256_set1_epi32(512)),10);
 auto c=_mm_packs_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
 return forecast11::clamp96(_mm256_inserti128_si256(_mm256_castsi128_si256(a),c,1));
}
template<class E>inline __m256i coords(const E&p){
 return forecast11::clamp96(_mm256_srai_epi16(_mm256_add_epi16(p.xx,_mm256_set1_epi16(8)),4));
}
template<class E>inline int correction(const E&p,__m256i a){
 auto w=_mm256_madd_epi16(a,p.adapt.state[p.t][0].beta.load());
 return forecast11::sum11(w);
}
}
