#include "pool13.hpp"
using namespace pool13;
namespace fractional{
struct Group{
 int task=-1;
 Cov13 stats{};
};
struct Ledger{
 int32_t id,task;double count;
 float g[48]{},h[1176]{};
 void add(int i,const Group&z){
  id=i;task=z.task;count=z.stats.n;
  int t=0;
  for(int j=0;j<48;j++){
   g[j]=z.stats.g[j];
   for(int k=0;k<=j;k++)h[t++]=z.stats.h[j][k];
  }
  assert(t==1176&&task>=0);
 }
};
static_assert(sizeof(Ledger)==4912);
void region(const Meta&m){
 string fn=dest(m.id)+".id";
 struct stat st;if(stat(fn.c_str(),&st)==0&&st.st_size>0&&st.st_size%4912==0)return;
 auto memory=make_unique<Group[]>(1362);auto seq=make_unique<Dynamic[]>(1362);
 Input13 reader;reader.apply(m,[&](auto&s,bool clear){
  auto&z=memory[s.c];auto&u=seq[s.c];
  if(clear)u=Dynamic{};
  assert(z.task<0||z.task==s.t);
  z.task=s.t;float x[C13];u.read(s,x);z.stats.add(x,s.y,s.q);
 });
 vector<Ledger> v;
 for(int i=0;i<1362;i++)if(memory[i].task>=0)v.emplace_back().add(i,memory[i]);
 p5::save5(fn,v.data(),v.size()*sizeof(Ledger));
}
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto v=files(part);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int k=0;k<int(v.size());k++){fractional::region(v[k]);if(k%8==0)cerr<<k<<endl;}
}
