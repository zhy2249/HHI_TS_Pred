// Fit six independent binary tests and a 64-entry signed score per table.
#include <bits/stdc++.h>
using namespace std;
#include "N1Odds.h"
struct Item{uint8_t active,y;uint16_t r;uint8_t x[224];};
static_assert(sizeof(Item)==228);
using Selector=pair<int,int>;
struct Table{Selector cuts[6]{};int val[64]{};vector<uint8_t> index;int power=0;};
inline void ck(bool ok){if(!ok)throw runtime_error("N1 table fit");}
constexpr double tick=M_LN2/32;
struct Shard{int a,b; double w;};
struct Pair{double s,h;};
int main(int argc,char**argv){
 ck(argc==5);
 ifstream in(argv[1],ios::binary|ios::ate);ck(bool(in));int n=int(in.tellg())/sizeof(Item);
 vector<Item> dat(n);in.seekg(0);ck(bool(in.read((char*)dat.data(),sizeof(Item)*n)));
 ifstream st(argv[2]);int tr;st>>tr;vector<double>w(n),b(n),d(n),g(n),h(n);Shard shard{};
 while(st>>shard.a>>shard.b>>shard.w)fill(w.begin()+shard.a,w.begin()+shard.b,shard.w);
 ck(tr>0&&tr<n);
 for(int i=0;i<n;i++){const auto&r=dat[i];ck(r.x[0]<10&&w[i]>0);b[i]=log((r.r+.5)/(511.5-r.r));}
 vector<Selector> ops;ifstream hfile(argv[3]);int u,v;
 while(hfile>>u>>v){ck(0<=u&&u<224&&0<=v&&v<255);ops.emplace_back(u,v);}
 int pool=int(ops.size());const int draw=min(196608,tr);ck(pool>=6);
 vector<int> sample(draw);vector<uint8_t> predicates(draw*pool);
 for(int z=0;z<draw;z++){
   int i=(int64_t(2*z+1)*tr)/(2*draw);sample[z]=i;
   for(int a=0;a<pool;a++)predicates[a*draw+z]=dat[i].x[ops[a].first]<=ops[a].second;
 }
 auto step=[&](int end){
  for(int i=0;i<end;i++){
   double p=1./(1+exp(-(b[i]+d[i]*tick)));
   g[i]=w[i]*(dat[i].y-p);h[i]=w[i]*p*(1-p);
  }
 };
 // Optimise the validation prefix using the exact discrete odds mapping.
 static const auto loss=[](int r,int q,int y){
   int t=oddsRow(r,clamp(q+97,0,192)/2);
   return -log2(((y?t:511-t)+.5)/512.);
 };
 double sw=accumulate(w.begin()+tr,w.end(),0.);
 auto dev=[&](){
  double delta=0;
  for(int i=tr;i<n;i++){const auto&r=dat[i];delta+=w[i]*(loss(r.r,0,r.y)-loss(r.r,int(d[i]),r.y));}
  return delta/sw;
 };
 vector<Table> tables;
 auto fit=[&](Table&t,int m,double shrink,bool packed){
  for(int i=0;i<m;i++)d[i]-=t.val[t.index[i]];
  step(m);
  Pair a[64]{};for(int i=0;i<m;i++){auto&z=a[t.index[i]];z.s+=g[i];z.h+=h[i];}
  // Neighbour cells share a weak zero-centred prior on the 6-bit address cube.
  double cur[64]{};
  for(int sweep=0;sweep<4;sweep++){
   for(int z=0;z<64;z++){
    double v=a[z].s;
    for(int j=0;j<6;j++)v+=1.25*cur[z^(1<<j)];
    cur[z]=v/(a[z].h+6.+7.5);
   }
  }
  // One two-bit exponent per table. Sort by exponent on export; only three boundaries need storing per bank.
  double best=1e300;
  for(int e=0;e<=(packed?3:0);e++){
   int vals[64];double err=0;
   for(int z=0;z<64;z++){
    double target=shrink*cur[z]/tick;
    vals[z]=(1<<e)*clamp(int(lround(target/(1<<e))),packed?-8:-127,packed?7:127);
    double diff=vals[z]-target;err+=(a[z].h+6.)*diff*diff;
   }
   if(err<best){best=err;t.power=e;copy(vals,vals+64,t.val);}
  }
  for(int i=0;i<m;i++)d[i]+=t.val[t.index[i]];
 };
 auto restart=[&](int keep,int limit,bool packed){
  fill(d.begin(),d.end(),0);
  for(auto&t:tables)fill(begin(t.val),end(t.val),0);
  for(int i=0;i<3;i++)for(int k=0;k<keep;k++)fit(tables[i%2?keep-1-k:k],limit,i==0?.65:.86,packed);
 };
 auto extend=[&](int len){
  for(int k=0;k<len;k++)for(int i=tr;i<n;i++)d[i]+=tables[k].val[tables[k].index[i]];
 };

 for(int t=0;t<44;t++){
  if(t==22)restart(22,tr,true);
  step(tr);
  Table tab;vector<int> idx(draw);vector<Pair> grad(draw);vector<bool> used(pool);
  for(int z=0;z<draw;z++)grad[z]={g[sample[z]],h[sample[z]]};
  for(int k=0;k<6;k++){
   int best=-1;double bestScore=-1e100;
   for(int a=0;a<pool;a++)if(!used[a]){
    Pair q[64]{};auto flag=predicates.data()+a*draw;
    for(int z=0;z<draw;z++){
     auto &l=q[idx[z]+(int(flag[z])<<k)];
     l.s+=grad[z].s;l.h+=grad[z].h;
    }
    double score=0;
    for(int j=0;j<(2<<k);j++)score+=q[j].s*q[j].s/(q[j].h+1.8);
    if(score>bestScore){bestScore=score;best=a;}
   }
   if(best<0){tab.cuts[k]={0,255};continue;}
   tab.cuts[k]=ops[best];used[best]=true;
   for(int z=0;z<draw;z++)idx[z]+=predicates[best*draw+z]<<k;
  }
  tab.index.resize(n);
  for(int i=0;i<n;i++){
   const auto*x=dat[i].x;int sel=0;
   for(int k=0;k<6;k++)sel|=int(x[tab.cuts[k].first]<=tab.cuts[k].second)<<k;
   tab.index[i]=sel;
  }
  fit(tab,tr,.54,t>=22);
  tables.push_back(move(tab));
 }
 ofstream out(argv[4]);
 for(auto z:vector<pair<int,bool>>{{22,false},{22,true},{38,true},{44,true}}){
  int keep=z.first;bool packed=z.second;
  restart(keep,tr,packed);extend(keep);double gain=dev();
  restart(keep,n,packed);
  out<<keep<<" "<<(packed?4:8)<<" "<<setprecision(15)<<gain<<'\n';
  for(int j=0;j<keep;j++){
   const auto&t=tables[j];out<<t.power<<" ";
   for(auto [k,b]:t.cuts)out<<k<<" "<<b<<" ";
   for(auto a:t.val)out<<a/(1<<t.power)<<" ";
   out<<"\n";
  }
 }
 ck(bool(out));
}
