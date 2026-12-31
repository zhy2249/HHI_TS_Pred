#include "project.hpp"
struct Histogram{
 uint64_t n=0;double H=0;
};
static Histogram obs[20][32][64][6];
int main(){
 base0();
 ofstream out("tables/observed.csv");out<<"group,slot,address,source,records,weight\n"<<setprecision(16);
 for(int g:{7,19,6,3,5,4}){
  int stride=width[g]+4;
  for(char part:{'b','v'}){
   File f("work/"+string(1,part)+to_string(g)+".data");
   for(auto&q:parts(part,g)){
    auto*data=f.next(q.n*stride);
    int subset=part=='b'?(q.train?0:1):2+q.ra;
    for(int i=0;i<q.n;i++){
     Cost v(data+i*stride);
     auto p=(row(v.raw,v.old)+.5)/512.;double w=q.weight[v.t]*p*(1-p);
     for(int k=0;k<width[g];k++)if(v.a[k]!=255){
      int m=rule[g][k].m[v.t];
      auto&u=obs[g][k][v.a[k]][subset];++u.n;u.H+=m*m*w;
     }
    }
   }
   assert(f.end());
  }
  for(int j=0;j<width[g];j++)for(int a=0;a<64;a++)for(int i=0;i<4;i++){
   auto&z=obs[g][j][a][i];out<<g<<','<<j<<','<<a<<','<<i<<','<<z.n<<','<<z.H<<'\n';
  }
 }
}
