#include "cell.h"
#include "chord.h"
#include "basis102.h"
#include <iostream>
#include <cassert>
#include <cstdlib>
#include <algorithm>
int main(){
 int steps=0,lo=100000,mind=100000,err=0,mb=0,mw=0,mo=0;
 auto num=[](int r,int d){
   int k=std::min(2*r+1,1023-2*r);
   int v=k<128?56*k:k<256?40*k+2048:16*k+8192;
   int c=k<128?21*k:k<256?3*k+2304:12*(512-k);
   int h=std::max({0,std::abs(d)-16,2*std::abs(d)-64});
   return 8192*r+v*d+(r<256?c:-c)*h+4096-(d>0);
 };
 for(int r=0;r<512;r++)for(int d=-96;d<=96;d++){
   int z=num(r,d),q=e103::emit<2>(r,d);
   assert(z>=0&&z<512*8192&&z/8192==q&&q+e103::emit<2>(511-r,-d)==511);
   if(d<96)mind=std::min(mind,num(r,d+1)-z);
   if(r<511)lo=std::min(lo,num(r+1,d)-z);
   assert(e103::emit<3>(r,d)==e102::parallel(r,d));
   err=std::max(err,std::abs(q-e102::parallel(r,d)));steps++;
 }
 assert(lo>=1280&&mind>=14);
 for(int m=0;m<512;m++)for(int y:{0,1})for(int a=-24;a<=24;a++){
    e103::Cell s;
    for(int i=0;i<7;i++)s.arrive(a,m,y);
    mb=std::max(mb,2*std::abs(s.sum));mw=std::max(mw,2*std::abs(s.dot));
    auto t=s;s.arrive(24,511,1);t.arrive(-24,0,0);
    assert(s.b==t.b&&s.w==t.w&&s.n==0&&s.dot==0&&s.sum==0);
 }
 int range=0;
 for(int a=64;a<=510;a++)for(int r=0;r<512;r++){
    int l=1+((a*std::min(r,511-r))>>9),m=a-l;
    if(m<256)m*=2;
    int j=0;while(l<256&&j<6){l*=2;j++;}
    assert(l>=64&&m>=64&&l<=510&&m<=510);range++;
 }
 for(int n=0;n<=5;n++)for(int m=n;m<=9*n;m++){
    for(int i=0;i<=64;i++)assert((64*n/(m+1)<=i)==(64*n<(i+1)*(m+1)));
    mo++;
 }
 std::cout<<"{\"row_score\":"<<steps<<",\"horizontal\":"<<lo<<",\"vertical\":"<<mind
 <<",\"err_vs_W1\":"<<err<<",\"bias_bound\":"<<mb<<",\"slope_bound\":"<<mw
 <<",\"range_pairs\":"<<range<<",\"MO\":"<<mo<<"}\n";
}
