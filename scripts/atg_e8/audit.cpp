// Retrospective reproduction of E4.1 and two different kinds of ablation.
// Build against the E4 study's frozen paths.hpp and AtgE4.h.
#include "paths.hpp"
#include "AtgE4.h"
#include <map>
#include <iostream>
#include <iomanip>
#include <array>
#include <sstream>
using namespace std;
using namespace e4;
struct Tot { uint64_t n=0,rbsp=0; double cost[12]{},exact=0; };
int main(int argc,char**argv){
  if(argc!=3)return 2;
  string er=argv[1],root=argv[2]; map<unsigned,int> lut[4][4];
  string names[]={"static","value","context","full"};

  double val[512][2]; int q15[512][2];
  for(int r=0;r<512;r++)for(int b=0;b<2;b++){
    val[r][b]=-log2(probability(b?r:511-r));q15[r][b]=lround(val[r][b]*32768);
  }
  for(int m=0;m<4;m++)for(int j=0;j<4;j++){
    ifstream f(root+"/"+names[m]+"/table"+to_string(j)+".txt");
    if(!f)throw runtime_error("table");
    int u,c,t,d;string rest;
    while(f>>u>>c>>t>>d){
      getline(f,rest);
      lut[m][u][c*65536u+t]=d;
      if(m==3 && AtgE4::adjustment(4*c+u,t)!=d)throw runtime_error("table mismatch");
    }
  }
  Tot a[2];array<map<unsigned,array<int,2>>,4> fit;
  ofstream g(root+"/recover.csv");
  g<<"lag,count,train_supported,hard,hard_correct,prior_bits,posterior_bits,correct\n";
  array<array<double,7>,4> rec{};
  ofstream h(root+"/per_case.csv");
  h<<"case,set,bits,static,value,context,full,full15,same,diff,noPriorSign,noTargetSign,sign_edge,eps0,eps1\n";
  h<<setprecision(12);
  for(int group=0;group<2;group++)for(auto seq:catalog(er)){
    if(seq.set!=group)continue;
    Tot z;
    frames(er,seq,[&](const auto& obs,int,W bits){
      z.rbsp+=bits; W history=0; int gap=0;
      for(auto x:obs){
        if(x.ctx==EP){gap++;continue;}
        if(x.ctx==END)continue;
        int p=x.state>>6,y=x.x,c=x.ctx;
        z.n++;int coeff[10]{};
        for(int j=0;j<4;j++){
          int t=(history>>(16*j))&65535;
          int pc=(t>>1)-1;
          if(t){
            unsigned pair=(c<<16)|pc,global=0xffff0000u|pc;
            if(!group){fit[j][pair][t&1]++;fit[j][global][t&1]++;}
            else {
              auto prior=fit[j][global];
              auto cond=fit[j][pair];
              double p0=(prior[t&1]+.5)/(prior[0]+prior[1]+1.);
              double phat=(cond[t&1]+16*p0)/(cond[0]+cond[1]+16);
              auto& b=rec[j];
              b[0]++;b[1]+=cond[0]+cond[1]>0;
              bool fixed=!min(cond[1],cond[0])&&max(cond[1],cond[0])>=32;
              b[2]+=fixed;b[3]+=fixed&&cond[t&1];b[4]+=-log2(p0);b[5]+=-log2(phat);b[6]+=phat>0.5 || (phat==0.5 && (t&1)==0);
            }
          }
          int keys[4]={0,t?2+(t&1):0,t>>1,t};
          int d=AtgE4::adjustment(4*c+j,t);
          for(int m=0;m<3;m++){
            const auto& tab=lut[m][j];
            auto it=tab.find(c*65536u+keys[m]);if(it!=tab.end())coeff[m]+=it->second;
          }
          coeff[3]+=d;
          if(c==pc)coeff[5]+=d;
          else coeff[6]+=d;
          if(pc<1299||pc>=1307)coeff[7]+=d;
          if(c<1299||c>=1307)coeff[8]+=d;
          if(pc>=1299&&pc<1307)coeff[9]+=d;
        }
        const int r=AtgE4::row(p,c,history,4);
        for(int k=0;k<10;k++){
          const int v=AtgE4::odds[512*(48+clamp(coeff[k],-48,48))+p];
          if(k<4)z.cost[k]+=val[p][y]-val[v][y];
          else z.cost[k]+=(q15[p][y]-q15[k==4?r:v][y])/32768.;
        }
        z.cost[10+(gap>0)]+=val[p][y]-val[r][y];
        gap=0;history=AtgE4::advance(history,c,y);
      }
    });
    auto& target=a[group];
    target.rbsp+=z.rbsp;target.n+=z.n;
    h<<seq.name<<","<<group<<","<<z.rbsp;
    for(int i=0;i<12;i++){target.cost[i]+=z.cost[i];h<<","<<z.cost[i];} h<<"\n";
  }
  for(int j=0;j<4;j++){
    g<<setprecision(12)<<j+1;
    for(double x:rec[j])g<<","<<x;
    g<<"\n";
  }
  ofstream out(root+"/original.csv");
  out<<"set,n,bits,static,value,context,full,full15,same,diff,noPriorSign,noTargetSign,sign_edge,eps0,eps1\n";
  for(int group=0;group<2;group++){
    out<<group<<","<<a[group].n<<","<<a[group].rbsp<<setprecision(14);
    for(double x:a[group].cost)out<<","<<x;
    out<<"\n";
  }
}
