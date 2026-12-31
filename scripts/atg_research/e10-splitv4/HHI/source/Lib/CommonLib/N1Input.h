#pragma once
#include <cstdint>
namespace n1 {
constexpr int D=224;
constexpr bool valid(unsigned id){
 switch(id){
 case 100:
 case 101:
 case 102:
 case 103:
 case 104:
 case 105:
 case 106:
 case 107:
 case 110:
 case 111:
 case 112:
 case 113:
 case 114:
 case 115:
 case 116:
 case 117:
 case 120:
 case 121:
 case 122:
 case 123:
 case 124:
 case 125:
 case 126:
 case 127:
 case 130:
 case 137:
 case 140:
 case 147:
 case 200:
 case 201:
 case 202:
 case 203:
 case 204:
 case 205:
 case 206:
 case 207:
 case 210:
 case 211:
 case 212:
 case 213:
 case 214:
 case 215:
 case 216:
 case 217:
 case 220:
 case 221:
 case 222:
 case 223:
 case 224:
 case 225:
 case 226:
 case 227:
 case 230:
 case 237:
 case 240:
 case 247:
 case 300:
 case 301:
 case 302:
 case 303:
 case 304:
 case 305:
 case 306:
 case 307:
 case 310:
 case 317:
 case 320:
 case 321:
 case 322:
 case 323:
 case 324:
 case 325:
 case 326:
 case 327:
 case 330:
 case 337:
 case 340:
 case 347:
 case 407:
 case 410:
 case 417:
 case 420:
 case 427:
 case 430:
 case 437:
 case 440:
 case 447:
 case 507:
 case 510:
 case 517:
 case 520:
 case 527:
 case 530:
 case 537:
 case 540:
 case 547:
 case 610:
 case 620:
 case 630:
 case 640:
  return true;
 default:return false;
 }
}
static_assert(!JVET_BJUT_ATG_N1||valid(JVET_BJUT_ATG_N1),"Unsupported N1-V4 mode");
constexpr unsigned sources(unsigned code){
 const unsigned b=code/10%10;
 return !b?0:(b<3?31:b==3?11:3);
}
struct Input {mutable uint8_t x[D]; unsigned mode; unsigned active;unsigned experiment;};
unsigned predict(const Input&,unsigned,unsigned);
#ifdef N1_CAPTURE
void record(const Input&,unsigned,unsigned,unsigned);
#endif
void additional(const Input&,unsigned,unsigned,uint64_t,int,int,int,int);
}
