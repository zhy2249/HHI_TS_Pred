#include "law21.hpp"
#include "look21.hpp"
using namespace try21;
struct Tangent{
 alignas(64)double h[16]{};
 double linear=0,power=0,energy=0,variance=0;
 void step(const observation21::Wave&p,int q,int y,int raw,int signedSum,const B21&law){
  if(p.writing)return;
  double a=prob4(q),d=0.;alignas(32)int16_t ticks[16];
  _mm256_store_si256((__m256i*)ticks,p.orientation);
  if(abs(p.stage)<48){
   #pragma omp simd reduction(+:d)
   for(int j=0;j<16;j++)d+=ticks[j]*h[j];
   d*=M_LN2/262144.;
  }
  linear+=(y-a)*d;power+=.5*a*(1.-a)*d*d;
  if(p.word.kind==1&&y&&p.hist.part<7)return;
  int ix=p.token&511,g=p.word.group;
  auto&m=p.net.event[2*ix+y];int sel=p.net.palette[ix]>>(4*y)&15;
  alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,p.feed);
  int drive=p.value9(y);
  Query21 x;x.set(raw,p.word.r,q,p.role==37?0:p.amount,p.stage,drive,signedSum,y);
  int e=x.value[law.plan[0]];
  for(int j=0;j<16;j++){
   int code=nibble(m,j);double gate=p.net.lut[sel][1][code]*(1./256);
   auto&w=law.theta[g][j];
   int v=clamp(int(b[j]),-6000,6000);
   double delta=v*(64*w[0]+(64+e)*w[1])*(1./2048);
   int prod=0;for(int i=5+y;i<=14;i+=2)prod+=w[i]*x.value[i];
   int mc=(nibble(p.net.drift[2*g+y],j)-8)*13;
   int mult=nibble(p.net.code[keyRow(4,p.word,y)],j)-5;
   int old=((drive*mc+4)>>3)-((v*mult+2)>>2);
   double z=prod*(1./8)-delta-old;
   if(abs(drive)<128)z+=8.*mc*d;
   h[j]=gate*h[j]+(1.-gate)*z;
  }
 }
};
struct Calib{
 double total=0.,lin=0.,kl=0.,nom=0.;uint64_t calls=0;
 void add(int r,int q,int y){
  nom+=price[q][y];if(q==r)return;
  double p=prob4(r);
  double z0=price[r][0]-price[q][0],z1=price[r][1]-price[q][1];
  total+=y?z1:z0;
  lin+=(y-p)*(z1-z0);kl-=p*z1+(1.-p)*z0;calls++;
 }
};
int main(int argc,char**argv){
 assert(argc>3);string section=argv[1];string tag=argv[2];setup();auto models=load21(tag);
 auto all=files(section);vector<string>out(all.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(all.size());i++){
  auto&m=all[i];Source d(m,section);
  vector<uint16_t>base;vector<Tangent>lin(argc);observation21::Wave p;p.prepare(".");int frame=0;
  double orig=0.;
  auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int f,int q,int y){
   if(frame!=f){frame=f;for(auto&v:lin)fill_n(v.h,16,0.);}
   for(int k=3;k<argc;k++)lin[k].step(u,q,y,e.role==37?512:e.u,d.signedSum[base.size()],models[atoi(argv[k])]);
   base.push_back(q);orig+=price[q][y];
  });
  ostringstream s;s<<setprecision(17);
  for(int k=3;k<argc;k++){
   int ix=atoi(argv[k]);Calib a;Arm model;model.prepare(".");model.law=&models[ix];model.signs=d.signedSum.data();
   size_t at=0;
   auto z=d.visit(model,[&](auto&,const Event&e,const Side&,int,int q,int y){a.add(base[at++],q,y);});
   assert(at==d.x.n&&abs(a.total-a.lin+a.kl)<.0001&&abs(orig-a.nom-a.total)<.0001);
   s<<m.id<<','<<ix<<','<<h<<','<<z<<','<<orig<<','<<a.nom<<','<<a.total<<','<<a.lin<<','<<a.kl<<','<<a.calls<<','<<lin[k].linear/M_LN2<<','<<lin[k].power/M_LN2<<'\n';
  }
  out[i]=s.str();cerr<<m.id<<endl;
 }
 string r="i,idx,original,hash,ref,trial,delta,score,kl,change,linear,energy\n";for(auto&t:out)r+=t;
 save21("probe_"+tag+"_"+section,r);
}
