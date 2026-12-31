#pragma once
namespace carry24{
struct Inputs{
 int8_t v[16];
 template<int Version>void build(const Event&e,const Side&s,bool implicit){
  auto t=s.val;int x=t[2]+t[3],y=t[4]+t[5];int a=max(0,int(t[14])-t[15]);
  v[0]=implicit;v[1]=(e.extra.quality&31)-14;
  if constexpr(Version==8){
   v[2]=len(x);v[3]=len(a);v[4]=len(t[10]);v[5]=len(y+1)-len(x+1);v[6]=a==0;v[7]=t[7]&1;
  }else{
   v[2]=e.extra.quality>>5;v[3]=x;v[4]=t[14];v[5]=len(a);v[6]=len(t[10]);v[7]=len(t[7]);
   v[8]=t[0]+t[1]-x;v[9]=min(x,4);v[10]=x==0;v[11]=a==0;v[12]=t[11]<=15;
   v[13]=(t[7]>>1)&1;v[14]=t[6]<=4;v[15]=t[8]>t[6];
  }
 }
};
struct Program{
 int16_t w[16],bias[8];
 template<int W>int score(const Event&e,const Side&s,bool start)const{
  Inputs a{};a.build<W>(e,s,start);
  auto v=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)a.v));
  return joint23::sum23(v,_mm256_loadu_si256((const __m256i*)w))*64;
 }
};
static_assert(sizeof(Program)==48);
struct Run{
 int score0=0;
 int width=0,shift=4,ablate=0;
 const Program*code=nullptr;
 int combine(const Event&e,const Side&s,int exact,int level,int stage,bool more){
  if(!width||stage<1||stage>7||which(e)!=1)return exact;
  if(stage==1){
   score0=width==8?code->score<8>(e,s,!more):code->score<16>(e,s,!more);
   if(ablate==1)score0=0;
  }
  int a=shift==4?2955:1477;
  int prior=fix3::scaleof(e.u);
  int u=(level*4096+clamp(exact,-786432,786432));
  int w=ablate==2?0:((u+(1<<(shift-1)))>>shift)+a*prior;
  return exact+score0+64*code->bias[stage-1]-w;
 }
};
}
