#include "measure18.hpp"
#include "joint18.hpp"
#include "small17.hpp"
constexpr int K18=48;
struct Cov{
 double n,truth[K18],teacher[K18],A[K18][K18];
 inline void update(learn18::Pair&p,int q,int qref,int y){
  alignas(32) int16_t v[K18];
  _mm256_store_si256((__m256i*)v,p.cx);
  _mm256_store_si256((__m256i*)(v+16),p.xh);
  _mm256_store_si256((__m256i*)(v+32),p.xx);
  // Rows 0..7 = controls (including the combined score), 8..15 = selected old products.
  _mm_store_si128((__m128i*)(v+8),_mm256_extracti128_si256(p.xx0,1));
  double x[K18];n++;double t=prob4(q),dt=y-t,dp=prob4(qref)-t,w=t*(1.-t);
  for(int j=0;j<32;j++)x[j]=v[j]*(1./32);
  double rd=abs(p.stage)<48?1./512:0;
  for(int j=32;j<K18;j++)x[j]=v[j]*rd;
  for(int j=0;j<K18;j++){
   double z=w*x[j];truth[j]+=dt*x[j];teacher[j]+=dp*x[j];
   #pragma omp simd
   for(int k=0;k<=j;k++)A[j][k]+=z*x[k];
  }
 }
};
int main(int argc,char**argv){
 assert(argc==3);string base=argv[1],key=argv[2];
 auto list=files("train");setup();assert(list.size()==77);vector<string>lines(list.size());
 auto bank=make_unique<Cov[]>(768);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int lane=0;lane<2;lane++){
  for(int ii=lane;ii<int(list.size());ii+=2){
   auto&m=list[ii];Study d(m,"train");vector<uint16_t>yref; yref.reserve(d.x.n);int exposed=0;
   pack17::Pair oracle;oracle.prepare(".");
   auto h0=d.visit(oracle,[&](auto&,const Event&,const Side&,int,int q,int){yref.push_back(q);});
   learn18::Pair p;p.prepare(".");p.action(key+"+null");int j=0;double bits=0;
   auto hash=d.visit(p,[&](auto&u,const Event&,const Side&,int,int q,int y){
    if(!u.writing){bank[384*lane+(u.token&511)].update(p,q,yref[j],y);exposed++;}
    bits+=price[q][y];j++;
   });
   ostringstream a;a<<setprecision(17)<<m.id<<','<<yref.size()<<','<<exposed<<','<<bits<<','<<h0<<','<<hash<<'\n';lines[ii]=a.str();
   if(ii%9==0)cerr<<base<<' '<<ii<<endl;
  }
 }
 static_assert(sizeof(Cov)==(1+K18*2+K18*K18)*sizeof(double));
 for(int r=0;r<384;r++){
  auto&a=bank[r],&b=bank[384+r];a.n+=b.n;
  for(int j=0;j<K18;j++){a.truth[j]+=b.truth[j];a.teacher[j]+=b.teacher[j];for(int k=0;k<=j;k++)a.A[j][k]+=b.A[j][k];}
 }
 string rows="i,n,active,nominal,teacher,hash\n";for(auto&s:lines)rows+=s;
 p5::save5("path18/work/"+base+".stat",bank.get(),384*sizeof(Cov));
 p5::save5("path18/tables/"+base+"_train.csv",rows.data(),rows.size());
}
