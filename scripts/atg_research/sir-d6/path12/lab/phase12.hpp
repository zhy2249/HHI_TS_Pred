#pragma once
#include "phase4.hpp"
namespace spectral12{
using namespace marks;
inline std::vector<Code> data12(const Meta&m){return marks::load(m);}
struct Window12{
 int id=0;int n=0;int peak=0;
 int count[4]{};
 int seen[144][144]{},value[144][144]{};
 int val(int x,int y)const{
  if(x<0||y<0||x>=128||y>=128)return 0;
  return seen[y][x]==id?value[y][x]:0;
 }
 void reset(int k){id=k;n=peak=0;fill_n(count,4,0);}
 void commit(const Code&u){
  assert(u.tu>0&&u.tu==id&&u.x()<u.w()&&u.y()<u.h()&&u.a()>0&&seen[u.y()][u.x()]!=id);
  int x=u.x(),y=u.y();
  seen[y][x]=id;value[y][x]=(u.sign()?-1:1)*u.a();n++;peak=max(peak,u.a());count[marks::shape(u.a())]++;
 }
};
constexpr int lagcount(int r){return 2*r*(r+1);}
inline int tag12(int x,int y){
 int m=max(abs(x),abs(y));
 if(x==0||y==0)return 2*(m-1)+(y?1:0);
 return 8+(abs(x)==abs(y)?2*(m-1):8+2*(m-2))+(x*y<0);
}
template<int R,class Callback>inline void offsets(Callback f){
 int k=0;
 for(int m=1;m<=R;m++){
  f(m,0,k++);f(0,m,k++);
  for(int i=1;i<=m;i++){f(m,i,k++);f(-m,i,k++);}
  for(int i=1;i<m;i++){f(i,m,k++);f(-i,m,k++);}
 }
 assert(k==lagcount(R));
}
}
