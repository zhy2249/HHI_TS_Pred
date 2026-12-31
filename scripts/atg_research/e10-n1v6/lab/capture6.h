#include <cstdio>
namespace e10 {
static void v5Record(const State &s,unsigned c,unsigned raw,unsigned y,const BinProbModel_Std&){
 if(c>=25)return;
 static FILE *fp=std::fopen("area.dat","wb");
 const uint16_t *t=s.texture9;
 uint16_t v[]={uint16_t(c),uint16_t(raw),uint16_t(y),uint16_t(s.a.lw+s.a.lh-1),t[89],t[90],t[91],t[92],t[93]};
 if(!fp||std::fwrite(v,sizeof v,1,fp)!=1)std::abort();
}
}
