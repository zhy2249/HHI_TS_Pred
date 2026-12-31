#pragma once
#include "single31.hpp"
namespace single31 {
constexpr int dimensions=24;
struct Field{
 int v[dimensions]{};
 template<class E,class S>void build(const E&e,const S&side,const Prior&r){
  auto*x=side.val;auto z=e.extra;
  bool coeff=e.role==31||(13<=e.role&&e.role<=16);
  int flags=(e.skip&1)+2*(e.merge&1)+4*(z.quality>>5);
  int w=std::min<int>(8,e.lw),h=std::min<int>(8,e.lh);
  int size=std::clamp(w+h-2,0,15);
  int group=region(e.c);
  v[0]=(r.word&7);
  v[1]=((r.word&1)<<4)|r.group;
  v[2]=((r.evidence&1)<<3)|(r.word&7);
  v[3]=(r.last==e.c)*4+(r.word&3);
  v[4]=e.u>>5;
  v[5]=size;
  v[6]=std::min(15,4*(w<h)+8*(h<w)+std::min(3,size/3));
  v[7]=flags;
  v[8]=z.quality>>2;
  v[9]=z.legal>>2;
  v[10]=(z.sp>>4)*4+((z.sp>>1)&3);
  v[11]=(z.fr>>4)*4+((z.fr>>1)&3);
  v[12]=(z.occupied>>4)*4+((z.occupied>>1)&3);
  v[13]=(z.shape>>1)&15;
  v[14]=coeff?std::clamp(4*((x[6]-1)>>2)+x[7],0,15):v[10];
  v[15]=coeff?std::min(15,int(x[14])-int(x[15])):v[12];
  v[16]=coeff?std::min(15,int(x[8])):v[11];
  v[17]=coeff?std::min(15,int(x[2])+int(x[3])):v[5];
  v[18]=coeff?std::min(15,4*std::min(3,int(x[12]))+x[7]):std::min(15,int(e.phase));
  v[19]=coeff?std::min(15,4*std::min(3,int(x[15]))+std::min(3,(int(x[14])-x[15])>>1)):v[9];
  v[20]=std::min(15,int(e.depth));
  v[21]=((r.word&1)<<3)|std::min(7,std::max(0,(e.u+128-r.old)>>5));
  v[22]=std::min(15,int(e.mode)*4+std::min(3,int(e.plane)));
  v[23]=((r.word&3)<<2)|(2*int(group==r.group)+(r.evidence&1));
 }
};
struct Plan {
 int level,control,step,decay,form,n;
 int field[8];
};
inline int limit(int j){return j==1?32:j==0||j==7?8:16;}
inline int groups(int g){return g==0?1:g==1?9:g==2?43:g==3?20:37;}
inline int bucket(int g,int c,int fam,int task){return g==0?0:g==1?region(c):g==2?(c>>5):g==3?fam:task;}
struct Online{
 int16_t w[37*8*32+43*8*32]{};
 uint8_t previous[43][8]{};
 int mem=0,active=0,hit=0,last=0;
 Plan opt;int off[8];
 void init(const Plan&p){
  opt=p;mem=0;assert(p.n>0&&p.n<=8);
  for(int i=0;i<p.n;i++){off[i]=mem;mem+=limit(p.field[i]);}
  active=groups(p.level)*mem;hit=last=0;
 }
 void reset(){
  std::fill_n(w,active,0);
  if(opt.control==1)std::memset(previous,255,sizeof previous);
 }
 struct Step{int g,n;int now[8],past[8];};
 inline int query(Step&tag,const Field&f,int u,int g){
  tag.g=g;tag.n=opt.n;int total=0;
  int begin=g*mem;auto*h=previous[g];
  for(int j=0;j<opt.n;j++){
   int id=f.v[opt.field[j]];assert(id>=0&&id<limit(opt.field[j]));
   int k=begin+off[j]+id;
   tag.now[j]=k;int x=w[k];int prev=-1;
   if(opt.control==1&&h[j]!=255){prev=begin+off[j]+h[j];x-=w[prev];}
   tag.past[j]=prev;
   total+=x;
  }
  total=std::clamp(total,-32768,32767);
  return adjust(u,total,opt.form);
 }
 inline void finish(const Step&tag,int q,int y){
  int err=1024*y-2*q-1;
  int delta=opt.step?floorShift(err,opt.step):err;
  auto update=[&](int k,int d){
   int v=w[k];int step=v+d-(opt.decay?floorShift(v,opt.decay):0);
   hit+=step>32767||step< -32768;last++;
   w[k]=int16_t(std::clamp(step,-32768,32767));
  };
  for(int j=0;j<tag.n;j++){
   int a=tag.now[j],b=tag.past[j];
   if(opt.control==1)previous[tag.g][j]=a-tag.g*mem-off[j];
   if(a==b)continue;
   update(a,delta);
   if(b>=0)update(b,-delta);
  }
 }
};
}
