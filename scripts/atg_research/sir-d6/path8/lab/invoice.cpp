#include "invoice.hpp"
using namespace fee8;
int main(int argc,char**argv){
 setup();assert(argc==2);string key=argv[1];assert(key=="train"||key=="select"||key=="price");
 bool fit=key!="price";auto list=files(key=="train"?key:"select");vector<string>logs(list.size());
 vector<Method8>model;if(!fit)model=get7<Method8>("path8/work/fee.w",Scenarios);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int item=0;item<int(list.size());item++){
  auto&m=list[item];Input z(m);Extra side(m);auto q=get7<Word>("path8/work/"+to_string(m.id)+".w",z.n);
  auto path=make_unique<fee8::State>();
  Gram8 gg[Classes]{};int k0=-1,ok=0;
  double gain[Scenarios][T8]{};int c[Scenarios][T8]{};
  for(int j=0;j<int(z.n);j++){
   auto&e=z[j];auto&s=side[j];if(s.flag)path->mark(s.flag);
   int t=phase4(e,s);
   if(k0>=0){
    if(k0!=e.c){cerr<<m.id<<' '<<j<<' '<<k0<<' '<<e.c<<' '<<int(e.plane)<<' '<<t<<endl;abort();}
    ok++;
   }
   k0=-1;if(t<0)continue;
   assert(e.c<1362&&e.plane>0&&s.val[2]<128&&s.val[3]<128);
   int r=q[j].q;
   float a[V8];path->make(e,s,t,r,a);
   int b=t+T8*(int(e.plane>1)+2*int(e.mode!=2));assert(b>=0&&b<Classes);
   if(fit)gg[b].add(a,r,e.y);
   else{
    for(int k=0;k<Scenarios;k++){
     double f=0;for(int i=0;i<V8;i++)f+=a[i]*model[k].w[b][i];
     int tick=clamp(int(lround(f*(16/log(2.)))),-36,36);
     int row=rmap(r,tick);
     gain[k][t]+=price[r][e.y]-price[row][e.y];c[k][t]+=r!=row;
    }
   }
   if(e.y)k0=next8(e,s,t);
   path->post(e,s,t,r);
  }
  assert(k0==-1);ostringstream l;l<<setprecision(16);
  if(fit){
   for(int t=0;t<Classes;t++){
    auto&g=gg[t];l<<m.id<<','<<t<<','<<ok<<','<<g.n<<','<<g.covered<<','<<g.changed<<','<<g.raw;
    for(double a:g.g)l<<','<<a;
    for(int i=0;i<V8;i++)for(int j=0;j<=i;j++)l<<','<<g.h[i][j];
    l<<'\n';
   }
  }else for(int k=0;k<Scenarios;k++)for(int j=0;j<T8;j++)l<<m.id<<','<<k<<','<<j<<','<<gain[k][j]<<','<<c[k][j]<<'\n';
  logs[item]=l.str();if(item%12==0)cerr<<m.id<<" "<<omp_get_wtime()<<'\n';
 }
 ofstream f("path8/tables/invoice_"+key+".csv");
 if(!fit)f<<"i,variant,stage,gain,changed\n";
 else{
  f<<"i,block,successor,n,available,changed,cost";
  for(int j=0;j<V8;j++)f<<",g"<<j;
  for(int j=0;j<V8;j++)for(int k=0;k<=j;k++)f<<",h"<<j<<'_'<<k;
  f<<'\n';
 }
 for(auto&l:logs)f<<l;
}
