#include "drift.hpp"
using namespace d6;
struct Pay{double gain=0;int n=0,d=0;};
struct Pass{
 fix3::Bank<38>b;
 a4x::Aggregate g;State6 state;
 Pay z[38]{};
 void reset(){b.reset();g.reset();state.clear();}
 void price(const Scheme&c,const Atom&a,const Event&e,const Side&s,int tk,int orig){
   auto role=e.role;auto&slot=b.target(role);
   if(a.pass()){z[role].n++;return;}
   if(!g.ongoing)g.open(a);g.part=s.val[12];
   auto probe=fix3::project(slot,role==37?512:e.u,a.r,tk);
   int raw=code3(a.r,probe.step+g.shift);
   int row=role!=37?state.call(c,e.c,e.u,a.r,raw):raw;
   auto&h=z[role];h.n++;h.d+=row!=orig;
   h.gain+=priceAt(orig,e.y)-priceAt(row,e.y);
   int t=(c.output==1||c.output==2)?row:raw;
   int u=(c.output==1||c.output==3)?row:raw;
   g.finish(t,e.y);fix3::observe(slot,probe,u,e.y);
 }
 static double priceAt(int q,int y){return ::price[q][y];}
};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");setup();
 auto a=files(part);vector<string>res(a.size());constexpr int N=size(channels);
 #pragma omp parallel for num_threads(3) schedule(dynamic)
 for(size_t k=0;k<a.size();k++){
  auto&m=a[k];auto nodes=readnode(nnfile(m.id));Input x(m);Extra w(m);auto ref=stream(m);
  Node<false,2>base;base.strength=3;base.load("path5/work");
  size_t j=0;auto v=make_unique<Pass[]>(N);
  for(size_t i=0;i<x.n;i++){
   auto&e=x[i];auto&s=w[i];
   if(s.flag&32){base.reset();for(int l=0;l<N;l++)v[l].reset();}
   if(j<nodes.size()&&nodes[j].at==i)base.begin(nodes[j++]);
   Atom f{};f.set(e,s);base.word=f;int tk=f.pass()?0:base.encodeTick(false);
   for(int l=0;l<N;l++)v[l].price(channels[l],f,e,s,tk,ref[i].q);
   if(!f.pass())base.net.write(base.state,f,base.feed,e.y);
  }
  assert(j==nodes.size());
  ostringstream t;t<<setprecision(15);
  for(int l=0;l<N;l++)for(int h=0;h<38;h++){
   auto&z=v[l].z[h];t<<m.id<<','<<channels[l].tag<<','<<h<<','<<z.n<<','<<z.gain<<",0,0,"<<z.d<<",0,0\n";
  }
  res[k]=t.str();if(k%10==0)cerr<<part<<" "<<k<<'\n';
 }
 report6("closed_"+part,"i,variant,task,n,bits,early,cost,changed,peak,na",res);
}
