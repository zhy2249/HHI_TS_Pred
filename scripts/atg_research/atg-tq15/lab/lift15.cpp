// Numerical identity check on stored signed incidence arrays only. No bitstreams.
#include <cstdint>
#include <algorithm>
static inline int pop(unsigned u){return __builtin_popcount(u);}
extern "C" void score15(int tiles,int s,const int8_t*sign,const uint8_t*active,const int32_t*sc,const int32_t*shift,
 int32_t*out,int32_t*moved,int64_t*stats){
 for(int t=0;t<tiles;t++){
  uint32_t mask[8]={},neg[8]={},cand[8]={};
  int offset=s*s*t,items=0,room=0;
  for(int i=0;i<s;i++)for(int j=0;j<s;j++){
   const int p=offset+i*s+j,v=sign[p];
   if(v){mask[i]|=1u<<j;items++;if(v<0)neg[i]|=1u<<j;}
   if(active[p]){cand[i]|=1u<<j;room++;}
  }
  stats[0]++;stats[1]+=items;stats[2]+=room;
  if(items<3||!room)continue;
  stats[3]++;
  int16_t sum[8][8]={};
  for(int i=0;i<s;i++)if(mask[i])for(int k=i+1;k<s;k++)if(mask[k]){
    stats[4]++;
    uint32_t both=mask[i]&mask[k];if(!both)continue;
    stats[5]++;
    int g=pop(both)-2*pop((neg[i]^neg[k])&both);
    if(!g)continue;
    stats[6]++;
    for(uint32_t m=mask[k]&cand[i];m;m&=m-1){
     int j=__builtin_ctz(m);sum[i][j]+=(neg[k]>>j&1)?-g:g;stats[7]++;
    }
    for(uint32_t m=mask[i]&cand[k];m;m&=m-1){
     int j=__builtin_ctz(m);sum[k][j]+=(neg[i]>>j&1)?-g:g;stats[7]++;
    }
  }
  int correct=0;
  for(int i=0;i<s;i++)for(uint32_t m=cand[i];m;m&=m-1){
    int j=__builtin_ctz(m),a=sum[i][j],p=offset+i*s+j;out[p]=a;
    if(!a)continue;
    stats[8]++;
    int d=std::min(32,std::abs(a));int sh=shift[t]+7;
    int b=sh<=0?(sc[t]*d)<<(-sh):(sc[t]*d+(1<<(sh-1)))>>sh;
    if(b){moved[p]=a<0?-b:b;++correct;}
  }
  stats[9]+=correct;stats[10]=std::max(stats[10],int64_t(correct));
 }
}
