#pragma once
#include "law21.hpp"
#include "joined24.hpp"
#include <omp.h>
namespace span25{
using namespace try21;
using Teacher=joined24::Engine<18>;
static inline int roleID(const Event&e,const Side&s){return e.role==37?37+epkind(s.line):e.role;}
static inline int coarse(int r){
 if(r==31||(r>=13&&r<=16))return 0;
 if(r==37||r==38)return 1;
 if(r>=39&&r<=41)return 2;
 if(r>38)return 3;
 if(r==10||r==11||r==12)return 4;
 if(r<4)return 5;
 return 6;
}
static inline int number(int r){return r==31||r>=13&&r<=16?0:r+1;}
struct Full:Teacher{
 const int16_t*ptr=nullptr;size_t j=0;
 void init(const Source&d){load18("path24/work/Joint24.bin",".");ptr=d.signedSum.data();}
 int query(const Event&e,const Side&s){
  secondary=ptr[j++];return Teacher::query(e,s);
 }
};
inline void store25(string file,string text){
 p5::save5("path25/tables/"+file+".csv",text.data(),text.size());
}
inline int backoff(const Event&e){return e.role==37?512:e.r;}
inline int raw25(const Event&e){return e.role==37?512:e.u;}
}
