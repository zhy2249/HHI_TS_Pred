// Train a single finite-state predictor. Split tests provide labels, never probability requests.
// Updates are exact for the frozen-prefix, fixed-suffix surrogate specified in the report.
#include "trace.h"
#include "E10/Evidence.h"
#include "E10/Rows.inc"
#include <omp.h>
namespace {
constexpr int L=97,mid=48,D=16,J=2*D+1;
using State=uint8_t;
using Map=array<State,L>;
using Costs=array<array<double,J>,L>;
using Seq=array<uint8_t,64>;
int clip(int s){return max(0,min(L-1,s));}
double price[1024][L],prob[512][L];
constexpr double step=.6931471805599453/16;
constexpr double ridge=18*step*step/(2*L);
struct Path{
  array<int8_t,L> a{};
  int bends() const{
    int k=0;for(int i=1;i<L;i++)k+=abs(a[i]-a[i-1]);return k;
  }
  double value(const Costs&c,double tau)const{
    double sum=tau*bends();
    for(int i=0;i<L;i++)sum+=c[i][D+a[i]];
    return sum;
  }
  State at(int h)const{return State(clip(h+a[h]));}
};
// |d(s+1)-d(s)|<=1 gives a monotone transition of slope at most two.
// Uniform-shift control is solved exactly too.
Path solve(const Costs&c,double tau,bool rigid){
  Path path;
  array<double,J> prev=c[0],cur;
  array<array<int8_t,J>,L> back;
  for(int s=1;s<L;s++){
    for(int i=0;i<J;i++){
      double v=prev[i];int k=i;
      if(!rigid){
        if(i>0&&prev[i-1]+tau<v){v=prev[i-1]+tau;k=i-1;}
        if(i+1<J&&prev[i+1]+tau<v){v=prev[i+1]+tau;k=i+1;}
      }
      back[s][i]=int8_t(k);cur[i]=v+c[s][i];
    }
    prev=cur;
  }
  int k=int(min_element(prev.begin(),prev.end())-prev.begin());
  double v=prev[k];
  for(int s=L-1;s>=0;s--){path.a[s]=int8_t(k-D);if(s)k=back[s][k];}
  verify(abs(path.value(c,tau)-v)<0.00001,"dp check");
  for(int s=1;s<L;s++)verify(path.at(s)>=path.at(s-1)&&path.at(s)<=2+path.at(s-1),"order");
  return path;
}
struct Test{int id,cut,lo,hi;};
struct Packet{
  vector<Test> rule;
  vector<Path> map;
  vector<double> init;
  void open(ifstream&f){
    int n;f>>n;verify(n>0&&n<=63,"packet size");rule.resize(n);
    for(auto &t:rule){
       int value;f>>t.id>>t.cut>>t.lo>>t.hi>>value;verify(f.good(),"packet");
       if(t.id==65535){
          t.lo=int(map.size());map.emplace_back();
          init.push_back(value/(4096.0*step));
       }
    }
  }
  State label(const e10::Input&x)const{
    auto h=rule.data();while(h->id!=65535)h=rule.data()+(x[h->id]<=h->cut?h->lo:h->hi);
    return State(h->lo);
  }
};
struct Train{e10::Input x;uint16_t y;};
struct Obs{uint16_t r,y;float target;Seq symbol,prefix;};
struct Fit{
  int g,depth;vector<Packet> packets;vector<Obs> data;
  void open(const string&root,string base,int group,int budget){
    g=group;string key=to_string(g);
    ifstream f(root+"/"+base+"/"+key+".trees");int count=0;f>>count;verify(f.good()&&count>0&&count<=64,"missing");
    depth=min(count,budget);packets.resize(depth);
    for(auto&b:packets)b.open(f);
    auto all=readall<Train>(root+"/fit/"+key+".u16");data.resize(all.size());
    for(size_t i=0;i<data.size();i++){
      auto &u=data[i];u.r=all[i].x[1];u.y=all[i].y;
      double fitLogit=log((u.r+.5)/(511.5-u.r));
      for(int b=0;b<depth;b++){
         u.symbol[b]=packets[b].label(all[i].x);fitLogit+=step*packets[b].init[u.symbol[b]];
      }
      u.target=float(1./(1+exp(-fitLogit)));
    }
  }
  void start(bool cold){
     for(auto&b:packets)for(size_t j=0;j<b.map.size();j++)
       b.map[j].a.fill(cold?0:int8_t(clamp(int(round(b.init[j])),-D,D)));
  }
  double measure(double target,double tau){
    double loss=0;
    for(auto&u:data){
      int h=mid;
      for(int i=0;i<depth;i++){u.prefix[i]=State(h);h=packets[i].map[u.symbol[i]].at(h);}
      double y=(1-target)*u.y+target*u.target;
      loss+=price[u.r][h]+y*(price[512+u.r][h]-price[u.r][h]);
    }
    for(const auto&b:packets)for(const auto&m:b.map){
       loss+=tau*m.bends();for(auto d:m.a)loss+=ridge*d*d;
    }
    return loss;
  }
  void train(string dest,double target,double tau,bool rigid,int passes,bool cold=false){
    start(cold);vector<Map> post(data.size());
    ofstream report(dest+"/"+to_string(g)+".csv");report<<"group,pass,packet,prev,now,excess_constant,bends,exits\n"<<setprecision(14);
    for(int it=0;it<passes;it++){
      double before=measure(target,tau),improve=0;
      for(auto&v:post)iota(v.begin(),v.end(),State(0));
      for(int i=depth-1;i>=0;i--){
        auto &b=packets[i];vector<Costs> hist(b.map.size());
        for(auto&c:hist)for(auto&row:c)for(int d=-D;d<=D;d++)row[d+D]=ridge*d*d;
        for(size_t j=0;j<data.size();j++){
           const auto &u=data[j];int s=u.prefix[i];auto &row=hist[u.symbol[i]][s];
           double y=(1-target)*u.y+target*u.target;
           auto &v=post[j];
           for(int d=-D;d<=D;d++){
              int h=v[clip(s+d)];
              row[D+d]+=price[u.r][h]+y*(price[u.r+512][h]-price[u.r][h]);
           }
        }
        double prev=0,now=0,excess=0;int bends=0,exits=0;
        for(size_t j=0;j<b.map.size();j++){
          auto &c=hist[j];Path &p=b.map[j];
          prev+=p.value(c,tau);
          p=solve(c,tau,rigid);
          now+=p.value(c,tau);bends+=p.bends();excess+=solve(c,tau,true).value(c,tau)-p.value(c,tau);
          for(int s=0;s<L;s++)exits+=p.at(s)!=s;
        }
        verify(now<prev+1e-5&&excess>=-1e-5,"block descent");improve+=prev-now;
        report<<g<<','<<it<<','<<i<<','<<prev<<','<<now<<','<<excess<<','<<bends<<','<<exits<<'\n';
        vector<Map> trans(b.map.size());
        for(size_t j=0;j<b.map.size();j++)for(int s=0;s<L;s++)trans[j][s]=b.map[j].at(s);
        if(i)for(size_t j=0;j<data.size();j++){
          Map v=post[j];auto &u=trans[data[j].symbol[i]];
          for(int s=0;s<L;s++)post[j][s]=v[u[s]];
        }
      }
      double after=measure(target,tau);
      verify(abs(before-after-improve)<.0001,"prefix-suffix conservation");
    }
    ofstream out(dest+"/"+to_string(g)+".fsm");out<<depth<<"\n";
    for(auto&b:packets){
       out<<b.rule.size()<<' '<<b.map.size()<<'\n';
       for(auto&t:b.rule)out<<t.id<<' '<<t.cut<<' '<<t.lo<<' '<<t.hi<<'\n';
       for(auto&m:b.map){for(int s=0;s<L;s++)out<<int(m.at(s))<<' ';out<<'\n';}
    }
  }
};
}
int main(int argc,char**argv){
  verify(argc==4,"root, output, basis");string root=argv[1],home=root+"/"+argv[2],guide=argv[3];
  for(int i=0;i<512;i++)for(int j=0;j<L;j++){
    double p=(odds[512*j+i]+.5)/512.;
    prob[i][j]=p;price[i][j]=-log1p(-p);price[i+512][j]=-log(p);
  }
  vector<string> names={"flat","orbit","short","fold"};
  for(auto&m:names)fs::create_directories(home+"/"+m);
  const int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<20;i++){
    int g=order[i];Fit z;z.open(root,guide,g,32);
    z.train(home+"/flat",.75,0,true,2);
    z.train(home+"/orbit",.75,.38,false,2);
    // Restricted budgets defined before reading development scores.
    int cap=g<=3||g==10?16:g==12||g==13||g==16?6:10;
    z.depth=min(cap,z.depth);z.packets.resize(z.depth);
    z.train(home+"/short",0.,0,true,2,true);
    z.train(home+"/fold",0.,1.5,false,2,true);
    #pragma omp critical
    cout<<g<<" complete"<<endl;
  }
}
