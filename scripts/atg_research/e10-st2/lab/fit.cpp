#include "data.h"
#include <thread>
#include <atomic>
#include <mutex>
using namespace std;
constexpr int N=32,cap=4096;
struct Sample{ Vector x; uint16_t r; uint8_t y,mask,stream; };
static vector<Sample> sampleSet[20];
static int totals[N][20],tickets[N][20];static bool ra[N];
static mutex loglock;
void collect(){
 ifstream ls("../metadata/train.lst");
 string path,conf;int i=0;mt19937 rng(43181);
 ofstream info("../tables/reservoir.csv");info<<"index,config,family,population,sampled\n";
 while(ls>>path>>conf){
  ensure(i<N,"overlap");ra[i]=conf=="RA";int base[20];for(int g=0;g<20;g++)base[g]=sampleSet[g].size();
  parse(path,[&](const Ev&e){
   if(e.kind)return;
   auto g=e.g;auto&v=sampleSet[g];
   int j=totals[i][g]++;
   if(j<cap)v.emplace_back();
   else{j=uniform_int_distribution<int>(0,j)(rng);if(j>=cap)return;}
   v[base[g]+j]=Sample{e.x,uint16_t(e.r),uint8_t(e.y),uint8_t(e.active),uint8_t(i)};
  });
  for(int g=0;g<20;g++){
   tickets[i][g]=int(sampleSet[g].size())-base[g];
   info<<i<<','<<conf<<','<<g<<','<<totals[i][g]<<','<<tickets[i][g]<<'\n';
  }i++;
 }
 ensure(i==N,"missing inputs");
}
struct Cell{
 double d=0,h=0;int count=0;
 inline void add(const Cell&b){d+=b.d;h+=b.h;count+=b.count;}
 inline Cell minus(const Cell&b)const{return {d-b.d,h-b.h,count-b.count};}
 inline double gain()const{return d*d/(h+12.);}
};
struct Data{
 int g;
 vector<vector<uint16_t>> cols;
 vector<int> width;
 Data(int family):g(family),cols(DIM),width(DIM,0){
  auto &v=sampleSet[g];
  for(int j=0;j<DIM;j++){
   auto&c=cols[j];c.reserve(v.size());
   for(auto&a:v){unsigned x=a.x.x[j];if(x>=Bins)throw runtime_error("feature bound at "+to_string(j));c.push_back(x);width[j]=max(width[j],int(x)+1);}
  }
 }
};
struct Fit {
 Data &data;
 int m,g;
 vector<Node> nodes;
 vector<int> ids;
 vector<Cell> deriv;
 int trees=0;
 struct Cut {double gain;int j,k,e;};
 int leaf(const Cell& u){
  return clamp(int(round(0.52*u.d/((u.h+12.)*(0.69314718055994530942/64)))),-96,96);
 }
 void split(int start,int end,int depth,Cell total) {
  const int pos=nodes.size();
  nodes.push_back(Node{0,255,uint8_t(leaf(total)+128)});
  if(depth==Depth||end-start<64||total.h<6.)return;
  Cut best{depth?9.:6.,-1,0,0};
  for(int j=0;j<DIM;j++){
   if(owner(j)?!(owner(j)&m):(!depth))continue;
   const auto &f=data.cols[j];int size=data.width[j];
   if(size<2)continue;
   static thread_local Cell hist[Bins];
   for(int t=start;t<end;t++){int i=ids[t];hist[f[i]].add(deriv[i]);}
   Cell run;const double prior=total.gain();
   auto try_cut=[&](const Cell& x,int a,int eq){
    if(x.count<28||total.count-x.count<28||x.h<2.5||total.h-x.h<2.5)return;
    double score=x.gain()+total.minus(x).gain()-prior;
    if(score>best.gain+1e-10)best={score,j,a,eq};
   };
   for(int a=0;a<size;a++){
    if(!hist[a].count)continue;
    run.add(hist[a]);try_cut(run,a,0);
    if(run.count!=hist[a].count)try_cut(hist[a],a,1);
    hist[a]=Cell{};
   }
  }
  if(best.j<0)return;
  const auto &f=data.cols[best.j];Cell l;
  int mid=start;
  for(int k=start;k<end;k++){
   int i=ids[k];
   if(best.e ? f[i]==best.k : f[i]<=best.k){
    l.add(deriv[i]);swap(ids[mid++],ids[k]);
   }
  }
  split(start,mid,depth+1,l);
  nodes[pos]=Node{uint16_t(best.k),uint8_t(best.j+128*best.e),uint8_t(nodes.size()-pos)};
  split(mid,end,depth+1,total.minus(l));
 }
 Fit(Data& data0,int mask):data(data0),m(mask),g(data0.g){
  auto&v=sampleSet[g];
  const int n=v.size();vector<int> score0(n);
  double mass[2]{};double factor[N]{};
  for(int i=0;i<N;i++)if(tickets[i][g])factor[i]=double(totals[i][g])/tickets[i][g]*clamp(sqrt(20000./totals[i][g]),.40,3.);
  for(int i=0;i<n;i++)if(v[i].mask&m){int j=v[i].stream;mass[ra[j]]+=factor[j];ids.push_back(i);}
  for(int i=0;i<N;i++)if(mass[ra[i]]>0)factor[i]*=ids.size()/((mass[0]&&mass[1]?2.:1.)*mass[ra[i]]);
  deriv.resize(n);
  for(int step=0;step<Trees&&ids.size()>=64;step++){
   Cell sum;
   for(int i:ids){
    auto &s=v[i];double w=factor[s.stream];
    double p=1./(1.+(1023.-2*s.r)/(1.+2*s.r)*exp(-0.01083042469624914546*score0[i]));
    deriv[i]={w*(s.y-p),w*p*(1-p),1};sum.add(deriv[i]);
   }
   const int pos=nodes.size();
   nodes.push_back(Node{});split(0,ids.size(),0,sum);
   if(nodes.size()==pos+2){nodes.resize(pos);break;}
   nodes[pos].jump=uint8_t(nodes.size()-pos);
   for(int i:ids){unsigned ntest=0;score0[i]+=score<false>(&nodes[pos],1,v[i].x,ntest);}
   ++trees;
  }
  ofstream out("../models/"+to_string(m)+"_"+to_string(g)+".txt");
  out<<trees<<' '<<nodes.size()<<'\n';
  for(auto&a:nodes)out<<a.cut<<' '<<int(a.key)<<' '<<int(a.jump)<<'\n';
  ensure(bool(out),"save");
 }
};
int main(){
 collect();cerr<<"Sampled";for(auto&pop:sampleSet)cerr<<" "<<pop.size();cerr<<endl;
 atomic<int> next{0};
 auto worker=[&](){
  while(true){
   int j=next++;if(j>=20)return;
   constexpr int order[]={12,13,7,10,16,0,1,2,6,9,5,4,19,3,15,11,14,17,18,8};int g=order[j];
   Data x(g);
   for(int m=1;m<=15;m++){
    Fit f(x,m);
    lock_guard<mutex> hold(loglock);cerr<<time(nullptr)<<" fitted "<<g<<" mask "<<m<<" eligible "<<f.ids.size()<<" trees "<<f.trees<<" nodes "<<f.nodes.size()<<endl;
   }
  }
 };
 thread w(worker);worker();w.join();
}
