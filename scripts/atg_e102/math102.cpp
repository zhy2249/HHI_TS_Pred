#include "basis102.h"
#include "tick.h"
#include <cmath>
#include <algorithm>
#include <iostream>
#include <iomanip>
#include <limits>
#include <stdexcept>
#include <vector>
#include <cstdint>
#include <string>
using namespace std;
void require(bool b){if(!b)throw runtime_error("integer proof failed");}
int main(){
  int hi=0,low=1<<30,dr=1<<30,dd=1<<30,largest=0;double worst=0;uint64_t ties=0,states=0,pairs=0,invalid=0;
  auto u=[](int r,int d){
    int k=min(2*r+1,1023-2*r),i=k/128;
    int v=(7-2*i)*k+128*i*(i+1);
    int y[]={0,2688,3072,1920,0};
    int h=max({0,abs(d)-16,2*abs(d)-64});
    int t=y[i]+(y[i+1]-y[i])*(k%128)/128;
    return 8192*r+8*v*d+(r>=256?-t:t)*h+4096-(d>0);
  };
  for(int r=0;r<512;r++){
    for(int d=-96;d<=96;d++){
      int f=e102::parallel(r,d),v=u(r,d);
      require(v>=0&&f==v/8192&&f>=0&&f<=511);
      require(f+e102::parallel(511-r,-d)==511);
      if(!d)require(f==r);
      if(r<511)dr=min(dr,u(r+1,d)-v);
      if(d<96)dd=min(dd,u(r,d+1)-v);
      int m=v-8192*r-4096+(d>0);low=min(low,m);hi=max(hi,m);
      ties+=((abs(m)%8192)==4096);
      double p=1./(1.+exp(-d/64.)*(511.5-r)/(r+.5));
      worst=max(worst,abs(512*p-(f+.5)));
      for(int a=256;a<=511;++a){
        int ls=1+(a*min(f,511-f)>>9);
        require(ls>0&&ls<a);
        largest=max(largest,ls);pairs++;
      }
      states++;
    }
  }
  require(dr>=1280&&dd>0&&states==512*193);
  uint64_t inv=0;int ambiguous=0;
  for(int k=1;k<=15;k++)for(int y=0;y<2;y++){
    vector<int>seen(32768);int mask=32767*y,t=(1<<k)-1;
    for(int p=0;p<32768;p++){
      int z=p-(p>>k)+(mask>>k);
      int h=(((p^mask)&t)==t);
      int x=(z^mask)+((z^mask)-h)/t;require(x==(p^mask));
      require(++seen[z]<=2);ambiguous+=seen[z]==2;
      for(int offset=0;offset<=15;offset++){
        int w=max(2,k+offset-7);
        require(((x-(x>>w))^mask)==p-(p>>w)+(mask>>w));inv++;
      }
    }
  }
  uint64_t ages=0;
  for(unsigned old=0;old<32;++old){
    unsigned start=UINT32_MAX-1250,epoch=uint8_t(start);
    for(unsigned j=1;j<=4096;j++){
      unsigned tick=start+j;
      unsigned got=uint8_t(tick-epoch);
      for(unsigned i=0;i<=190;i++)invalid+=((got<=i)!=(j<=i));
      require(got<=224&&got>0);
      if((tick&31)==old&&got>=192)epoch=uint8_t(tick-192);
      ages++;
    }
  }
  require(!invalid);
  int maxE=0,maxDot=0;
  for(int y=0;y<=1;y++)for(int q=0;q<512;q++)for(int d=-24;d<=24;d++){
    e102::Moment a;
    for(int i=0;i<15;i++)a.observe(d,q,y);
    maxE=max(maxE,abs(a.sum));maxDot=max(maxDot,abs(a.dot));
    auto b=a;a.observe(24,511,1);b.observe(-24,0,0);
    require(a.n==0&&!a.dot&&!a.sum&&a.b==b.b&&a.w==b.w);
  }
  cout<<setprecision(15)<<"{\n\"rows\":"<<states<<",\"intervals\":"<<pairs<<",\"min_d\":"<<dd<<",\"min_r\":"<<dr
      <<",\"lo\":"<<low<<",\"hi\":"<<hi<<",\"tie\":"<<ties<<",\"max_abs_vs_logit_rows\":"<<worst
      <<",\"max_lps\":"<<largest<<",\"pole\":"<<inv<<",\"ambiguous\":"<<ambiguous
      <<",\"age\":"<<ages<<",\"sum\":"<<maxE<<",\"dot\":"<<maxDot<<"}\n";
}
