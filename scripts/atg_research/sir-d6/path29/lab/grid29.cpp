#include "affine28.hpp"
#include "label28.hpp"
#include "sse28.hpp"
namespace side29 {
using namespace quick28;
constexpr int limit=8,span=2*limit+1;
struct E {
 int value;
 int16_t id[5],u,s;uint8_t y;
 int score(int delta,int kind)const{
  return step28::row(u,value+delta*(kind?4*int(s):256));
 }
};
struct Scores{float delta[2][160][span]{};};
void gather(const string&part){
 step28::Table<160,8,true> model;
 model.load("path28/work/Lite28.bin",7783827563618779414ULL);
 auto ls=files(part);vector<string>out(ls.size());vector<vector<Scores>>all(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto &m=ls[i];Source d(m,part);step28::Chain<8,true>h;
  ostringstream result,keys;result<<setprecision(15);
  uint64_t digest=0;int64_t size=0;
  for(int j=0;j<int(d.x.n);){
   auto &v=d.x[j];int k=j+1;while(k<d.x.n&&d.x[k].seq==v.seq)k++;h.reset();
   vector<E>rows;rows.reserve(k-j);Measure base;
   int kind=-1,level=-1,changed=0,unstable=0,n=0;
   double a[2][160][span]{};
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
     if(kind<0){kind=e.extra.quality;level=d.s[r].layer;}
     changed+=kind!=e.extra.quality;unstable+=level!=d.s[r].layer;n++;
     for(int type=0;type<2;type++)
      for(int u=-limit;u<=limit;u++)a[type][x.id[3]][u+limit]+=price[original][e.y]-price[x.score(u,type)][e.y];
    }else x.u=512;
    base.post(original,e.y,j==0,e.role==37);digest=digest*11400714819323198485ULL+original;
   }
   base.flush();size+=base.total;
   assert(kind>=0&&level>=0);auto&b=all[i].emplace_back();
   for(int t=0;t<2;t++)for(int g=0;g<160;g++)for(int z=0;z<span;z++)b.delta[t][g][z]=float(a[t][g][z]);
   result<<m.id<<','<<int(v.seq)<<','<<kind<<','<<level<<','<<n<<','<<changed<<','<<unstable<<','<<base.total<<','<<digest<<'\n';
   j=k;
  }
  out[i]=result.str();if(i%7==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-t<<endl;
 }
 string p="i,frame,kind,level,n,changed,unstable,base,digest\n";
 ofstream bin("path29/work/"+part+".grid",ios::binary);
 for(int i=0;i<ls.size();i++){
  p+=out[i];bin.write((char*)all[i].data(),sizeof(Scores)*all[i].size());
 }
 bin.close();assert(bin);p5::save5("path29/tables/"+part+"_frame.csv",p.data(),p.size());
}
}
int main(){setup();side29::gather("select");side29::gather("train");}
