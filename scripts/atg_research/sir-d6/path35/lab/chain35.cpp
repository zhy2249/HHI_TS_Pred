#include "tail35.hpp"
namespace special35{
struct Row {
 alignas(32) int16_t b[6][34];
 inline int evaluate(const Fields&v,int k)const{
  auto&p=b[k-2];int a=0;
  #pragma omp simd reduction(+:a)
  for(int i=0;i<34;i++)a+=int(v.feat[i])*p[i];
  return a;
 }
};
static_assert(sizeof(Row)==416);
struct Trial{
 gradient35::Learning active;
 Measure me;
 int peak=0,total=0;double cost[8]{};
 void reset(bool init){
  if(!init)me.flush();
  peak=max(peak,active.peak);total+=active.n;
  active=gradient35::Learning();
 }
};
void run(){
 ifstream f("path35/work/formula.i16",ios::binary|ios::ate);assert(f);int n=f.tellg()/(34*6*2);f.seekg(0);vector<Row>laws(n);
 for(auto&v:laws)f.read((char*)v.b,34*6*2);assert(f&&f.peek()==EOF);
 auto ls=files("select");vector<string>out(ls.size());double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,"select");int frame=-1;Handle h;h.load();
  vector<Trial>set(n+1);
  for(int i=0;i<d.x.n;i++){
   auto&e=d.x[i];auto&s=d.s[i];int y=e.y;
   if(frame!=e.seq){for(auto&v:set)v.reset(frame<0);frame=e.seq;h.reset();}
   int original=h.ask(e,s,d.score[i],d.signedSum[i]);
   if(which(e)<0)for(auto&v:set)v.me.post(original,y,!frame,e.role==37);
   else{
    int k=h.p.k;
    for(int ix=0;ix<=n;ix++){
     auto&z=set[ix];int score=(k<2||ix==n)?h.p.memory.partial:laws[ix].evaluate(h.field,k);
     int q=z.active.prepare(one,k,score,e.u,h.p.memory.current,h.p.weights.rates);
     z.active.post(one,k,y,q);
     if(ix==n)assert(q==original);
     z.me.post(q,y,!frame,false);z.cost[k]+=price[original][y]-price[q][y];
    }
   }
   h.update(e,y);
  }
  ostringstream o;o<<setprecision(15);
  for(int ix=0;ix<=n;ix++){
   auto&r=set[ix];r.reset(false);
   o<<m.id<<','<<ix<<','<<r.me.digest<<','<<r.me.total<<','<<r.me.cost<<','<<r.me.first<<','<<r.peak<<','<<r.total;
   for(double t:r.cost)o<<','<<t;o<<'\n';
  }
  out[j]=o.str();if(j%6==0)cerr<<j<<' '<<omp_get_wtime()-t0<<endl;
 }
 string z="i,id,digest,payload,cost,first,peak,calls,k0,k1,k2,k3,k4,k5,k6,k7\n";for(auto&v:out)z+=v;
 p5::save5("path35/tables/chain.csv",z.data(),z.size());
}
}
int main(){setup();pull29::load();special35::run();}
