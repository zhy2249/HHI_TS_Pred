#include "trace.h"
#include "E10/Evidence.h"
#include "E10/Rows.inc"
#include <random>
#include <map>
#include <tuple>
#include <omp.h>
namespace fold {
constexpr int L=97,N=L-1,B=18,MAX=30,W=6,K=1<<W;
using U=uint8_t;
using Row=array<double,L>;
using Cost=array<Row,L>;
constexpr double tick=0.6931471805599453/16;
Row loss[1024];
struct Bound{
  int d=0,l=0,u=N;
  int apply(int s)const{return min(u,max(l,s+d));}
  Bound after(Bound a)const{
    return {a.d+d,apply(a.l),apply(a.u)};
  }
  int charge()const{return (l!=0)+(u!=N);}
  double penalty(double lambda)const{
    return 12*tick*tick*d*d+lambda*charge()+.0005*(l+N-u);
  }
  double score(const Cost &c,double tau)const{
    double v=penalty(tau);
    for(int s=0;s<L;++s)v+=c[s][apply(s)];
    return v;
  }
};
// prefix[t][a] is the cost if rows s<t are all sent to a.
// For any d, l<=u implies disjoint lower and upper tails.
Bound fit(const Cost&c,double tau,bool rigid){
   array<Row,L+1> prefix{};array<double,L+1> natural{};
   if(!rigid)for(int s=0;s<L;s++)for(int a=0;a<L;a++)prefix[s+1][a]=prefix[s][a]+c[s][a];
   double best=1e100;Bound chosen{};
   for(int d=-B;d<=B;d++){
     Bound f{d,0,N};
     for(int s=0;s<L;s++)natural[s+1]=natural[s]+c[s][f.apply(s)];
     if(rigid){
       double v=natural[L]+f.penalty(tau);
       if(v<best-1e-10){chosen=f;best=v;}
       continue;
     }
     double low=1e100;int l=0;
     for(int m=0;m<L;m++){
       int a=clamp(m-d,0,L),b=clamp(m+1-d,0,L);
       double lev=prefix[a][m]-natural[a]+(m>0?tau:0.)+.0005*m;
       if(lev<low-1e-10){low=lev;l=m;}
       double val=low+natural[b]+prefix[L][m]-prefix[b][m]+(m<N?tau:0.)+.0005*(N-m)+12*tick*tick*d*d;
       if(val<best-1e-10){chosen={d,l,m};best=val;}
     }
   }
   verify(abs(chosen.score(c,tau)-best)<1.e-5,"interval minimum");
   return chosen;
}
struct Record{e10::Input x;uint16_t y;};
struct Test{int f=0,t=0;};
struct Block{array<Test,W> cut;array<Bound,K> T;};
struct Sample{
   int r;double truth,wish;
   U bin[MAX],at[MAX];
   Bound post{};
};
struct Axis{
   int f;vector<int> cut;
   vector<U> levels;
};
struct Stat{double g=0,h=0;};
struct Compact{double a,b;int j;};
struct Learner{
   int g;int depth;
   vector<Block> track;
   vector<Record> raw;
   vector<Sample> obs;
   vector<Axis> axes;
   vector<int> order;
   void load(const string&root,int group){
     g=group;string name=to_string(g);
     raw=readall<Record>(root+"/fit/"+name+".u16");
     auto q=readall<float>(root+"/dictionary/"+name+".f32");verify(q.size()==raw.size(),"teacher only on training");
     obs.resize(raw.size());order.resize(raw.size());iota(order.begin(),order.end(),0);
     mt19937 rng(1007+g);shuffle(order.begin(),order.end(),rng);
     order.resize(min(size_t(55000),raw.size()));
     for(size_t j=0;j<raw.size();j++){
       auto&u=obs[j];u.r=raw[j].x[1];u.truth=raw[j].y;u.wish=.85*q[j]+.15*u.truth;
     }
     ifstream src(root+"/dictionary/"+name+".tests");map<int,vector<int>> cuts;int k,t;
     while(src>>k>>t)cuts[k].push_back(t);
     for(auto &kv:cuts){
       Axis a;a.f=kv.first;a.cut=kv.second;sort(a.cut.begin(),a.cut.end());
       for(auto j:order)a.levels.push_back(U(lower_bound(a.cut.begin(),a.cut.end(),raw[j].x[a.f])-a.cut.begin()));
       axes.push_back(move(a));
     }
     verify(axes.size()>=W,"candidate count");
   }
   void generate(int n){
     depth=n;track.resize(depth);
     vector<double> energy;
     for(auto&u:obs)energy.push_back(log((u.r+.5)/(511.5-u.r)));
     vector<Compact> part(order.size());
     for(int r=0;r<depth;r++){
        auto &z=track[r];
        for(size_t j=0;j<part.size();j++){
           int i=order[j];double p=1/(1+exp(-energy[i]));
           part[j]={obs[i].wish-p,p*(1-p),0};
        }
        // In one address the test bits are independent of previous responses.
        for(int b=0;b<W;b++){
          const int groups=1<<b;Stat total[K]{};
          for(auto a:part){auto &v=total[a.j];v.g+=a.a;v.h+=a.b;}
          double best=-1;int axis=-1,cut=-1;
          for(size_t h=0;h<axes.size();h++){
             auto &v=axes[h];
             int levels=int(v.cut.size());verify(levels<=16,"candidate bound");
             Stat bin[17][K/2]{};
             for(size_t j=0;j<part.size();j++){
                auto a=part[j];auto &p=bin[v.levels[j]][a.j];p.g+=a.a;p.h+=a.b;
             }
             Stat left[K]{};
             for(int l=0;l<levels;l++){
               double profit=0;
               for(int i=0;i<groups;i++){
                  auto &p=left[i];p.g+=bin[l][i].g;p.h+=bin[l][i].h;
                  if(total[i].h<=0)continue;
                  double w=p.h/total[i].h;
                  double resid=p.g-w*total[i].g;
                  profit+=resid*resid/(p.h*(1-w)+3.);
               }
               if(profit>best){axis=int(h);cut=l;best=profit;}
             }
          }
          verify(axis>=0,"test");z.cut[b]={axes[axis].f,axes[axis].cut[cut]};
          for(size_t j=0;j<part.size();j++)part[j].j+=int(axes[axis].levels[j]<=cut)<<b;
        }
        Stat total[K]{};
        for(size_t j=0;j<raw.size();j++){
          auto &u=obs[j];int addr=0;
          for(int k=0;k<W;k++){auto t=z.cut[k];addr+=int(raw[j].x[t.f]<=t.t)<<k;}
          u.bin[r]=U(addr);
          double p=1/(1+exp(-energy[j]));
          total[addr].g+=u.wish-p;total[addr].h+=p*(1-p);
        }
        for(int k=0;k<K;k++){
          auto &v=total[k];z.T[k].d=clamp(int(round(.64*v.g/((v.h+9)*tick))),-B,B);
        }
        for(size_t j=0;j<raw.size();j++)energy[j]+=tick*z.T[obs[j].bin[r]].d;
     }
     raw.clear();raw.shrink_to_fit();axes.clear();axes.shrink_to_fit();
   }
   double cost(double tau){
     double sum=0;
     for(auto&u:obs){
        int h=48;
        for(int j=0;j<depth;j++){u.at[j]=U(h);h=track[j].T[u.bin[j]].apply(h);}
        sum+=loss[u.r][h]+u.wish*(loss[512+u.r][h]-loss[u.r][h]);
     }
     for(int j=0;j<depth;j++)for(auto t:track[j].T)sum+=t.penalty(tau);
     return sum;
   }
   void optimize(const string&dest,int cap,bool rigid,double tau,int passes){
     depth=cap;
     auto save=track;
     ofstream report(dest+"/"+to_string(g)+".csv");
     report<<"g,iter,layer,before,after,excess_flat,clamps,visited_tails,changed,events\n"<<setprecision(15);
     vector<Cost> c(K);
     for(int it=0;it<passes;it++){
       double start=cost(tau),profit=0;
       for(auto &u:obs)u.post={};
       for(int j=depth-1;j>=0;j--){
         auto &z=track[j];fill(c.begin(),c.end(),Cost{});
         for(const auto&u:obs){
           auto &v=c[u.bin[j]][u.at[j]];
           int r=u.r;
           for(int s=0;s<L;s++){
             int h=u.post.apply(s);
             v[s]+=loss[r][h]+u.wish*(loss[r+512][h]-loss[r][h]);
           }
         }
         double prev=0,now=0,excess=0;int charge=0;
         for(int k=0;k<K;k++){
           auto&t=z.T[k];prev+=t.score(c[k],tau);
           t=fit(c[k],tau,rigid);charge+=t.charge();now+=t.score(c[k],tau);
           excess+=fit(c[k],tau,true).score(c[k],tau)-t.score(c[k],tau);
         }
         verify(prev>now-1.e-5&&excess>=-1.e-5,"coordinate minimum");
         profit+=prev-now;int hit=0,change=0;
         for(auto&u:obs){
           auto t=z.T[u.bin[j]];int s=u.at[j];
           hit+=t.apply(s)!=clamp(s+t.d,0,N);change+=t.apply(s)!=s;
           u.post=u.post.after(t);
         }
         report<<g<<','<<it<<','<<j<<','<<prev<<','<<now<<','<<excess<<','<<charge<<','<<hit<<','<<change<<','<<obs.size()<<'\n';
       }
       double end=cost(tau);verify(abs(start-end-profit)<.0003,"monoid suffix correctness");
     }
     ofstream f(dest+"/"+to_string(g)+".bound");
     f<<depth<<' '<<W<<'\n';
     for(int i=0;i<depth;i++){
       for(auto t:track[i].cut)f<<t.f<<' '<<t.t<<' ';
       f<<'\n';
       for(auto t:track[i].T)f<<t.d<<' '<<t.l<<' '<<t.u<<'\n';
     }
     // Cross-entropy without target entropy, per selected training event.
     double ell=0,plain=0;
     for(auto &u:obs){
        int h=48;
        for(int i=0;i<cap;i++)h=track[i].T[u.bin[i]].apply(h);
        auto price=[&](int s){
          return loss[u.r][s]+u.wish*(loss[u.r+512][s]-loss[u.r][s]);
        };
        ell+=price(h);plain+=price(48);
     }
     ofstream stat(dest+"/"+to_string(g)+".value");
     stat<<setprecision(17)<<cap<<' '<<obs.size()<<' '<<ell<<' '<<plain<<'\n';
     track=save;
   }
};
void init(){
 for(int i=0;i<512;i++)for(int j=0;j<L;j++){
   double p=(odds[512*j+i]+.5)/512.;
   loss[i][j]=-log1p(-p);loss[i+512][j]=-log(p);
 }
}
}

using namespace fold;
int main(int argc,char**argv){
  verify(argc==3,"root,output");init();
  string root=argv[1],dir=root+"/"+argv[2];
  const int levels[]={2,5,10,18,30};
  for(auto k:levels)fs::create_directories(dir+"/store/"+to_string(k));
  fs::create_directories(dir+"/store/syntax");
  const int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<20;i++){
    int g=order[i];
    Learner z;z.load(root,g);
    z.generate(30);
    for(int k:levels)z.optimize(dir+"/store/"+to_string(k),k,false,.42,2);
    Learner y;y.load(root,g);
    y.axes.erase(remove_if(y.axes.begin(),y.axes.end(),[](const Axis&a){return (a.f>=112&&a.f<128)||(a.f>=176&&a.f<250)||a.f>=282;}),y.axes.end());
    int n=g<=3||g==10?18:(g==12||g==13||g==16?5:10);
    verify(y.axes.size()>=6,"syntax capacity");
    y.generate(n);
    y.optimize(dir+"/store/syntax",n,false,.42,2);
    #pragma omp critical
    cout<<g<<" frontier"<<endl;
  }
}
