#include "hooks.h"
#include <fstream>
#include <string>
#include <stdexcept>
#include <vector>
#include <cmath>
namespace mixlab {
using namespace std;
struct Raw {unsigned v,lps;};
#include "writer.inc"
Trial t;
Out src,coded;
unsigned index=0;
FILE *statFile=nullptr;
bool trace=false;
void begin() {
  if(!index) {
    trace=getenv("MX_DUMP")!=nullptr;
    if(trace){statFile=fopen("trace.dat","wb");if(!statFile)abort();}
  }
  src=Out{}; coded=Out{};
}
void end() {
 src.finish();coded.finish();
 store(to_string(index)+".rbsp",src.buf);
 store("alt/"+to_string(index)+".rbsp",coded.buf);
 ++index;
}
void ep(unsigned value,unsigned length){
 for(int i=int(length)-1;i>=0;--i){int x=(value>>i)&1;src.bypass(x);coded.bypass(x);}
}
void observe(unsigned raw,unsigned q,unsigned bin,unsigned ctx,const uint16_t* info) {
 src.regular(int(bin),raw,nullptr);coded.regular(int(bin),q,nullptr);
 if(!trace||!t.n)return;
 t.raw=uint16_t(raw);t.predicted=uint16_t(q);t.y=uint8_t(bin);t.g=uint8_t(e10::families[ctx]);t.ctx=uint16_t(ctx);
 if(info){
   t.flag[0]=uint8_t(info[12]);
   for(int i=1;i<8;i++)t.flag[i]=uint8_t(info[i+24]);
 }
 if(fwrite(&t,1,offsetof(Trial,code)+t.n,statFile)!=offsetof(Trial,code)+t.n)abort();
}
}
