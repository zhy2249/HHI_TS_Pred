#include "fusion7.hpp"
#include "links7.hpp"
using namespace edge7;
using namespace path7;
struct Word8 {uint16_t q,h;};
static_assert(sizeof(Word8)==4);
struct Cost {int n=0;double o=0,a=0,f=0,b=0,entropy=0;};
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");
 auto v=files(part);vector<string> lines(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int l=0;l<int(v.size());l++){
  auto&m=v[l]; Input x(m);Extra z(m);
  auto pos=node5::readnode(node5::nnfile(m.id));
  auto orig=get7<Sym>(dir7(m.id)+".sym",x.n);
  Fusion<2,0,true,false,true> e;e.load(".",2048);
  int j=0;uint64_t digest=0,ref=0;
  Cost c[2][49]{};vector<Word8>a(x.n);double loss=0;
  for(size_t k=0;k<x.n;k++){
   auto t=x[k];auto&w=z[k];
   if(w.flag&32)e.reset();
   if(j<int(pos.size())&&pos[j].at==k)e.begin(pos[j++]);
   int y=t.y;t.y^=1;
   int r=e.query(t,w),p=t.role==37?512:t.u,b=t.role==37?512:t.r;
   assert(e.t==orig[k].tag&&y==orig[k].y);
   auto&u=c[!!t.seq][e.t];u.n++;u.o+=price[p][y];u.a+=price[b][y];u.f+=price[orig[k].r][y];u.b+=price[r][y];
   double pr=prob4(r);u.entropy+=pr*price[r][1]+(1.-pr)*price[r][0];
   loss+=price[r][y];
   digest=digest*11400714819323198485ULL+r;
   ref=ref*11400714819323198485ULL+orig[k].r;
   a[k]={uint16_t(r),uint16_t(e.row)};e.commit(y);
  }
  assert(j==int(pos.size()));
  ostringstream s;s<<setprecision(16);
  for(int i=0;i<2;i++)for(int g=0;g<49;g++){
    auto&b=c[i][g];
    s<<m.id<<','<<i<<','<<g<<','<<b.n<<','<<b.o<<','<<b.a<<','<<b.f<<','<<b.b<<','<<b.entropy<<','<<loss<<','<<digest<<','<<ref<<'\n';
  }
  p5::save5("path8/work/"+to_string(m.id)+".w",a.data(),a.size()*sizeof(Word8));lines[l]=s.str();
 }
 string tag="path8/tables/trace_"+part+".csv";
 ofstream f(tag);f<<"i,follow,role,n,current,base,fold,edge,entropy,cost,digest,foldhash\n";for(auto&l:lines)f<<l;
}
