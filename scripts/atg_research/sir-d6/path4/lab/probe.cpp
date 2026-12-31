#include "zone.hpp"
struct B{double g=0,h=0;int n=0;};
static B aux[8][D][64];
static uint16_t rows[8][D][64][513];
void unit(const Data4&v,bool fit,string&result){
 Zone z;
 double costs[8][D]{},parts[8]{};int counts[8]{};
 for(int i=0;i<int(v.raw.n);i++){
  auto&e=v.raw[i];auto&s=v.side[i];z.begin(e,s);
  int j=phase4(e,s);if(j<0)continue;
  U keys[D];z.describe(e,s,keys);
  int q=v.pr[i];double p=prob4(q);
  if(fit){
   for(int k=0;k<D;k++){auto&st=aux[j][k][keys[k]];st.g+=e.y-p;st.h+=p*(1.-p);st.n++;}
  }else{
   double a=price[q][e.y];counts[j]++;parts[j]+=a;
   for(int k=0;k<D;k++)costs[j][k]+=a-price[rows[j][k][keys[k]][q]][e.y];
  }
  z.post(e,s);
 }
 if(fit)return;
 ostringstream out;out<<setprecision(16);
 for(int j=0;j<8;j++)for(int k=0;k<D;k++){
  out<<v.m.id<<','<<j<<','<<lbl[k]<<','<<counts[j]<<','<<parts[j]<<','<<costs[j][k]<<'\n';
 }
 result=out.str();
}
int main(){
 setup();string x;auto train=files("train");int i=0;
 for(auto&m:train){Data4 a(m);unit(a,true,x);if(++i%20==0)cerr<<i<<'\n';}
 ofstream f("path4/tables/stats.csv");f<<"stage,feature,group,n,g,h,tick\n";
 for(int j=0;j<8;j++)for(int k=0;k<D;k++)for(int a=0;a<64;a++){
  auto&s=aux[j][k][a];int t=clamp(int(round(s.g*16./log(2.)/(s.h+16))),-24,24);
  f<<j<<','<<lbl[k]<<','<<a<<','<<s.n<<','<<s.g<<','<<s.h<<','<<t<<'\n';
  for(int q=0;q<=512;q++)rows[j][k][a][q]=rmap(q,t);
 }
 f.close();auto v=files("select");vector<string>ans(v.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int k=0;k<int(v.size());k++){Data4 a(v[k]);unit(a,false,ans[k]);}
 writeLines("probe","i,stage,label,events,prior,bits",ans);
}
