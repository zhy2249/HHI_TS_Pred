#include <cstdint>
#include <stdexcept>
#include <algorithm>
#include <vector>
#include <iostream>
#include <random>
#include <array>
#include <cassert>
#define CHECK(c,m) do{if(c)throw std::runtime_error(m);}while(0)
inline int64_t floorRatio(int64_t v, int64_t q) { return v < 0 ? -((-v+q-1)/q) : v/q; }

struct Allocation {
  int count[3]{}, lower[3]{}, prior[3]{}, done[3]{};
  int64_t rem[3]{};
  void prepare(int gap) {
    // Classes 0, 1 and 2 correspond to the two DQ phases and the entry level.
    const int n = count[0]+count[1]+count[2];
    const int score[3]={0,5,-13};
    const int sum=5*count[1]-13*count[2];
    const int den=128*n;
    int left=-int((int64_t(7)*gap*n+64)/128);
    for(int i=0;i<3;i++){
      int64_t a=int64_t(gap)*(n*(score[i]-7)-sum);
      lower[i]=int(floorRatio(a,den));
      rem[i]=a-int64_t(lower[i])*den;
      left-=count[i]*lower[i];
    }
    CHECK(left<0 || left>n, "TQ2-D1 allocation");
    for(int i=0;i<3;i++){
      prior[i]=left;
      for(int k=0;k<3;k++)if(rem[k]>rem[i])prior[i]-=count[k];
    }
  }
  int take(int i) {
    int rank=0;
    for(int j=0;j<3;j++)if(rem[j]==rem[i])rank+=done[j];
    ++done[i];
    return lower[i]+int(rank<prior[i]);
  }
};


using namespace std;
int main(){
 std::mt19937 g(123);
 int cases=0;
 for(int n=1;n<=1024;n++){
  for(int k=0;k<10;k++){
   int u=int(g()%(n+1)),e=(u<n?k&1:0),gap=2+g()%6000;
   vector<int> v(n);
   fill_n(v.begin(),u,1);
   if(e)v[n-1]=2;
   shuffle(v.begin(),v.end(),g);
   Allocation a;
   for(auto m:v)++a.count[m];
   a.prepare(gap);
   vector<int> ans;
   int sum=0;long long high=-(1ll<<60),low=1ll<<60;
   for(int m:v){
     int r=a.take(m);
     long long err=128LL*n*r-1LL*gap*((m==1?5:m==2?-13:0)*n-7*n-(5*u-13*e));
     high=max(high,err);low=min(low,err);sum+=r;
   }
   assert(high-low<=128LL*n&&sum==-int((7LL*n*gap+64)/128));cases++;
  }
 }
 cout<<"Native allocation cases "<<cases<<" passed"<<endl;
}
