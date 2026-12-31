#include "events25.hpp"
namespace span25 {
constexpr int Big=NF*32*8;
struct Bin{
 double gw[3]{},ww[3]{},kg[3]{},kl[3]{};unsigned n=0;
};
struct Cell{
 int id=0;
 uint32_t ct[Big]{};float g[3][Big]{},w[3][Big]{};
 void add(const Path&p,int stage,int y,int u,int prior,int ref){
  float z[3],h[3];
  int row[3]={u,prior,ref};
  for(int t=0;t<3;t++){float a=(row[t]+.5f)/512;z[t]=y-a;h[t]=a*(1.f-a);}
  for(int j=0;j<NF;j++){
   int k=j*256+p.x[j]*8+stage;ct[k]++;
   for(int l=0;l<3;l++){g[l][k]+=z[l];w[l][k]+=h[l];}
  }
 }
};
void collect(string part){
 auto meta=files(part);vector<Cell>store(meta.size());vector<string>rows(meta.size());double st=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(meta.size());j++){
  auto&m=meta[j];Source d(m,part);Full p;p.init(d);auto&b=store[j];Stream s{};int paths=0,total=0;
  auto h=d.visit(p,[&](auto&u,const Event&e,const Side&t,int f,int q,int y){
   if(!s.capture(e,t,u.amount,f))return;
   paths+=s.expected==s.row.start;total++;
   b.add(s.row,s.expected,y,e.u,e.r,q);s.post(y);
  });
  assert(s.expected==-1);ostringstream v;v<<m.id<<','<<total<<','<<paths<<','<<h<<'\n';rows[j]=v.str();
  if(j%5==0)cerr<<m.id<<' '<<omp_get_wtime()-st<<endl;
 }
 string text="i,events,paths,digest\n";
 vector<double>all(7*Big);int n=0;
 for(auto&b:store){
  text+=rows[n++];
  for(int j=0;j<Big;j++){
   all[j]+=b.ct[j];
   for(int k=0;k<3;k++){all[(1+k)*Big+j]+=b.g[k][j];all[(4+k)*Big+j]+=b.w[k][j];}
  }
 }
 store25("sample_"+part,text);p5::save5("path25/work/"+part+".solo",all.data(),all.size()*8);
}
}
int main(int argc,char**argv){setup();for(int j=1;j<argc;j++)span25::collect(argv[j]);}
