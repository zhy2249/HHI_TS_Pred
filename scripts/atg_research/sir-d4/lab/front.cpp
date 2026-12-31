#include "scores.hpp"
inline int scaled(int d,int n){return (d<0?-1:1)*((abs(d)*n+8)>>4);}
int main(int argc,char**argv){
 setup();int nf=define();string mode=argv[1],label=argv[2];ofstream f("tables/"+label+".csv");header(f);
 Program model[5];bool testing=mode=="audit";int used=testing?1:4;
 for(int i=0;i<used;i++){
  model[i].read(argv[i+3]);assert(model[i].fold==(testing?9:i));
 }
 for(auto&s:segments)if((s.title>=4)==testing){
  auto&P=model[testing?0:s.title];vector<string>names;
  vector<pair<int,int>> agg;
  for(int k=1;k<=P.rounds;k++)if(k==1||k==3||k==5||k==P.rounds){
   for(int n:{8,12})agg.push_back({k,n});
   if(k==P.rounds)agg.push_back({k,16});
  }
  for(char m:P.names)for(auto [k,n]:agg)names.push_back(string(1,m)+to_string(k)+"u"+to_string(n));
  Table0 acc(names);
  stream(s,[&](const Record&e,const Bus&b){
   auto*out=acc.ref0(e);U k[NF];assert(build(e,b,k)==nf);
   for(auto&set:P.tab[e.task]){
    int d=0,j=0;
    for(auto [length,strength]:agg){
     while(j<length&&j<(int)set.size()){auto&z=set[j++];d+=z.v[k[z.k]&(P.n-1)];}
     (out++)->push(e.t>>11,e.b,scaled(d,strength),j);
    }
   }
  });acc.write(f,s.i);
 }
 assert(f);
}
