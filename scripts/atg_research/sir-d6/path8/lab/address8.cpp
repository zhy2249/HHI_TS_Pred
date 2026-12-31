#include "address8.hpp"
using namespace addr8;
struct Part{
 int active=0,touch=0,clipped=0,n=0,move[NM]{};double paid=0,gain[NM]{};
};
int main(int argc,char**argv){
 setup();Tables tables;assert(argc==2);bool fit=string(argv[1])=="fit";auto list=files(fit?"train":"select");
 auto banks=make_unique<Bank[]>(2);vector<string>out(list.size());vector<Predictor> pred;
 if(!fit)pred=get7<Predictor>("path8/work/address8.f",NM);
 #pragma omp parallel for schedule(static) num_threads(2)
 for(int c=0;c<2;c++){
  for(int j=c;j<int(list.size());j+=2){
   auto&m=list[j];Input x(m);auto rates=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);
   Addresses a(m);auto st=make_unique<Sketch>();Part b[G]{};int visits=0;
   for(size_t k=0;k<x.n;k++){
    auto&e=x[k];if(!k||e.seq!=x[k-1].seq)st->clear();
    a.read(tables,e);if(!a.cols)continue;
    auto&u=b[e.role];u.n++;u.active+=a.n!=0;u.touch+=a.n;u.clipped+=a.clipped;
    int r=rates[k].q;float v[P];st->extract(v,a,e,r);
    u.paid+=price[r][e.y];
    if(fit)banks[c].add(v,e.role,e.y,r);
    else for(int n=0;n<NM;n++){
     auto w=pred[n].w[e.role];double g=0;
     for(int h=0;h<P;h++)g+=v[h]*w[h];
     int q=rmap(r,clamp(int(lround(g*16./log(2.))),-36,36));
     u.gain[n]+=price[r][e.y]-price[q][e.y];u.move[n]+=r!=q;
    }
    st->observe(a,e,r);visits++;
   }
   assert(a.k==a.mem.size());ostringstream s;s<<setprecision(16);
   for(int g=0;g<G;g++)if(b[g].n){
    auto&u=b[g];s<<m.id<<','<<g<<','<<u.n<<','<<u.active<<','<<u.touch<<','<<u.clipped<<','<<u.paid;
    for(int n=0;n<NM;n++)s<<','<<u.gain[n]<<','<<u.move[n];
    s<<'\n';
   }
   if(j%10==0)cerr<<j<<' '<<visits<<' '<<omp_get_wtime()<<'\n';
   out[j]=s.str();
  }
 }
 if(fit)p5::save5("path8/work/ad8.raw",banks.get(),sizeof(Bank)*2);
 ofstream l(string("path8/tables/ad_")+argv[1]+".csv");l<<"i,task,n,active,lookups,clipped,paid";
 for(int i=0;i<NM;i++)l<<",s"<<i<<",m"<<i;l<<'\n';for(auto&s:out)l<<s;
}
