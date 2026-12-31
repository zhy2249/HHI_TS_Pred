// Min-plus price frontier over archived scalar observations only.
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cassert>
#include <cmath>
struct From{short s;short h;};
struct Label{int k,h;double gap;};
extern "C" int solve(int n,int W,int pull,int both,int beam,const int* ep,const double*cost,int*obs,double*out){
 const int size=1<<W;
 const double inf=1e22;
 int t=0;
 std::vector<double>a(size,inf),b(size,inf);
 std::vector<From> pred(n*size);
 std::vector<int>keep={0},next;
 a[0]=0;long long work=0;int items=0,states=0;
 for(int p=0;p<n;p++){
  const double*z=cost+p*3*16*4;
  int cls=0;
  if(t>=pull-1){
   // the least expensive *certifiable* role is frozen independently of the hidden bit
   double best=inf;
   for(int k=1;k<=2;k++)for(int h=0;h<16;h++)if(z[(16*k+h)*4]<best){cls=k;best=z[(16*k+h)*4];}
   assert(cls!=0);
  }
  int eat=cls==2;
  Label ls[16];int count=0;
  int col[4];
  for(int l=0;l<4;l++){
   int slot=(p*4+l)%(size*4);
   // fixed column masks, independent of any cost, class, picture or QP
   int val=(slot*5+slot*slot*2+slot/4+3)&((size>>1)-1);
   col[l]=1+(val<<1);
   if(l>=2&&W>1)col[l]^=1;
  }
  for(int h=0;h<16;h++){
   double g=z[(cls*16+h)*4];if(g>=inf)continue;
   int k=0;
   for(int l=0;l<(both?4:2);l++)if(h&(1<<l))k^=col[l];
   int j=0;while(j<count&&k!=ls[j].k)j++;
   if(j==count)ls[count++]={k,h,g};
   else if(g<ls[j].gap)ls[j]={k,h,g};
  }
  obs[2*p]=cls;items+=count;states+=keep.size();
  for(int u:keep){
   for(int j=0;j<count;j++){
    auto &l=ls[j];int dst=u^l.k;work++;
    if(eat){
     if((dst&1)!=(ep[p]&1))continue;
     dst>>=1;
    }
    double val=a[u]+l.gap;
    if(val<b[dst]){
     if(b[dst]==inf)next.push_back(dst);
     b[dst]=val;pred[p*size+dst]={short(u),short(l.h)};
    }
   }
  }
  if(next.empty())return 0;
  if(beam>0 && int(next.size())>beam){
   std::nth_element(next.begin(),next.begin()+beam,next.end(),[&](int i,int j){return b[i]==b[j]?i<j:b[i]<b[j];});
   for(int j=beam;j<int(next.size());j++)b[next[j]]=inf;
   next.resize(beam);
  }
  for(int u:keep)a[u]=inf;
  a.swap(b);next.swap(keep);next.clear();t=(eat?0:t+1);
 }
 int best=keep[0];for(int k:keep)if(a[k]<a[best])best=k;
 out[0]=a[best];out[1]=work;out[2]=items;out[3]=states;
 for(int p=n-1;p>=0;p--){From f=pred[p*size+best];obs[2*p+1]=f.h;best=f.s;}
 assert(best==0);
 return 1;
}
