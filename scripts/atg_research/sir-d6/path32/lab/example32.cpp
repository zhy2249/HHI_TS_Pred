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
 int read(const blend32::Keys&a,const Option&opt,const Event&e,const delta30::Key&key){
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
  return q;
 }
};

}
void sample32(){
 setup();pull29::load();blend32::full.load("path30/work/Slim30.bin",4232266631994003532ULL);
 auto a=files("select");auto m=a.front();::Input f(m);Extra ext(m);run16::Tape t;t.load(".",m,f,"path16/work/keys/"+pad(m.id));
 projection32::Option opt;ifstream inp("path32/work/project.txt");while(inp>>opt.id>>opt.model>>opt.bit>>opt.step){for(auto&v:opt.code)inp>>v;if(opt.id=="S22")break;}assert(inp);
 projection32::Award live;live.begin();ostringstream o;
 o<<"i,j,context,raw,y,sum,side,n,first,index,sign,before,innovation,predicted_sum,predicted_side,q,drive,rate,inc,after\n";
 for(int j=0;j<8;j++){
  auto&e=f[j];auto*s=ext[j].val;if(e.role==37)continue;
  blend32::Keys x;x.bind(e,t,j);if(x.n==0)continue;delta30::Key key{};
  if(united30::coeff(e.role))key.coefficient(s[2],s[3],s[6],s[7],s[8],s[12],s[14],s[15]);else key.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
  int u=0,c=0;for(int k=0;k<x.n;k++){u+=x.m[k]*live.x[x.a[k]];c+=x.c[k]*live.x[x.a[k]];}
  int old=live.x[x.a[0]];
  int q=live.read(x,opt,e,key),err=e.y*1024-2*q-1,r=x.power+1;
  int inc=blend32::sym(err,r);
  int sum=clamp(blend32::sym(x.sum*256+u,8),-192,192),side=clamp(blend32::sym(x.contrast*256+c,8),-192,192);
  o<<m.id<<','<<j<<','<<e.c<<','<<e.u<<','<<int(e.y)<<','<<x.sum<<','<<x.contrast<<','<<x.n<<','<<x.a[0]/64<<','<<x.a[0]%64<<','<<x.m[0]<<','<<old<<','<<u<<','<<sum<<','<<side<<','<<q<<','<<err<<','<<r<<','<<inc<<','<<live.x[x.a[0]]<<'\n';
 }
 string y=o.str();p5::save5("path32/tables/example.csv",y.data(),y.size());
}
int main(){sample32();}
