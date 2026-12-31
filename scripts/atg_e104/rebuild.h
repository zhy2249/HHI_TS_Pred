#include "basis102.h"
#ifndef ARITY
#define ARITY 6
#endif
#include "trace.h"
#include "E101/Evidence.h"
#include "E101/Transfer.h"
#include <algorithm>
#include <map>
#include <random>
#include <tuple>
#include <omp.h>
using U=uint8_t;
constexpr int W=ARITY,K=1<<W,D=48,MAX=48,B=D;
constexpr double tick=1./64;
constexpr double ridge=10*tick*tick;
using Cell=array<int,K>;
struct Price{double low,odds;};
Price prices[5][512][193];
void init(){
 for(int a=0;a<5;a++)for(int r=0;r<512;r++)for(int s=-96;s<=96;s++){
    double p=(e102::prob(a,r,s)+.5)/512;
    prices[a][r][s+96]={-log1p(-p),log1p(-p)-log(p)};
 }
}
struct Core{e101::Input x;uint16_t y;};
struct Record{std::array<uint16_t,400> x;uint16_t y;};
struct Test{int f=0,t=0;};
struct Block{array<Test,W> cut;array<int,K> T{};};
struct Sample{
   int r;double truth,wish,omega=1;int limit=48;
   U bin[MAX],at[MAX];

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
     {
       auto orig=readall<Core>(root+"/fit/"+name+".u16");
       auto extra=readall<array<uint16_t,96>>(root+"/trail/"+name+".u16");verify(orig.size()==extra.size(),"same sample");
       raw.resize(orig.size());for(size_t i=0;i<raw.size();i++){
          copy(orig[i].x.begin(),orig[i].x.end(),raw[i].x.begin());
          copy(extra[i].begin(),extra[i].end(),raw[i].x.begin()+240);
          raw[i].y=orig[i].y;
       }
     }
     auto q=readall<float>(root+"/teach/"+name+".f32");verify(q.size()==raw.size(),"teacher only on training");
     obs.resize(raw.size());order.resize(raw.size());iota(order.begin(),order.end(),0);
     mt19937 rng(1007+g);shuffle(order.begin(),order.end(),rng);
     order.resize(min(size_t(98000),raw.size()));
     for(size_t j=0;j<raw.size();j++){
       auto&u=obs[j];u.r=raw[j].x[1];u.truth=raw[j].y;u.wish=.89*q[j]+.11*u.truth;
     }
     ifstream src(root+"/teach/"+name+".tests");map<int,vector<int>> cuts;int k,t;
     while(src>>k>>t)cuts[k].push_back(t);
     for(auto &kv:cuts){
       Axis a;a.f=kv.first;a.cut=kv.second;sort(a.cut.begin(),a.cut.end());
       for(auto j:order)a.levels.push_back(U(lower_bound(a.cut.begin(),a.cut.end(),raw[j].x[a.f])-a.cut.begin()));
       axes.push_back(move(a));
     }
     verify(axes.size()>=W,"candidate count");
   }
   void trim(int mode){
     restrictShape(0);clocks();
     axes.erase(remove_if(axes.begin(),axes.end(),[&](const Axis&a){
       int f=a.f;
       bool row=f==1||f==34||f==110||f==111||f==196||f==198||f==199||f==206||f==229||f==304||f==305;
       bool age=f>=336&&f<=363,mark=f>=364&&f<=377;
       bool target=f==16||f==19||f==33||f==196||f==197||f==200||f==201||f==230||f==234||f==235||(f>=260&&f<280)||f==301||f==304||f==305||f==308||(f>=315&&f<=320)||f==328||f==333;
       bool edge=(54<=f&&f<58)||(62<=f&&f<68)||f==78||f==79||(84<=f&&f<94)||(180<=f&&f<=183)||f==188||f==189||f==226||f==232||f==233;
       bool anyY=target||f==20||f==23||f==24||f==27||f==28||f==31||f==309||f==310||f==311||f==312||f==313||f==314||f==329||f==330||f==331;
       const bool ordinal=(f>=16&&f<=39)||(f>=192&&f<=197)||(f>=200&&f<=203)||f==229||f==230||f==234||f==235||f>=240;
       const bool root=(f==0||f==2||f==3||f==4||f==13||f==14||f==15||(f>=40&&f<=111)||(f>=176&&f<=191)||f==232||f==233);
       if(mode>=20){
          if(mode>=30){
            if(f>=336||row||anyY||f==167||f==172)return true;
            if(mode==37 && edge)return true;
            if(mode==38 && ((f>=96&&f<=111)||(f>=204&&f<=207)))return true;
            if(mode==39 && ((f>=80&&f<=95)||(f>=178&&f<=183)||f==186||f==187||f==222||f==223||f==226||f==227))return true;
            if(g<=2)return !root;
            if(mode>=37)return false;
            if(mode==30)return f>=240;
            if(mode==31)return false;
            if(mode==32)return ordinal;
            if(mode==33)return f>=240 && !(f<260||(f>=280&&f<300));
            if(mode==34)return f>=240||edge;
            if(mode==35)return edge;
            if(mode==36)return f>=240||ordinal||(f>=96&&f<112);
          }
          if(f>=336||edge||f==167||f==172)return true;
          if(g<=3)return !root||row;
          if(mode==20)return ordinal||row;
          if(mode==21)return f>=240||row||anyY;
          if(mode==22)return row||anyY;
          if(mode==23)return row||target;
          if(mode==24)return f>=240||target;
          if(mode==25)return f>=240;
       }
       if(mode==11)return f>=336||row||anyY||edge;
       if(mode==12)return f>=336||row||anyY;
       if(mode==13)return f>=336||row||target||edge;
       if(mode==14)return f>=336||row||anyY||edge||f>=240||f==167||f==172;
       if(mode==15)return f>=336||row||anyY||edge||f==167||f==172;
       if(mode==8)return row||f>=336;
       if(mode==9)return f>=336||target;
       if(mode==10)return f>=336||row||target;
       if(mode==1)return row;
       if(mode==2)return age;
       if(mode==3)return mark;
       if(mode==4)return mark||age;
       if(mode==5)return (240<=f&&f<336)||target;
       if(mode==6)return target||row;
       if(mode==7)return f>=336;
       return false;
     }),axes.end());
   }
   void mass(int n,int h,int objective){
      double total=0;
      for(size_t i=0;i<obs.size();i++){
         auto &x=obs[i];int Q=int(raw[i].x[13]);
         x.limit=(!Q?0:Q<=94?h:n);
         if(objective==1||objective==3)x.omega=exp2(clamp((Q-94)/8.,-1.,1.5));
         if(objective==2||objective==3)x.wish=(x.wish-.11*x.truth)/.89;
         if(objective==6||objective==7||objective==8){
             // Match source contributions more nearly than raw bin counts.
             double y=x.truth,T=(x.wish-.11*y)/.89,r=(x.r+.5)/512;
             double x0=log(r/(1-r)),u0=log(T/(1-T));
             x.omega=exp2(clamp((Q-94)/11.,-1.,1.));
             if(objective==7)x.wish=.89/(1+exp(-x0-clamp(u0-x0,-1.5,1.5)))+.11*y;
             if(objective==8)x.wish=.89/(1+exp(-x0-1.10*clamp(u0-x0,-1.5,1.5)))+.11*y;
         }
         if(objective==5)x.wish=.78*(x.wish-.11*x.truth)/.89+.22*x.truth;
         if(objective==4)x.wish=.64*(x.wish-.11*x.truth)/.89+.36*x.truth;
         total+=x.omega;
      }
      for(auto &x:obs)x.omega*=double(obs.size())/total;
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
           double w=obs[i].limit>r?obs[i].omega:0;part[j]={w*(obs[i].wish-p),w*p*(1-p),0};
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
          if(r<u.limit){total[addr].g+=u.omega*(u.wish-p);total[addr].h+=u.omega*p*(1-p);}
        }
        for(int k=0;k<K;k++){
          auto &v=total[k];z.T[k]=clamp(int(round(.53*v.g/((v.h+9)*tick))),-B,B);
        }
        for(size_t j=0;j<raw.size();j++)if(obs[j].limit>r)energy[j]+=tick*z.T[obs[j].bin[r]];
     }
     raw.clear();raw.shrink_to_fit();axes.clear();axes.shrink_to_fit();
   }
   void exclude(bool noError,bool reduced=false){
     axes.erase(remove_if(axes.begin(),axes.end(),[&](const Axis&v){
        int f=v.f;
        if(noError&&112<=f&&f<128)return true;
        if(reduced){
          if((f>=100&&f<=111)||(f>=204&&f<=207)||f==228||f==159||f==166||f==172)return true;
        }
        return false;
     }),axes.end());
   }
   void clocks(){
     for(auto &a:axes)if((a.f>=240&&a.f<260)||a.f==300||a.f==332){
       int hi=(a.f==332?190:7);
       a.cut.erase(remove_if(a.cut.begin(),a.cut.end(),[&](int t){return t>hi;}),a.cut.end());
       for(auto&x:a.levels)x=min(x,U(a.cut.size()));
     }
     axes.erase(remove_if(axes.begin(),axes.end(),[](const Axis&a){return a.cut.empty();}),axes.end());
   }
   double loss(int model,const vector<int>&score){
     double sum=0;
     for(size_t j=0;j<obs.size();j++){
       auto&x=obs[j];auto q=prices[model][x.r][clamp(score[j],-96,96)+96];
       sum+=x.omega*(q.low+x.wish*q.odds);
     }
     return sum;
   }
   void restrictShape(int regime) {
     axes.erase(remove_if(axes.begin(),axes.end(),[&](const Axis&v){
        int f=v.f;
        if((f>=112&&f<128)||(f==239))return true;
        if((f>=321&&f<=327)||f==204||f==207||f==100||f==101||f==104||f==106||f==107||f==108||f==109||f==228)return true;
        if(!regime)return false;
        // Remove every field which reads actual auxiliary labels. No protected previous decisions
        // are replaced in the syntax or the baseline context memory.
        bool label=(f==16||f==20||f==24||f==28||f==19||f==23||f==27||f==31||
          f==33||f==196||f==197||f==200||f==201||f==230||f==234||f==235||
          (f>=260&&f<280)||f==301||f==304||f==305||(f>=308&&f<=320)||f==328||(f>=329&&f<=331)||f==333);
        if(regime==1)return label;
        if(regime==3)return label||f==1||f==34||f==108||f==109||f==110||f==111||f==196||f==198||f==199||f==206||f==207||f==228||f==229;
        return label||f>=240||(f>=16&&f<40)||(f>=192&&f<198)||f==202||f==203||f==229;
     }),axes.end());
   }
   using CRow=array<double,2*D+1>;
   struct Lattice{int base=0,k=0,width=4;};
   static pair<Cell,Lattice> quant(const array<CRow,K>&m,int width){
      Cell pick{};Lattice best{};double risk=1e80;
      if(width==8){
        for(int x=0;x<K;x++)pick[x]=int(min_element(m[x].begin(),m[x].end())-m[x].begin())-D;
        return {pick,{0,0,8}};
      }
      for(int k=0;k<=4;k++){
        int step=1<<k,n=1<<width;
        for(int below=0;below<n;below++){
          int a=-below*step;
          double z=0;Cell t{};
          for(int x=0;x<K;x++){
             auto &row=m[x];int bestIdx=D;
             for(int u=max(-D,a);u<=min(D,a+(n-1)*step);u+=step){
               if(row[u+D]<row[bestIdx])bestIdx=u+D;
             }
             z+=row[bestIdx];t[x]=bestIdx-D;
          }
          if(z+1e-10<risk){risk=z;pick=t;best={a,k,width};}
        }
      }
      return {pick,best};
   }
   void fit(const string&out,int model,int n,int bits,int passes){
     fs::create_directories(out);
     auto b=track;
     vector<int> score(obs.size());
     vector<Lattice> lattice(n);
     double plain=loss(model,score);
     for(size_t j=0;j<obs.size();j++)for(int i=0;i<min(obs[j].limit,n);i++)score[j]+=b[i].T[obs[j].bin[i]];
     auto objective=[&](){
       double p=loss(model,score);
       for(int i=0;i<n;i++)for(int x:b[i].T)p+=ridge*x*x;
       return p;
     };
     ofstream log(out+"/"+to_string(g)+".csv");log<<setprecision(15);
     log<<"g,epoch,test,cost_delta,loss_to_full,zero_cells\n";
     for(int epoch=0;epoch<passes;epoch++){
       double start=objective(),delta=0;
       for(int j=n-1;j>=0;j--){
         int i=(epoch%2==0?j:n-1-j);
         array<CRow,K> cost{};
         for(auto&k:cost)for(int d=-D;d<=D;d++)k[d+D]=ridge*d*d;
         for(size_t p=0;p<obs.size();p++){
            auto&x=obs[p];if(i>=x.limit)continue;int id=x.bin[i];int u=score[p]-b[i].T[id];auto &c=cost[id];auto&a=prices[model][x.r];
            if(u>=-96+D&&u<=96-D){
               auto*src=a+u+96-D;
               for(int d=0;d<2*D+1;d++)c[d]+=x.omega*(src[d].low+x.wish*src[d].odds);
            }else{
               for(int d=-D;d<=D;d++){auto h=a[clamp(u+d,-96,96)+96];c[d+D]+=x.omega*(h.low+x.wish*h.odds);}
            }
         }
         auto [next,dsc]=quant(cost,bits);
         lattice[i]=dsc;double dif=0,excess=0;Cell adj;int zeros=0;
         for(int k=0;k<K;k++){
            auto&c=cost[k];int d=next[k],v=b[i].T[k];
            dif+=c[d+D]-c[v+D];excess+=c[d+D]-*min_element(c.begin(),c.end());
            adj[k]=d-v;b[i].T[k]=d;zeros+=d==0;
            if(bits!=8)verify(d>=dsc.base&&d<dsc.base+(1<<(bits+dsc.k))&&(d-dsc.base)%(1<<dsc.k)==0,"quantizer");
         }
         if(epoch||bits==8)verify(dif<=1.e-6,"block descent");
         for(size_t p=0;p<obs.size();p++)if(i<obs[p].limit)score[p]+=adj[obs[p].bin[i]];
         delta+=dif;log<<g<<','<<epoch<<','<<i<<','<<dif<<','<<excess<<','<<zeros<<'\n';
       }
       verify(abs(objective()-start-delta)<.0003,"balance");
     }
     ofstream f(out+"/"+to_string(g)+".code");f<<model<<' '<<n<<' '<<W<<' '<<bits<<'\n';
     for(int i=0;i<n;i++){
        f<<lattice[i].base<<' '<<lattice[i].k<<' ';
        for(auto t:b[i].cut)f<<t.f<<' '<<t.t<<' ';
        f<<'\n';for(int v:b[i].T)f<<v<<' ';f<<'\n';
     }
     ofstream v(out+"/"+to_string(g)+".value");v<<setprecision(17)<<g<<' '<<obs.size()<<' '<<n<<' '<<loss(model,score)<<' '<<plain<<'\n';
   }
};














