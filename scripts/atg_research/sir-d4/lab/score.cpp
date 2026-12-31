#include "score.hpp"
int main(int argc,char**argv){
 setup();int nf=define();string mode=argv[1],label=argv[2];ofstream f("tables/"+label+".csv");header(f);
 Program model[5];bool testing=mode=="audit";int used=testing?1:4;
 for(int i=0;i<used;i++){
  model[i].read(argv[i+3]);assert(model[i].fold==(testing?9:i));
 }
 for(auto&s:segments)if((s.title>=4)==testing){
  auto&P=model[testing?0:s.title];vector<string>names;
  for(char m:P.names)for(int k=1;k<=P.rounds;k++)names.push_back(string(1,m)+to_string(k));
  Table0 acc(names);
  stream(s,[&](const Record&e,const Bus&b){
   auto*out=acc.ref0(e);U k[NF];assert(build(e,b,k)==nf);
   for(auto&set:P.tab[e.task]){
    int d=0;
    for(int j=0;j<P.rounds;j++){
     if(j<(int)set.size())d+=set[j].v[k[set[j].k]&(P.n-1)];
     (out++)->push(e.t>>11,e.b,d,min(j+1,int(set.size())));
    }
   }
  });
  acc.write(f,s.i);
 }
 assert(f);
}
