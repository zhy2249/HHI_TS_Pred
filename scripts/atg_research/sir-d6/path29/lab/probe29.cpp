#include "joint29.hpp"
namespace signal29{
using namespace pull29;
constexpr int F=38,B=32;
struct Cells{
 struct G{double score,h;};
 G stats[F][160][B]{};
 int8_t rule[F][160][B]{};
 void condense(){
  for(int f=0;f<F;f++)for(int t=0;t<160;t++){
   double h=0,grad=0;for(auto&p:stats[f][t]){h+=p.h;grad+=p.score;}
   for(int a=0;a<B;a++){
    auto&p=stats[f][t][a];
    double z=(p.score-p.h*grad/max(h,1.e-6))/(p.h+4.);
    rule[f][t][a]=clamp<long>(lround(z*(16/M_LN2)),-16,16);
   }
  }
 }
};
struct Memory{
 int prev=37,prevs=37,last=0,prevband=0,word=0,pr=0,tag=0,same=0;
 void reset(){*this=Memory();}
 void fields(const Event&e,const Side&s,int sum,int diff,U*out){
  int co=which(e)>=0; auto*t=s.val;int p=co?int(t[12]):0;
  int j=0;auto put=[&](int v){out[j++]=clamp(v,0,31);};auto x=e.extra;
  put(e.u>>4);put((sum+64)>>2);put((diff+64)>>2);
  put((x.quality>>1));put(s.layer);put(e.mode);put(e.phase);put(e.merge*2+e.skip);
  put(x.geo>>1);put(x.sp>>1);put(x.fr>>1);put(x.occupied>>1);put(x.legal>>1);put(x.route>>1);put(x.shape>>1);put(x.recency>>1);
  put(co?t[7]:0);put(co?t[6]:0);put(co?t[8]:0);put(co?t[9]:0);put(co?t[14]:0);put(co?t[15]:0);
  put(co?t[2]+t[3]:0);put(co?16+t[2]+t[3]-t[4]-t[5]:0);put(co?len(t[0])+len(t[1]):0);put(co?p:0);
  put(prev);put(2*(prevs%16)+last);put(word&31);put(prevband);put(2*same+last);put(min(pr,15)*2+last);
  put(co?min(7,p)*4+t[7]:0);put(co?2*min(15,int(t[8]))+(p>0):0);put(co?min(7,(int(t[6])-1)>>1)*4+t[7]:0);
  put((e.plane&1)*16+(e.u>>5));put(16*int(co)+prevs%16);put((e.c&31));
  assert(j==F);
 }
 void update(const Event&e,int y){if(e.role==37)return;
  same=e.role==prev?min(15,same+1):0;pr=e.c==tag?min(15,pr+1):0;word=((word<<1)|y)&31;
  prev=e.role;prevs=st2::family[e.c];last=y;prevband=e.u>>4;tag=e.c;
 }
};
struct Count{long long n=0;double now=0,target=0,raw=0,first=0,kl=0;double gain[F]{};};
void run(){
 setup();load();auto cells=make_unique<Cells>();auto spare=make_unique<Cells>();double t0=omp_get_wtime();
 string label[]={"raw","sum","contrast","qpMode","layer","mode","phase","skipMerge","geo","space","freq","occupied","legal","route","shape","recency","dq","step","visited","large","mass","occupancy","radius","radiusGap","dim","prefix","lastRole","lastGroupY","last5","lastP","runRoleY","runCtxY","prefixState","visitedPrefix","stepState","planeP","coefLastGroup","ctxLow"};
 for(int test=0;test<2;test++){
  string set=test?"select":"train";auto ls=files(set);vector<string>out(ls.size());
  #pragma omp parallel for num_threads(2) schedule(static,1)
  for(int idx=0;idx<ls.size();idx++){
   auto&m=ls[idx];Source d(m,set);Reference teacher;teacher.init(d);
   auto&bank=omp_get_thread_num()?*spare:*cells;Memory hist;int last=-1;step28::Chain<8,true>h;Count bins[38]{};uint64_t dig=0;int pos=0;
   auto digest=d.visit(teacher,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
    auto&count=bins[e.role];
    if(f!=last){h.reset();hist.reset();last=f;}
    int curr=512;bool ep=e.role==37;
    if(!ep){
     auto slot=lite.slot[e.c];auto&v=lite.items[slot];
     quick28::Input feat;feat.set(e.u,u.amount,u.secondary,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
     int16_t state[8];memcpy(state,h.h,16);int score=64*u.amount;
     for(int z=0;z<8;z++)score+=((state[z]+4)>>3)*v.w[z]+int(feat.x[z])*v.correction[z];
     curr=h.predict(v,e.u,u.amount,u.secondary,e.extra.quality,e.lw,e.lh,e.depth);h.apply(v,y,u.amount);
     assert(step28::row(e.u,score)==curr);
     U a[F];hist.fields(e,s,u.amount,u.secondary,a);hist.update(e,y);
     double p=prior27(curr),b=prior27(q);
     if(!test){
      double score2=.8*(b-p)+.2*(y-p),info=p*(1-p);
      for(int z=0;z<F;z++){
       auto&x=bank.stats[z][slot][a[z]];
       x.score+=score2;x.h+=info;
      }
     }else{
      int prev=-99;double gain=0;
      for(int z=0;z<F;z++){
       int d=cells->rule[z][slot][a[z]];if(!d)continue;
       if(d!=prev){int next=step28::row(e.u,score+d*256);gain=price[curr][y]-price[next][y];prev=d;}
       count.gain[z]+=gain;
      }
     }
    }
    count.n++;count.now+=price[curr][y];count.target+=price[q][y];count.raw+=price[ep?512:e.u][y];
    if(f==1)count.first+=price[curr][y]-price[q][y];
    double b=prior27(q);count.kl+=b*(price[curr][1]-price[q][1])+(1-b)*(price[curr][0]-price[q][0]);
    dig=dig*11400714819323198485ULL+curr;
   });
   ostringstream o;o<<setprecision(14);
   for(int g=0;g<38;g++){
    auto&v=bins[g];o<<set<<','<<m.id<<','<<g<<','<<v.n<<','<<digest<<','<<dig<<','<<v.now<<','<<v.target<<','<<v.raw<<','<<v.first<<','<<v.kl;
    for(auto cost:v.gain)o<<','<<cost;o<<'\n';
   }
   out[idx]=o.str();
   if(idx%10==0)cerr<<set<<' '<<idx<<' '<<omp_get_wtime()-t0<<endl;
  }
  string txt="part,i,role,events,teacher,digest,lite,goal,rawrate,first,kl";
  for(auto&k:label)txt+=","+k;txt+="\n";for(auto&s:out)txt+=s;
  p5::save5("path29/tables/probe_"+set+".csv",txt.data(),txt.size());
  if(!test){
   for(int f=0;f<F;f++)for(int k=0;k<160;k++)for(int a=0;a<B;a++){
    auto&u=cells->stats[f][k][a],&v=spare->stats[f][k][a];u.score+=v.score;u.h+=v.h;
   }
   cells->condense();p5::save5("path29/work/probe.i8",cells->rule,sizeof cells->rule);
  }
 }
}
}
int main(){signal29::run();}
