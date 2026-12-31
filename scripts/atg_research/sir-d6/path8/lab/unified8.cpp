#include "dynamics.hpp"
#include "address8.hpp"
using namespace path8;
using namespace path7;
constexpr int ExtraN=30,Total=Choices+ExtraN;
struct Kernel8{
 double m[Total+1][Total]{};
 void add(int*x,int top,double d,double h){
  for(int i=0;i<top;i++){
   int u=x[i];if(!u)continue;
   m[Total][i]+=u*d;
   double a=u*h;auto q=m[i];
   for(int j=0;j<=i;j++)q[j]+=x[j]*a;
  }
 }
};
struct Bundle{Kernel8 mat[Roles];};
struct Memory8{
 Slow path[Roles][Total][64]{};
 void reset(){for(auto&a:path)for(auto&b:a)fill_n(b,64,Slow{});}
};
int main(){
 setup();addr8::Tables tab;auto list=files("train");auto mem=make_unique<Bundle[]>(2);
 auto seed=get7<U>("path8/work/seed8.bin",Roles*Choices);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int id=0;id<2;id++){
  auto st=make_unique<Memory8>();
  for(size_t j=id;j<list.size();j+=2){
   auto&m=list[j];Input x(m);Extra side(m);addr8::Addresses extra(m);
   auto q=get7<uint16_t>("path8/work/"+to_string(m.id)+".plain",x.n);
   int idx[Total]{},d=0,h=0,tag=-1,top=0;
   for(size_t i=0;i<x.n;i++){
    auto&e=x[i];auto&s=side[i];if(s.flag&32){assert(tag<0);st->reset();}
    extra.read(tab,e);
    if(tag<0){
     Atom a{};a.set(e,s);if(a.pass())continue;
     tag=target(a,task7(e,s),true);
     for(int n=0;n<Choices;n++){
      int u=get8(a,n/2,e);
      if(a.kind==1&&a.group!=31&&n/2==11)u=pack(7,s.val[12]);
      idx[n]=compact(u,seed[tag*Choices+n]);
     }
     top=Choices+(tag!=49?extra.cols:0);
     fill(idx+Choices,idx+top,-1);
     if(tag!=49)for(int n=0;n<extra.n;n++)idx[Choices+extra.slot[n]]=extra.index[n]&63;
    }
    int p=pm(q[i]);d+=1024*e.y-p;h+=p*(1024-p);
    if(tag==49&&e.y&&s.val[12]<7)continue;
    int fi[Total];
    for(int n=0;n<top;n++){
     if(idx[n]<0){fi[n]=0;continue;}
     auto&cell=st->path[tag][n][idx[n]];fi[n]=cell.value();cell.put(d,h);
    }
    mem[id].mat[tag].add(fi,top,d/1024.,h/1048576.);
    d=h=0;tag=-1;
   }
   assert(tag<0);
   if(j%8==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
  }
 }
 p5::save5("path8/work/unified8.raw",mem.get(),sizeof(Bundle)*2);
}
