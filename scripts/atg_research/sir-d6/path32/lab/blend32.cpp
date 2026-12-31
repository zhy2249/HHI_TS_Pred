#include "joint29.hpp"
#include "wire30.hpp"
namespace blend32 {
using namespace quick28;
struct Policy{
 string name;int engine,base8,shift,fade,ramp,reuse;
};
struct Keys{
 int a[30],m[30],c[30],n=0,sum=0,contrast=0,power=0;
 void bind(const Event&e,const run16::Tape&t,int pos){
  int g=st2::family[e.c],sub=prior16::task(g,e.role);auto&mp=pull29::maps[4*g+sub];
  auto*source=(prior16::obtain[g]?t.data->extra:t.data->kept).v.data()+t.offset[pos];
  for(int j=0;j<mp.n;j++)if(source[j]!=255){
   int k=mp.idx[j];int index=source[j]&pull29::desc[k].mask;
   int v=mp.add[j]+mp.mul[j]*pull29::base.w[k][index];
   sum+=v;contrast+=v*mp.sign[j];
   if(!mp.mul[j])continue;
   a[n]=k*64+index;m[n]=mp.mul[j]>0?1:-1;c[n]=m[n]*mp.sign[j];n++;
  }
  power=n?31-__builtin_clz(n):0;
 }
};
inline int rn(int v,int shift){return shift?(v+(1<<(shift-1)))>>shift:v;}
inline int sym(int v,int shift){return v<0?-rn(-v,shift):rn(v,shift);}
using Reader=united30::Reader<4,4,false>;
Reader full;
struct Branch{
 Reader::Model h;
 Policy p;Measure w;
 int16_t innovation[354*64]{};uint8_t count[354*64]{};
 int frames=0,first=0;long long changes=0,clip=0,writes=0,revisit=0;
 void reset(){
  if(frames){w.flush();if(frames==1)first=w.total;}
  if(!frames||!p.reuse){memset(innovation,0,sizeof innovation);memset(count,0,sizeof count);}
  frames++;h.reset();
 }
 void post(const Event&e,const delta30::Key&key,const Keys&a){
  int sum=a.sum*p.base8*32,side=a.contrast*p.base8*32;
  if(p.shift<90){
   for(int j=0;j<a.n;j++){
    int id=a.a[j];int v=innovation[id];
    if(p.ramp>0)v=sym(v*min<int>(count[id],1<<p.ramp),p.ramp);
    sum+=v*a.m[j];side+=v*a.c[j];
   }
  }
  sum=clamp(sym(sum,8),-192,192);side=clamp(sym(side,8),-192,192);
  int y=e.y,q;
  if(p.engine==0)q=prior16::predict(e.u,sum);
  else{
   Reader::Model::Temporary v;
   q=h.predict(v,e.role,full,e.c,key,e.u,sum,side,e.extra.quality,e.lw,e.lh,e.depth);
   h.commit(v,e.role,full.fixed.get(e.c),y,sum);
  }
  w.post(q,y,frames==1,false);
  if(sum!=clamp(a.sum,-192,192))changes++;
  if(p.shift>=90||a.n==0)return;
  int drive=1024*y-2*q-1;int step=std::max(0,p.shift+a.power);
  int delta=sym(drive,step);
  for(int j=0;j<a.n;j++){
   int id=a.a[j],old=innovation[id];
   int base=old-(p.fade?sym(old,p.fade):0);
   int v=base+delta*a.m[j];clip+=v< -32768||v>32767;
   innovation[id]=int16_t(std::clamp(v,-32768,32767));writes++;
   if(p.ramp>0){if(count[id]<(1<<p.ramp))count[id]++;else revisit++;}
  }
 }
};
void run(string tag,string part){
 setup();pull29::load();full.load("path30/work/Slim30.bin",4232266631994003532ULL);
 ifstream cfg("path32/work/"+tag+".txt");Policy p;vector<Policy>controls;
 while(cfg>>p.name>>p.engine>>p.base8>>p.shift>>p.fade>>p.ramp>>p.reuse)controls.push_back(p);assert(!controls.empty());
 double start=omp_get_wtime();auto ls=files(part);vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];::Input x(m);Extra s(m);run16::Tape t;t.load(".",m,x,"path16/work/keys/"+pad(m.id));
  vector<Branch>runs(controls.size());for(int k=0;k<runs.size();k++)runs[k].p=controls[k];
  int frame=-1;
  for(int j=0;j<x.n;j++){
   auto&e=x[j];if(e.seq!=frame){frame=e.seq;for(auto&r:runs)r.reset();}
   if(e.role==37){for(auto&r:runs)r.w.post(512,e.y,!frame,true);continue;}
   delta30::Key key{};Keys a;a.bind(e,t,j);
   if(united30::coeff(e.role)){auto*z=s[j].val;key.coefficient(z[2],z[3],z[6],z[7],z[8],z[12],z[14],z[15]);}
   else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
   for(auto&r:runs)r.post(e,key,a);
  }
  ostringstream records;records<<setprecision(15);
  for(auto&r:runs){
   r.reset();auto&v=r.w;
   records<<m.id<<','<<r.p.name<<','<<v.digest<<','<<v.total<<','<<v.cost<<','<<r.first<<','<<r.changes<<','<<r.writes<<','<<r.clip<<','<<r.revisit<<'\n';
  }
  out[i]=records.str();if(i%5==0)cerr<<m.id<<' '<<omp_get_wtime()-start<<endl;
 }
 string z="i,name,digest,payload,nominal,first,changed,writes,clipped,mature\n";for(auto&s:out)z+=s;
 p5::save5("path32/tables/"+tag+"_"+part+".csv",z.data(),z.size());
}
}
int main(int argc,char**argv){assert(argc==3);blend32::run(argv[1],argv[2]);}
