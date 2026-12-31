#include "schedule25.hpp"
namespace field26{
struct Planned{float K[7][16][16],Z[7][16][16],B[49][4];};
inline int total(__m256i t){
 auto a=_mm_add_epi32(_mm256_extracti128_si256(t,1),_mm256_castsi256_si128(t));
 a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));return _mm_cvtsi128_si32(a);
}
inline __m256i transform(const float matrix[16][16],__m256i v){
 alignas(32) int16_t a[16];_mm256_store_si256((__m256i*)a,v);
 auto x=_mm256_setzero_ps(),y=x;
 for(int k=0;k<16;k++){
  auto z=_mm256_set1_ps(a[k]);
  x=_mm256_fmadd_ps(z,_mm256_loadu_ps(matrix[k]),x);
  y=_mm256_fmadd_ps(z,_mm256_loadu_ps(matrix[k]+8),y);
 }
 return _mm256_permute4x64_epi64(_mm256_packs_epi32(_mm256_cvtps_epi32(x),_mm256_cvtps_epi32(y)),0xd8);
}
}
#include "sweep26.hpp"
namespace span26{
using namespace span25;
struct Test:sweep26::Engine<18>{
 size_t j=0;const int16_t*ptr;
 int query(const Event&e,const Side&s){
  secondary=ptr[j++];return sweep26::Engine<18>::query(e,s);
 }
};
void run(){
 field26::Planned choices[9];
 ifstream in("path26/work/sweep.f32",ios::binary);in.read((char*)choices,sizeof choices);assert(in&&in.peek()==EOF);
 auto all=files("select");vector<string>output(all.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<all.size();i++){
  const auto&m=all[i];Source d(m,"select");ostringstream text;text<<setprecision(17);
  for(int k=-1;k<9;k++){
   vector<int>styles;
   if(k<0)styles={0};
   else if(k%3==2)styles={0,1,5};
   else styles={0,1,2,4,5};
   for(int st:styles){
    Test v;v.load18("path24/work/Joint24.bin",".");v.ptr=d.signedSum.data();v.style=st;v.spec=k<0?nullptr:&choices[k];
    int f=0;Measure w;double parts[7]{};
    auto h=d.visit(v,[&](Test&u,const Event&e,const Side&s,int t,int q,int y){
     if(f!=t){if(f)w.flush();f=t;}
     w.post(q,y,f==1,e.role==37);
     parts[coarse(u.t)]+=price[q][y];
    });
    w.flush();assert(h==w.digest&&v.j==d.x.n);
    text<<m.id<<','<<k<<','<<st<<','<<w.total<<','<<w.cost<<','<<w.first;
    for(double a:parts)text<<','<<a;
    text<<','<<h<<'\n';
   }
  }
  output[i]=text.str();cerr<<i<<" "<<m.id<<" "<<omp_get_wtime()-start<<endl;
 }
 string out="i,model,style,payload,cost,first,g0,g1,g2,g3,g4,g5,g6,digest\n";
 for(auto&v:output)out+=v;
 p5::save5("path26/tables/sweep.csv",out.data(),out.size());
}
}
int main(){setup();span26::run();}
