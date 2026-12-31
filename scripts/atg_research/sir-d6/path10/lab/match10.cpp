#include "integer10p.hpp"
#include "flat10.hpp"
#include "view9.hpp"
using namespace future9;
using namespace edge7;
template<bool Lite>void verify(const Meta&m,ostream&out){
 Flat9<Lite,false> p;p.boot(".");Host9<Lite,false>r;r.boot(".");
 Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));size_t n=0;
 uint64_t hash=0;int active=0,peak=0,clip=0,moving=0,frames=0,paths=0,reads=0;
 double cost=0;
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];auto&b=s[k];int y=e.y;
  if(b.flag&32){assert(!p.hist.ongoing);p.reset();r.reset();frames++;}
  if(n<nodes.size()&&nodes[n].at==k){r.begin(nodes[n]);p.begin(nodes[n++]);}
  int control=r.query(e,b);e.y=1-y;
  int q=p.query(e,b);
  assert(q==control&&r.row==p.row&&r.hist.ongoing==p.hist.ongoing&&r.stage==p.stage);
  hash=hash*11400714819323198485ULL+q;cost+=price[q][y];
  active+=!p.word.pass();
  r.commit(y);p.commit(y);
  if(!p.word.pass()&&!p.hist.ongoing){
   paths++;auto&i=p.filter;auto&j=r.filter;assert(i.used==j.used&&i.shift==j.shift);
   reads+=i.used;
   int signal=p.value9(y);moving+=signal!=0;peak=max(peak,abs(signal));clip+=abs(signal)==128;
   for(int t=0;t<i.used;t++){
    int id=i.where[t];assert(id==j.where[t]&&i.v[id]==j.v[id]&&i.scale[t]==j.scale[t]);
   }
  }
 }
 assert(n==nodes.size()&&m.frames==frames&&!p.hist.ongoing);
 out<<m.id<<','<<(Lite?"Scale4":"Scale8")<<','<<x.n<<','<<frames<<','<<active<<','<<paths<<','<<reads<<','<<moving<<','<<peak<<','<<clip<<','<<sizeof(p)<<','<<sizeof(r)<<','<<hash<<','<<cost<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];auto list=files(part);
 vector<string>lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(list.size());j++){
  ostringstream f;f<<setprecision(16);
  verify<true>(list[j],f);verify<false>(list[j],f);lines[j]=f.str();
  if(j%12==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream w("path10/tables/verified_"+part+".csv");
 w<<"i,label,n,frames,active,paths,access,nonzero,peak,limit,object,reference,digest,cost\n";
 for(auto&s:lines)w<<s;
}
