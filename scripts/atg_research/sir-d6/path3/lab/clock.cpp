#include "units.hpp"
struct Time{
 double g=0,h=0,d=0;
 void push(double diff,double curve,double drift,double b){
  g+=diff-b*g;h+=curve-b*h;d+=drift-b*d;
 }
};
enum Typ{Role,Only,Delta,RoleBand,RoleFav,RoleHost,RoleFlux,RoleCoarse,RoleTrend,Center,Scope,ClassBias,Coarse,Uniform};
struct Spec{string name;Typ kind;int bits;double ridge,amp;int delay;};
const Spec methods[]={
 {"ref",Role,8,1.e7,0,0},{"u64",Role,6,16.,.75,0},{"u256",Role,8,16.,.75,0},{"u1k",Role,10,16.,.75,0},{"uAll",Role,25,16.,.75,0},
 {"aggressive",Role,10,8.,1.,0},{"prior",Role,10,48.,1.,0},{"inertia",Role,10,8.,.5,0},
 {"ct",Only,8,16.,.65,0},{"dc",Delta,8,16.,.75,0},{"skew",Center,10,24.,.75,0},{"balance",Scope,10,24.,.75,0},
 {"confidence",RoleFav,10,16.,.75,0},{"partition",RoleBand,10,16.,.75,0},{"coarsen",Coarse,10,16.,.75,0},
 {"roleprior",RoleHost,10,16.,.75,0},{"roleboost",RoleFlux,10,16.,.75,0},{"quality",RoleCoarse,10,16.,.75,0},
 {"past",RoleTrend,10,16.,.75,0},{"single",Uniform,10,16.,.75,0},{"family",ClassBias,10,16.,.75,0},
 {"uStep8",Role,10,16.,.75,8},{"uStep32",Role,10,16.,.75,32}};
inline int key(const Tick&e,Typ k){
 int u=e.role,p=e.base==512?256:e.base,v=e.flux==512?256:e.flux;
 switch(k){
  case Only:case Delta:case Center:return e.c;
  case RoleFav:return u*2+int(v>=256);
  case RoleBand:return u*8+v/64;
  case Coarse:return u*4+v/128;
  case RoleHost:return u*3+int(e.host>e.base)+2*int(e.host<e.base);
  case RoleFlux:return u*3+int(e.flux>e.host)+2*int(e.flux<e.host);
  case RoleCoarse:return u*4+(e.geom%32)/8;
  case RoleTrend:return u*4+2*int(p>=256)+int(v>=p);
  case ClassBias:return unit6(u);
  case Uniform:return 0;
  default:return u;
 }
}
constexpr int count0=sizeof(methods)/sizeof(Spec);
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");
 ifstream src("work/"+part+".txt");Meta m;
 ofstream out(string(dir6)+"clocks_"+part+".csv");out<<setprecision(16)<<"i,key,role,n,reached,altered,extra,early,late\n";
 struct Trial{double gain=0,early=0,late=0;int count=0,eligible=0,altered=0;};
 int done=0;
 while(m.next(src)){
  Timeline a(m);Trial cells[count0][38]{};
  for(int j=0;j<count0;j++){
   auto &p=methods[j];vector<Time>bank(Events);double b=ldexp(1.,-p.bits);int clock=0;array<Tick,32> pending{};
   auto add=[&](const Tick&e){
    if(e.c==1363+ep_site(4648)||e.c==1363+ep_site(4160))return;
    auto&w=bank[key(e,p.kind)];
    double v=prob(e.flux),old=prob(e.base);
    w.push(e.y-v,v*(1-v),v-old,b);
   };
   for(size_t i=0;i<a.n;i++){
    auto&e=a[i];int role=e.role;auto&v=cells[j][role];v.count++;
    if(e.start&32){clock=0;fill(bank.begin(),bank.end(),Time{});}
    if(e.c==1363+ep_site(4648)||e.c==1363+ep_site(4160))continue;
    v.eligible++;
    if(p.delay){int k=clock%p.delay;if(clock>=p.delay)add(pending[k]);pending[k]=e;clock++;}
    auto &w=bank[key(e,p.kind)];
    double s=p.kind==Delta?-w.d:p.kind==Center||p.kind==Scope?.5*(w.g-w.d):w.g;
    int q=quantrow(e.flux,s*p.amp/(w.h+p.ridge));
    double gain=price[e.flux][e.y]-price[q][e.y];v.gain+=gain;v.altered+=q!=e.flux;
    (w.h<12?v.early:v.late)+=gain;
    if(!p.delay)add(e);
   }
   for(int r=0;r<38;r++){
    auto&c=cells[j][r];out<<m.id<<','<<p.name<<','<<r<<','<<c.count<<','<<c.eligible<<','<<c.altered<<','<<c.gain<<','<<c.early<<','<<c.late<<'\n';
   }
  }
  if(++done%8==0)cerr<<done<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
