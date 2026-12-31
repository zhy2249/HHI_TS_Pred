#include "label28.hpp"
#include "joint29.hpp"
#include "wire30.hpp"
namespace gap34{
using namespace quick28;
struct Bucket{
 double now=0,slim=0,big=0,want=0,ev=0;
 int64_t n=0;
 void add(int a,int b,int c,int y){
  n++;now+=a==512?1:price[a][y];slim+=b==512?1:price[b][y];big+=c==512?1:price[c][y];
  double p=prior27(c),r=prior27(b);
  want+=p*log2(p/r)+(1-p)*log2((1-p)/(1-r));
  ev+=(y-r)*(p-r);
 }
};
void audit(string part){
 auto ls=files(part);vector<string>out(ls.size());double t=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<ls.size();j++){
  auto&m=ls[j];Source d(m,part);Reference u;u.init(d);
  united30::Wrapper<4,4,0>p;p.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  int prev=-1;Bucket info[2][64]{};Measure me;
  auto dig=d.visit(u,[&](Reference&r,const Event&e,const Side&s,int f,int c,int y){
   if(f!=prev){if(prev>=0)me.flush();p.reset();prev=f;}
   p.amount=r.amount;p.secondary=r.secondary;
   int b=p.query(e,s);p.commit(y);me.post(b,y,!f,e.role==37);
   int k=roleID(e,s);assert(k>=0&&k<64);
   info[e.extra.quality>>5][k].add(e.role==37?512:e.u,b,c,y);
  });
  me.flush();ostringstream text;text<<setprecision(14);
  for(int l=0;l<2;l++)for(int z=0;z<64;z++){
   auto&r=info[l][z];if(!r.n)continue;
   text<<m.id<<','<<l<<','<<z<<','<<r.n<<','<<r.now<<','<<r.slim<<','<<r.big<<','<<r.want<<','<<r.ev<<','<<me.digest<<','<<me.total<<','<<dig<<'\n';
  }
  out[j]=text.str();
  if(j%8==0)cerr<<part<<' '<<j<<' '<<omp_get_wtime()-t<<endl;
 }
 string s="i,inter,role,n,current,slim,joint,kl,cov,slimDigest,slimBits,teacherDigest\n";
 for(auto&v:out)s+=v;p5::save5("path34/tables/gap_"+part+".csv",s.data(),s.size());
}
}
int main(){setup();pull29::load();gap34::audit("train");gap34::audit("select");}
