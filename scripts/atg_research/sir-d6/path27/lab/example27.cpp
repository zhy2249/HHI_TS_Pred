#include "schedule25.hpp"
#include "joined27.hpp"
namespace check27{
using namespace span25;
struct Demo:joined27::Engine<16,3>{
 size_t i=0;int r=0;const int16_t*sign;
 string result;
 int query(const Event&e,const Side&s){secondary=sign[i++];return r=joined27::Engine<16,3>::query(e,s);}
 void commit(int y){
  if(!result.empty()||writing||role>=13||word.id<25||word.id>=168||!y||i<40){joined27::Engine<16,3>::commit(y);return;}
  auto old=state;
  int id=word.id,index=token&511;
  int tag=net.records[index].tag;int flag=word.group;int b=2*flag+y;
  int prob=unit24::memory(raw,amount),drive=clamp(addr14::rd(355*(amount+4*stage),9),-128,128);
  auto pos=request.bank;auto&record0=net.records[index];
  uint64_t rawcodes=0;memcpy(&rawcodes,record0.read,6);
  int16_t vec[16];memcpy(vec,&feed,32);
  joined27::Engine<16,3>::commit(y);
  ostringstream row;
  for(int l=0;l<16;l++){
   int symbol=nibble(record0.update,l),r3=int(rawcodes>>(3*l))&7;
   auto&cmd=net.prog[pos];
   int m0=int8_t(cmd[0][0][symbol]),a0=cmd[0][1][symbol];
   int m1=int8_t(cmd[1][0][symbol]),a1=cmd[1][1][symbol];
   int k=clamp(64*int(net.code[flag][l][0])+(64+64*y-prob)*net.code[flag][l][1],-32768,32767);
   int adj=(clamp(int(vec[l]),-6000,6000)*int(int16_t(k*4))*4+16384)>>15;
   auto tap=[&](int v){return int(nibble(net.matrix[v][b],l))-8;};
   int target=clamp(8*m1-adj+2*drive*tap(0)+((secondary*tap(1)+1)>>1)+64*tap(2),-16128,16128);
   int h1=target+((a1*(int(old.h[l])-target)+128)>>8);
   assert(h1==state.h[l]);
   row<<i-1<<','<<id<<','<<flag<<','<<int(net.address[id])<<','<<index<<','<<pos<<','<<l<<','<<r3<<','<<int(net.levels.v[pos][r3])<<','<<(tag&7)<<','<<symbol<<','<<m0<<','<<a0<<','<<m1<<','<<a1<<','<<old.h[l]<<','<<target<<','<<h1<<','<<raw<<','<<r<<','<<y<<','<<drive<<','<<adj<<','<<tap(0)<<','<<tap(1)<<','<<tap(2)<<','<<secondary<<'\n';
  }
  result=row.str();
 }
};
}
int main(){
 using namespace check27;
 setup();auto f=files("select");auto p=find_if(f.begin(),f.end(),[](auto&m){return m.id==30;});assert(p!=f.end());
 Source d(*p,"select");Demo z;z.sign=d.signedSum.data();z.load18("path27/work/Cell27.bin",".");
 auto h=d.visit(z,[](auto&,const Event&,const Side&,int,int,int){});
 assert(h==5080980813698703740ULL&&!z.result.empty());
 string s="event,context,task,address,index,bank,lane,selector,read,shift,symbol,b0,a0,b1,a1,start,target,finish,raw,q,y,drive,adjust,tap0,tap1,tap2,contrast\n"+z.result;
 p5::save5("path27/tables/example.csv",s.data(),s.size());
}
