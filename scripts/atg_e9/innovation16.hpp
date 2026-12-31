#pragma once
#include "facts16.hpp"
// Exact exclusion at equal age in the last 64 events of a syntax family.
namespace Inno16 {
constexpr int features=32;
struct Pair{
 double sum=0,weight=0;
 void update(double d,double v,double rate){
  sum=sum*rate+d;weight=weight*rate+v;
 }
 void add(double d,double v){sum+=d;weight+=v;}
 double value()const{return sum/(weight+4);}
};
struct Scale{
 Pair a,b,c;
 void add(double e,double v){
   a.update(e,v,7./8);b.update(e,v,63./64);c.update(e,v,511./512);
 }
};
struct Eve{unsigned index=0;double error=0,wt=0;};
struct Cell{
 Scale family,small[8],base[8],shift[3],direction,pressure;
 unsigned pos=0;
 Eve ring[64]{};
 Pair window;
 void add(double e,double v,int y,int d,int p,int b,int t,unsigned ctx,Pair *inside){
   auto &old=ring[pos];
   inside[old.index].add(-old.error,-old.wt);
   window.add(e-old.error,v-old.wt);
   inside[ctx].add(e,v);old={ctx,e,v};
   pos=(pos+1)&63u;
   family.add(e,v);small[p].add(e,v);base[b].add(e,v);
   shift[d+1].add(e,v);direction.add(d*e,d*d*v);
   pressure.add(t*e,v);
 }
};
inline unsigned pRow(const Fact16&x,unsigned parent){return parent==28?x.qPlain:parent==26?x.qMerge:x.qPeak;}
using Vector=array<double,features>;
struct Device{
 Scale self[1362],all;
 Cell groups[20];Pair inside[1362]{};
 unsigned calls[1362]{};
 unsigned token=0;
 static inline int sign(int v){return int(v>0)-int(v<0);}
 void expose(const Fact16 &x,int g,int r,int q,Vector &buf) const {
   int c=x.ctx;
   double p=(q+.5)/512.,u=(r+.5)/512.;
   int d=sign(q-r),b=sign(q-256);if(b==0)b=1;
   auto scaling=[](double y){return clamp(y,-2.0,2.0);};
   double den=p*(1-p)+.03;
   auto&f=groups[g];int j=0;
   buf[j++]=1;
   buf[j++]=2*p-1;
   buf[j++]=scaling((p-u)/den);
   buf[j++]=d;
   buf[j++]=scaling((int(x.state.slow[0])-int(x.state.slow[1]))/(32768.*den));
   buf[j++]=scaling((int(x.state.used[0])-int(x.state.used[1]))/(32768.*den));
   buf[j++]=scaling((int(x.state.used[0])-int(x.state.slow[0]))/(32768.*den));
   buf[j++]=scaling((int(x.state.used[1])-int(x.state.slow[1]))/(32768.*den));
   auto push=[&](const Scale &s,double w=1){
      buf[j++]=s.a.value()*w;buf[j++]=s.b.value()*w;buf[j++]=s.c.value()*w;
   };
   push(self[c]);push(f.family);
   push(f.small[q>>6]);push(f.shift[d+1]);
   push(f.direction,d);
   push(f.pressure,b);
   push(all);
   buf[j++]=f.window.value();
   buf[j++]=(f.window.sum-inside[c].sum)/(4+f.window.weight-inside[c].weight);
   buf[j++]=inside[c].value();
   if(j!=features)throw runtime_error("count");
 }
 void update(const Fact16&x,int g,int r,int q){
   double p=(q+.5)/512.;
   int d=sign(q-r),b=q>=256?1:-1;
   int c=x.ctx,y=x.truth;
   double e=y-p,v=p*(1-p);
   groups[g].add(e,v,y,d,q>>6,r>>6,b,c,inside);
   self[c].add(e,v);all.add(e,v);calls[c]++;token=2+2*c+y;
 }
};
struct Moments{
 double fields[features][features]{},grad[features]{},size=0;
 void add(const Vector &u,double e,double w){
    for(int i=0;i<features;i++){
       double v=u[i]*w;
       for(int j=0;j<=i;j++)fields[i][j]+=v*u[j];
       grad[i]+=e*u[i];
    }
    size++;
 }
};
constexpr int partitions=40;
struct Fit{
 Moments row[partitions];
};
} // namespace Inno16
