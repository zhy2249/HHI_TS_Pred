#include "observer20.hpp"
using namespace probe20;
constexpr int D20=88;
struct Gram20{
 double count=0,clipped=0,channels[30]{},S[D20][D20]{};
 void run(double*v,int g,int y,int q,int raw){
  double p=prob4(raw);
  int width=prior16::width[g];
  v[86]=0;for(int j=0;j<width;j++)v[86]+=v[56+j];
  v[87]=clamp(v[86],-192.,192.);
  count++;clipped+=v[86]!=v[87];
  double cost=p*(1.-p);
  for(int j=0;j<D20;j++){
   if(v[j]==0.)continue;
   double term=cost*v[j];
   #pragma omp simd
   for(int k=0;k<=j;k++)S[j][k]+=term*v[k];
  }
 }
};
int main(int argc,char**argv){
 assert(argc==2);setup();string split=argv[1];assert(split=="train"||split=="select");auto list=files(split);
 auto mom=make_unique<Gram20[]>(TASKS*2);vector<string>lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int t=0;t<2;t++){
  direct18::Wave p;p.prepare(".");
  for(int i=t;i<int(list.size());i+=2){
   auto&m=list[i];Study d(m,split);run16::Tape tx;tx.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
   vector<int16_t>amount=d.score;fill(d.score.begin(),d.score.end(),0);size_t index=0;int exposed=0;
   auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int fr,int q,int y){
    size_t j=index++;int role=e.role;
    if(role==37)return;
    assert(e.r==e.u&&e.role<37);
    auto&r=mom[t*TASKS+role];int g=st2::family[e.c],s=prior16::task(g,role);
    Input20 X;X.fill(e,u.feed,u.state.h,u.z);alignas(64)double v[D20]{};
    for(int k=0;k<DIM;k++)v[k]=X.z[k]*(1./512);
    auto* ptr=(prior16::obtain[g]?tx.data->extra:tx.data->kept).v.data()+tx.offset[j];
    for(int k=0;k<prior16::width[g];k++){
     if(ptr[k]==255)continue;
     assert(ptr[k]<64);int c=tx.t.start[g]+k;
     v[56+k]=tx.t.rows[c].bias+tx.t.rows[c].m[s]*tx.model[0][c][ptr[k]];
     r.channels[k]++;
    }
    r.run(v,g,y,q,e.u);assert(v[87]==amount[j]);exposed++;
   });
   assert(index==d.x.n&&exposed==m.n);
   lines[i]=to_string(m.id)+","+to_string(exposed)+","+to_string(h)+"\n";if(i%10==0)cerr<<split<<" "<<i<<endl;
  }
 }
 static_assert(sizeof(Gram20)==(32+D20*D20)*sizeof(double));
 for(int i=0;i<TASKS;i++){
  auto&a=mom[i],&b=mom[TASKS+i];a.count+=b.count;a.clipped+=b.clipped;
  for(int k=0;k<30;k++)a.channels[k]+=b.channels[k];
  for(int j=0;j<D20;j++)for(int k=0;k<=j;k++)a.S[j][k]+=b.S[j][k];
 }
 string out="i,n,digest\n";for(auto&v:lines)out+=v;
 p5::save5("path20/work/"+split+".joint",mom.get(),TASKS*sizeof(Gram20));keep("joint_"+split,out);
}
