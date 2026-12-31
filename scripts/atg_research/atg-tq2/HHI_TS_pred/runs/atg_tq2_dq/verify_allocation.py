from data import *
import hashlib
def create():
    s=(R/'DQBalance.h').read_text()
    s=s[s.index('inline int64_t floorRatio'):s.index('inline void reconstruct')]
    p=R/'verify_int.cpp'
    p.write_text('''#include <cstdint>
#include <stdexcept>
#include <algorithm>
#include <vector>
#include <iostream>
#include <random>
#include <array>
#include <cassert>
#define CHECK(c,m) do{if(c)throw std::runtime_error(m);}while(0)
'''+s+'''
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
''')
    subprocess.run(['g++','-O2','-std=c++17',str(p),'-o',str(R/'verify_int')],check=True)
    subprocess.run([str(R/'verify_int')],check=True)
if __name__=='__main__':create()
