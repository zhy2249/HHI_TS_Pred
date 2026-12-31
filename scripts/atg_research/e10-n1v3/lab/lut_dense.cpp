// Fit six independent binary tests and a 64-entry signed score per table.
#include <bits/stdc++.h>
using namespace std;
#include "N1Odds.h"
struct Item{uint8_t active,y;uint16_t r;uint8_t x[128];};
static_assert(sizeof(Item)==132);
using Selector=pair<int,int>;
struct Table{Selector cuts[6]{};int val[64]{};vector<uint8_t> index;};
inline void ck(bool ok){if(!ok)throw runtime_error("N1 table fit");}
constexpr double tick=M_LN2/32;
struct Shard{int a,b; double w;};
struct Pair{double s,h;};
int main(int argc,char**argv){
 ck(argc==7);unsigned mask=atoi(argv[6]);
 int axis=atoi(argv[1]);ifstream in(argv[2],ios::binary|ios::ate);ck(bool(in));int n=int(in.tellg())/sizeof(Item);
 vector<Item> dat(n);in.seekg(0);ck(bool(in.read((char*)dat.data(),sizeof(Item)*n)));
 ifstream st(argv[3]);int tr;st>>tr;vector<double>w(n),b(n),d(n),g(n),h(n);Shard shard{};
 while(st>>shard.a>>shard.b>>shard.w)fill(w.begin()+shard.a,w.begin()+shard.b,shard.w);
 ck(tr>0&&tr<n);
 int write=0,fitN=0;
 for(int i=0;i<n;i++)if((dat[i].active|32u)&mask){
   if(i<tr)fitN++;
   if(write!=i){dat[write]=dat[i];w[write]=w[i];}
   write++;
 }
 n=write;tr=fitN;ck(tr>0&&tr<n);w.resize(n);dat.resize(n);
 
 for(int i=0;i<n;i++){const auto&r=dat[i];ck(int((r.x[0]>=10)+(r.x[0]>=16)+(r.x[0]>=21))==axis&&w[i]>0);b[i]=log((r.r+.5)/(511.5-r.r));}
 vector<Selector> ops;ifstream hfile(argv[4]);int u,v;
 while(hfile>>u>>v){ck(0<=u&&u<128&&0<=v&&v<255);ops.emplace_back(u,v);}
 int pool=int(ops.size());const int draw=min(196608,tr);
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
 auto fit=[&](Table&t,int m,double shrink){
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
  for(int z=0;z<64;z++)t.val[z]=clamp(int(lround(shrink*cur[z]/tick)),-127,127);
  for(int i=0;i<m;i++)d[i]+=t.val[t.index[i]];
 };
 vector<double> curve{0};
 for(int t=0;t<(axis==0?22:18)&&pool;t++){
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
  fit(tab,tr,.54);
  for(int i=tr;i<n;i++)d[i]+=tab.val[tab.index[i]];
  curve.push_back(dev());tables.push_back(move(tab));
 }
 double best=*max_element(curve.begin(),curve.end());
 int keep=0;while(keep<int(tables.size())&&curve[keep]<.985*best)keep++;
 tables.resize(keep);fill(d.begin(),d.end(),0);
 for(auto &t:tables)fill(begin(t.val),end(t.val),0);
 for(int i=0;i<3;i++)for(int k=0;k<keep;k++)fit(tables[i%2?keep-1-k:k],n,i==0?.65:.86);
 ofstream out(argv[5]);out<<keep<<" "<<setprecision(15)<<curve[keep]<<" "<<best<<'\n';
 for(auto&v:curve)out<<v<<" ";
 out<<"\n";
 for(auto&t:tables){
  for(auto [j,x]:t.cuts)out<<j<<" "<<x<<" ";
  for(auto x:t.val)out<<x<<" ";
  out<<"\n";
 }
 ck(bool(out));
}
