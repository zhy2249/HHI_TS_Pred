// Selection on fixed grammar predicates. No encoder search or data from confirmation titles.
#include "probe.hpp"
#include "model.hpp"
#include <iomanip>
#include <numeric>
#include <sstream>
using namespace std;
using namespace e8;
#include "extend.inc"
struct Obs {
 uint16_t f[MAXF];
 uint16_t q;int16_t d;
 uint8_t domain,y; double r,h;
};
using Bag=vector<Obs>;
Bag train[G];
int F;
struct Stat {
 double g[4]{},h[4]{};unsigned n=0;
 inline void push(const Obs&v){g[v.domain]+=v.r;h[v.domain]+=v.h;n++;}
 inline void add(const Stat&b){
    n+=b.n;
    for(int i=0;i<4;i++){g[i]+=b.g[i];h[i]+=b.h[i];}
 }
};
int domain(const string&name){
 if(name.find("BasketballDrill")==0)return 0;
 if(name.find("KristenAndSara")==0)return 1;
 if(name.find("Johnny")==0)return 2;
 if(name.find("PartyScene")==0)return 3;
 throw runtime_error("invalid training title");
}
void load(const string& data,const string& list){
 ifstream f(list);
 string role,name;int len;
 while(f>>role>>name>>len)if(role=="fit"){
  int who=domain(name);
  for(int j=0;j<len;j++){
    const string part=data+"/"+name+"/"+to_string(j);
    ifstream r(part+".ev",ios::binary),m(part+".view",ios::binary);
    ifstream ee(part+".extra",ios::binary);Evidence e;Raw x;View v;Flow state83{};Path p{};unsigned stops=0;
    while(r.read((char*)&x,sizeof x)){
      if(x.ctx==65534){p.ep(x.x);continue;}
      if(x.ctx==65535){stops++;continue;}
      if(!m.read((char*)&v,sizeof v))throw runtime_error("short view");
      const unsigned c=x.ctx;unsigned q=x.st>>6;
      int d=p.adjust(c); Features z(p,c,q,v,d);
      if(!ee.read((char*)&e,sizeof(e)))throw runtime_error("short evidence");
      unsigned base=q;
      q=teacher83.eval(c,q,d,z);state83.begin(v.node,v.tu);extend(z,v,e,q,c,family(c),state83,base);state83.commit(family(c),base,q,x.x);
      Obs& o=train[family(c)].emplace_back();
      F=z.n;copy_n(z.f,F,o.f);o.domain=who;o.q=q;o.d=d;o.y=x.x;
      p.push(c,base,v,x.x);
    }
    if(stops!=1||m.peek()!=EOF)throw runtime_error("mismatched structure");
  }
 }
 if(!F)throw runtime_error("empty training");
}
const double ln2=log(2.);
struct Answer { int shift=0; double paid=0; };
Answer common(const Stat &a,bool robust){
 double g=0,h=0;
 for(int i=0;i<4;i++){g+=a.g[i];h+=a.h[i];}
 double sign=g>0?1.:-1.;
 double r=abs(g)/(h+8.);
 if(robust)for(int i=0;i<4;i++)r=min(r,sign*(g-a.g[i])/(h-a.h[i]+8.));
 if(r<=0)return {};
 int s=min(48,int(floor(16.*log1p(r)/ln2+1e-10)));
 if(!s)return {};
 double u=s*ln2/16;
 double penalty=expm1(u)-u;
 double gain=(abs(g)*u-(h+8.)*penalty)/ln2;
 if(robust)for(int i=0;i<4;i++)gain=min(gain,(sign*(g-a.g[i])*u-(h-a.h[i]+8.)*penalty)/ln2);
 if(gain<=0)return {};
 return {int(sign*s),gain};
}
// For each film residualize the prospective binary split against
// a film intercept using the current Bernoulli information weights.
inline double splitScore(const Stat&L,const Stat&T,bool robust){
 if(L.n<48||T.n<L.n+48)return 0;
 double g=0,h=0,z[4]{},b[4]{};
 for(int i=0;i<4;i++)if(T.h[i]>1e-10){
    double a=L.h[i]/T.h[i];
    z[i]=L.g[i]-a*T.g[i];b[i]=L.h[i]*(1-a);
    g+=z[i];h+=b[i];
 }
 double gain=g*g/(h+8.);
 if(robust)for(int i=0;i<4;i++){
    double g0=g-z[i];
    if(g*g0<=0)return 0;
    gain=min(gain,g0*g0/(h-b[i]+8.));
 }
 return gain/(2*ln2);
}
ofstream report;
struct Sample {
 uint16_t q; int16_t d; uint8_t y,domain;
};
struct Training {
 int g;bool robust;int round;
 string text,tag;
 vector<Sample> x;
 vector<vector<uint16_t>> a;
 vector<int> order,adj;
 vector<double> r,h;
 Tree rule;
 void prepare(int gid){
    g=gid;int n=train[g].size();
    x.resize(n);a.resize(F);
    for(int j=0;j<F;j++){
      a[j].resize(n);
      for(int i=0;i<n;i++)a[j][i]=train[g][i].f[j];
    }
    for(int i=0;i<n;i++){
      auto &v=train[g][i];
      x[i]={v.q,v.d,v.y,v.domain};
    }
    Bag{}.swap(train[g]);
    order.resize(n);adj.resize(n);r.resize(n);h.resize(n);
 }
 Stat hist[5120];
 int node(int start,int end,int depth){
    Stat T;
    for(int ii=start;ii<end;ii++){int i=order[ii];T.g[x[i].domain]+=r[i];T.h[x[i].domain]+=h[i];T.n++;}
    auto leaf=common(T,robust);
    int idx=rule.rows.size();rule.rows.push_back({});
    double best=4.;int f=-1,b=-1;
    if(depth<5 && T.n>=128){
      for(int j=0;j<F;j++){
        char bank=Features::kind[j];
        if(text.find(bank)==string::npos || (bank=='C'&&g!=12&&g!=13) || (bank=='L'&&g!=10) || (bank=='S'&&g!=16))continue;
        auto &c=a[j];int lo=5120,hi=0;
        for(int ii=start;ii<end;ii++){
          int i=order[ii],v=c[i],k=x[i].domain;
          if(v>=5120)throw runtime_error("feature alphabet");
          hist[v].g[k]+=r[i];hist[v].h[k]+=h[i];hist[v].n++;
          lo=min(lo,v);hi=max(hi,v);
        }
        Stat left;
        for(int v=lo;v<=hi;v++)if(hist[v].n){
          left.add(hist[v]);hist[v]={};
          if(v!=hi){
           double score=splitScore(left,T,robust);
           if(score>best+1e-7){best=score;f=j;b=v;}
          }
        }
      }
    }
    if(f<0){
      rule.rows[idx]={-1,leaf.shift,-1,-1};
      for(int ii=start;ii<end;ii++)adj[order[ii]]+=leaf.shift;
      return idx;
    }
    auto &column=a[f];
    int mid=stable_partition(order.begin()+start,order.begin()+end,[&](int i){return column[i]<=b;})-order.begin();
    report<<tag<<","<<GNAME[g]<<","<<round<<","<<depth<<","<<idx<<","<<Features::names[f]<<","<<b<<","<<T.n<<","<<mid-start<<","<<best<<"\n";
    int l=node(start,mid,depth+1),q=node(mid,end,depth+1);
    rule.rows[idx]={f,b,l,q};
    return idx;
 }
 void grow(Policy& model,string name,string blocks,bool transfer,int rounds){
    text=blocks;tag=name;robust=transfer;
    if(name=="sign" && g!=16)return;
    if(name=="band" && g!=12 && g!=13)return;
    int n=x.size();
    for(int i=0;i<n;i++)adj[i]=model.plus?x[i].d:0;
    if(name=="tail" || name=="plain" || name=="activity" || name=="edges"){
      for(int i=0;i<n;i++)for(const auto &tree:model.group[g]){
        int id=0;
        for(;;){const auto &z=tree.rows[id];if(z.feat<0){adj[i]+=z.val;break;}id=a[z.feat][i]<=z.val?z.lo:z.hi;}
      }
    }
    for(round=0;round<rounds;round++){
      for(int i=0;i<n;i++){
        int q=core.row(x[i].q,adj[i]);double p=prob(q);
        h[i]=p*(1.-p);r[i]=x[i].y-p;order[i]=i;
      }
      rule.rows.clear(); node(0,n,0);
      if(rule.rows.size()==1&&!rule.rows[0].val)break;
      model.group[g].push_back(rule);
    }
 }
};
int main(int argc,char**argv){
 if(argc!=3)throw runtime_error("learn RUN SPECS");
 string root=argv[1];core.read(root+"/base.tbl");teacher83.read(root+"/selected.tbl");load(root+"/data",root+"/develop.txt");
 struct Spec {string tag,features; int add,robust,rounds;Policy model;};
 vector<Spec> catalog;
 ifstream rules(argv[2]);string line;
 while(getline(rules,line)){
   if(line.empty()||line[0]=='#')continue;
   istringstream ss(line);Spec z;
   if(!(ss>>z.tag>>z.features>>z.add>>z.robust>>z.rounds))throw runtime_error("bad spec");
   if(z.features.find('D')!=string::npos && !z.add)throw runtime_error("using E4 data with Current");
   z.model.plus=false;
   if(z.tag=="tail"||z.tag=="plain"||z.tag=="activity"||z.tag=="edges")z.model.read(root+"/e8.tbl");
   catalog.push_back(z);
 }
 ofstream header(root+"/fields.tsv");
 for(int i=0;i<F;i++)header<<i<<"\t"<<Features::kind[i]<<"\t"<<Features::names[i]<<"\n";
 report.open(root+"/cuts.csv");report<<"model,group,round,depth,node,feature,threshold,count,left,score\n";
 Training engine;
 for(unsigned g=0;g<G;g++){
   cout<<GNAME[g]<<" n="<<train[g].size()<<endl;
   engine.prepare(g);
   for(auto& z:catalog)engine.grow(z.model,z.tag,z.features,z.robust,z.rounds);
 }
 for(auto&z:catalog){z.model.silent=false;z.model.write(root+"/"+z.tag+".tbl");}
}
