// Counterfactual substitution on the exact HHI interval machine.
// For every cut, compute the cost of both mixed paths. No replay per cut.
#include "transport.hpp"
#include <random>
#include <numeric>
struct Transition {
  uint16_t next,shift;
};
static Transition table[1024][512];
static U cost[512][2];
struct Event {
  uint16_t c,p,q,v,w;
  uint8_t x;
};
using Z=int64_t;
inline U bits(U k){return 8*((k+9)/8);}
static void prepare(){
  for(U p=0;p<512;p++)for(U x=0;x<2;x++){
    cost[p][x]=lround(-32768*log2(probability(x?p:511-p)));
    for(U v=64;v<512;v++){
      U lps=AtgE4::lps(v,p);
      U y=x==(p>>8)?v-lps:lps;
      U k=x==(p>>8)?U(y<256):min(6u,8u-(31u-__builtin_clz(y)));
      require(64<=(y<<k)&&(y<<k)<=511,"width closure");
      table[2*p+x][v]={uint16_t(y<<k),uint16_t(k)};
    }
  }
}
struct Charge {
  Z lrK=0,rlK=0,lrB=0,rlB=0,price=0,moved=0,active=0,n=0;
  void add(const Event& e,int u,int v,int r,int s){
    // u/v: K of E4 prefix + Current suffix before/after event
    // r/s: K of Current prefix + E4 suffix before/after event
    lrK+=u-v;rlK+=s-r;lrB+=int(bits(u))-int(bits(v));rlB+=int(bits(s))-int(bits(r));
    price+=int(cost[e.p][e.x])-int(cost[e.q][e.x]);
    active+=e.p!=e.q;moved+=u!=v||s!=r;n++;
    if(e.p==e.q&&(u!=v||s!=r))throw runtime_error("a common row changed a hybrid path");
  }
  Charge& operator+=(const Charge& c){
    lrK+=c.lrK;rlK+=c.rlK;lrB+=c.lrB;rlB+=c.rlB;price+=c.price;moved+=c.moved;active+=c.active;n+=c.n;return *this;
  }
};
using Account=array<Charge,C>;
static void advance(U* __restrict out,const U* __restrict in,const Transition* __restrict map){
  for(int v=64;v<512;v++)out[v]=map[v].shift+in[map[v].next];
}
// Bypass and termination shifts are common offsets. All cost arrays here count regular decisions only.
static Charge invert(const vector<Event>& events,int common,int k0,int k1,Account& a,
                    const vector<int>* left=nullptr,const vector<int>* right=nullptr){
  alignas(64) U x[2][512]{},y[2][512]{};
  int uNext=k1,rNext=k0;
  U idx=0;
  Charge total;
  for(size_t i=events.size();i-->0;){
    auto& e=events[i];idx^=1;
    advance(x[idx],x[idx^1],table[2*e.p+e.x]);
    advance(y[idx],y[idx^1],table[2*e.q+e.x]);
    int u=k1+int(x[idx][e.w])-int(y[idx][e.w]);
    int r=k0+int(y[idx][e.v])-int(x[idx][e.v]);
    if(left&&(u!=left->at(i)||r!=right->at(i)))throw runtime_error("cut differs from explicit hybrid");
    Charge rec;rec.add(e,u,uNext,r,rNext);a[e.c]+=rec;total+=rec;
    uNext=u;rNext=r;
  }
  require(int(x[idx][510])+common==k0&&int(y[idx][510])+common==k1&&uNext==k0&&rNext==k1,"endpoints");
  int saving=int(bits(k0))-int(bits(k1));
  require(total.lrB==saving&&total.rlB==saving&&total.lrK==k0-k1&&total.rlK==k0-k1,"telescoping");
  return total;
}
static int emitHybrid(const vector<Event>& events,size_t cut,bool ltr){
  Writer w;
  for(size_t i=0;i<events.size();i++){
    auto& e=events[i];
    U row=((i<cut)==ltr)?e.q:e.p;
    w.regular(e.x,row,AtgE4::lps(w.width,row));
    if((i%3)==0)w.bypassBit(e.x);
  }
  w.terminate();
  return int(w.shifts);
}
static void test(){
  mt19937 gen(4100);
  size_t samples=0;
  for(int trial=0;trial<1000;trial++){
    vector<Event> events(64+gen()%61);
    U v=510,w=510;
    for(auto &e:events){
      e.c=gen()%C;e.p=gen()%512;e.q=(gen()%3==0?e.p:gen()%512);e.x=gen()%2;
      e.v=v;e.w=w;
      v=table[2*e.p+e.x][v].next;w=table[2*e.q+e.x][w].next;
    }
    vector<int> l,r;
    for(size_t i=0;i<=events.size();i++){
      l.push_back(emitHybrid(events,i,true));r.push_back(emitHybrid(events,i,false));samples+=2;
    }
    Account a{};
    invert(events,int((events.size()+2)/3+7),l[0],r[0],a,&l,&r);
  }
  cout<<"explicit mixed paths "<<samples<<endl;
}
static vector<Raw> readObs(const string& key){
  ifstream f(key,ios::binary|ios::ate);
  require(f&&f.tellg()>0&&f.tellg()%8==0,key);
  vector<Raw> x(f.tellg()/8);f.seekg(0);f.read((char*)x.data(),x.size()*8);
  require(bool(f),key);
  return x;
}
int main(int argc,char**argv){
  prepare();
  if(argc==1){test();return 0;}
  require(argc==5,"suffix original_dir captured_dir n output");
  string original=argv[1],candidate=argv[2],dest=argv[4];
  int n=stoi(argv[3]);
  Account account{};
  ofstream records(dest+"/hybrid.csv");
  records<<"index,k0,k1,lrK,rlK,lrB,rlB,priceQ15,active,moved\n";
  for(int i=0;i<n;i++){
    auto base=readObs(original+"/"+to_string(i)+".ev"),output=readObs(candidate+"/"+to_string(i)+".ev");
    require(base.size()==output.size()&&base.back().ctx==END,"event count");
    vector<Event> events;
    U v=510,w=510;W history=0;
    int common=7,k0=0,k1=0;
    for(size_t j=0;j<base.size();j++){
      Raw a=base[j],b=output[j];
      if(a.ctx!=b.ctx||a.x!=b.x||a.state!=b.state)throw runtime_error("syntax mismatch");
      if(a.ctx==EP){common++;continue;}
      if(v!=a.range||w!=b.range)throw runtime_error("width mismatch");
      if(a.ctx==END){require(j+1==base.size()&&a.x==1,"Trm");break;}
      if(a.ctx>=C||a.state>32767||a.x>1)throw runtime_error("invalid source observation");
      U p=a.state>>6,q=AtgE4::row(p,a.ctx,history,4);
      if(a.lps!=AtgE4::lps(v,p)||b.lps!=AtgE4::lps(w,q))throw runtime_error("LPS");
      events.push_back({a.ctx,uint16_t(p),uint16_t(q),a.range,b.range,a.x});
      auto d=table[2*p+a.x][v],e=table[2*q+a.x][w];
      k0+=d.shift;k1+=e.shift;
      v=d.next;w=e.next;
      history=AtgE4::advance(history,a.ctx,a.x);
    }
    k0+=common;k1+=common;
    auto total=invert(events,common,k0,k1,account);
    records<<i<<','<<k0<<','<<k1<<','<<total.lrK<<','<<total.rlK<<','<<total.lrB<<','<<total.rlB<<','
           <<total.price<<','<<total.active<<','<<total.moved<<'\n';
  }
  ofstream out(dest+"/hybrid_groups.csv");
  out<<"context,bins,active,moved,priceQ15,lrK,rlK,lrB,rlB\n";
  for(U i=0;i<C;i++){
    auto z=account[i];
    if(!z.n)continue;
    out<<i<<','<<z.n<<','<<z.active<<','<<z.moved<<','<<z.price<<','<<z.lrK<<','<<z.rlK<<','<<z.lrB<<','<<z.rlB<<'\n';
  }
}
