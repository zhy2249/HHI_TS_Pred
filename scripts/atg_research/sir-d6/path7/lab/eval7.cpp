#include "node7.hpp"
using namespace path7;
constexpr int Mod=7;
struct Coefficient{double v[Mod][Tasks][D]{};};
struct Charge{
 double b=0,l=0,p=0;int n=0,change=0;
 void add(const Charge&t){b+=t.b;l+=t.l;p+=t.p;n+=t.n;change+=t.change;}
};
int main(){
 setup();auto v=files("select");auto mat=get7<Coefficient>("path7/work/coef7.raw",Rel);
 vector<string>res(v.size()),stats(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(v.size());i++){
  auto&m=v[i];Source a(m);Charge total[Rel][Mod][Tasks]{};
  for(int j=0;j<int(a.v.size());j++){
   if(!a.v[j].w)continue;
   double d[Tasks][Mod];int t0[Tasks][Mod];
   for(int k=0;k<Rel;k++){
    Sparse x;if(a.features(x,j,k)<0)continue;
    for(auto t=a.offset[j];t<a.offset[j+1];t++){
     auto&u=a.flat[t];
     for(int f=0;f<Mod;f++){
      double z=0;auto w=mat[k].v[f][u.t];
      for(int r=0;r<x.n;r++)z+=x.x[r]*w[x.id[r]];
      z=clamp(z,-1.95,1.95);
      d[u.t][f]=z;t0[u.t][f]=48+int(lround(z*(16./log(2.))));
      total[k][f][u.t].p+=(z*u.g-.5*z*z*u.h)/log(2.);
     }
    }
    for(unsigned t=a.v[j].at;t<a.end(j);t++){
     auto&e=a.data[t];int c=e.r,y=e.y;
     for(int f=0;f<Mod;f++){
      auto&u=total[k][f][e.tag];
      int r=table0[c][t0[e.tag][f]];
      u.n++;u.change+=r!=c;
      u.b+=price[c][y];u.l+=price[c][y]-price[r][y];
     }
    }
   }
  }
  ostringstream l,b;l<<setprecision(14);b<<setprecision(14);
  for(int k=0;k<Rel;k++)for(int f=0;f<Mod;f++){
   Charge all;
   for(int t=0;t<Tasks;t++){
    auto&u=total[k][f][t];all.add(u);
    b<<m.id<<','<<k<<','<<f<<','<<t<<','<<u.n<<','<<u.change<<','<<u.b<<','<<u.l<<','<<u.p<<'\n';
   }
   l<<m.id<<','<<k<<','<<f<<','<<all.n<<','<<all.change<<','<<all.b<<','<<all.l<<','<<all.p<<'\n';
  }
  res[i]=l.str();stats[i]=b.str();
  if(i%5==0)cerr<<i<<' '<<omp_get_wtime()<<'\n';
 }
 for(int j=0;j<2;j++){
  auto f=j?"path7/tables/tasks7.csv":"path7/tables/eval7.csv";
  ofstream w(f);w<<"i,src,mode,"<<(j?"task,":"")<<"events,changed,base,saved,ideal\n";
  for(auto&z:j?stats:res)w<<z;
 }
}
