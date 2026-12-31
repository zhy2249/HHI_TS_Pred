#include "prior16.hpp"
using namespace prior16;
int main(int argc,char**argv){
 assert(argc==4);ifstream cases(argv[1]);assert(cases);
 string root=argv[2],part=argv[3];
 Teacher t;t.load(root+"/../sir-d5/meta/teacher.txt");
 struct Op{int counts[354]{};};
 ostringstream out;out<<"i,g,j,seen\n";
 Meta m;
 while(m.next(cases)){
  string id=to_string(m.id);id=string(3-id.size(),'0')+id;Keys z(m.file,root+"/path16/work/"+part+"/"+id);
  Input x(m);Op a;
  for(size_t i=0;i<x.n;i++){
   auto&e=x[i];if(e.role==37)continue;
   int g=st2::family[e.c];auto*v=z.next(g);
   for(int j=0;j<width[g];j++)a.counts[t.start[g]+j]+=v[j]!=255;
  }
  assert(z.end());
  for(int g=0;g<20;g++)for(int j=0;j<width[g];j++)out<<m.id<<','<<g<<','<<j<<','<<a.counts[t.start[g]+j]<<'\n';
 }
 ofstream f(root+"/path16/work/"+part+"_seen.csv");f<<out.str();assert(f);
}
