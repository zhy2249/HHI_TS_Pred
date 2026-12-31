#include "label28.hpp"
#include "joint29.hpp"
#include "view35.hpp"
#include "sum35.hpp"
namespace gradient35{
using namespace quick28;
struct Spec {Spec(Plan p):key(p){} Plan key;Learning m;Measure w;double parts[3]{};int opens=0,peak=0;};
template<int B>void apply(int id,string name,uint64_t stamp,const string&part){
 auto ls=files(part);vector<string>out(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,part);int frame=-1;
  test35::Run<B> p;
  p.settings=batch35::plans[std::max(0,id)];
  p.weights.load(id<0?"path34/work/R2p0.bin":"path35/work/"+name+".bin",stamp);
  vector<Spec> v;v.emplace_back(Plan{0,0});v.emplace_back(Plan{1,0});
  for(int plan=2;plan<=6;plan++)for(int shift:{-1,0,1})v.emplace_back(Plan{plan,shift});
  for(int k=0;k<d.x.n;k++){
   auto&e=d.x[k];auto&s=d.s[k];int y=e.y;
   if(e.seq!=frame){
    for(auto&r:v){
     if(frame>=0)r.w.flush();
     r.peak=max(r.peak,r.m.peak);r.opens+=r.m.n;r.m=Learning();
    }
    frame=e.seq;p.reset();
   }
   p.amount=d.score[k];p.secondary=d.signedSum[k];
   int b=p.query(e,s);p.commit(e.y);
   if(which(e)<0){
    for(auto&r:v)r.w.post(b,y,frame==0,e.role==37);
    continue;
   }
   for(auto&r:v){
    int q=r.m.prepare(r.key,p.k,p.memory.partial,e.u,p.memory.current,p.weights.rates);
    r.m.post(r.key,p.k,y,q);
    if(r.key.schedule==1){assert(b==q);assert(!memcmp(&p.memory.live[e.role],&r.m.banked[std::min(4,p.k)],16));}
    r.w.post(q,y,frame==0,false);r.parts[std::min(2,p.k)]+=price[b][y]-price[q][y];
   }
  }
  ostringstream o;o<<setprecision(15);
  for(auto&r:v){
   r.w.flush();r.opens+=r.m.n;r.peak=max(r.peak,r.m.peak);
   o<<m.id<<','<<name<<','<<r.key.schedule<<','<<r.key.shift<<','<<r.w.digest<<','<<r.w.total<<','<<r.w.cost<<','<<r.opens<<','<<r.peak;
   for(double q:r.parts)o<<','<<q;o<<'\n';
  }
  out[j]=o.str();
 }
 string z="i,model,plan,shift,digest,payload,fee,reads,peak,sig,gt1,tail\n";for(auto&v:out)z+=v;
 p5::save5("path35/tables/feedback_"+name+".csv",z.data(),z.size());
 cerr<<name<<' '<<omp_get_wtime()-t<<endl;
}
}
int main(int argc,char**argv){
 setup();pull29::load();
 for(int i=1;i<argc;i+=3){
  int k=stoi(argv[i]);auto name=string(argv[i+1]);auto stamp=stoull(argv[i+2]);
  if(k<0||batch35::plans[k].banks==4)gradient35::apply<4>(k,name,stamp,"select");
  else gradient35::apply<8>(k,name,stamp,"select");
 }
}
