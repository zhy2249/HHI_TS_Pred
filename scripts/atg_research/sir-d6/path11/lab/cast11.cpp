#include "view9.hpp"
using namespace future9;
struct Transport{
 Reduced net;int8_t move[144][16]{};
};
void convert(int index,int epoch){
 string prefix="path11/work/teacher/C16_"+to_string(index)+"_"+to_string(epoch);
 ifstream f(prefix+".bin",ios::binary);assert(f);
 Model m(2);for(auto&v:m.x)f.read((char*)&v,sizeof(Vec));
 Vec term[96];for(auto&v:term)f.read((char*)&v,sizeof(Vec));
 Vec cells[256];for(auto&v:cells)f.read((char*)&v,sizeof(Vec));
 Vec coeff[144];for(auto&v:coeff)f.read((char*)&v,sizeof(Vec));assert(f&&f.peek()==EOF);
 for(int j=baseRead;j<baseWrite;j++)for(float&v:m.x[j].z)v*=1.f/.75f;
 IntModel q;q.make(m,8,4,true);BitBank<false> u;u.pack(q);
 Transport out{};auto&b=out.net;
 memcpy(b.exp,u.exp,sizeof b.exp);
 memcpy(b.terms,u.terms,baseWrite*16);
 b.lift.make(cells);
 for(int t=0;t<48;t++)for(int j=0;j<8;j++)for(int k=0;k<16;k++){
  float p=float(2*(j/2)+1)/8,lam=1.f-term[t].z[k]-term[48+t].z[k]*(float(j%2)-p);
  pairValue(b.code,(8*t+j)*16+k,clamp(int(lround(4*lam)),-5,10)+5);
 }
 for(int t=0;t<144;t++)for(int j=0;j<16;j++)out.move[t][j]=int8_t(clamp(lround(128.f*coeff[t].z[j]),-96L,96L));
 int h=0;
 for(int k=0;k<Events;k++)for(int y=0;y<2;y++){
  if(y&&discard(k))continue;
  int idx=code6(k,y);assert(idx==h++);
  memcpy(b.alpha+8*idx,u.alpha+8*(2*k+y),8);
  memcpy(b.terms+16*(baseWrite+idx),u.terms+16*(baseWrite+2*k+y),16);
 }
 assert(h==Keep);
 p5::save5(prefix+".int",&out,sizeof out);
 if(false){
  Reduced z{};z.load("path6/work",0);int dif=0;
  for(size_t i=0;i<sizeof(z);i++)dif+=((U*)&z)[i]!=((U*)&out)[i];
  cout<<"old table diff "<<dif<<'\n';
 }
}
int main(int argc,char**argv){
 assert(argc==4);for(int t=atoi(argv[1]);t<atoi(argv[2]);t++)convert(t,atoi(argv[3]));
}
