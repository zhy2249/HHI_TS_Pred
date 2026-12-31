#pragma once
#include "samples.hpp"
#include "SIR_D4.hpp"
using U=uint8_t;
struct Input{
 string key;int id,title,ra,n,bits;string events;
};
vector<Input> panel;
void start5(){
 init();ifstream f("meta/panel.txt"),z("work/list.txt");Input s;
 while(f>>s.key>>s.id>>s.title>>s.ra>>s.n>>s.bits){
  string name,tmp;z>>name>>tmp>>tmp>>s.events;assert(s.key==name);
  for(int i=0;i<6;i++)z>>tmp;
  assert(z);panel.push_back(s);
 }
 assert(panel.size()==64);
}
struct Regular{
 Record event;
 uint16_t row;
 int16_t move;
};
static_assert(sizeof(Regular)==20);
template<class F>
void process(const Input&s,F&obj){
 File f("work/"+s.key+".stream");
 int marker=0;
 while(!f.end()){
  int op=f.byte();
  if(op==254){obj.finish();continue;}
  if(op==255){obj.reset(marker++);continue;}
  if(!op){
   Regular r;memcpy(&r,f.next(sizeof r),sizeof r);
   obj.reg(r);continue;
  }
  assert(op>=64&&op<=96);int n=op-64;
  uint32_t v=0;memcpy(&v,f.next((n+7)/8),(n+7)/8);
  for(int i=0;i<n;i++)obj.ep((v>>(n-1-i))&1,n,i);
 }
}

