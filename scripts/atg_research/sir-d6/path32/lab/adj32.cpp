#define main initial32
#include "blend32.cpp"
#undef main
namespace projection32 {
using namespace blend32;
struct Ridge {
 double cost=0;
 double h[30][30]{},g[30]{},acts[30]{};
 void add(const blend32::Keys&v,int y,int q,const int16_t*z) {
  double p=(q+.5)/512;double a=y-p;
  const double t=M_LN2/16384.;
  int start=0;while(start<20&&pull29::priorT.start[start+1]<=v.a[0]/64)start++;
  int base=pull29::priorT.start[start];
  for(int i=0;i<v.n;i++){
   int j=v.a[i]/64-base;assert(j>=0&&j<30);
   double d=v.m[i]*z[v.a[i]]*t;
   g[j]+=a*d;acts[j]+=1.;
   if(!d)continue;
   double f=p*(1-p)*d*t;
   for(int k=0;k<=i;k++){
    int l=v.a[k]/64-base;
    h[j][l]+=f*v.m[k]*z[v.a[k]];
   }
  }
 }
};
struct Unit{
 int16_t x[354*64]{};
 blend32::Reader::Model state;
 void reset(){state.reset();memset(x,0,sizeof x);}
 int step(int s,int z,int m,const Event&e,const delta30::Key&k){
  int q;int c=clamp(z,-192,192);s=clamp(s,-192,192);
  if(!m)return prior16::predict(e.u,s);
  blend32::Reader::Model::Temporary t;
  q=state.predict(t,e.role,blend32::full,e.c,k,e.u,s,c,e.extra.quality,e.lw,e.lh,e.depth);
  state.commit(t,e.role,blend32::full.fixed.get(e.c),e.y,s);
  return q;
 }
};
struct Option{
 string id;int model,bit,step;
 int code[354];
};
struct Award:Unit{
 Measure charge;int frames=0;long long count=0,changed=0,nc=0,clipped=0,first=0;
 void begin(){
  if(frames){charge.flush();if(frames==1)first=charge.total;}
  reset();frames++;
 }
 void read(const blend32::Keys&a,const Option&opt,const Event&e,const delta30::Key&key){
  int ids[30],signs[30],rates[30],n=0;
  int u=0,w=0;
  for(int j=0;j<a.n;j++){
   int k=a.a[j];int rate=opt.code[k>>6];if(rate<0)continue;
   int h=x[k]*(1<<opt.step);
   u+=a.m[j]*h;w+=a.c[j]*h;
   ids[n]=k;signs[n]=a.m[j];rates[n]=rate;n++;
  }
  int s=blend32::sym(a.sum*256+u,8),c=blend32::sym(a.contrast*256+w,8);
  int q=step(s,c,opt.model,e,key);charge.post(q,e.y,frames==1,false);
  count+=n;changed+=u!=0;nc+=n>0;
  int err=1024*e.y-2*q-1;int bound=1<<(opt.bit-1);
  for(int j=0;j<n;j++){
   int ix=ids[j];int old=x[ix];int decision=max(0,1+a.power+opt.step-rates[j]);
   int delta=blend32::sym(err,decision);
   int z=old-blend32::sym(old,10)+signs[j]*delta;
   clipped+=z< -bound||z>=bound;
   x[ix]=clamp(z,-bound,bound-1);
  }
 }
};
void run(string part,string tag){
 setup();pull29::load();blend32::full.load("path30/work/Slim30.bin",4232266631994003532ULL);
 auto ls=files(part);double t=omp_get_wtime();bool fit=part=="train";
 vector<Option>list;
 if(!fit){
  ifstream f("path32/work/"+tag+".txt");Option q{};
  while(f>>q.id>>q.model>>q.bit>>q.step){for(auto&v:q.code)f>>v;assert(f);list.push_back(q);}
  assert(!list.empty());
 }
 vector<string>out(ls.size());vector<array<Ridge,40>> data(fit?ls.size():0);
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];::Input x(m);Extra extra(m);run16::Tape tape;tape.load(".",m,x,"path16/work/keys/"+pad(m.id));
  Unit ref[2],change[2];vector<Award>cases(list.size());int frame=-1;uint64_t dig[2]{},base[2]{};
  for(int j=0;j<x.n;j++){
   auto&e=x[j];auto*s=extra[j].val;
   if(frame!=e.seq){
    frame=e.seq;
    if(fit){for(auto&v:ref)v.reset();for(auto&v:change)v.reset();}
    else for(auto&v:cases)v.begin();
   }
   if(e.role==37){
    if(fit){for(int b=0;b<2;b++){dig[b]=dig[b]*11400714819323198485ULL+512;base[b]=base[b]*11400714819323198485ULL+512;}}
    else for(auto&v:cases)v.charge.post(512,e.y,frame==0,true);
    continue;
   }
   int g=st2::family[e.c];delta30::Key key{};blend32::Keys a;a.bind(e,tape,j);
   if(united30::coeff(e.role))key.coefficient(s[2],s[3],s[6],s[7],s[8],s[12],s[14],s[15]);
   else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
   if(fit){
    for(int b=0;b<2;b++){
     auto&v=change[b];auto&z=data[i][20*b+g];
     int baseline=ref[b].step(a.sum,a.contrast,b,e,key);
     if(a.n)z.add(a,e.y,baseline,v.x);
     int s=0,c=0;for(int k=0;k<a.n;k++){int r=v.x[a.a[k]];s+=a.m[k]*r;c+=a.c[k]*r;}
     int q=v.step(blend32::sym(a.sum*256+s,8),blend32::sym(a.contrast*256+c,8),b,e,key);
     z.cost+=price[baseline][e.y]-price[q][e.y];
     base[b]=base[b]*11400714819323198485ULL+baseline;
     dig[b]=dig[b]*11400714819323198485ULL+q;
     int delta=blend32::sym(1024*e.y-2*q-1,1+a.power);
     for(int k=0;k<a.n;k++){
      int ix=a.a[k],old=v.x[ix];v.x[ix]=clamp(old-blend32::sym(old,10)+a.m[k]*delta,-32768,32767);
     }
    }
   }else for(int k=0;k<list.size();k++)cases[k].read(a,list[k],e,key);
  }
  ostringstream o;o<<setprecision(15);
  if(fit)o<<m.id<<','<<base[0]<<','<<base[1]<<','<<dig[0]<<','<<dig[1]<<'\n';
  else for(int k=0;k<list.size();k++){
   auto&v=cases[k];v.begin();auto&q=v.charge;
   o<<m.id<<','<<list[k].id<<','<<q.digest<<','<<q.total<<','<<q.cost<<','<<v.first<<','<<v.count<<','<<v.nc<<','<<v.clipped<<'\n';
  }
  out[i]=o.str();if(i%8==0)cerr<<part<<' '<<i<<' '<<omp_get_wtime()-t<<endl;
 }
 string z=fit?"i,z4,slim,zUpdate,sUpdate\n":"i,name,digest,payload,nominal,first,writes,enabled,clipped\n";
 for(auto&s:out)z+=s;
 p5::save5("path32/tables/"+tag+"_"+part+".csv",z.data(),z.size());
 if(fit)p5::save5("path32/work/credit.f64",data.data(),data.size()*sizeof(data[0]));
}
}
int main(int argc,char**argv){assert(argc==3);projection32::run(argv[1],argv[2]);}
