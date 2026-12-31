#include "affine28.hpp"
#include "label28.hpp"
#include "sse28.hpp"
namespace side29 {
using namespace quick28;
constexpr int limit=8,span=2*limit+1;
constexpr int C=1362;
constexpr int N=5;
int width[N]{1,20,37,160,C};
int bits[N][C+1]{};
struct E {
 int value;
 int16_t id[N],u,s;uint8_t y;
 int score(int delta,int kind)const{
  return step28::row(u,value+delta*(kind?4*int(s):256));
 }
};
struct Cost{double gain[span]{};};
struct Price{
 vector<int>adjust;
 int n=0,b=1;
 double ideal=0,gross=0,estimate=0;
};
inline int mag(int x){return 2+2*(31-__builtin_clz(abs(x)));}
Price solve(const vector<Cost>&s,int route,int which){
 int K=width[route];Price p;p.adjust.resize(K);
 struct Trial{double gross,net;int address,delta,sign;};
 vector<Trial>order;
 for(int i=0;i<K;i++){
  auto&m=s[i];
  p.ideal+=*max_element(m.gain,m.gain+span);
  Trial a{0,0,i,0,0};
  for(int k=-limit;k<=limit;k++)if(k){
   double q=m.gain[k+limit];int b=mag(k);
   if(q-b>a.net)a={q,q-b,i,k,b};
  }
  if(a.delta)order.push_back(a);
 }
 sort(order.begin(),order.end(),[](auto&a,auto&b){return a.net==b.net?a.address<b.address:a.net>b.net;});
 double sum=0;int cost=0;
 for(int j=0;j<int(order.size());j++){
  sum+=order[j].gross;cost+=order[j].sign;
  int size=cost+bits[route][j+1]+1;
  if(sum-size>p.gross-p.b){p.gross=sum;p.b=size;p.n=j+1;}
 }
 p.estimate=p.gross-p.b;
 for(int j=0;j<p.n;j++)p.adjust[order[j].address]=order[j].delta;
 return p;
}
void main29(){
 ifstream q("path29/work/lengths.i32",ios::binary);q.read((char*)bits,sizeof bits);assert(q&&q.peek()==EOF);
 step28::Table<160,8,true> model;
 model.load("path28/work/Lite28.bin",7783827563618779414ULL);
 auto ls=files("select");vector<string>out(ls.size()),feat(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto &m=ls[i];Source d(m,"select");step28::Chain<8,true>h;
  ostringstream result,keys;result<<setprecision(15);
  uint64_t digest=0;int64_t size=0;
  for(int j=0;j<int(d.x.n);){
   auto &v=d.x[j];int k=j+1;while(k<d.x.n&&d.x[k].seq==v.seq)k++;h.reset();
   vector<E>rows;rows.reserve(k-j);Measure base;
   vector<Cost> bank[2][N];
   for(int mode=0;mode<2;mode++)for(int w=0;w<N;w++)bank[mode][w].resize(width[w]);
   for(int r=j;r<k;r++){
    auto&e=d.x[r];auto&x=rows.emplace_back();x.y=e.y;
    int original=512;
    if(e.role!=37){
     x.id[0]=0;x.id[1]=st2::family[e.c];x.id[2]=e.role;x.id[3]=model.slot[e.c];x.id[4]=e.c;
     x.u=e.u;int s=x.s=d.score[r],side=d.signedSum[r];auto&m0=model.get(e.c);
     quick28::Input f;f.set(e.u,s,side,e.extra.quality,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.skip,e.merge);
     int16_t state[8];memcpy(state,h.h,16);
     int score=64*s;for(int z=0;z<8;z++)score+=((state[z]+4)>>3)*m0.w[z]+int(f.x[z])*m0.correction[z];
     x.value=score;
     original=h.predict(m0,e.u,s,side,e.extra.quality,e.lw,e.lh,e.depth);
     assert(x.score(0,0)==original);h.apply(m0,e.y,s);
     for(int type=0;type<2;type++){
      double g[span];for(int u=-limit;u<=limit;u++)g[u+limit]=price[original][e.y]-price[x.score(u,type)][e.y];
      for(int w=0;w<N;w++){
       int id=x.id[w];assert(id>=0&&id<width[w]);
       auto&b=bank[type][w][id];
       for(int z=0;z<span;z++)b.gain[z]+=g[z];
      }
     }
    }else x.u=512;
    base.post(original,e.y,j==0,e.role==37);digest=digest*11400714819323198485ULL+original;
   }
   base.flush();size+=base.total;
   for(int type=0;type<2;type++)for(int method=0;method<N;method++){
    auto rate=solve(bank[type][method],method,type);
    Measure write;
    for(auto&x:rows)write.post(x.u==512?512:x.score(rate.adjust[x.id[method]],type),x.y,j==0,x.u==512);
    write.flush();assert(abs(base.cost-write.cost-rate.gross)<.001);
    result<<m.id<<','<<int(v.seq)<<','<<type<<','<<method<<','<<base.total<<','<<write.total<<','<<rate.n<<','<<rate.b<<','<<rate.ideal<<','<<rate.gross<<','<<rate.estimate<<'\n';
    for(int x=0;x<width[method];x++)if(rate.adjust[x])keys<<m.id<<','<<int(v.seq)<<','<<type<<','<<method<<','<<x<<','<<rate.adjust[x]<<'\n';
   }
   j=k;
  }
  out[i]=result.str();feat[i]=keys.str();cerr<<m.id<<" "<<digest<<" "<<size<<" "<<omp_get_wtime()-t<<endl;
 }
 string p="i,frame,axis,mode,base,candidate,n,header,ideal,gross,net\n",g="i,frame,axis,mode,key,delta\n";
 for(int i=0;i<ls.size();i++){p+=out[i];g+=feat[i];}
 p5::save5("path29/tables/decision.csv",p.data(),p.size());p5::save5("path29/tables/terms.csv",g.data(),g.size());
}
}
int main(){setup();side29::main29();}
