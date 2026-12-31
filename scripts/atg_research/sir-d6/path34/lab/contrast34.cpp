#include "label28.hpp"
#include "joint29.hpp"
#include "wire30.hpp"
#include "orbit34.hpp"
namespace contrast34{
using namespace quick28;
constexpr int Slots=4*32*16;
struct Matrix {
 double sum[Slots][64][3]{};
 void add(const Event&e,const Side&s,int q){
  const auto*t=s.val;
  int row=(std::min(3,int(t[12]))*32+std::min(31,t[2]+t[3]))*16+t[8];
  int j=orbit34::zone(t[2],t[3],t[4],t[5]);
  assert(row>=0&&row<Slots);
  double p=prior27(q);auto&z=sum[row][j];z[0]+=e.y-p;z[1]+=p*(1-p);z[2]++;
 }
};
void collect(string part){
 auto ls=files(part);vector<string>txt(ls.size());double time=omp_get_wtime();
 auto out=make_unique<Matrix[]>(part=="train"?2:ls.size());
 #pragma omp parallel for num_threads(2)schedule(static,1)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,part);united30::Wrapper<4,4,0>p;p.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  int f=-1;Measure charge;
  for(int i=0;i<d.x.n;i++){
   auto&e=d.x[i];auto&s=d.s[i];
   if(e.seq!=f){if(f!=-1)charge.flush();p.reset();f=e.seq;}
   p.amount=d.score[i];p.secondary=d.signedSum[i];
   int q=p.query(e,s);p.commit(e.y);charge.post(q,e.y,!f,e.role==37);
   if(which(e)>=0)out[part=="train"?omp_get_thread_num():j].add(e,s,q);
  }
  charge.flush();txt[j]=to_string(m.id)+","+to_string(charge.digest)+","+to_string(charge.total)+"\n";
 }
 int n=ls.size();
 if(part=="train"){
  auto*x=(double*)&out[0],*y=(double*)&out[1];
  for(int j=0;j<sizeof(Matrix)/8;j++)x[j]+=y[j];n=1;
 }
 string s="i,digest,payload\n";for(auto&v:txt)s+=v;
 p5::save5("path34/tables/contrast_"+part+".csv",s.data(),s.size());
 p5::save5("path34/work/"+part+".cells",out.get(),sizeof(Matrix)*n);
 cerr<<part<<' '<<omp_get_wtime()-time<<endl;
}
}
int main(){setup();pull29::load();contrast34::collect("train");contrast34::collect("select");}
