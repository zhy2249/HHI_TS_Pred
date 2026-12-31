#include "pool13.hpp"
using namespace pool13;
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);vector<string>rows(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  Input13 f;auto&m=list[i];auto st=make_unique<Dynamic[]>(1362);auto state=make_unique<Cov13[]>(37);
  string file=dest(m.id);ifstream memo(file+".snap");
  if(memo&&getline(memo,rows[i])&&rows[i].size()>23){rows[i]+="\n";continue;}
  uint64_t key=f.apply(m,[&](auto&x,bool first){
   if(first)st[x.c]=Dynamic{};
   float o[C13];st[x.c].read(x,o);state[x.t].add(o,x.y,x.q);
  });
  rows[i]=to_string(m.id)+","+to_string(m.n)+","+to_string(key)+","+to_string(f.changed)+"\n";
  p5::save5(file+".mom",state.get(),37*sizeof(Cov13));p5::save5(file+".snap",rows[i].data(),rows[i].size());if(i%10==0)cerr<<i<<endl;
 }
 string a="i,n,digest,role_changed\n";for(auto&s:rows)a+=s;p5::save5("path13/tables/cap_"+part+".csv",a.data(),a.size());
}
