#include "label28.hpp"
#include "joint29.hpp"
#include "reader34.hpp"
namespace path35{
using namespace quick28;
using Model=fieldwire::Reader<4,4,false>;
struct Point{
 Model::Model self;Measure me;
 double bits[6]{};
 void clear(bool first){if(!first)me.flush();self.reset();}
};
struct Runs{
 int npath=0,ncoef=0,gt=0,first=0,ep=0,zero=0,implied=0,stay=0,dk=0,dd=0,cc=0;
 int wait=-1,s0,c0;delta30::Key firstKey{};
 uint8_t live[37]{};
 void before(const Event&e,const Side&s,const delta30::Key&key,int a,int b,int pos){
  if(pos<0){assert(wait==-1);return;}
  if(wait==-1){
   npath++;firstKey=key;implied+=pos==1;memset(live,0,37);
   assert(pos==0||pos==1);
  }else{
   assert(pos==wait);stay++;
   assert(firstKey.v[0]==key.v[0]&&firstKey.v[1]==key.v[1]&&firstKey.v[2]==key.v[2]);
   dk+=firstKey.v[3]!=key.v[3];
  }
  ncoef++;dd+=live[e.role]++;cc+=live[e.role]>1;
  if(pos==0){assert(a==0&&b==0);zero+=!e.y;}
  else{
   gt++;
   if(pos==1){s0=a;c0=b;first++;}
  }
  wait=e.y&&pos<7?pos+1:-1;
 }
};
void run(string part){
 auto ls=files(part);vector<string>out(ls.size());double t0=omp_get_wtime();
 Model model;model.load("path34/work/R2p0.bin",11419222111338631622ULL);
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,part);Runs ctr;
  Point bank[24];int frame=-1;
  for(int i=0;i<d.x.n;i++){
   auto&e=d.x[i];auto&s=d.s[i];int y=e.y;
   if(frame!=e.seq){assert(ctr.wait==-1);for(auto&r:bank)r.clear(frame<0);frame=e.seq;}
   if(e.role==37){assert(ctr.wait==-1);for(auto&r:bank)r.me.post(512,y,!frame,true);ctr.ep++;continue;}
   int a=d.score[i],b=d.signedSum[i];
   int k=-1;delta30::Key key{};
   if(which(e)>=0){
    auto*t=s.val;k=t[12];
    key.coefficient(t[2],t[3],t[6],t[7],t[8],k,t[14],t[15]);
    orbit34::describe(key,t[2],t[3],t[4],t[5],t[8],k);
    orbit34::map(key,2);
   }else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
   ctr.before(e,s,key,a,b,k);
   for(int n=0;n<24;n++){
    int flags=n/3,reduce=n%3;
    auto&r=bank[n];auto&state=r.self;
    int sum=a,c=b;
    if(k>0){
     if(reduce==1){sum=ctr.s0;c=ctr.c0;}
     if(reduce==2){sum=0;c=0;}
    }
    auto h=state.h.h[0],prior=state.live[e.role].d[0];Model::Model::Temporary aux;
    auto&obs=(flags&1)&&k>=0?ctr.firstKey:key;
    int q=state.predict<1>(aux,e.role,model,e.c,obs,e.u,sum,c,e.extra.quality,e.lw,e.lh,e.depth);
    state.commit(aux,e.role,model.fixed.get(e.c),y,sum);
    if(ctr.wait>=0){
     if(flags&2)state.h.h[0]=h;
     if(flags&4)state.live[e.role].d[0]=prior;
    }
    r.me.post(q,y,!frame,false);
    r.bits[k<0?0:k==0?1:k==1?2:k<4?3:4]+=price[q][y];
   }
  }
  assert(ctr.wait<0);ostringstream o;o<<setprecision(15);
  for(int n=0;n<24;n++){
   auto&r=bank[n];r.me.flush();
   o<<m.id<<','<<n<<','<<n%3<<','<<(n/3&1)<<','<<(n/3>>1&1)<<','<<(n/12)<<','<<r.me.digest<<','<<r.me.total<<','<<r.me.cost;
   for(int k=0;k<5;k++)o<<','<<r.bits[k];
   o<<','<<ctr.npath<<','<<ctr.ncoef<<','<<ctr.gt<<','<<ctr.first<<','<<ctr.ep<<','<<ctr.zero<<','<<ctr.implied<<','<<ctr.stay<<','<<ctr.dk<<','<<ctr.cc<<'\n';
  }
  out[j]=o.str();
  if(j%8==0)cerr<<part<<' '<<j<<' '<<omp_get_wtime()-t0<<endl;
 }
 string a="i,id,base,bind,thinH,thinD,digest,payload,fee,rest,sig,gt1,gt23,gt47,paths,count,gt,first,ep,zeros,implied,repeats,changed,overlap\n";
 for(auto&s:out)a+=s;
 p5::save5("path35/tables/assay_"+part+".csv",a.data(),a.size());
}
}
int main(){setup();pull29::load();path35::run("select");}
