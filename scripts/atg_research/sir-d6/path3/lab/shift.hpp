#pragma once
#include "simd.hpp"
struct Plan{
 string code,source;
 int eta,clip; // inverse weight in units of 1/4, clip level in units of 1/1024, 0 means linear
 float amp;
};
template<bool small>struct Transfer:Instance<small>{
 int shift4=0,limit=0;
 void scale(const Plan&opt){
  shift4=opt.eta;limit=opt.clip;assert(shift4>=0&&shift4<=4&&limit>=0);
 }
 void freeze(const Plan&opt){
  scale(opt);Model m(2);m.load("../path2/work/"+opt.source);
  for(int k=baseRead;k<baseWrite;k++)for(auto&v:m.x[k].z)v*=opt.amp/.75f;
  IntModel q;q.make(m,small?4:8,4,true);
  this->weights.pack(q);
  string name="path2/work/"+opt.code+(small?"_4":"_8")+".dat";
  ofstream o(name,ios::binary);o.write((const char*)&this->weights,sizeof this->weights);o.close();assert(o);
 }
 void restore(const Plan&opt){
  scale(opt);string name="path2/work/"+opt.code+(small?"_4":"_8")+".dat";
  ifstream o(name,ios::binary);o.read((char*)&this->weights,sizeof this->weights);
  assert(o&&o.peek()==EOF);bound();
 }
 void bound()const{
  int64_t maxsum=0;int widest=0,wout=0,peak=0;
  auto&bank=this->weights;
  auto top=[&](int a,int b,int i){int z=0;for(int j=a;j<b;j++)z=max(z,abs(bank.weight(j,i))*(1<<nibble(bank.exp,j)));return z;};
  for(int i=0;i<H;i++){
   int mx=0;
   for(int g=0;g<3;g++){
    int u=0;for(int j=0;j<F;j++){int k=64*(j<6?j:j+6*g);u+=top(k,k+64,i);}
    mx=max(mx,u);
   }
   int n=baseRead+Events,v=top(baseRead,n,i)+top(n,n+48,i)+top(n+48,n+80,i)+top(n+80,n+96,i);
   int reach=1024+(shift4*mx+2)/4;
   assert(mx*shift4<=32767&&mx+reach<32768&&2*reach<32768&&v<32768);
   maxsum+=int64_t(v)*(limit?min(limit,mx+reach):mx+reach);
   peak=max(peak,reach);widest=max(widest,mx);wout=max(wout,v);
  }
  assert(maxsum<INT_MAX);cerr<<"bounds "<<small<<" "<<widest<<" "<<peak<<" "<<wout<<" "<<maxsum<<endl;
 }
 // Dense small integer baseline used for verifying the SIMD candidate.
 struct Work{int e[H]{};};
 int plain(const State&s,const Atom&f,Work&w)const{
  if(f.pass())return f.r;
  auto&bank=this->weights;int64_t score=0;
  for(int i=0;i<H;i++){
   int b=0,v=0;
   for(int j=0;j<F;j++){int k=f.in(j);b+=bank.weight(k,i)*(1<<nibble(bank.exp,k));}
   for(int j=0;j<4;j++){int k=baseRead+f.out(j);v+=bank.weight(k,i)*(1<<nibble(bank.exp,k));}
   w.e[i]=int(rnd(b*shift4,2));int v0=s.h[i]+b;
   score+=v*int64_t(limit?clamp(v0,-limit,limit):v0);
  }
  return rmap(f.r,int(rnd(score,14)));
 }
 void exact(State&s,const Atom&v,const Work&w,int y)const{
  if(v.pass())return;
  auto&bank=this->weights;int k=2*v.id+y;
  for(int j=0;j<H;j++){
   int id=nibble(bank.alpha,k*16+j);assert(id<15);
   int u=8*bank.weight(baseWrite+k,j)-w.e[j];
   int next=u+int(rnd(levels[id]*int(s.h[j]-u),8));
   assert(abs(next)<=16000);s.h[j]=next;
  }
 }
 inline int query(const State&s,const Atom&f,__m256i&tail,int&k0)const{
  if(f.pass())return f.r;
  auto b=this->expand(f.in(0));auto v=this->expand(baseRead+f.id);
  for(int i=1;i<F;i++)b=_mm256_add_epi16(b,this->expand(f.in(i)));
  for(int i=1;i<4;i++)v=_mm256_add_epi16(v,this->expand(baseRead+f.out(i)));
  auto abs=_mm256_abs_epi16(b);
  auto scaled=_mm256_mullo_epi16(_mm256_set1_epi16(shift4),abs);
  tail=_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(scaled,_mm256_set1_epi16(2)),2),b);
  auto x=_mm256_add_epi16(b,_mm256_loadu_si256((const __m256i*)s.h));
  if(limit)x=_mm256_min_epi16(_mm256_set1_epi16(limit),_mm256_max_epi16(_mm256_set1_epi16(-limit),x));
  auto z=_mm256_madd_epi16(x,v);auto a=_mm_add_epi32(_mm256_extracti128_si256(z,1),_mm256_castsi256_si128(z));
  a=_mm_add_epi32(a,_mm_srli_si128(a,8));a=_mm_add_epi32(a,_mm_srli_si128(a,4));
  k0=clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);return rmap(f.r,k0);
 }
 inline void commit(State&s,const Atom&v,__m256i tail,int y)const{
  if(v.pass())return;
  int k=v.id*2+y;
  auto table=_mm_setr_epi8(0,2,4,8,16,32,64,-128,-64,-32,-16,-8,-4,-2,-1,0);
  auto coeff=_mm_shuffle_epi8(table,this->get4(this->weights.alpha+k*8));
  auto a=_mm256_slli_epi16(_mm256_cvtepu8_epi16(coeff),7);
  auto u=_mm256_sub_epi16(_mm256_slli_epi16(this->raw(baseWrite+k),small?7:3),tail);
  auto diff=_mm256_sub_epi16(_mm256_loadu_si256((const __m256i*)s.h),u);
  auto prod=_mm256_mulhrs_epi16(a,_mm256_abs_epi16(diff));
  auto y0=_mm256_add_epi16(u,_mm256_sign_epi16(prod,diff));
  _mm256_storeu_si256((__m256i*)s.h,y0);
 }
};
inline vector<Plan>readPlan(string file){ifstream f(file);vector<Plan>v;Plan p;while(f>>p.code>>p.source>>p.eta>>p.clip>>p.amp)v.push_back(p);assert(!v.empty());return v;}
