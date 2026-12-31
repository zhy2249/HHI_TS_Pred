#include "pool13.hpp"
#include "blend13.hpp"
using namespace pool13;
template<int ID,int K>void test(const std::vector<Sample>&v,const Meta&m,ostream&o){
 constexpr int mode=ID/5;
 blend13::Decoder<K,mode> d;
 d.model.read("path13/work/atom"+to_string(ID)+".dat",0);
 double score=0,early=0;int changed=0;uint64_t digest=0;
 int b[1362]={};
 for(auto&s:v){
  if(s.c==65535){d.reset();std::fill_n(b,1362,0);continue;}
  int q=d.query({s.u,s.m,s.v,s.b,s.q,s.tick,s.phase,fix3::scaleof(s.u),s.t,s.c});
  double fee=price[s.q][s.y]-price[q][s.y];score+=fee;early+=b[s.c]++<16?fee:0;changed+=s.q!=q;
  digest=digest*11400714819323198485ULL+q;d.commit(s.y);
 }
 o<<m.id<<','<<ID<<','<<K<<','<<mode<<','<<sizeof(d.model)+sizeof(blend13::inv)<<','<<(mode?sizeof(d.buf):0)<<','<<100*score/m.bits<<','<<100*early/m.bits<<','<<double(changed)/m.n<<','<<digest<<'\n';
}
int main(){
 setup();auto a=files("select");std::vector<string>txt(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(a.size());j++){
  auto&m=a[j];vector<Sample>v;v.reserve(m.n+m.frames);
  Input13 reader;int prior=0;
  reader.apply(m,[&](auto&z,bool first){if(prior!=reader.frames){prior=reader.frames;Sample b{};b.c=65535;v.push_back(b);}v.push_back(z);});
  ostringstream o;o<<setprecision(13);
  #define P(k) test<k+1,32>(v,m,o);test<k+2,128>(v,m,o);test<k+3,256>(v,m,o)
  P(0);P(5);P(10);
  txt[j]=o.str();cerr<<m.id<<endl;
 }
 string s="i,id,centers,mode,fixed,extra,score,early,changed,hash\n";for(auto&l:txt)s+=l;
 p5::save5("path13/tables/bound.csv",s.data(),s.size());
}
