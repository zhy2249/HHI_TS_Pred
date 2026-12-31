#include "ERFields.h"
#include <cstdio>
#include <cstdlib>
namespace e10 {
const uint16_t acquisition[48]={0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,511};
unsigned State::additive(unsigned,unsigned,unsigned r,const BinProbModel_Std&)const{return r;}
struct RItem{uint16_t r,y,x[ER_DIM];};
constexpr int erCap=8192;
struct Reservoir {
 RItem* records[14]{};
 unsigned population[14]{},seed[14]{};
 int draw(int j){
  auto n=population[j]++;
  if(!n){seed[j]=0xac5646+73*j;records[j]=new RItem[erCap];}
  if(n<erCap)return int(n);
  auto &v=seed[j];v^=v<<13;v^=v>>17;v^=v<<5;
  return int(uint64_t(v)*(n+1)>>32);
 }
 ~Reservoir(){
  auto f=std::fopen("fields.dat","wb");if(!f)std::abort();
  std::fwrite(population,sizeof population,1,f);
  for(int j=0;j<14;j++){
    auto n=std::min(population[j],unsigned(erCap));
    if(n&&std::fwrite(records[j],sizeof(RItem),n,f)!=n)std::abort();
    delete[] records[j];
  }
  if(std::fclose(f))std::abort();
 }
};
}
void erRecord(const e10::State&s,unsigned c,unsigned r,unsigned y,const BinProbModel_Std&m){
 static e10::Reservoir data;
 const int g=e10::families[c];
 int j=g<6?g:g==9?(c<170?6:7):g==10?((c<750||(c>=1125&&c<1164))?8:(c<789||c>=1164)?9:10):11+std::clamp(int(s.a.kind)-1,0,2);
 int i=data.draw(j);
 if(i<e10::erCap){auto &t=data.records[j][i];t.r=r;t.y=y;e10::gather(s,c,r,m,t.x);}
}
