#include <bits/stdc++.h>
using namespace std;
constexpr int DIM=62,Bins=256;
int task,Trees,Depth;
int owner(int idx){return idx<2?0:1<<((idx-2)/12);}
inline void ensure(bool b,const string&s){if(!b)throw runtime_error(s);}
struct Vector {uint8_t x[DIM];};
struct Record{uint16_t c,r;uint8_t y,g,k,active;Vector x;};
static_assert(sizeof(Record)==70);
struct Node {
 uint8_t cut;
 uint8_t key; // feature (0..127), bit 7 denotes an equality test, 255 is terminal
 uint8_t jump; // relative right child or signed leaf plus 128
};
static_assert(sizeof(Node)==3);
template<bool Count>inline int score(const Node *p,const int n,const Vector&x,unsigned&checks){
 int d=0;
 for(int j=0;j<n;j++){
  const Node *q=p+1;
  for(;q->key!=255;){
   unsigned val=x.x[q->key&127];
   bool yes=(q->key&128)?val==q->cut:val<=q->cut;
   q+=yes?1:q->jump;
   if constexpr(Count)checks++;
  }
  d+=int(q->jump)-128;p+=p->jump;
 }
 return d;
}
constexpr int N=137;
struct Sample{Vector x;uint16_t r;uint8_t y,mask,stream;};
static vector<Sample> sampleSet[4];
static int totals[N][4],tickets[N][4];static bool ra[N];
mutex loglock;
void collect(){
 ifstream ls("../metadata/train"+to_string(task)+".lst");
 string file;int i=0,z;
 while(ls>>file>>z){
  ensure(i<N,"wrong sample count");ra[i]=z;
  for(int g=0;g<4;g++)ls>>totals[i][g];
  ifstream f(file,ios::binary);ensure(bool(f),"missing trace");
  Record t;
  while(f.read((char*)&t,sizeof t)){
   ensure(t.k<4&&t.r<=511&&t.g==task&&t.y<=1,"bad record");
   sampleSet[t.k].push_back(Sample{t.x,t.r,t.y,uint8_t(t.active|32),uint8_t(i)});
   ++tickets[i][t.k];
  }
  ensure(!f.gcount(),"end");
  for(int g=0;g<4;g++)ensure(tickets[i][g]==min(totals[i][g],4096),"count");
  ++i;
 }
 ensure(i==N,"expected 137");
}
struct Cell{
 double d=0,h=0;int count=0;
 inline void add(const Cell&b){d+=b.d;h+=b.h;count+=b.count;}
 inline Cell minus(const Cell&b)const{return {d-b.d,h-b.h,count-b.count};}
 inline double gain()const{return d*d/(h+12.);}
};
struct Data{
 int g;
 vector<vector<uint8_t>> cols;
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
   const int src=owner(j);
   if(src&&!(src&m))continue;
   if(task==6 && src && src<8 && src!=(1<<g))continue;
   if(task==3 && g==3 && src==4)continue;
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
    if(j!=127&&run.count!=hist[a].count)try_cut(hist[a],a,1);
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
  nodes[pos]=Node{uint8_t(best.k),uint8_t(best.j+128*best.e),uint8_t(nodes.size()-pos)};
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
   if(int(nodes.size())==pos+2){nodes.resize(pos);break;}
   nodes[pos].jump=uint8_t(nodes.size()-pos);
   for(int i:ids){unsigned ntest=0;score0[i]+=score<false>(&nodes[pos],1,v[i].x,ntest);}
   ++trees;
  }
  ofstream out("../models/"+to_string(task)+"_"+to_string(m)+"_"+to_string(g)+".txt");
  out<<trees<<' '<<nodes.size()<<'\n';
  for(auto&a:nodes)out<<int(a.cut)<<' '<<int(a.key)<<' '<<int(a.jump)<<'\n';
  ensure(bool(out),"save");
 }
};


int main(int argc,char**argv){
 ensure(argc==2,"task");
 task=stoi(argv[1]);Trees=task==5?5:10;Depth=task==5?3:4;
 collect();
 int kmax=task==2?1:task==3||task==5?4:3;
 vector<Data> bank;for(int g=0;g<kmax;g++)bank.emplace_back(g);
 vector<pair<int,int>> jobs;
 int mx=task<=3?15:31;
 for(int m=mx;m>=1;m--)for(int g=0;g<kmax;g++){
  if(task==3&&g==3&&m!=15)continue;
  if(task==6&&!(m&((1<<g)|8|16)))continue;
  jobs.push_back({m,g});
 }
 for(int g=0;g<kmax;g++)if(task!=3||g!=3)jobs.push_back({32,g});
 atomic<int> next{0};
 auto worker=[&](){
  for(;;){
   unsigned ix=next++;if(ix>=jobs.size())return;
   auto [m,g]=jobs[ix];
   Fit f(bank[g],m);
   lock_guard<mutex> guard(loglock);
   cerr<<time(nullptr)<<" "<<task<<" "<<m<<" "<<g<<" "<<sampleSet[g].size()<<" "<<f.ids.size()<<" "<<f.trees<<" "<<f.nodes.size()<<endl;
  }
 };
 thread th(worker);worker();th.join();
}
