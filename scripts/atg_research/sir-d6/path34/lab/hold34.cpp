#include "label28.hpp"
#include "joint29.hpp"
#include "hold34.hpp"
namespace guard34{
using namespace quick28;
struct Unit{
 united30::Wrapper<4,4,0> ctrl;
 Memory h;Measure me;
 int prev=-1,changes=0;double bygroup[3]={};int maxId=0;
 void reset(bool first){
  if(!first)me.flush();h.clear();ctrl.reset();prev=-1;
 }
};
void test(){
 vector<Policy> plans={{0,0}};
 for(int kind: {1,3,4,5,7,8,11})for(int path=0;path<4;path++){
  for(int keep:{0,224})for(int v:{-16,16})plans.push_back({kind,v,path,keep});
 }
 auto ls=files("select");double t0=omp_get_wtime();vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,"select");vector<Unit> u(plans.size());
  u[0].ctrl.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  for(int l=1;l<u.size();l++)u[l].ctrl.weights=u[0].ctrl.weights;
  int frame=-1;
  for(int i=0;i<d.x.n;i++){
   auto&e=d.x[i];auto&s=d.s[i];
   if(e.seq!=frame){for(auto&t:u)t.reset(frame<0);frame=e.seq;}
   if(e.role==37){for(auto&t:u)t.me.post(512,e.y,!frame,true);continue;}
   int choice=0,g=st2::family[e.c],role=e.role,id=u[0].ctrl.weights.fixed.slot[e.c],q=0;
   int cclass=united30::coeff(role)?0:role<=3?1:2;
   for(int a=0;a<plans.size();a++){
    auto&v=u[a];auto&p=v.ctrl;auto plan=plans[a];
    if(!a||plans[a-1].kind!=plan.kind){
     choice=group(plan.kind,id,g,role,e.phase,e.plane,e.depth,s.val[7],e.lw+e.lh,e.u);
     assert(choice>=0&&choice<160);
    }
    v.changes+=v.prev>=0&&choice!=v.prev;v.prev=choice;v.maxId=max(v.maxId,choice);
    p.amount=d.score[i];p.secondary=d.signedSum[i];
    auto current=v.h.read(choice);
    if(a==0)assert(!memcmp(&current,&p.memory.h.h[0],16));
    p.memory.h.h[0]=current;
    int b=p.query(e,s);p.commit(e.y);
    v.h.post(choice,plan,current,p.memory.h.h[0],e.y,b,e.u,p.weights.fixed.get(e.c));v.me.post(b,e.y,!frame,false);
    if(!a)q=b;
    v.bygroup[cclass]+=price[q][e.y]-price[b][e.y];
   }
  }
  ostringstream o;o<<setprecision(15);
  for(int a=0;a<u.size();a++){
   auto&v=u[a];auto&t=v.me;t.flush();
   o<<m.id<<','<<plans[a].kind<<','<<plans[a].path<<','<<plans[a].keep<<','<<plans[a].frac<<','<<t.digest<<','<<t.total<<','<<t.cost<<','<<t.first<<','<<v.h.moves<<','<<v.h.clips<<','<<v.h.capped<<','<<v.changes<<','<<v.maxId<<','<<v.bygroup[0]<<','<<v.bygroup[1]<<','<<v.bygroup[2]<<'\n';
  }
  out[j]=o.str();
  if(j%5==0)cerr<<j<<' '<<omp_get_wtime()-t0<<endl;
 }
 string r="i,kind,path,keep,frac,digest,payload,cost,first,n,reads,writes,changes,top,coef,part,other\n";for(auto&z:out)r+=z;
 p5::save5("path34/tables/hold.csv",r.data(),r.size());
}
}
int main(){setup();pull29::load();guard34::test();}
