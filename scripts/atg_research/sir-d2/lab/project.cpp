#include "project.hpp"
struct Stat{double base=0,a[64]{},mass=0,live=0;};
Stat h[20][32];
int main(){
 base0();ofstream out("tables/cuts.csv"),weight("meta/mass.txt"),tags("tables/tags.csv");
 out<<"group,tid,mask,depth,count,events,active,loss,energy\n"<<setprecision(15);tags<<"group,task,mask,count\n";
 for(int g=0;g<20;g++)if(g!=12){
  File f("work/b"+to_string(g)+".data");const int w=width[g];
  map<pair<int,unsigned>,int> bags;
  for(const auto&v:parts('b',g)){
   auto*buf=f.next(v.n*(4+w));if(!v.train)continue;
   for(int i=0;i<v.n;i++){
    Cost x(buf+i*(w+4));assert(verify0(x,g));
    double s=v.weight[x.t],p=(row(x.raw,x.old)+.5)/512.;
    bags[{x.t,groupkey(x,g)}]++;
    for(int j=0;j<w;j++){
     auto&u=h[g][j];u.mass+=s;int q0=x.a[j];
     if(q0==255)continue;
     double m=rule[g][j].m[x.t];
     u.live+=s;u.a[q0]+=s*p*(1-p)*m*m;
    }
   }
  }
  assert(f.end());
  for(auto&kv:bags)tags<<g<<','<<kv.first.first<<','<<kv.first.second<<','<<kv.second<<'\n';
  for(int j=0;j<w;j++){
   auto&u=h[g][j];const auto&v=rule[g][j];
   weight<<setprecision(15)<<g<<' '<<j;
   for(int k=0;k<64;k++)weight<<' '<<u.a[k];weight<<'\n';
   for(int m=0;m<64;m++){
    double x[64]{},z[64]{};
    for(int k=0;k<64;k++){int i=squeeze(k,m);x[i]+=u.a[k]*v.w[k];z[i]+=u.a[k];}
    double d=0;
    for(int k=0;k<64;k++){
     int i=squeeze(k,m);if(z[i])d+=u.a[k]*pow(v.w[k]-x[i]/z[i],2);
    }
    d*=unit*unit/(2*log(2.));if(!m)u.base=d;
    out<<g<<','<<j<<','<<m<<','<<__builtin_popcount(m)<<','<<(1<<__builtin_popcount(m))<<','<<u.mass<<','<<u.live<<','<<d<<','<<u.base<<'\n';
   }
  }
 }
}
