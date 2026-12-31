#pragma once
#include <algorithm>
#include <cstdint>
namespace single31 {
constexpr int floorShift(int v,int k){return (v+(1<<(k-1)))>>k;}
constexpr int adjust(unsigned raw,int d,int form){
 int odd=2*int(raw)+1,m=std::min(odd,1024-odd);
 if(form==0)return int(raw)+floorShift(m*d,17);
 if(form==1)return int(raw)+int((int64_t(odd)*(1024-odd)*d+(1LL<<25))>>26);
 return int(raw)+floorShift(m*d,16);
}
constexpr int correct(int d,int row,int truth,int speed,int forget){
 int err=1024*truth-(2*row+1);
 int decay=forget?floorShift(d,forget):0;
 int delta=speed==0?err:floorShift(err,speed);
 return std::clamp(d-decay+delta,-32768,32767);
}
constexpr int region(int c){
 if(c<25)return 0;
 if(c<70)return 1;
 if(c<109)return 2;
 if(c<168)return 3;
 if(c<211)return 4;
 if(c<711)return (c>=269&&c<445)||c>=535?6:5;
 if(c<833)return 7;
 if(c<1125)return c>=927&&c<1103?6:5;
 if(c<1203)return 7;
 return 8;
}
struct Prior{
 unsigned word=0,evidence=0,majority=0;
 int last=1362,group=9,old=256;
 void reset(){*this=Prior{};}
 void append(int c,int u,int y){
  word=(word<<1)|unsigned(y);
  evidence=(evidence<<1)|unsigned((u>>8)!=y);
  majority=(majority<<1)|(u>>8);
  last=c;group=region(c);old=u;
 }
};
struct Spec{
 int level,width,source,speed,decay,form;
 int groups()const{
  if(level==0)return 1;
  if(level==1)return 9;
  if(level==2)return 43;
  if(level==3)return 1362;
  if(level==4)return 20;
  if(level==5)return 4;
  return 86;
 }
 int size()const{return groups()*(1<<width);}
 int at(unsigned c,unsigned u,unsigned family,const Prior&r)const{
  int g=level==0?0:level==1?region(c):level==2?c>>5:level==3?c:level==4?family:level==5?u>>7:c>>4;
  unsigned h=r.word;
  if(source==1)h=r.evidence;
  if(source==2)h=(r.word<<1)|(r.evidence&1);
  if(source==3)h=(r.word<<1)|int(c==unsigned(r.last));
  if(source==4)h=(r.word<<1)|int(region(c)==r.group);
  if(source==5)h=(r.word<<2)|(r.old>>7);
  if(source==6)h=(r.word<<4)|r.group;
  if(source==7)h=(r.evidence<<1)|(r.word&1);
  if(source==8)h=(u>>6);
  if(source==9)h=(r.word<<2)|(u>>7);
  return (g<<width)|(h&((1<<width)-1u));
 }
};
}
