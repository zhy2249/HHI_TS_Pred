#pragma once
#include "trim.hpp"
#include "shape6.hpp"
namespace path7{
using namespace d6;
struct Sym{
 uint16_t r;U tag,y;
};
constexpr int Tasks=49;
inline int task7(const Event&e,const Side&v){
 if(e.role!=37)return e.role;
 int k=37+epkind(v.line);
 assert(k<Tasks);return k;
}
struct Link7{
 int parent=-1,elder=-1,prev=-1,west=-1,north=-1,first=-1,second=-1;
};
inline bool inside(const Spot&a,const Spot&b){
 return a.channel==b.channel&&a.x<=b.x&&a.y<=b.y&&a.x+a.w>=b.x+b.w&&a.y+a.h>=b.y+b.h&&a.w*a.h>b.w*b.h;
}
inline string dir7(int id){return "path7/work/"+to_string(id);}
template<class T>vector<T> get7(string file,size_t n){
 vector<T>v(n);ifstream f(file,ios::binary);f.read((char*)v.data(),sizeof(T)*n);assert(f&&f.peek()==EOF);return v;
}
struct Grid7{
 int w=0,h=0;
 vector<int>a[2];
 void build(int x,int y){
  w=x/2+1;h=y/2+1;assert(w<=4097&&h<=2161);
  a[0].assign(w*h,-1);a[1].assign(w*h,-1);
 }
 int get(int x,int y,int c){
  return x<0||y<0?-1:a[c][(y>>1)*w+(x>>1)];
 }
 void paint(const Spot&u,int j){
  assert((u.w|u.h|u.x|u.y)%2==0);
  for(int y=0;y<u.h;y+=2)fill_n(a[u.channel].data()+((u.y+y)>>1)*w+(u.x>>1),u.w>>1,j);
 }
};
inline vector<Link7>make7(const vector<Spot>&v,const vector<Index>&frames,const vector<Record>&a){
 int w=0,h=0;for(auto&u:v){w=max(w,u.x+u.w);h=max(h,u.y+u.h);}
 vector<Grid7>g(frames.size());vector<Link7>b(v.size());vector<int>stack;
 int k=-1,z=0,l=-1;
 for(int j=0;j<int(v.size());j++){
  auto&u=v[j];assert(u.at<a.size()&&(!j||u.at>v[j-1].at));
  while(z<=int(u.at)){
   if(a[z].flags&32){assert(z==int(u.at));k++;assert(k<int(frames.size()));g[k].build(w,h);stack.clear();l=-1;}
   z++;
  }
  if(!u.w){stack.clear();l=-1;continue;}
  assert(u.channel<2&&k>=0);
  auto&s=b[j];
  int last=-1;
  while(!stack.empty()&&!inside(v[stack.back()],u)){last=stack.back();stack.pop_back();}
  if(!stack.empty()){
   s.parent=stack.back();
   if(last>=0&&b[last].parent==s.parent)s.elder=last;
  }
  s.prev=l;
  int x=u.x+u.w/2,y=u.y+u.h/2;
  auto get=[&](int idx,int xx,int yy){
   if(idx<0)return -1;
   assert(idx<=k);
   int q=g[idx].get(xx,yy,u.channel);assert(q<j);
   if(idx==k&&q>=0&&inside(v[q],u))return -1;
   return q;
  };
  s.west=get(k,u.x-1,y);
  s.north=get(k,x,u.y-1);
  assert(frames[k].f<k&&frames[k].g<k);
  s.first=get(frames[k].f,x,y);
  s.second=get(frames[k].g,x,y);
  g[k].paint(u,j);
  stack.push_back(j);l=j;
 }
 assert(k+1==int(frames.size()));return b;
}
}
