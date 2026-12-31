#include "events.hpp"
using namespace d6;
int main(int argc,char**argv){
 assert(argc==2);string key=argv[1];setup();assert(key=="train"||key=="select"||key=="check");
 auto v=files(key);vector<string>lines(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t j=0;j<v.size();j++){
  auto&m=v[j];Input x(m);Extra a(m);auto nodes=node5::readnode(node5::nnfile(m.id));
  node5::Node<false,2>model;model.load("path5/work");model.strength=3;
  uint64_t dig=0;int count=0,n=0,act=0,reg=0,pass=0;double raw=0,core=0,final0=0;
  vector<Record>out(x.n);
  for(size_t i=0;i<x.n;i++){
   auto e=x[i];auto&s=a[i];int y=e.y;e.y=1-y;
   if(s.flag&32){model.reset();count++;}
   bool enter=n<int(nodes.size())&&nodes[n].at==i;
   if(enter)model.begin(nodes[n++]);
   int q=model.query(e,s);auto&b=model.word;
   bool skip=b.pass();
   auto&f=out[i];f.c=skip?1424:b.id;f.u=e.role==37?512:e.u;f.m=e.role==37?512:e.r;f.q=q;
   f.task=e.role;f.y=y;f.kind=skip?3:b.kind;f.flags=s.flag|(enter?64:0);
   reg+=e.role<37;pass+=skip;
   if(!skip)act++;
   model.commit(y);
   dig=dig*11400714819323198485ULL+q;
   raw+=price[f.u][y];core+=price[f.m][y];final0+=price[q][y];
  }
  assert(count==m.frames&&reg==m.n&&size_t(n)==nodes.size()&&act+pass==int(x.n));
  p5::save5(inputname(m.id),out.data(),sizeof(Record)*x.n);
  ostringstream w;w<<setprecision(16);
  w<<m.id<<','<<x.n<<','<<reg<<','<<act<<','<<count<<','<<n<<','<<raw<<','<<core<<','<<final0<<','<<dig<<'\n';lines[j]=w.str();
 }
 report6("events_"+key,"i,n,regular,active,frames,entries,raw,host,nominal,digest",lines);
}
