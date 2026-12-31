#include "shared.hpp"
using namespace a4x;
template<bool Lite>
void go(const Data4&d,ostream&out){
 Walker<Lite> a;a.load("path3/work");
 uint64_t digest=0,n=0,read=0,write=0,pass=0,active=0,sites=0,ep=0;
 double saved=0,cur=0,core=0;
 for(size_t i=0;i<d.raw.n;i++){
  auto e=d.raw[i];auto&s=d.side[i];
  if(s.flag&32){assert(!a.hist.ongoing);a.reset();}
  int y=e.y;e.y^=1;
  bool cont=a.hist.ongoing;
  int k=a.query(e,s);
  Atom b{};b.set(e,s);assert(a.word.id==b.id);
  int q0=e.role==37?512:e.u,base=b.r;
  cur+=price[q0][y]-price[k][y];core+=price[base][y]-price[k][y];
  saved+=price[d.pr[i]][y]-price[k][y];
  digest=digest*11400714819323198485ULL+k;
  if(!b.pass()){
   if(b.kind==1)assert(cont!=start(e,s));
   if(a.word.group!=b.group||a.word.grade!=b.grade||memcmp(a.word.key,b.key,F)){
    cerr<<"bad "<<d.m.id<<' '<<i<<' '<<int(e.role)<<' '<<cont<<'\n';abort();
   }
   for(int j=0;j<4;j++)assert(b.out(j)==a.word.out(j));
   auto u=Map128.rule[region(b)];
   assert((a.hist.at<0)==(u.id<0));
   if(u.id>=0&&!cont)assert(a.hist.at==u.off+key4(value(b,u.id),u.layout));
   read+=a.hist.at>=0&&!cont;
   sites+=b.kind==1&&!cont;
   active++;n+=cont;
  }else pass++;
  a.commit(y);
  write+=!b.pass()&&a.hist.at>=0&&!a.hist.ongoing;
  ep+=e.role==37&&k!=512;
 }
 assert(read==write&&!a.hist.ongoing);
 out<<d.m.id<<','<<(Lite?4:8)<<','<<d.raw.n<<','<<active<<','<<pass<<','<<sites<<','<<n<<','<<read<<','<<write<<','<<ep<<','<<digest<<','<<saved<<','<<cur<<','<<core<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];
 auto a=files(part);vector<string>w(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t k=0;k<a.size();k++){
  Data4 d(a[k]);ostringstream v;v<<setprecision(16);
  go<false>(d,v);go<true>(d,v);w[k]=v.str();
 }
 cerr<<sizeof(Walker<false>)<<" "<<sizeof(Walker<true>)<<" "<<sizeof(Aggregate)<<endl;
 writeLines("verify_"+part,"i,width,n,active,skip,sites,repeat,reads,writes,ep,hash,bits,cur,host",w);
}
