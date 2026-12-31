#pragma once
#include <cstdint>
#include <algorithm>
#include <cstring>
namespace link12{
constexpr int NN=12;
constexpr int dx12[NN]={1,0,1,1,2,0,2,2,1,1,2,2};
constexpr int dy12[NN]={0,1,1,-1,0,2,1,-1,2,-2,2,-2};
inline int sgn12(int x){return (x!=0)-2*(x<0);}
inline int round12(int x,int n){return (x+(1<<(n-1))-(x<0))>>n;}
struct Hist12{
 int id=0,n=0;
 int16_t value[136*136]{};
 int32_t gen[136*136]{};
 int a[NN]{},z[NN]{},count[NN]{},power[NN]{},linear[NN]{},weight[NN]{},ma[NN]{},mb[NN]{},extra[NN]{},both[NN]{};
 void begin(int i){
  id=i;n=0;
  for(int k=0;k<NN;k++)a[k]=z[k]=count[k]=power[k]=linear[k]=weight[k]=ma[k]=mb[k]=extra[k]=both[k]=0;
 }
 template<class Fn>void read(int x,int y,int m,Fn fn){
  int pos=136*(y+4)+x+4;
  for(int j=0;j<NN;j++){
   int d=136*dy12[j]+dx12[j];
   int v=id==gen[pos+d]?value[pos+d]:0;
   int w=id==gen[pos-d]?value[pos-d]:0;
   if(v||w)fn(j,v,w);
  }
 }
 void commit(int x,int y,int m,int bit){
  int s=bit?-1:1;
  read(x,y,m,[&](int j,int u,int v){
   int k=m*(u+v);
   int f=sgn12(u)+sgn12(v),level=m+1;
   int size=(u!=0)+(v!=0),mul=level*(u+v+f);
   int w=m*m*(u*u+v*v);
   a[j]+=s*f;count[j]+=size;z[j]+=s*k;power[j]+=w;
   linear[j]+=s*(2*f+k);weight[j]+=2*size+m*(std::abs(u)+std::abs(v));
   ma[j]+=s*mul;mb[j]+=level*level*((std::abs(u)+1)*(std::abs(u)+1)*(u!=0)+(std::abs(v)+1)*(std::abs(v)+1)*(v!=0));
   int v1=extra[j];extra[j]=v1+s*k-round12(w*v1,6);both[j]=both[j]+s*f-round12(size*both[j],4);
  });
  int p=136*(y+4)+x+4;value[p]=int16_t(m*s);gen[p]=id;n++;
 }
};
}
