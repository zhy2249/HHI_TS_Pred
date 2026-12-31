#include "../../sir-d5/speed/build/lite.hpp"
#include "../../sir-d5/speed/lab/api.hpp"
int main(int argc,char**argv){
 if(argc!=3)abort();auto*m=loadNet(0xD5A4);Buffer buf(argv[1]);ofstream o(argv[2],ios::binary);unsigned n=0;
 for(auto[pos,end]:buf.spans){
  clearHidden(m);
  for(int i=pos;i<pos+end;i++){
   uint16_t x=precomputed(m,buf.p+i,buf.addr.start+buf.off[i]);o.write((char*)&x,2);n++;
  }
 }
 o.close();if(!o||int(n)!=buf.n)abort();
}
