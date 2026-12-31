#pragma once
#include "shift.hpp"
#include "fixed.hpp"
struct Spec{
 string name;int mode,precision;float scale;
};
inline string weightfile(const Spec&z){
 return "path3/work/"+z.name+".param";
}
inline int pieces(int mode){return (mode==0||mode==1)?1:(mode==2||mode==3||mode==5)?2:8;}
inline int keyRow(int mode,const Atom&v,int y){
 if(mode==0||mode==1)return v.group;
 if(mode==2||mode==3||mode==5)return 2*v.group+y;
 return 8*v.group+2*min(3,int(v.r)/128)+y;
}
inline int code3(int ref,int t){return rmap(ref,t);}
template<bool Lit>struct Lift:Instance<Lit>{
 int mode;
 uint8_t code[48*8*8]{};
 int weight(int u,int j)const{return nibble(code,16*u+j)-5;}
 void learn(const Spec&spec){
  mode=spec.mode;bool plain=mode==0;
  string path=plain?"path2/work/C16_3_6.bin":mode==1?"path3/work/J16_1_6.bin":"path3/work/J16_4_6.bin";
  ifstream f(path,ios::binary);
  Model m(2);for(auto&v:m.x)f.read((char*)&v,sizeof(Vec));
  Vec beta[96];if(!plain)for(auto&v:beta)f.read((char*)&v,sizeof(Vec));assert(f&&f.peek()==EOF);
  for(int k=baseRead;k<baseWrite;k++)for(float&v:m.x[k].z)v*=spec.scale/.75f;
  IntModel integer;integer.make(m,Lit?4:8,4,true);
  this->weights.pack(integer);
  memset(code,0,sizeof(code));
  for(int b=0;b<48;b++)for(int gate=0;gate<pieces(mode);gate++){
   int y=gate%2;float p=mode==3?(y?.75f:.25f):mode==4?float(2*(gate/2)+1)/8:.5f;
   for(int j=0;j<16;j++){
    float u=plain?1.f:1.f-beta[b].z[j]-(mode==1?0.f:beta[48+b].z[j]*(y-p));
    int k=mode==5?int(lround(2*u))*2:int(lround(4*u));
    pairValue(code,(b*pieces(mode)+gate)*16+j,clamp(k,-5,10)+5);
   }
  }
  ofstream dst(weightfile(spec),ios::binary);
  dst.write((char*)&this->weights,sizeof this->weights);
  if(!plain)dst.write((char*)code,pieces(mode)*48*8);
  dst.close();assert(dst);
 }
 void init(const Spec&spec){
  this->mode=spec.mode;ifstream in(weightfile(spec),ios::binary);
  in.read((char*)&this->weights,sizeof this->weights);
  if(mode)in.read((char*)code,pieces(mode)*48*8);
  else memset(code,0x99,48*8);
  if(!in||in.peek()!=EOF)throw runtime_error("wrong file");
  auto&bank=this->weights;int64_t maxsum=0;int hi=0,hv=0,hs=0;
  auto top=[&](int a,int b,int i){int z=0;for(int j=a;j<b;j++){
    int shift=nibble(bank.exp,j);if(shift>7)throw runtime_error("wrong exponent");
    z=max(z,abs(bank.weight(j,i))*(1<<shift));}return z;};
  for(int i=0;i<H;i++){
   int mx=0;for(int g=0;g<3;g++){
    int u=0;for(int j=0;j<F;j++){int k=64*(j<6?j:j+6*g);u+=top(k,k+64,i);}
    mx=max(mx,u);
   }
   int n=baseRead+Events,v=top(baseRead,n,i)+top(n,n+48,i)+top(n+48,n+80,i)+top(n+80,n+96,i);
   int largest=0;for(int k=0;k<pieces(mode)*48;k++)largest=max(largest,abs(weight(k,i)));
   int reach=1024+(largest*min(mx,6000)+2)/4;
   if(mx+reach>=32768||2*reach>=32768||v>=32768)throw runtime_error("lane overflow");
   maxsum+=int64_t(v)*(mx+reach);hi=max(hi,mx);hs=max(hs,reach);hv=max(hv,v);
  }
  if(maxsum>=INT_MAX)throw runtime_error("sum overflow");
  for(int i=0;i<2*Events*H;i++)if(nibble(bank.alpha,i)==15)throw runtime_error("bad gate");
  cerr<<"verified "<<spec.name<<' '<<hi<<' '<<hs<<' '<<hv<<' '<<maxsum<<endl;
 }
 inline int query(const State&s,const Atom&f,__m256i&store)const{
  if(f.pass())return 0;
  auto b=this->expand(f.in(0)),v=this->expand(baseRead+f.id);
  for(int i=1;i<F;i++)b=_mm256_add_epi16(b,this->expand(f.in(i)));
  for(int i=1;i<4;i++)v=_mm256_add_epi16(v,this->expand(baseRead+f.out(i)));
  store=b;
  auto x=_mm256_add_epi16(b,_mm256_loadu_si256((const __m256i*)s.h));
  auto z=_mm256_madd_epi16(x,v);auto a=_mm_add_epi32(_mm256_extracti128_si256(z,1),_mm256_castsi256_si128(z));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  return clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);
 }
 inline void write(State&s,const Atom&f,__m256i b,int y)const{
  if(f.pass())return;
  int id=2*f.id+y,ix=keyRow(mode,f,y);
  auto table=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  auto coeff=_mm_shuffle_epi8(table,this->get4(this->weights.alpha+id*8));
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  auto k=_mm256_cvtepi8_epi16(_mm_sub_epi8(this->get4(code+8*ix),_mm_set1_epi8(5)));
  auto prod=_mm256_mullo_epi16(_mm256_min_epi16(_mm256_abs_epi16(b),_mm256_set1_epi16(6000)),_mm256_abs_epi16(k));
  auto amount=_mm256_sign_epi16(_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(prod,_mm256_set1_epi16(2)),2),k),b);
  auto u=_mm256_sub_epi16(_mm256_slli_epi16(this->raw(baseWrite+id),Lit?7:3),amount);
  auto diff=_mm256_sub_epi16(_mm256_loadu_si256((const __m256i*)s.h),u);
  auto prod0=_mm256_mulhrs_epi16(a,_mm256_abs_epi16(diff));
  auto y0=_mm256_add_epi16(u,_mm256_sign_epi16(prod0,diff));
  _mm256_storeu_si256((__m256i*)s.h,y0);
 }
};
