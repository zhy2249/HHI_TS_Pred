#include "label28.hpp"
#include "joint29.hpp"
#include "deploy35.hpp"
namespace trial35{
using namespace quick28;
template<int B>struct Item{
 batch35::Run<B> model;
 string label;Measure me;
 int held=0,maxH=0;double cost[4]{};
 void init(int mode,const string&name,uint64_t expect){
  label=name;model.settings=batch35::plans[max(mode,0)];
  assert(model.settings.banks==B);
  model.weights.load((mode<0?"path34/work/R2p0":"path35/work/"+name)+string(".bin"),expect);
 }
 void begin(bool first){if(!first)me.flush();model.reset();}
 void push(const Event&e,const Side&s,int a,int c){
  model.amount=a;model.secondary=c;
  int r=model.query(e,s);model.commit(e.y);
  me.post(r,e.y,!e.seq,e.role==37);
  if(e.role==37)return;
  int j=model.k;held+=j>=0&&batch35::hold(model.settings.end,j,e.y);
  cost[j<0?0:min(3,j+1)]+=price[r][e.y];
 }
 void send(ostringstream&out,int id){
  me.flush();out<<id<<','<<label<<','<<me.digest<<','<<me.total<<','<<me.cost<<','<<me.first<<','<<held;
  for(double t:cost)out<<','<<t;out<<'\n';
 }
};
void run(int argc,char**argv){
 auto ls=files("select");double t0=omp_get_wtime();vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,"select");int frame=-1;
  vector<Item<4>>v;vector<Item<8>>w;
  v.emplace_back().init(-1,"Radius34",11419222111338631622ULL);
  for(int i=1;i<argc;i+=3){
   int key=stoi(argv[i]);unsigned long long stamp=stoull(argv[i+2]);
   if(batch35::plans[key].banks==4)v.emplace_back().init(key,argv[i+1],stamp);
   else w.emplace_back().init(key,argv[i+1],stamp);
  }
  for(int i=0;i<d.x.n;i++){
   auto&e=d.x[i];auto&s=d.s[i];
   if(e.seq!=frame){for(auto&g:v)g.begin(frame<0);for(auto&g:w)g.begin(frame<0);frame=e.seq;}
   for(auto&g:v)g.push(e,s,d.score[i],d.signedSum[i]);
   for(auto&g:w)g.push(e,s,d.score[i],d.signedSum[i]);
  }
  ostringstream text;text<<setprecision(15);
  for(auto&g:v)g.send(text,m.id);for(auto&g:w)g.send(text,m.id);
  out[j]=text.str();
  if(j%7==0)cerr<<j<<' '<<omp_get_wtime()-t0<<endl;
 }
 string s="i,label,digest,bits,cost,first,held,other,sig,gt1,tail\n";for(auto&v:out)s+=v;
 p5::save5("path35/tables/score.csv",s.data(),s.size());
}
}
int main(int argc,char**argv){setup();pull29::load();trial35::run(argc,argv);}
