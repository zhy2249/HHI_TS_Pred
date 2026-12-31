#pragma once
#include <cstdint>
namespace nx {
constexpr int D=62;
struct Input {
 unsigned task=0,mask=0;
 uint8_t x[D]{};
 unsigned available=0,family=0,kind=0;
 unsigned pos=0,prefix=0,previous=0,flags=0,steps=0;
 unsigned w=0,h=0,plane=0,mx=0,my=0;
 unsigned gt=0,num=0,high=0,total=0,lastLevel=0;
 int error[4]{};
 uint8_t pair[2]{};
 uint8_t cb[3]{};
 void reset(unsigned code){*this=Input{};task=code/100;mask=code%100;}
 bool on(unsigned g)const{return task==9||task==g;}
 bool need(unsigned g,unsigned b)const{return on(g)&&(mask&b);}
 void init(unsigned g){family=g;available=0;steps=previous=flags=0;}
 void tu(){cb[0]=cb[1]=cb[2]=0;}
 void level(){
   init(5);num=high=total=lastLevel=0;
   for(int &c:error)c=0;
 }
};
unsigned predict(Input&,unsigned,unsigned,unsigned,unsigned);
void finish(Input&,unsigned,unsigned,unsigned);
}
