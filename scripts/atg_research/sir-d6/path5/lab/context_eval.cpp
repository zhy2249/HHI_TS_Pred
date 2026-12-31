#include "intgate.hpp"
using namespace p5;
namespace ctxprobe{
constexpr int nlanes=6;
struct Observe{
 node5::Node<false,2> model;
 unsigned long long rows=0;
 double bits[38]{},cost[38]{},raw[38]{},host[38]{};
 int n[38]{},moved[38]{};
};
struct Session{
 Meta m{};unique_ptr<Input>a;unique_ptr<Extra>b;
 vector<node5::Position>z;
 size_t i=0,j=0;int frames=0;
 Observe paths[nlanes];
 void init(){
  string s=getenv("SIR5_BASE");string input=getenv("SIR5_PICK");
  auto prev=std::filesystem::current_path();
  std::filesystem::current_path(s);
  setup();for(auto&v:files("select"))if(to_string(v.id)==input)m=v;
  assert(m.frames>0);a=make_unique<Input>(m);b=make_unique<Extra>(m);z=node5::readnode(node5::nnfile(m.id));
  for(auto&lane:paths){lane.model.strength=3;lane.model.load("path5/work");}
  std::filesystem::current_path(prev);
 }
 void close(){
  assert(i==a->n&&j==z.size()&&m.frames==frames);
  ofstream o("probe.csv");o<<"i,lane,role,n,changed,bits,raw,host,hash\n"<<setprecision(16);
  for(int k=0;k<nlanes;k++){
   auto&v=paths[k];
   for(int c=0;c<38;c++)o<<m.id<<','<<k<<','<<c<<','<<v.n[c]<<','<<v.moved[c]<<','<<v.bits[c]<<','<<v.raw[c]<<','<<v.host[c]<<','<<v.rows<<'\n';
  }
  o.flush();o.close();assert(o);
 }
 int next(int k,unsigned c,unsigned u,unsigned v,unsigned truth){
  auto e=(*a)[i];auto&side=(*b)[i];auto&w=paths[k];
  assert(i<a->n&&e.y==truth&&e.c==c&&e.seq+1==frames);
  if(!k)assert(e.u==u&&e.r==v);
  if(j<z.size()&&z[j].at==i)w.model.begin(z[j]);
  e.y=0;e.u=u;e.r=v;
  int q=w.model.query(e,side);
  auto t=e.role;
  int pred=t==37?512:int(u),base=t==37?512:int(v);
  w.rows=w.rows*11400714819323198485ULL+q;
  w.n[t]++;w.moved[t]+=q!=paths[0].model.row;
  w.bits[t]+=price[q][truth];w.raw[t]+=price[pred][truth];w.host[t]+=price[base][truth];
  w.model.commit(truth);
  if(k+1==nlanes){if(j<z.size()&&z[j].at==i)j++;i++;}
  return q;
 }
};
static Session s;
void writeout(){s.close();}
void advanceEpoch(){
 if(!s.frames){s.init();std::atexit(writeout);}
 ++s.frames;for(auto&t:s.paths)t.model.reset();
}
int updateC8(int lane,unsigned c,unsigned raw,unsigned mid,unsigned truth){
 return s.next(lane,c,raw,mid,truth);
}
void observeEP(unsigned y){for(int i=0;i<nlanes;i++)s.next(i,1362,256,256,y);}
}
