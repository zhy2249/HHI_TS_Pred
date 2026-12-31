#include "label28.hpp"
#include "wire29.hpp"
#include "wire30.hpp"
#include "plain31.hpp"
namespace hold32{
using namespace quick28;
constexpr int B=8;
struct Arm{
 Measure w[4];int first[4]{};
 plain31::Carry<1> tiny;
 plain31::Carry<2> pair;
 plain31::Carry<4> quad;
 void reset(int frame){
  if(frame>0)for(int j=0;j<4;j++){
   w[j].flush();if(frame==1)first[j]=w[j].total;
  }
  tiny.reset();pair.reset();quad.reset();
 }
 void bin(int u,const Event&e,plain31::Local a,int y,bool init){
  w[0].post(u,y,init,e.role==37);
  if(e.role==37){
   for(int j=1;j<4;j++)w[j].post(u,y,init,true);
   return;
  }
  auto act=[&](auto&model,int j){
   typename std::decay_t<decltype(model)>::Pending p;
   int q=model.read(p,e.c,u,a);model.update(p,y);
   w[j].post(q,y,init,false);
  };
  act(tiny,1);act(pair,2);act(quad,3);
 }
};
void run(){
 setup();
 auto ls=files("select");double start=omp_get_wtime();
 vector<string>result(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,"select");Reference teacher;teacher.init(d);
  wire29::Wrapper<1,false>lean;
  united30::Wrapper<4,4,false>slim;
  lean.weights.load("path29/work/Lean29.bin",9601916066538456759ULL);
  slim.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  auto lite=lean;auto cold=slim;
  memset(lite.weights.rates,0,sizeof lite.weights.rates);
  memset(cold.weights.rates,0,sizeof cold.weights.rates);
  Arm bank[B];int frame=0,index=0;
  auto check=d.visit(teacher,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
   if(f!=frame){
    for(auto&a:bank)a.reset(frame);
    frame=f;lean.reset();lite.reset();slim.reset();cold.reset();
   }
   int k=index++;plain31::Local a{};
   bool ep=e.role==37;
   if(!ep){
    if(plain31::coeff(e.c)){auto*x=s.val;a=plain31::Local::bin(x[2],x[3],x[14],x[15],x[6],x[7]);}
    else{a=plain31::Local::structure(e.lw,e.lh,e.extra.legal);a.scan=(e.extra.sp>>4)*4+((e.extra.sp>>1)&3);}
   }
   auto test=[&](auto&t){
    t.amount=d.score[k];t.secondary=d.signedSum[k];int r=t.query(e,s);
    t.commit(y);return r;
   };
   int values[B]={ep?512:e.u,ep?512:d.x[k].r,ep?512:e.r,test(lite),test(lean),test(cold),test(slim),q};
   for(int j=0;j<B;j++)bank[j].bin(values[j],e,a,y,f==1);
  });
  assert(index==d.x.n&&frame==m.frames);
  const char*names[B]={"Current","567","Z4","Lite28","Lean29","Cold30","Slim30","Joint24"};
  ostringstream o;o<<setprecision(15);
  for(int j=0;j<B;j++){
   auto&a=bank[j];a.reset(frame);
   for(int k=0;k<4;k++){
    auto&r=a.w[k];
    o<<m.id<<','<<names[j]<<','<<k<<','<<r.total<<','<<r.cost<<','<<a.first[k]<<','<<r.digest<<','<<check<<'\n';
   }
  }
  result[i]=o.str();if(i%6==0)cerr<<m.id<<' '<<omp_get_wtime()-start<<endl;
 }
 string p="i,base,online,payload,nominal,first,digest,teacher\n";for(auto&s:result)p+=s;
 p5::save5("path32/tables/hold.csv",p.data(),p.size());
}
}
int main(){hold32::run();}
