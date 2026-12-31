#include "model21.hpp"
#include "law21.hpp"
namespace rep21 {
using namespace try21;
template<int Form,int Mode>struct Candidate:joint21::Engine<Form,Mode>{
 const int16_t*signs=nullptr;size_t at=0;
 inline int query(const Event&e,const Side&s){
  if constexpr(Form&&Form!=6)this->secondary=signs[at++];
  return joint21::Engine<Form,Mode>::query(e,s);
 }
};
template<int Form,int Mode>__attribute__((noinline))void run21(const Source&d,int k,ostream&o){
 Candidate<Form,Mode>p;p.load18("path21/work/ctrl"+to_string(k)+".data",".");
 p.signs=d.signedSum.data();
 int f=0;Measure w;
 auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int fr,int q,int y){
  if(fr!=f){if(f)w.flush();f=fr;}
  w.post(q,y,fr==1,e.role==37);
 });
 w.flush();assert(w.digest==h&&f==d.m.frames);
 o<<d.m.id<<','<<k<<','<<h<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<w.ep<<','<<sizeof(p)<<'\n';
}
}
int main(int argc,char**argv){
 using namespace rep21;
 assert(argc>=3);
 setup();auto all=files("select");vector<string>out(all.size());
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int k=0;k<int(all.size());k++){
  auto&m=all[k];Source d(m,"select");ostringstream s;s<<setprecision(17);
  for(int j=2;j<argc;j++){
   int n=atoi(argv[j]);
   if(n<0)throw runtime_error("bad model");
   if(n<4)run21<0,1>(d,n,s);
   else if(n<8)run21<1,1>(d,n,s);
   else if(n<12)run21<2,1>(d,n,s);
   else if(n<16)run21<3,1>(d,n,s);
   else if(n<20)run21<4,1>(d,n,s);
   else if(n<24)run21<5,1>(d,n,s);
   else if(n>=26&&n<28)run21<0,2>(d,n,s);
   else if(n>=28&&n<30)run21<1,2>(d,n,s);
   else if(n>=30&&n<32)run21<2,2>(d,n,s);
   else throw runtime_error("invalid form");
  }
  out[k]=s.str();cerr<<m.id<<endl;
 }
 string a="i,idx,hash,payload,cost,first,ep,bytes\n";for(auto&w:out)a+=w;save21(argv[1],a);
}
