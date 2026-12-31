#include "label28.hpp"
#include "joint29.hpp"
#include "reader34.hpp"
namespace angle34{
using namespace quick28;
struct Track{
 Measure w;
 double mass[3]{};
 void begin(bool cold){if(!cold)w.flush();}
 int count=0;
};
template<int N>struct Term:Track {
 string name;
 fieldwire::Wrapper<N,4,false> p;
 void init(int mode,string tag,uint64_t key){name=tag;p.mode=mode;p.weights.load((mode<0?"path30/work/":"path34/work/")+tag+".bin",key);if(mode<0)p.mode=0;}
 int post(const Event&e,const Side&s,int a,int b){
  p.amount=a;p.secondary=b;int q=p.query(e,s);p.commit(e.y);w.post(q,e.y,!e.seq,e.role==37);
  if(e.role!=37){mass[e.role==31?0:which(e)>=0?1:2]+=price[q][e.y];count++;}
  return q;
 }
 void start(bool cold){begin(cold);p.reset();}
 void save(ostringstream&o,int id){
  w.flush();o<<id<<','<<name<<','<<w.digest<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<mass[0]<<','<<mass[1]<<','<<mass[2]<<','<<count<<'\n';
 }
};
void check(int argc,char**argv){
 auto ls=files("select");vector<string>out(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,"select");int frame=-1;
  vector<Term<4>> v;vector<Term<5>> other;
  v.emplace_back().init(-1,"Slim30",4232266631994003532ULL);
  for(int i=1;i<argc;i+=3){
   int c=stoi(argv[i]);if(c==8)other.emplace_back().init(c,argv[i+1],stoull(argv[i+2]));
   else v.emplace_back().init(c,argv[i+1],stoull(argv[i+2]));
  }
  for(int l=0;l<d.x.n;l++){
   auto&e=d.x[l];auto&s=d.s[l];
   if(e.seq!=frame){
    for(auto&r:v)r.start(frame<0);
    for(auto&r:other)r.start(frame<0);
    frame=e.seq;
   }
   for(auto&r:v)r.post(e,s,d.score[l],d.signedSum[l]);
   for(auto&r:other)r.post(e,s,d.score[l],d.signedSum[l]);
  }
  ostringstream ss;ss<<setprecision(15);
  for(auto&r:v)r.save(ss,m.id);
  for(auto&r:other)r.save(ss,m.id);
  out[j]=ss.str();
  if(j%5==0)cerr<<j<<' '<<omp_get_wtime()-t<<endl;
 }
 string txt="i,label,digest,payload,cost,first,sig,gt,remaining,n\n";for(auto&z:out)txt+=z;
 p5::save5("path34/tables/orbit.csv",txt.data(),txt.size());
}
}
int main(int argc,char**argv){setup();pull29::load();angle34::check(argc,argv);}
