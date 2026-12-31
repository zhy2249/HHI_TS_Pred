#pragma once
// SIR-D4 numerical predictor, C++17. Calls only use decoded public fields and a frozen 567 probability row.
// A read never takes a bin value. The caller must commit each completed regular event exactly once.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <map>
#include <stdexcept>
#include <tuple>
#include <vector>
#include <string>
namespace sird4 {
using std::clamp;using std::min;using std::vector;
struct Input{
 int ctx,u,q,role,phase,plane,lw,lh,depth,mode,skip;
};
struct Output{int table,history,tick,row;};
inline int step(int x){return (x>=-40)+(x>=-12)+(x>=-3)+(x>=0)+(x>=4)+(x>=13)+(x>=41);}
inline int shift(int x,int h){return x<0?-((-x+(1<<(h-1)))>>h):((x+(1<<(h-1)))>>h);}
inline int age(int x){return int(x>1)+int(x>3)+int(x>15);}
inline int recent(int d,bool special){
 if(d>=10000)return 0;
 if(!special)return 1+(d>1)+(d>3)+(d>7)+(d>15)+(d>31)+(d>127);
 return 1+(d>1)+(d>3)+(d>7)+(d>15)+(d>63)+(d>255);
}
struct Message{
 int role=37,c=1362,y=0,q=256,u=256,time=-10000;
 int err()const{return y?511-q:q;}
 int bias()const{return 4*y+err()/128;}
 int mark()const{return (q-u>-25)+(q-u>-6)+(q-u>=6)+(q-u>=25);}
};
struct History {
 Message prev[4],latest[9][2],slot[37],before[3],different;
 int tick=0,rate=0,score=0,count=0,ones=0,bits=0,miss=0;
 int clan[9]{},pos[9]{},tot[9]{},trend[9]{},delta[9]{},gap[9]{},tag[37]{},state[37]{},last[3]{};
 int index(int id,const Input&e,int g)const{
  int c=e.ctx,u=e.u,q=e.q,a=c%16,b=c%32,z=q/64,k=step(q-u),j=min(e.mode,3);
  const auto&h=prev[0];const auto&x=latest[g][0];const auto&l=latest[g][1];
  const auto&f=(g==lastdir?different:h);
  auto band=[](int a){return clamp(a,0,7);};
  if(id<22){
   switch(id){
    case 0:return 0;case 1:return c%256;case 2:return q/4;
    case 3:return (u/64)*8+z;case 4:return (u/64)*8+k;case 5:return (u/32)*8+k;
    case 6:return b*8+z;case 7:return b*8+k;case 8:return a*16+(u/128)*4+k/2;
    case 9:return (c%64)*4+q/128;case 10:return (u/16)*8+z;case 11:return (x.c%32)*8+x.bias();
    case 12:return (x.c%128)*2+x.y;case 13:return a*8+x.bias();case 14:return (l.c%128)*2+l.y;
    case 15:return clan[g]*8+z;case 16:return a*16+clan[g];
    case 17:return band((trend[g]+2048)/512)*8+z;
    case 18:return 64*(x.c==c)+x.bias()*8+z;case 19:return x.role*4+2*x.y+l.y;
    case 20:return b*8+4*(x.c==c)+2*x.y+l.y;
    default:return (u/128)*32+4*band((trend[g]+1024)/256)+k/2;
   }
  }
  if(id<54){
   const auto &s=prev[(id-22)/8];
   switch((id-22)%8){
    case 0:return s.c%256;case 1:return s.role*4+q/128;case 2:return (s.c%128)*2+s.y;
    case 3:return (s.c%64)*4+2*s.y+u/256;case 4:return 8*a+s.bias();
    case 5:return (s.c%32)*8+s.bias();case 6:return 32*(s.q/64)+16*s.y+k*2+q/256;
    default:return (s.role%32)*8+s.bias();
   }
  }
  if(id<76){
   const auto&t=prev[1];
   switch(id){
    case 54:return (h.c+2048-c)%256;case 55:return (h.c%16)*16+a;
    case 56:return (t.c%16)*16+h.c%16;case 57:return (h.c%8)*32+a*2+h.y;
    case 58:return 16*a+bits%16;case 59:return (q/32)*16+bits%16;
    case 60:return k*16+bits%16;case 61:return (h.role%32)*8+bits%8;
    case 62:return (t.c%64)*4+bits%4;case 63:return min(count,7)*8+min(ones,7);
    case 64:return 64*(q/128)+8*min(7,count)+min(7,ones);
    case 65:return bits;case 66:return min(7,count)*32+b%8*4+bits%4;
    case 67:return 8*h.bias()+t.bias();case 68:return 4*miss+k/2;
    case 69:return band((score+2048)/512)*32+z*4+k/2;
    case 70:return 16*band((score+2048)/512)+a;
    case 71:return (f.c%128)*2+f.y;case 72:return (f.role%32)*8+f.bias();case 73:return 8*b+f.bias();
    case 74:return (f.role%32)*8+4*f.y+age(tick-f.time);
    default:return h.role*4+k/2;
   }
  }
  if(id<121){
   int i=(id-76)/5;const auto &w=latest[i][0];
   int u0=age(tick-w.time),r=w.time<0?0:u0+1;
   switch((id-76)%5){
    case 0:return 4*(w.c%64)+u0;case 1:return w.time<0?0:1+(w.c%31)*8+4*w.y+u0;
    case 2:return (r*8+w.bias())*4+q/128;
    case 3:return (r*8+band((trend[i]+1024)/256))*4+k/2;
    default:return (r*5+w.mark())*8+w.bias();
   }
  }
  if(id<139){
   int p=min(3,e.plane),o=min(3,e.skip),n=min(15,e.lw+e.lh);
   switch(id){
    case 121:return 64*j+16*o+4*p+z/2;
    case 122:return 16*n+min(3,e.depth)*4+(e.lw>=e.lh)+(e.lw>e.lh);
    case 123:return 32*(n/2)+4*z+j;case 124:return 16*(e.phase%16)+4*o+j;
    case 125:return 16*a+4*o+j;case 126:return (e.phase%16)*16+2*k+u/256;
    case 127:return (q/16)*8+(e.lw+e.lh)%8;
    case 128:return 8*band((rate+256)/64)+k;
    case 129:return 16*a+clamp((rate+256)/32,0,15);
    case 130:return 32*band((score+1024)/256)+8*clamp((rate+256)/128,0,3)+k;
    case 131:return a*16+clan[g];case 132:return min(count,7)*32+min(ones,3)*8+z;
    case 133:return 64*p+bits%64;case 134:return 64*o+bits%64;
    case 135:return 16*(e.phase%16)+bits%16;case 136:return (h.c%32)*8+prev[1].c%8;
    case 137:return (h.c%32)*8+f.c%8;default:return tick<2?0:1+(prev[1].role%31)*8+h.bias();
   }
  }
  if(id<148){
   int i=(id-139)/3;const auto&w=before[i];
   switch((id-139)%3){
    case 0:return (w.c%128)*2+w.y;
    case 1:return (w.role%32)*8+last[i];
    default:return (w.role%32)*8+w.bias();
   }
  }
  if(id<220){
   int i=(id-148)/8;const auto&w=latest[i][0];int t=tick-w.time,d=w.time<0?0:recent(min(t,300),false);
   switch((id-148)%8){
    case 0:return d*32+8*(clan[i]%4)+k;
    case 1:return d*32+4*(w.time<0?0:1+w.role%7)+clan[i]%4;
    case 2:return d*32+4*min(7,pos[i])+min(3,tot[i]);
    case 3:return d*32+4*band((delta[i]+128)/32)+z/2;
    case 4:return 16*a+4*(clan[i]%4)+age(t);
    case 5:return 8*(w.c%32)+clan[i]%8;
    case 6:return 16*clan[i]+min(3,pos[i])*4+min(3,e.plane);
    default:return 16*clan[i]+2*band((trend[i]+1024)/256)+(gap[i]>1);
   }
  }
  int i=(id-220)/3;const auto&w=slot[i];int d=w.time<0?0:recent(min(300,tick-w.time),true);
  switch((id-220)%3){
   case 0:return d*32+8*(tag[i]%4)+(w.time<0?0:1+w.c%7);
   case 1:return d*32+4*w.bias()+k/2;
   default:return d*32+4*band((state[i]+1024)/256)+z/2;
  }
 }
 int lastdir=-1;
 void commit(const Input&e,int g,int y){
  int t=e.role,v=y*1024-2*e.q-1,d=y?e.q-e.u:e.u-e.q;
  Message now{t,e.ctx,y,e.q,e.u,tick};
  if(prev[0].role!=t){
   if(tick){before[2]=before[1];before[1]=before[0];before[0]=prev[0];last[2]=last[1];last[1]=last[0];last[0]=min(count,7);}
   count=0;ones=0;
  }
  if(g!=lastdir){
   different=prev[0];pos[g]=0;tot[g]=0;
   int a=tick-latest[g][0].time;gap[g]=(a>2)+(a>8)+(a>32);
  }
  lastdir=g;pos[g]=min(31,pos[g]+1);tot[g]=min(31,tot[g]+y);
  slot[t]=now;tag[t]=(2*tag[t]+y)%8;
  state[t]=clamp(state[t]*3/4+v,-4095,4095);
  delta[g]=clamp(delta[g]*3/4+d,-2047,2047);rate=clamp(rate*7/8+d,-2047,2047);
  count=min(15,count+1);ones=min(15,ones+y);
  for(int i=3;i;i--)prev[i]=prev[i-1];
  prev[0]=now;latest[g][1]=latest[g][0];latest[g][0]=now;
  bits=(bits*2+y)%256;
  trend[g]=clamp(trend[g]*3/4+v,-4095,4095);score=clamp(score*7/8+v,-8191,8191);
  clan[g]=(2*clan[g]+y)%16;miss=(miss*2+(now.err()>=256))%64;++tick;
 }
};

struct Address{
 int index,scale,sign;
};
struct Slot{
 int kind,exp,base,n;
 Address at(const Input&e,const History&h)const{
  const int sub=e.ctx,area=min(7,(e.lw+e.lh)/2),s=step(e.q-e.u),q=e.q/64,mode=e.mode%4,flag=e.skip%3;
  int i=0,side=1;
  switch(kind){
   case 0:i=sub;break;case 1:break;case 2:i=area;break;case 3:i=mode;break;
   case 4:i=s;break;case 5:i=q;break;case 6:case 16:side=e.q<256?-1:1;break;
   case 7:case 18:side=(e.q>e.u)-(e.q<e.u);break;
   case 8:i=h.prev[0].role%16;break;case 9:i=h.prev[0].bias();break;case 10:i=h.bits%8;break;
   case 11:i=e.phase%16;break;case 12:i=clamp(e.lw-e.lh+2,0,4);break;case 13:i=area;break;
   case 14:case 19:i=flag;break;case 15:case 17:break;
   case 20:i=area*2+(e.q>=256);break;case 21:i=min(3,e.mode)*4+area/2;break;
   case 22:i=e.u/64;break;case 23:i=min(3,e.plane)*4+s/2;break;
   case 24:i=area*3+flag;break;case 25:i=sub%4*4+s/2;break;
   case 26:i=(e.lw>e.lh?2:e.lw==e.lh?1:0)*4+min(3,e.depth);break;
  }
  if(i>=n)throw std::logic_error("slot range");
  return {base+i,exp,side};
 }
};
struct Query{int id;std::array<int8_t,256> weight;};
struct Read{Slot slot;int sign,amplitude;};
struct Task{vector<Query>maps;vector<Read>terms;vector<Slot>emit;};
struct Model{
 std::array<Task,37>tasks;
 std::array<uint8_t,37>owner{};
 int count=0;
 explicit Model(const std::string&path){
  std::ifstream f(path,std::ios::binary);
  auto num=[&](){int v=f.get();if(v<0)throw std::runtime_error("short file");return v;};
  for(char s:std::string("SD4A"))if(num()!=s)throw std::runtime_error("wrong model");
  int cap=num();if(cap>8)throw std::runtime_error("budget");
  for(auto&v:owner){v=num();if(v>8)throw std::runtime_error("direction");}
  std::map<std::tuple<int,int,int>,Slot>active;
  constexpr int sizes[]={1362,1,8,4,8,8,1,1,16,8,8,16,5,8,3,1,1,1,1,3,16,16,8,16,24,16,16};
  constexpr int exp0[]={3,7,11};
  for(int t=0;t<37;t++){
   Task&T=tasks[t];int n=num(),m=num();if(n>cap||m>16)throw std::runtime_error("length");
   for(int i=0;i<n;i++){
    Query q;q.id=num();q.id+=256*num();if(q.id>=331)throw std::runtime_error("address map");
    for(int b=0;b<256;b+=4){
     int word=num();word+=num()*256;word+=num()*65536;
     for(int k=0;k<4;k++){int v=word&63;word>>=6;q.weight[b+k]=int8_t(v>=32?v-64:v);}
    }
    T.maps.push_back(q);
   }
   for(int i=0;i<m;i++){
    int k=num(),w=num(),ex=0,j=0,sender=t;
    if(k>=207||w>=32||(w%16)>9)throw std::runtime_error("projection");
    if(k<99){
     int h=k/3;ex=exp0[k%3];
     if(h<15){j=h;sender=h==0?-1:h>=13?owner[t]:t;}
     else if(h<24){j=15;sender=h-15;}
     else{j=16;sender=h-24;}
    }else if(k<173){j=17;sender=(k-99)/2;ex=exp0[(k-99)%2];}
    else if(k<191){j=18;sender=(k-173)/2;ex=exp0[(k-173)%2];}
    else{j=19+(k-191)/2;ex=exp0[1+(k-191)%2];}
    const auto key=std::make_tuple(j,ex,sender);
    if(!active.count(key)){
     Slot a{j,ex,count,sizes[j]};count+=a.n;active[key]=a;
     for(int w0=0;w0<37;w0++)if(j==0||((j>=13&&j<=16)||j==18?owner[w0]==sender:w0==sender))tasks[w0].emit.push_back(a);
    }
    T.terms.push_back({active.at(key),w>=16?-1:1,w%16});
   }
  }
  if(f.peek()!=std::char_traits<char>::eof())throw std::runtime_error("unexpected suffix");
 }
};
struct DecoderState{
 History common;
 vector<int32_t>state;
 explicit DecoderState(const Model&m):state(m.count){}
 void reset(){std::fill(state.begin(),state.end(),0);common=History{};}
 template<class Odds> Output predict(const Model&m,const Input&e,const Odds&mapping)const{
  const Task&t=m.tasks.at(e.role);int A=0,B=0;
  for(const auto&q:t.maps)A+=q.weight.at(common.index(q.id,e,m.owner[e.role]));
  for(const auto&z:t.terms){
   auto a=z.slot.at(e,common);int v=state.at(a.index);
   // No signed left shift of negative values.
   B+=a.sign*z.sign*(v*(1<<z.amplitude));
  }
  int64_t prod=int64_t(B)*11+128;int s=prod<0?-int((-prod+255)/256):int(prod/256);
  int k=clamp(shift(9216*A+s,14),-48,48);
  return {A,B,k,mapping(e.q,k)};
 }
 void commit(const Model&m,const Input&e,int y){
  if(y!=0&&y!=1)throw std::logic_error("not binary");
  int res=1024*y-2*e.q-1;
  for(const auto&bank:m.tasks.at(e.role).emit){
   auto a=bank.at(e,common);
   auto&v=state.at(a.index);
   v=clamp(v-shift(v,a.scale)+res*a.sign,-65535,65535);
  }
  common.commit(e,m.owner[e.role],y);
 }
};
} // namespace sird4
