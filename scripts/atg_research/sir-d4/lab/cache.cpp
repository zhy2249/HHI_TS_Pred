#include "scores.hpp"
int main(int argc,char**argv){
 setup();int nf=define();string mode=argv[1],label=argv[2];Program model[5];bool testing=mode=="audit";int used=testing?1:4;
 for(int i=0;i<used;i++){
  model[i].read(argv[i+3]);assert(model[i].fold==(testing?9:i));
 }
 for(auto&s:segments)if((s.title>=4)==testing){
  auto&P=model[testing?0:s.title];ofstream w("work/"+s.id+"."+label,ios::binary);
  stream(s,[&](const Record&e,const Bus&b){
   U k[NF];assert(build(e,b,k)==nf);
   signed char dest[32]{};int m=0;
   for(auto&set:P.tab[e.task]){
    for(auto&term:set)dest[m++]=term.v[k[term.k]&(P.n-1)];
    m+=P.rounds-int(set.size());
   }
   assert(m<=32);w.write((char*)dest,m);
  });assert(w);
 }
}
