#include "observer20.hpp"
using namespace probe20;
constexpr int D=DIM+1;
struct Moment{
 double cells=0;double S[D][D]{};
 inline void add(const Input20&x,int amount,int raw){
  cells++;double r=prob4(raw),w=r*(1-r);
  double v[D];for(int k=0;k<DIM;k++)v[k]=x.z[k]*(1./512);
  v[TARGET]=amount;
  for(int j=0;j<D;j++){
   double m=w*v[j];
   #pragma omp simd
   for(int k=0;k<=j;k++)S[j][k]+=m*v[k];
  }
 }
};
int main(int argc,char**argv){
 assert(argc==2);setup();string split=argv[1];auto list=files(split);
 assert(split=="train"||split=="select");
 int n=list.size();vector<string>lines(n);
 auto mom=make_unique<Moment[]>(2*TASKS*n);
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int i=0;i<n;i++){
  auto&m=list[i];Study d(m,split);ostringstream o;o<<setprecision(17);
  auto orig=d.score;
  for(int pass=0;pass<2;pass++){
   direct18::Wave p;p.prepare(".");if(pass)fill(d.score.begin(),d.score.end(),0);
   int at=0;double bits=0.;vector<array<int64_t,6>>v(TASKS);
   auto hash=d.visit(p,[&](auto&u,const Event&e,const Side&s,int,int q,int y){
    bits+=price[q][y];
    if(e.role<TASKS){
     if(e.role==31)assert(orig[at]==0);
     auto&stat=v[e.role];stat[0]++;stat[1]+=abs(orig[at]);stat[2]+=orig[at]!=0;stat[3]+=int(u.hist.ongoing);
     stat[4]+=int(2*e.u+1);stat[5]+=prob4(q)>.5;
     Input20 x;x.fill(e,u.feed,u.state.h,u.z);
     mom[(i*2+pass)*TASKS+e.role].add(x,orig[at],e.u);
    }
    at++;
   });assert(at==int(d.x.n));
   for(int t=0;t<TASKS;t++){
    o<<i<<','<<m.id<<','<<pass<<','<<t<<','<<hash<<','<<bits;
    for(auto k:v[t])o<<','<<k;
    o<<'\n';
   }
  }
  lines[i]=o.str();if(!(i%8))cerr<<i<<endl;
 }
 string r="serial,i,stream,task,hash,bits,n,absolute,used,repeat,raw,positive\n";for(auto&t:lines)r+=t;
 p5::save5("path20/work/"+split+".mom",mom.get(),2*TASKS*n*sizeof(Moment));
 keep("stats_"+split,r);
}
