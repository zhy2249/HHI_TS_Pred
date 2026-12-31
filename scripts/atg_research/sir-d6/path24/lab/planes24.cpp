#include "facts24.hpp"
#include "planes24.hpp"
namespace plane24{
constexpr int targets=3;
struct Total{
 double H[Dim][Dim]{},grad[Dim]{},cross[targets][Dim]{},base[targets]{},linear[targets]{},n=0;
};
struct Temp{
 alignas(64)float H[Dim][Dim]{};
 int pos=0;
 void flush(Total&r){
  if(!pos)return;
  for(int i=0;i<Dim;i++)for(int j=0;j<=i;j++){r.H[i][j]+=H[i][j];H[i][j]=0;}
  pos=0;
 }
 void note(Total&x,facts24::Base&p,const Event&e,int q,int y){
  auto&net=p.net;const auto&w=p.word;const bool ep=e.role==37;
  auto bg=net.extra(w.group);
  auto rd=net.extra(48+w.band);
  auto v=net.move(96+w.group);
  auto angle=_mm256_mulhrs_epi16(_mm256_mullo_epi16(v,_mm256_set1_epi16(clamp(p.correction,-16,16))),_mm256_set1_epi16(2944));
  auto g0=_mm256_add_epi16(net.extra(80+w.grade),angle);
  auto g1=_mm256_add_epi16(_mm256_add_epi16(bg,rd),g0);
  auto g2=_mm256_sub_epi16(g1,net.extra(48+(ep?16:e.u>>4)));
  auto g3=_mm256_sub_epi16(g1,rd);
  auto dot=[&](__m256i a){
   return joint23::sum23(p.xx,a)*(M_LN2/(1<<18));
  };
  double objective[targets]={dot(g1),dot(g2),dot(g3)};
  int v0[blocks];describe(ep?256:e.u,ep?0:p.amount,ep?0:p.secondary,v0);
  alignas(64)float a[Dim];
  int16_t src[16];memcpy(src,&p.xx,32);
  for(int j=0;j<blocks;j++){
   float b=float(double(v0[j])*(M_LN2/(1<<24)));
   for(int i=0;i<16;i++)a[j*16+i]=b*src[i];
  }
  const double z=q==512?.5:(q+.5)/512,wt=z*(1-z),err=y-z;
  for(int k=0;k<targets;k++){
   const double phi=objective[k];x.base[k]+=phi*phi*wt;x.linear[k]+=phi*err;
   for(int i=0;i<Dim;i++)x.cross[k][i]+=phi*wt*a[i];
  }
  for(int i=0;i<Dim;i++){
   x.grad[i]+=err*a[i];
   float b=float(wt*a[i]);
   int stop=(i+16)&~15;
   #pragma omp simd
   for(int j=0;j<stop;j++)H[i][j]+=b*a[j];
  }
  if(++pos==1024)flush(x);x.n++;
 }
};
void compute(string part){
 auto ls=files(part);
 vector<string>meta(ls.size());
 auto mk=make_unique<Total[]>(96);
 double st=omp_get_wtime();
 #pragma omp parallel for schedule(static,1)num_threads(2)
 for(int j=0;j<int(ls.size());j++){
  auto&m=ls[j];facts24::Base p;try21::Source d(m,part);p.attach(d);auto b=make_unique<Temp[]>(48);
  auto t=mk.get()+omp_get_thread_num()*48;
  auto digest=d.visit(p,[&](auto&v,const Event&e,const Side&,int fr,int q,int y){if(!v.writing)b[v.word.group].note(t[v.word.group],v,e,q,y);});
  for(int k=0;k<48;k++)b[k].flush(t[k]);
  ostringstream s;s<<m.id<<','<<digest<<'\n';meta[j]=s.str();
  if(j%5==0)cerr<<part<<" "<<m.id<<' '<<omp_get_wtime()-st<<endl;
 }
 string text="i,digest\n";for(auto&w:meta)text+=w;
 vector<double>v(sizeof(Total)*48/8),w(v.size());
 memcpy(v.data(),mk.get(),8*v.size());memcpy(w.data(),mk.get()+48,8*v.size());
 for(size_t i=0;i<v.size();i++)v[i]+=w[i];
 p5::save5("path24/tables/plane_"+part+".csv",text.data(),text.size());
 p5::save5("path24/work/"+part+".plane",v.data(),v.size()*8);
}
}
int main(int argc,char**argv){setup();for(int i=1;i<argc;i++)plane24::compute(argv[i]);}
