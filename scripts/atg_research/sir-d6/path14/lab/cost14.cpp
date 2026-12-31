#include "cost14.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
struct Sample14{
 Meta m;Input x;Extra s;Prepared a;vector<Spot>nodes;
 Sample14(const Meta&l):m(l),x(l),s(l),nodes(node5::readnode(node5::nnfile(m.id))){
  ostringstream path;path<<"path4/work/signs/"<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";a.load12(path.str(),x,s);
 }
};
static double cpu(){timespec x;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&x);return x.tv_sec+x.tv_nsec*1e-9;}
template<int F> __attribute__((noinline)) void run(const Sample14&d,int cycle,int idx,ostream&out){
 prism13::Engine<false,F> u;u.prepare(".");
 auto&m=d.m;size_t a=0,b=0;int frames=0;double bits=0,ep=0;uint64_t hash=0;
 double start=cpu();
 for(size_t j=0;j<d.x.n;j++){
  auto e=d.x[j];auto&s=d.s[j];int y=e.y;e.y^=1;
  int r;
  if constexpr(F==Blank)r=e.role==37?512:e.r;
  else{
   if(s.flag&32){u.reset();frames++;}
   if(b<d.nodes.size()&&d.nodes[b].at==j)u.begin(d.nodes[b++]);
   if(e.role==37&&(s.line==4160||s.line==4648))d.a.v.at(a++).feed(u);
   r=u.query(e,s);u.commit(y);
  }
  hash=11400714819323198485ULL*hash+r;
  double fee=price[r][y];bits+=fee;
  if(e.role==37)ep+=fee;
 }
 double time=cpu()-start;
 if constexpr(F!=Blank)if(frames!=m.frames||b!=d.nodes.size()||a!=d.a.v.size()||u.hist.ongoing)abort();
 out<<m.id<<','<<F<<','<<cycle<<','<<idx<<','<<d.x.n<<','<<time<<','<<bits<<','<<ep<<','<<hash<<'\n';
}
int main(){
 setup();auto list=files("select");
 using Fn=void(*)(const Sample14&,int,int,ostream&);
 constexpr int core=DropBank|DropSpace|DropMean|DropOnline|DropFinal|DropRoute;
 vector<Fn>f={run<Blank>,run<0>,run<DropFinal>,run<DropWrite>,run<DropOnline>,run<DropBank>,run<DropRoute>,run<DropMean>,run<DropSpace>,run<DropNode>,run<DropMove>,run<DropRead|DropWrite>,run<DropWrite|DropOnline>,run<core>,run<core|DropWrite>,run<DropWrite|DropRead|DropOnline|DropFinal|DropMean|DropBank|DropNode>};
 ostringstream out;out<<setprecision(16)<<"i,off,cycle,slot,n,secs,bits,ep,hash\n";
 int tc=0;
 for(auto&m:list){
  Sample14 d(m);bool budget=m.id==32||m.id==35||m.id==62||m.id==65||m.id==86||m.id==88||m.id==117||m.id==120;
  for(int s=0;s<=(budget?4:0);s++){
   for(int k=0;k<int(f.size());k++){
    int j=(k+(s-1)*4+tc)%int(f.size());if(!s)j=k;
    else if(s%2==0)j=(tc+(s-1)*4+16-k)%16;
    f[j](d,s,k,out);
   }
  }
  if(budget)tc+=2;
  cerr<<m.id<<' '<<budget<<' '<<cpu()<<endl;
 }
 string a=out.str();p5::save5("path14/tables/drop.csv",a.data(),a.size());
}
