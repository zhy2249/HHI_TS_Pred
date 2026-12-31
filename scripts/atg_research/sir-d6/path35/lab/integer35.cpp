#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <immintrin.h>
#include <cstdlib>
static int round35(long long x,int n){
 long long a=x+(1LL<<(n-1));
 if(a<0)return -int((-a+(1LL<<n)-1)/(1LL<<n));
 return int(a/(1LL<<n));
}
int main(){
 unsigned long long n=0,checks=0;
 for(int d=-7161;d<=7161;d++){
  int c=round35(d,10),l=d-1024*c;
  if(l< -512||l>511)abort();
  for(int a=-3072;a<=3072;a+=8){
   __m128i v=_mm_add_epi16(_mm_set1_epi16(a),_mm_setr_epi16(0,1,2,3,4,5,6,7));
   __m128i p=_mm_mulhrs_epi16(v,_mm_set1_epi16(32*l));
   __m128i t=_mm_add_epi16(_mm_mullo_epi16(v,_mm_set1_epi16(c)),p);
   alignas(16) int16_t k[8];_mm_store_si128((__m128i*)k,t);
   for(int j=0;j<8&&a+j<=3072;j++){
    if(k[j]!=round35((a+j)*d,10))abort();
    n++;
   }
  }
 }
 for(int h=-12288;h<=12288;h++)for(int m=-32;m<=28;m++){
  if(round35(h+64*m,3)!=round35(h,3)+8*m)abort();
  checks++;
 }
 printf("%llu %llu\n",n,checks);
}
