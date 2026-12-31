// Order-averaged marginal gains on actual selected rows. No counterfactual changes to syntax.
#include "paths.hpp"
#include "AtgE4.h"
#include <map>
#include <iostream>
using namespace e4;
using namespace std;
using Z=int64_t;
int q[512][2];
struct Group {
  W count=0;
  Z saved24=0;
};
int main(int argc,char**argv){
 if(argc!=3)throw runtime_error("decompose dir out");
 string root=argv[1],dest=argv[2];
 for(U s=0;s<512;s++)for(U x=0;x<2;x++)q[s][x]=lround(-32768*log2(probability(x?s:511-s)));
 ofstream f(dest+"/attribution.csv");
 f<<"case,group,target,bins,all24,signSource24,signTarget24,same24,other24,reset24,lag1,lag2,lag3,lag4\n";
 ofstream g(dest+"/ablate.csv");
 g<<"case,group,baseQ15,full,same,different,signOnly,removeSign,removePriorSign,removeTargetSign\n";
 auto sign=[](U c){return c>=1299&&c<1307;};
 for(const Seq& seq:catalog(root)){
   if(seq.set>1)continue;
   struct Stats{W bins=0; Z all=0,source=0,target=0,same=0,other=0,reset=0,lag[4]{};};
   Stats s[C]{};
   W raw=0;Z save[7]{};
   frames(root,seq,[&](const auto& obs,int,W){
     uint16_t prev[4]{};
     for(auto& e:obs){
       U c=e.ctx;
       if(c>=C)continue;
       auto& t=s[c];
       int a[4];
       int masks[7]={15,0,0,0,0,0,0};
       for(int j=0;j<4;j++){
         a[j]=AtgE4::adjustment(4*c+j,prev[j]);
         U prior=prev[j]?prev[j]/2-1:C;
         masks[c==prior?1:2]|=1<<j;
         masks[(sign(c)||sign(prior))?3:4]|=1<<j;
         if(!sign(prior))masks[5]|=1<<j;
         if(!sign(c))masks[6]|=1<<j;
       }
       int d[16]{},cost[16]{};
       int r=e.state>>6;
       cost[0]=q[r][e.x];raw+=cost[0];
       for(int k=1;k<16;k++){
         d[k]=d[k&(k-1)]+a[__builtin_ctz(k)];
         int row=AtgE4::odds[(48+clamp(d[k],-48,48))*512+r];
         cost[k]=q[row][e.x];
       }
       for(int k=0;k<7;k++)save[k]+=cost[0]-cost[masks[k]];
       t.bins++;
       t.all+=24*(cost[0]-cost[15]);
       if(sign(c))t.target+=24*(cost[0]-cost[15]);
       for(int j=0;j<4;j++)if(a[j]){
         int z=0;
         for(int k=0;k<16;k++)if(!(k&(1<<j))){
           int n=__builtin_popcount(k);
           z+=(n==0||n==3?6:2)*(cost[k]-cost[k|(1<<j)]);
         }
         t.lag[j]+=z;
         U prior=prev[j]?prev[j]/2-1:C;
         if(sign(prior))t.source+=z;
         if(prior==C)t.reset+=z;
         else if(prior==c)t.same+=z;
         else t.other+=z;
       }
       for(int j=3;j;j--)prev[j]=prev[j-1];
       prev[0]=2+2*c+e.x;
     }
   });
   for(U c=0;c<C;c++){
     auto&t=s[c];
     if(!t.bins)continue;
     if(t.all!=t.same+t.other+t.reset||t.all!=t.lag[0]+t.lag[1]+t.lag[2]+t.lag[3])throw runtime_error("partition");
     f<<seq.name<<','<<seq.set<<','<<c<<','<<t.bins<<','<<t.all<<','<<t.source<<','<<t.target<<','
      <<t.same<<','<<t.other<<','<<t.reset;
     for(auto x:t.lag)f<<','<<x;
     f<<'\n';
   }
   g<<seq.name<<','<<seq.set<<','<<raw;
   for(auto x:save)g<<','<<x;
   g<<'\n';
 }
}
