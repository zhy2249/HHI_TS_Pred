#include "signal12.hpp"
using namespace study12;
void signals(const Meta&m){
 string fn=dest(m.id)+".signal";struct stat sb;if(!stat(fn.c_str(),&sb)&&size_t(sb.st_size)==sizeof(Gram12)*49)return;
 auto rows=charged(m);
 auto cur=make_unique<Local12[]>(49);auto stats=make_unique<Gram12[]>(49);
 auto memory=make_unique<State12[]>(1412);
 for(auto&v:rows){
  if(v.start)fill_n(memory.get(),1412,State12{});
  if(v.task==37||v.task==38)continue;
  alignas(64)float z[L12];
  auto&g=memory[v.c==1362?v.c+v.task:v.c];
  g.query(v,z);cur[v.task].add(v,z,stats[v.task]);
 }
 for(int i=0;i<49;i++)cur[i].flush(stats[i]);
 p5::save5(fn,stats.get(),49*sizeof(Gram12));
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){signals(list[i]);if(i%10==0)cerr<<i<<endl;}
}
