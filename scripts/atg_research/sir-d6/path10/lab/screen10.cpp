#include "vectors10.hpp"
using namespace mode10;
struct Cell10{
 double count=0,res=0,h=0;
 inline void add(double g,double w){count++;res+=g;h+=w;}
 double delta()const{return clamp(res/(h+32),-.85,.85);}
};
constexpr int extra=12;
constexpr int pairs[extra][2]={{1,19},{1,15},{1,24},{1,13},{13,19},{13,17},{12,19},{13,18},{1,18},{1,22},{11,15},{2,3}};
constexpr int KV=K10+extra;
constexpr int Cnt10=49*(K10*64+extra*2048);
inline int addr(int tag,const Ax&a,int k){
 if(k<K10)return (k*49+tag)*64+a.z[k];
 auto&keys=pairs[k-K10];return (K10*49)*64+((k-K10)*49+tag)*2048+64*int(a.z[keys[0]])+a.z[keys[1]];
}
int main(int argc,char**argv){
 setup();assert(argc==2);int slot=atoi(argv[1]);string name=slot?"8":"4";
 vector<Cell10> f(Cnt10);auto train=files("train");
 double t0=omp_get_wtime();
 #pragma omp parallel num_threads(2)
 {
  vector<Cell10> b(Cnt10);
  #pragma omp for schedule(static)
  for(int i=0;i<int(train.size());i++){
   scan(train[i],[&](auto&e,auto&s,auto&u,auto&c,int t,int y){
    Ax a;a.read(e,s,u,c.q[slot],t);
    double p=pval(c.q[slot]);
    for(int k=0;k<KV;k++){int j=addr(t,a,k);assert(j>=0&&j<Cnt10);b[j].add(y-p,p*(1-p));}
   });
  }
  #pragma omp critical
  for(int k=0;k<Cnt10;k++){f[k].res+=b[k].res;f[k].h+=b[k].h;f[k].count+=b[k].count;}
 }
 cerr<<"trained "<<omp_get_wtime()-t0<<'\n';
 auto sel=files("select");vector<string> out(sel.size());vector<double> force(Cnt10);
 for(int k=0;k<Cnt10;k++)force[k]=f[k].delta();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(sel.size());i++){
  double scores[49][KV]{};int count[49]{};
  scan(sel[i],[&](auto&e,auto&s,auto&u,auto&c,int t,int y){
   Ax a;a.read(e,s,u,c.q[slot],t);count[t]++;
   double p=pval(c.q[slot]);
   for(int k=0;k<KV;k++){
    double d=force[addr(t,a,k)];
    scores[t][k]+=d*((y-p)-d*.5*p*(1-p));
   }
  });
  ostringstream w;w<<setprecision(13);
  for(int t=0;t<49;t++)if(count[t]){
   for(int k=0;k<KV;k++){
    string key=k<K10?names[k]:string(names[pairs[k-K10][0]])+"_"+names[pairs[k-K10][1]];
    w<<sel[i].id<<','<<t<<','<<key<<','<<count[t]<<','<<scores[t][k]*100/M_LN2/sel[i].bits<<'\n';
   }
  }
  out[i]=w.str();
 }
 ofstream w("path10/tables/screen"+name+".csv");w<<"i,t,feature,n,score\n";for(auto&s:out)w<<s;
 cerr<<"total "<<omp_get_wtime()-t0<<'\n';
}
