#include "dynamics.hpp"
#include "links7.hpp"
using namespace path8;
using namespace path7;
struct Matrix8{
 Kernel grams[Roles][4];
};
struct State8{
 Fees rows[Roles][Choices][64]{};
 void zero(){for(auto&v:rows)for(auto&y:v)fill_n(y,64,Fees{});}
};
int main(){
 setup();auto samples=files("train");auto seed=get7<U>("path8/work/seed8.bin",Roles*Choices);
 auto mat=make_unique<Matrix8[]>(2);
 #pragma omp parallel for schedule(static) num_threads(2)
 for(int id=0;id<2;id++){
  auto st=make_unique<State8>();auto&g=mat[id].grams;
  for(size_t j=id;j<samples.size();j+=2){
   auto&m=samples[j];Input x(m);Extra side(m);
   auto p=get7<uint16_t>("path8/work/"+to_string(m.id)+".plain",x.n);
   int d=0,h=0,tag=-1,indices[Choices]{};
   for(int i=0;i<int(x.n);i++){
    auto&e=x[i];auto&s=side[i];if(s.flag&32){assert(tag<0);st->zero();}
    if(tag<0){
     Atom a{};a.set(e,s);if(a.pass())continue;
     tag=target(a,task7(e,s),true);
     int key[Key];for(int k=0;k<Key;k++)key[k]=get8(a,k,e);
     if(a.kind==1&&a.group!=31)key[11]=pack(7,s.val[12]);
     for(int n=0;n<Choices;n++)indices[n]=compact(key[n/2],seed[tag*Choices+n]);
    }else assert(which(e)>=0&&tag==49);
    int prob=pm(p[i]);d+=1024*e.y-prob;h+=prob*(1024-prob);
    if(tag==49&&e.y&&s.val[12]<7)continue;
    int v[4][Choices];
    for(int n=0;n<Choices;n++){
     auto&u=st->rows[tag][n][indices[n]];
     v[0][n]=u.z.value();v[1][n]=u.a.value();v[2][n]=u.b.value();v[3][n]=u.c.value();
     u.update(d,h);
    }
    for(int k=0;k<4;k++)g[tag][k].add(v[k],d/1024.,h/1048576.);
    tag=-1;d=h=0;
   }
   assert(tag<0);
   if(j%8==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
  }
 }
 p5::save5("path8/work/joint8.raw",mat.get(),2*sizeof(Matrix8));
}
