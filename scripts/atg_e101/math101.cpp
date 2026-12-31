#include "CommonLib/E101/Transfer.h"
#include <cstdint>
#include <cstdio>
#include <algorithm>
#include <cmath>
#include <cassert>
#include <array>
using namespace std;
int f(int r,int d,int k){
  return e101::move(unsigned(r),d,k);
}
inline int64_t round0(int64_t n,int m){
   int64_t a=1ll<<m;
   return n>=0?n/a:-1-((-1-n)/a);
}
int main(){
 long long shifts=0,products=0,columns=0;
 for(int k=15;k<=17;k++){
   int limit=(k==15?32:k==16?48:96);double worst=0;
   int maxdiff=0,exact=0;
   for(int d=-limit;d<=limit;d++){
    for(int r=0;r<512;r++){
      int q=f(r,d,k);
      assert(0<=q&&q<=511);
      assert(q+f(511-r,-d,k)==511);
      assert(!r||q>=f(r-1,d,k));assert(d==-limit||q>=f(r,d-1,k));
      assert(d||q==r);++shifts;
      if(k!=15)q=f(q,d,k);
      double x=(r+.5)/512, t=double(d)/(1<<(k-10))*(k==15?1:2);
      double y=x/(x+(1-x)*exp(-t));
      int nearest=clamp(int(512*y),0,511);
      exact+=nearest==q;maxdiff=max(maxdiff,abs(nearest-q));worst=max(worst,abs(y-(q+.5)/512.));
    }
   }
   printf("log_den=%d cap=%d comparisons=%d max_row_gap=%d same_as_logistic=%d max_gap=%.9f\n",k,limit,(2*limit+1)*512,maxdiff,exact,worst);
 }
 for(int z=-24;z<=24;z++)for(int q=0;q<512;q++){
   long long a=int64_t(z)*(-2*q-1),b=int64_t(z)*(1023-2*q);
   assert(round0(b,4)-round0(a,4)==64*z);
   assert(abs(round0(a,4))<=1535&&abs(round0(b,4))<=1535);
   ++products;
 }
 int maxlabels=0,nonneg=0,old=0;
 for(int r=0;r<512;r++)for(int z=-9;z<=9;z++)for(int g=-12;g<=12;g++){
   int b=z*524288/3,w=g*262144/2;
   int prev_s=0,last_q=-1,last_phi=-100,cnt=0;
   for(int s=-1408;s<=1408;s++){
     int p=clamp(s,-24,24);int h=int(round0(32ll*b+int64_t(p)*w+131072,18));
     assert(h==round0(2ll*b+round0(int64_t(p)*w,4)+8192,14));
     int y=f(f(r,clamp(s+h,-96,96),17),clamp(s+h,-96,96),17);
     if(last_phi==p)assert(y>=last_q);
     if(last_q!=y||last_phi!=p){++cnt;prev_s=s;}
     assert(prev_s<=s);last_q=y;last_phi=p;
   }
   assert(cnt>=49&&cnt<=433);
   if(w>=0){
       assert(cnt<=241);nonneg=max(nonneg,cnt);
       if(cnt>193&&!old++){printf("counterexample to 193: r=%d base=%d slope=%d count=%d\n",r,b,w,cnt);}
     }
     if(r==255&&b==0&&w==-1310720){printf("tight unrestricted %d\n",cnt);assert(cnt==433);}
     if(r==255&&b==1048576&&w==0){printf("tight nonnegative %d\n",cnt);assert(cnt==241);}
   maxlabels=max(maxlabels,cnt);++columns;
 }
 assert(nonneg==241&&maxlabels==433);
 printf("checked %lld moves, %lld innovation pairs, %lld full columns, observed maximum %d labels\n",shifts,products,columns,maxlabels);
}
