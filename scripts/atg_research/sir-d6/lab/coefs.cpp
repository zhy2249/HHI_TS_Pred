#include "coeff.hpp"
#define CM_TRAINER 1
#include "../../sir-d5/meta/E10Probability.h"
struct Stat{double x=0,h=0;};
struct Bin{Stat b[3];int step[3];};
int main(){
 ofstream out("tables/coeff_survey.csv");out<<setprecision(15)<<"i,granularity,metric,level,actual,cost,n\n";
 vector<vector<Bin>>store(2*Fd);
 for(int j=0;j<Fd;j++){
  store[j].resize(64*8);store[Fd+j].resize(1363*64);
 }
 double move[512][2][49]{};
 for(int r=0;r<512;r++)for(int q=-24;q<=24;q++){
  int w=e10::oddsRow(r,q+48);
  move[r][0][q+24]=log2((1023-2.*w)/(1023-2.*r));
  move[r][1][q+24]=log2((2.*w+1)/(2.*r+1));
 }
 for(int pass:{0,1}){
  if(pass)for(auto&s:store)for(auto&v:s)for(int j=0;j<3;j++){
   auto&a=v.b[(j+1)%3];auto&b=v.b[(j+2)%3];
   v.step[j]=clamp(lround(16/log(2.)*(a.x+b.x)/(a.h+b.h+16.)),-24L,24L)+24;
  }
  ifstream list("work/train.txt");Meta m;int cnt=0;
  while(m.next(list)){
   Input a(m);Extra z(m);int k=fold(m.seq);
   int count[8]{};double cost[2*Fd][8]{},charge[8]{};
   for(int i=0;i<int(a.n);i++){
    auto&e=a[i];if(which(e)<0)continue;
    Features f;f.make(e,z[i]);
    int target=f.target;count[target]++;
    double p=p0(e),delta=e.y-p,curv=p*(1-p);charge[target]-=log2(e.y?p:1-p);
    int adj[2]={target*64,e.c*64};
    for(int j=0;j<Fd;j++){
     int idx=f.idx[j];assert(idx<64&&idx>=0);
     for(int l=0;l<2;l++){
      auto&v=store[j+l*Fd][adj[l]+idx];
      if(!pass){v.b[k].x+=delta;v.b[k].h+=curv;}
      else cost[j+l*Fd][target]+=move[e.r][e.y][v.step[k]];
     }
    }
   }
   if(pass)for(int j=0;j<2*Fd;j++)for(int u=0;u<8;u++)out<<m.id<<','<<j/Fd<<','<<keynames[j%Fd]<<','<<u<<','<<cost[j][u]<<','<<charge[u]<<','<<count[u]<<'\n';
   if(++cnt%10==0)cerr<<pass<<":"<<cnt<<endl;
  }
 }
}
