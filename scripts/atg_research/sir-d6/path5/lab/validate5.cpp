#include "shadow.hpp"
using namespace node5;using namespace p5;
template<bool Lite>void validate(const Meta&m,ostream&o){
 Input a(m);Extra e(m);auto items=readnode(nnfile(m.id));Node<Lite,2> fast;fast.strength=3;fast.load("path5/work");
 Mirror<Lite,2> slow(fast);
 size_t j=0;int decoded=0,n=0,pre=0,ep=0,masked=0,repeat=0;uint64_t hash=0;
 for(unsigned k=0;k<a.n;k++){
  auto r=a[k];auto&s=e[k];
  if(s.flag&32){fast.reset();slow.clear();decoded++;}
  if(j<items.size()&&items[j].at==k){
   fast.begin(items[j]);slow.set(items[j]);pre+=items[j].w!=0;j++;
  }
  int real=r.y;
  int v=slow.step(r,s);
  r.y^=1;repeat+=fast.hist.ongoing;
  int p=fast.query(r,s);assert(p==v);
  n+=!fast.word.pass()&&fast.word.kind==0;ep+=r.role==37&&v!=512;masked+=fast.word.pass();
  fast.commit(real);
  for(int h=0;h<16;h++)assert(fast.state.h[h]==slow.h[h]);
  hash=hash*11400714819323198485ULL+v;
 }
 assert(j==items.size()&&decoded==m.frames&&!fast.hist.ongoing);
 o<<m.id<<','<<(Lite?4:8)<<','<<a.n<<','<<decoded<<','<<n<<','<<j<<','<<pre<<','<<ep<<','<<masked<<','<<repeat<<','<<hash<<'\n';
}
int main(int argc,char**argv){
 assert(argc==2);setup();string part=argv[1];
 if(part=="bounds"){
  ofstream o("path5/tables/bounds.csv");o<<"label,unshifted,node_shift,read_upper,history,dot,object\n";
  Node<false,2> h;h.load("path5/work");bounds(h,"C8",o);
  Node<true,2> g;g.load("path5/work");bounds(g,"C4",o);return 0;
 }
 auto r=files(part);vector<string>rows(r.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t j=0;j<r.size();j++){
  ostringstream o;validate<false>(r[j],o);validate<true>(r[j],o);
  rows[j]=o.str();if(j%8==0)cerr<<j<<'\n';
 }
 store5("match_"+part,"i,width,events,frames,syntax,entries,valid,converted,pass,repeat,identity",rows);
}
