#pragma once
#include "links7.hpp"
namespace path7 {
constexpr int Rel=9,L=3,D=Tasks*L;
struct Point{
 double g=0,h=0;
 unsigned t=0,n=0,one=0;
 void add(int y,double p){
  g+=y-p;h+=p*(1.-p);n++;one+=y;
 }
 void step(const Point&q){n+=q.n;one+=q.one;g+=q.g;h+=q.h;}
};
struct Path{
 Point a[Tasks];int id[Tasks],n=0;
 void init(){n=0;fill_n(id,Tasks,-1);}
 void push(const Sym&e){
  int&t=id[e.tag];if(t<0){t=n++;a[t]={};a[t].t=e.tag;}
  a[t].add(e.y,prob4(e.r));
 }
 void add(const Point&z){
  assert(z.t<Tasks);int&t=id[z.t];if(t<0){t=n++;a[t]={};a[t].t=z.t;}
  a[t].step(z);
 }
};
struct Sparse{
 int n=0,id[D];double x[D];
 inline void push(int k,double v){if(v){assert(n<D&&k<D);id[n]=k;x[n]=v;n++;}}
 void build(const Point*rows,int size){
  n=0;
  for(int i=0;i<size;i++){
   auto&w=rows[i];int t=w.t;
   push(t,1);
   push(t+Tasks,2.*w.one/w.n-1.);
   push(t+2*Tasks,clamp(w.g/(1+w.h),-3.,3.));
  }
 }
};
struct Source{
 vector<Spot> v;vector<Link7> links;vector<Sym>data;
 vector<uint32_t>offset;vector<Point>flat;
 explicit Source(const Meta&m):v(node5::readnode(node5::nnfile(m.id))),links(get7<Link7>(dir7(m.id)+".lnk",v.size())),data(get7<Sym>(dir7(m.id)+".sym",m.n+m.ep)){
  offset.resize(v.size()+1);flat.reserve(v.size()*7);Path z;
  for(unsigned j=0;j<v.size();j++){
   offset[j]=flat.size();if(!v[j].w)continue;z.init();
   for(unsigned k=v[j].at;k<end(j);k++)z.push(data[k]);
   flat.insert(flat.end(),z.a,z.a+z.n);
  }
  offset.back()=flat.size();
 }
 unsigned end(unsigned j)const{return j+1<v.size()?v[j+1].at:data.size();}
 int features(Sparse&x,int j,int kind)const{
  auto&l=links[j];int index[]={l.parent,l.elder,l.prev,l.west,l.north,l.first,l.second,l.elder,l.parent};
  int p=index[kind];x.n=0;if(p<0)return -1;assert(p<j);
  if(kind==7){
   Path b;b.init();for(unsigned u=offset[p];u<offset[j];u++)b.add(flat[u]);x.build(b.a,b.n);
  }else if(kind==8){
   // Parent geometry is measured relative to the current observed node.
   auto&u=v[j];auto&w=v[p];
   int w0=len(w.w)-len(u.w),h0=len(w.h)-len(u.h);
   x.push(min(4,w0)*5+min(4,h0),1);
   x.push(25+min(3,int(u.part))+4*min(3,int(u.depth)),1);
   x.push(41+2*(w.x!=u.x)+(w.y!=u.y),1);
   x.push(45+2*(u.x+u.w==w.x+w.w)+(u.y+u.h==w.y+w.h),1);
  }else x.build(flat.data()+offset[p],offset[p+1]-offset[p]);
  return p;
 }
};
struct Matrix{
 double v[Tasks][D+1][D]{};
 void train(const Point&b,const Sparse&x){
  auto&mat=v[b.t];
  for(int k=0;k<x.n;k++){
   int i=x.id[k];mat[D][i]+=x.x[k]*b.g;
   auto*z=mat[i];auto a=b.h*x.x[k];
   for(int j=0;j<=k;j++)z[x.id[j]]+=a*x.x[j];
  }
 }
};
}
