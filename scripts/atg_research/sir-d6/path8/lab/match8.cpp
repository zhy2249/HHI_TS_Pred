#include "compact8.hpp"
#include "fit8.hpp"
using namespace path7;
using namespace path8;
template<bool big>void run(const Meta&m,ostream&o){
 Reader8<big> p;p.load(".");Joined<Mixed> u;u.filter.setup(big?17:7);u.load(".",2048);
 Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));
 int j=0,num=0,touched=0,span=0,longest=0,updates=0,saturated=0,high=0;
 uint64_t h=0;double cost=0;
 for(size_t i=0;i<x.n;i++){
  auto e=x[i];auto&b=s[i];int y=e.y;
  if(b.flag&32){assert(!span);num++;p.reset();u.reset();}
  if(j<int(nodes.size())&&nodes[j].at==i){p.begin(nodes[j]);u.begin(nodes[j]);j++;}
  int ref=u.query(e,b);e.y^=1;
  int v=p.query(e,b);assert(v==ref&&p.row==u.row&&p.t==u.t);
  bool active=!p.word.pass();span+=active;
  p.commit(y);u.commit(y);
  assert(p.hist.ongoing==u.hist.ongoing);
  if(active&&!p.hist.ongoing){
   auto&f=p.filter;auto&g=u.filter;assert(f.used==g.count&&g.shift==f.shift&&g.d==f.delta);
   for(int k=0;k<f.used;k++){
    int a=f.where[k];assert(a==g.location[k]&&f.scale[k]==g.scale[k]&&int(f.v[a])==g.st[a].v);
    updates++;high=max(high,abs(int(f.v[a])));saturated+=abs(int(f.v[a]))==32767;
   }
   longest=max(longest,span);span=0;touched++;
  }
  h=h*11400714819323198485ULL+v;cost+=price[v][y];
 }
 assert(j==int(nodes.size())&&num==m.frames&&span==0&&longest<=8&&updates==u.filter.calls);
 o<<m.id<<','<<(big?"Proj4":"Proj1")<<','<<num<<','<<x.n<<','<<touched<<','<<updates<<','<<saturated<<','<<high<<','<<longest<<','<<sizeof(p)<<','<<sizeof(p.filter)<<','<<h<<','<<cost<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];
 auto a=files(part);vector<string>lines(a.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t j=0;j<a.size();j++){
  ostringstream o;o<<setprecision(16);run<false>(a[j],o);run<true>(a[j],o);lines[j]=o.str();
  if(j%8==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 ofstream f("path8/tables/match_"+part+".csv");f<<"i,label,frames,n,paths,updates,saturation,peak,length,object,filter,digest,cost\n";for(auto&v:lines)f<<v;
}
