from nine import *
import struct
def emit():
 buf=(work8/'directions.bin').read_bytes()
 rows=by([v for v in tab8('projections')if v['id']=='17'],lambda v:int(v['role']))
 compact=(work8/'Proj4.dat').read_bytes()
 assert sha(work8/'Proj4.dat')=='cb1005a244dc10927c9ee0c6b62852d5ad84101ec4d5e94a6cb34eb235cd019a'
 chk=0
 for x in compact:chk=(chk*65599+x)%2**64
 code=['''#pragma once
#include "compact8.hpp"
namespace sparse9 {
using namespace path8;
struct Direct{
 int16_t v[2048]{};
 uint16_t where[6]{};int8_t scale[6]{};
 int delta=0,mass=0,shift=0,used=0;
 void load(const string&root,uint64_t check=0){
  Coding8<true> reference;reference.load(root,check?check:'''+str(chk)+'''ULL);
 }
 void reset(){fill_n(v,2048,0);delta=mass=shift=used=0;}
 template<int N>static inline int rnd9(int x){static_assert((-1>>1)==-1);return (x+(1<<(N-1))-(x<0))>>N;}
 template<int Pos,int W>inline int cell(int c,int a){
  where[Pos]=uint16_t(c);scale[Pos]=int8_t(a);
  return W*rnd9<4>(rnd9<5>(v[c])*a);
 }
 int read(const Atom&a,const Event&e,const Side&,int t,bool rep,int,int){
  if(rep)return shift;
  int g=target(a,t,true);delta=mass=0;int w=0;
  switch(g){''']
 for t,rr in rows.items():
  code.append(f'   case {t}: used={len(rr)};')
  for j,r in enumerate(rr):
   k,l,w,b=map(int,(r['key'],r['layout'],r['weight'],r['offset']))
   addr=str(b);amp='16'
   if l<6:addr+=f'+compact(get8(a,{k},e),{l})'
   else:
    z1,z2,m,p,q0,q1,q2,q3=struct.unpack_from('<4B4b',buf,8*(8*t+k-22))
    bit=f'((get8(a,{z1},e)>>{m})&1)'
    if k<26:amp=f'({q0}+16*{bit})'
    else:
     idx=f'({bit}*2+((get8(a,{z2},e)>>{p})&1))'
     amp=f'sig<{q0},{q1},{q2},{q3}>({idx})'
   code.append(f'    w+=cell<{j},{w}>({addr},{amp});')
  code.append('    break;')
 code.append('''   default:used=0;break;
  }
  return shift=clamp(rnd9<8>(w),-24,24);
 }
 template<int A,int B,int C,int D>static inline int sig(int i){
  constexpr int8_t v[4]={A,B,C,D};return v[i];
 }
 inline void write(int,int r,int y,bool live){
  if(!used)return;
  int p=r==512?512:2*r+1;
  delta+=1024*y-p;mass+=p*(1024-p);
  if(live)return;
  int x=delta+rnd9<18>(11*mass*shift);
  for(int j=0;j<used;j++){
   auto&b=v[where[j]];
   b=int16_t(clamp(int(b)+rnd9<2>(rnd9<4>(x*scale[j]))-rnd9<9>(b),-32767,32767));
  }
 }
};
}''')
 put(lab9/'sparse9.hpp','\n'.join(code)+'\n')
 s=(lab9/'integer9.hpp').read_text().replace('namespace edge7{','namespace edge7{').replace('#include "compact8.hpp"','#include "sparse9.hpp"')
 s=s.replace('template<bool Tiny,bool Pair,bool Large=true>struct Host9','template<bool Tiny,bool Pair,bool Large=true>struct Flat9').replace('path8::Coding8<Large> filter;','sparse9::Direct filter;')
 # Only instantiate the two ordinary, byte-wide write codes in this deployment.
 put(lab9/'flat9.hpp',s.replace('struct Slot9','struct DirectSlot9').replace('Slot9 hist','DirectSlot9 hist').replace('ForecastData','PackedWeights').replace('Predictor9','DirectEngine'))
if __name__=='__main__':emit()
