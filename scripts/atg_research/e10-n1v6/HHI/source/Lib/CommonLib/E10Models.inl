#if JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3
// An exact integer realization of the 97 x 512 frozen odds map.
// For x=2*r+1 and y=1024-x, each pair satisfies
//   q/(512-q) * y/x <= num/den < (q+1)/(511-q) * y/x
// simultaneously for all 512 target entries (upper endpoint infinite at 511).
// Largest numerator or denominator 3525. The shift fits in uint32_t.
namespace e10 {
namespace {
struct Ratio { uint16_t num, den; };
constexpr Ratio oddsRatio[97] = {
  {1,8}, {50,383}, {122,895}, {40,281}, {524,3525}, {43,277}, {148,913}, {151,892},
  {67,379}, {187,1013}, {139,721}, {61,303}, {366,1741}, {137,624}, {58,253}, {79,330},
  {1,4}, {59,226}, {214,785}, {80,281}, {11,37}, {86,277}, {225,694}, {410,1211},
  {64,181}, {223,604}, {187,485}, {31,77}, {325,773}, {245,558}, {105,229}, {79,165},
  {1,2}, {401,768}, {247,453}, {160,281}, {22,37}, {95,153}, {83,128}, {216,319},
  {169,239}, {223,302}, {155,201}, {215,267}, {37,44}, {245,279}, {221,241}, {384,401},
  {1,1}, {401,384}, {241,221}, {279,245}, {44,37}, {267,215}, {201,155}, {302,223},
  {239,169}, {319,216}, {128,83}, {153,95}, {37,22}, {281,160}, {453,247}, {768,401},
  {2,1}, {165,79}, {229,105}, {558,245}, {773,325}, {77,31}, {485,187}, {604,223},
  {181,64}, {1211,410}, {694,225}, {277,86}, {37,11}, {281,80}, {785,214}, {226,59},
  {4,1}, {330,79}, {253,58}, {624,137}, {1741,366}, {303,61}, {721,139}, {1013,187},
  {379,67}, {892,151}, {913,148}, {277,43}, {3525,524}, {281,40}, {895,122}, {383,50},
  {8,1},
};
inline unsigned oddsRow(unsigned raw, int state)
{
  if (state == 48) return raw;
  const auto &p = oddsRatio[state];
  const uint32_t x = (2 * raw + 1) * p.num;
  const uint32_t y = (1023 - 2 * raw) * p.den;
  return (x << 9) / (x + y);
}
}
} // namespace e10
#endif

// N1-V6. Tables are constant. Comparisons are independent of score order.
namespace e10 {
const unsigned n1Identity=0xbc23u;
const char *const revision="V6-35-SFRTH_4";
namespace {
alignas(64) constexpr uint8_t v5table[][32] = {
  {217,102,200,84,197,83,164,48,234,103,202,119,183,199,183,100,168,101,248,100,166,98,244,112,233,118,250,135,214,212,245,210},
  {248,212,180,148,216,146,134,112,254,248,233,228,251,150,152,113,247,178,149,64,165,16,65,16,251,211,151,208,168,82,116,112},
  {120,74,152,53,204,190,252,202,137,115,191,145,159,63,255,220,36,53,20,0,121,89,152,70,155,58,87,52,239,142,206,122},
  {87,137,71,80,91,207,23,255,171,202,171,217,173,255,123,255,36,87,50,160,6,173,0,239,137,237,135,218,122,239,54,222},
  {152,136,151,134,219,184,193,144,171,133,197,130,236,169,243,195,136,135,135,118,151,134,97,80,152,100,100,81,202,135,165,116},
  {236,152,185,136,154,136,184,136,249,152,168,136,188,136,132,135,187,120,118,87,101,23,49,119,167,104,133,55,206,104,144,86},
  {38,6,54,6,21,72,50,55,150,104,132,102,130,86,160,35,96,119,101,102,102,203,102,119,118,186,200,255,100,249,117,151},
  {120,191,99,168,70,151,100,164,138,140,134,187,119,167,152,184,86,159,0,83,51,132,1,65,172,207,119,205,117,182,52,134},
  {83,101,51,85,70,38,52,85,138,88,248,36,104,170,68,83,3,103,3,118,72,105,5,103,106,56,139,7,122,184,120,86},
  {56,103,236,151,104,136,236,251,74,88,153,230,72,70,168,200,71,195,101,83,35,84,48,50,188,103,64,51,152,100,50,114},
  {80,83,99,136,102,135,118,151,32,100,83,117,69,86,86,119,113,198,130,215,134,167,196,248,48,102,96,134,84,118,134,167},
  {56,44,9,12,184,251,105,107,73,122,25,10,137,169,154,184,230,245,131,50,203,255,252,255,119,153,152,184,137,172,204,255},
  {153,121,116,168,154,155,185,169,58,41,115,168,9,118,57,106,221,203,170,137,255,137,251,217,154,185,104,120,167,218,135,152},
  {171,41,124,106,122,22,155,41,121,152,122,154,166,70,154,89,123,136,106,137,56,5,120,72,185,217,169,154,68,71,72,185},
  {121,80,115,120,139,36,229,183,143,83,102,71,166,5,48,7,143,125,137,126,173,37,246,117,143,122,120,127,185,168,98,99},
  {166,152,153,98,136,86,138,72,200,168,168,96,170,186,175,201,235,155,150,71,214,171,89,155,250,138,208,0,186,157,252,68},
  {90,72,86,87,87,70,85,85,35,158,85,100,55,72,85,99,76,21,86,117,142,9,86,82,158,108,102,86,174,75,102,81},
  {132,118,167,135,118,103,169,120,30,165,28,172,50,121,88,138,167,85,185,134,118,151,186,168,31,6,76,61,29,10,107,87},
  {83,21,99,116,247,134,113,165,91,119,22,41,87,21,35,36,99,83,165,3,246,229,162,52,105,70,120,72,136,5,101,85},
  {217,235,104,191,221,128,86,81,151,185,2,137,118,128,21,82,35,170,16,48,112,5,0,0,138,222,194,150,95,93,178,137},
  {87,127,88,107,4,90,7,58,86,121,103,141,2,119,2,249,119,138,101,136,182,248,134,250,101,119,85,137,135,249,6,255},
  {2,247,200,162,83,224,192,160,6,250,159,188,0,248,246,208,137,233,186,166,185,246,240,240,14,223,124,137,1,171,169,157},
  {54,188,19,120,86,89,68,71,136,108,66,40,82,87,34,73,85,108,64,110,152,92,119,105,149,103,52,92,119,108,72,111},
  {220,134,206,117,219,151,137,103,152,56,168,90,57,6,122,119,170,153,152,119,118,119,119,119,148,134,131,54,120,118,120,118},
  {205,254,204,152,170,198,188,136,172,236,235,187,248,149,251,104,153,139,137,51,166,183,168,16,204,186,235,118,189,172,186,171},
  {135,185,101,132,65,51,133,117,207,139,6,108,144,39,53,71,250,255,154,255,0,72,135,137,128,186,129,174,144,0,82,138},
  {85,103,85,102,113,85,102,82,3,20,19,35,83,70,120,69,86,109,82,100,86,63,85,66,38,38,85,68,115,87,164,96},
  {99,53,126,13,164,68,76,159,113,67,155,70,32,84,200,53,168,102,124,71,87,87,201,183,82,68,137,86,1,64,248,70},
  {103,167,85,119,52,177,73,128,118,196,157,215,52,64,79,82,135,175,84,94,116,166,183,136,167,167,131,197,149,117,166,50},
  {100,34,185,115,100,69,133,152,148,150,196,153,130,119,176,133,153,103,154,118,136,121,120,137,184,133,166,105,99,122,52,121},
  {34,51,185,136,68,68,148,66,85,70,102,122,85,84,85,2,65,68,251,200,83,84,245,134,85,69,118,153,85,85,101,52},
  {185,151,209,144,12,6,86,134,186,148,246,82,138,229,198,197,143,124,129,134,189,90,135,74,121,86,155,118,73,88,139,56},
  {103,39,71,56,88,216,53,52,120,137,120,121,152,184,36,116,252,245,251,214,250,245,248,231,247,112,165,64,164,131,115,129},
  {120,187,55,70,6,151,203,122,103,152,54,38,101,117,140,93,152,223,121,102,37,255,157,155,105,155,139,139,71,138,175,191},
  {218,66,153,135,153,86,187,170,72,64,100,130,186,106,153,169,154,147,153,149,105,150,202,154,73,244,87,179,136,170,152,217},
  {86,151,103,27,134,250,139,154,86,164,87,17,70,215,118,134,70,118,102,23,102,203,153,136,86,50,119,6,72,117,133,83},
  {83,100,76,22,149,101,92,109,103,67,156,102,135,104,158,120,101,117,37,2,115,117,44,89,165,118,118,65,101,133,125,105},
  {184,142,170,153,120,116,153,153,201,187,153,152,249,165,169,153,157,187,223,179,90,188,250,207,138,168,137,144,71,153,172,155},
  {1,106,86,5,0,39,167,5,3,222,104,172,0,151,121,181,139,137,104,23,152,153,105,2,184,120,171,207,123,153,152,169},
  {99,19,67,35,67,116,67,131,164,99,97,65,228,244,112,98,99,3,3,3,35,83,67,19,83,116,65,53,244,212,82,52},
  {69,68,66,69,65,68,69,69,68,68,83,68,66,68,67,68,35,3,50,1,49,36,32,19,83,53,195,98,85,68,66,100},
  {154,169,74,175,171,169,4,189,112,234,167,191,0,166,4,91,106,65,144,81,206,215,137,255,6,175,13,59,84,250,120,175},
  {138,117,93,85,106,32,253,228,150,118,132,102,12,6,255,71,119,102,119,65,120,86,154,93,135,104,119,101,223,126,255,159},
  {151,168,135,134,53,86,125,143,102,119,105,184,237,237,239,252,153,185,136,136,3,86,88,139,137,101,136,152,53,90,134,138},
  {69,184,250,200,206,221,250,207,88,135,55,0,0,2,32,1,101,201,249,185,250,239,149,102,126,119,140,102,5,86,139,122},
  {71,39,137,83,134,39,55,118,9,151,106,135,8,247,102,119,239,71,207,146,175,24,150,134,71,118,219,134,58,167,133,166},
  {149,149,132,115,245,247,194,120,120,70,24,70,245,151,128,4,166,99,135,116,244,103,243,183,168,69,102,38,247,167,198,56},
  {217,101,136,122,255,172,122,22,248,87,119,139,171,53,36,0,24,135,57,125,175,220,63,152,6,118,6,202,248,131,164,33},
  {247,248,135,153,150,137,138,123,0,3,156,252,135,136,137,136,200,215,185,136,151,136,151,137,4,40,136,220,136,136,152,136},
  {223,53,116,158,127,150,136,117,71,120,148,64,214,150,134,66,15,5,103,207,255,68,96,151,100,89,164,98,231,115,64,48},
  {152,153,152,153,169,137,150,155,185,121,149,171,170,153,176,153,153,201,153,171,203,169,137,250,152,152,152,169,154,201,120,184},
  {122,140,118,119,27,122,80,119,108,122,118,136,143,124,87,121,149,84,132,96,48,114,64,114,114,102,151,116,160,67,250,119},
  {134,150,116,134,60,71,124,40,119,101,135,135,78,6,106,104,116,134,149,152,140,102,173,120,103,102,102,104,109,103,104,119},
  {151,135,54,232,55,135,167,6,147,119,96,120,105,119,139,118,151,135,87,167,103,232,151,135,117,119,117,135,118,135,133,119},
  {184,182,87,103,122,156,87,88,134,137,138,113,153,153,155,172,253,148,90,37,88,98,7,20,190,115,186,65,174,170,188,154},
  {157,144,45,102,2,101,213,133,118,102,75,85,83,102,152,86,122,196,20,73,163,133,166,228,83,119,69,85,147,118,201,104},
};
template<int step> inline int v5score(unsigned t, unsigned a){
  return step * int((v5table[t][a&31]>>((a>>5)*4))&15u);
}
}
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m) const
{
 if (g == 0) {
  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=int(raw),w=a.lw,h=a.lh,lw=a.lw0,lh=a.lh0,aw=a.aw0,ah=a.ah0;
  const uint16_t q0=uint16_t((c));
  const uint16_t q1=uint16_t((raw));
  const uint16_t q4=uint16_t(a.qt);
  const uint16_t q6=uint16_t(a.split);
  const uint16_t q7=uint16_t(a.part);
  const uint16_t q8=uint16_t(__builtin_popcount(a.legal));
  const uint16_t q11=uint16_t(a.lw0);
  const uint16_t q15=uint16_t(a.split*4+a.part);
  const uint16_t q16=uint16_t(uint16_t(p.history>>0));
  const uint16_t q17=uint16_t(q16>>1);
  const uint16_t q20=uint16_t(uint16_t(p.history>>16));
  const uint16_t q24=uint16_t(uint16_t(p.history>>32));
  const uint16_t q26=uint16_t(uint16_t(p.history>>48));
  const uint16_t q30=uint16_t((q16&1)+2*(q20&1)+4*(q24&1)+8*(q26&1));
  const uint16_t q33=uint16_t((q16?1+families[q17-1]:0));
  const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
  const uint16_t q44=uint16_t(a.bt);
  const uint16_t q47=uint16_t(a.legal);
  const uint16_t q51=uint16_t(a.ah0);
  const uint16_t q60=uint16_t(evidence.cover[0]);
  const uint16_t q61=uint16_t(evidence.cover[1]);
  const uint16_t q62=uint16_t(evidence.thin[0]);
  const uint16_t q63=uint16_t(evidence.thin[1]);
  const uint16_t q66=uint16_t(evidence.narrow[0]);
  const uint16_t q67=uint16_t(evidence.narrow[1]);
  const uint16_t q68=uint16_t(clip(w+h));
  const uint16_t q69=uint16_t(clip(16+w-h));
  const uint16_t q70=uint16_t(clip(32+w+h-2*a.depth));
  const uint16_t q72=uint16_t(clip(lw?16+w-lw:0));
  const uint16_t q73=uint16_t(clip(lh?16+h-lh:0));
  const uint16_t q74=uint16_t(clip(aw?16+w-aw:0));
  const uint16_t q75=uint16_t(clip(ah?16+h-ah:0));
  const uint16_t q76=uint16_t(clip(lw?32+w+h-lw-lh:0));
  const uint16_t q77=uint16_t(clip(aw?32+w+h-aw-ah:0));
  const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
  const uint16_t q81=uint16_t(q62+q63);
  const uint16_t q82=uint16_t(q66+q67);
  const uint16_t q83=uint16_t(q60+q61);
  const uint16_t q84=uint16_t(evidence.support[0]+evidence.support[1]);
  const uint16_t q86=uint16_t(evidence.mean[0]);
  const uint16_t q87=uint16_t(evidence.mean[1]);
  const uint16_t q88=uint16_t(evidence.strong[0]);
  const uint16_t q90=uint16_t(evidence.highest[0]);
  const uint16_t q91=uint16_t(evidence.highest[1]);
  const uint16_t q92=uint16_t(q86+q87);
  const uint16_t q93=uint16_t(std::max(q90,q91));
  const uint16_t q96=uint16_t((m.getWinSizes()));
  const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
  const uint16_t q176=uint16_t(texture9[0]);
  const uint16_t q177=uint16_t(texture9[1]);
  const uint16_t q183=uint16_t(texture9[7]);
  const uint16_t q188=uint16_t(texture9[12]);
  const uint16_t q203=uint16_t(texture9[27]);
  const uint16_t q204=uint16_t(texture9[28]);
  const uint16_t q212=uint16_t(texture9[36]);
  const uint16_t q213=uint16_t(texture9[37]);
  const uint16_t q214=uint16_t(texture9[38]);
  const uint16_t q215=uint16_t(texture9[39]);
  const uint16_t q217=uint16_t(texture9[41]);
  const uint16_t q220=uint16_t(texture9[44]);
  const uint16_t q221=uint16_t(texture9[45]);
  const uint16_t q222=uint16_t(texture9[46]);
  const uint16_t q226=uint16_t(texture9[50]);
  const uint16_t q234=uint16_t(texture9[58]);
  const uint16_t q235=uint16_t(texture9[59]);
  const uint16_t q238=uint16_t(texture9[62]);
  const uint16_t q239=uint16_t(texture9[63]);
  const uint16_t q242=uint16_t(texture9[66]);
  const uint16_t q243=uint16_t(texture9[67]);
  const uint16_t q249=uint16_t(texture9[73]);
  const uint16_t q252=uint16_t(texture9[76]);
  const uint16_t q255=uint16_t(texture9[79]);
  const uint16_t q256=uint16_t(texture9[80]);
  const uint16_t q258=uint16_t(texture9[82]);
  const uint16_t q260=uint16_t(texture9[84]);
  const uint16_t q285=uint16_t(texture9[109]);
  const uint16_t q287=uint16_t(texture9[111]);
  const uint16_t q290=uint16_t(texture9[114]);
  const uint16_t q299=uint16_t(texture9[123]);
  const uint16_t q302=uint16_t(texture9[126]);
  const uint16_t q303=uint16_t(texture9[127]);
  const uint16_t q306=uint16_t(texture9[130]);
  const uint16_t q307=uint16_t(texture9[131]);
  const uint16_t q311=uint16_t(texture9[135]);
  const uint16_t q314=uint16_t(texture9[138]);
  const uint16_t q315=uint16_t(texture9[139]);
  const uint16_t q317=uint16_t(texture9[141]);
  const uint16_t q319=uint16_t(texture9[143]);
  int d0 = -828, d1 = 0, d2 = 0, d3 = 0;
  d0 += v5score<8>(0, (unsigned(q258<=101)<<0) | (unsigned(q93<=3)<<1) | (unsigned(q302<=58)<<2) | (unsigned(q226<=217)<<3) | (unsigned(q82<=6)<<4) | (unsigned(q47<=4)<<5));
  d1 += v5score<4>(1, (unsigned(q317<=140)<<0) | (unsigned(q256<=32)<<1) | (unsigned(q70<=36)<<2) | (unsigned(q239<=4)<<3) | (unsigned(q177<=252)<<4) | (unsigned(q204<=63)<<5));
  d2 += v5score<4>(2, (unsigned(q82<=10)<<0) | (unsigned(q235<=146)<<1) | (unsigned(q81<=17)<<2) | (unsigned(q1<=238)<<3) | (unsigned(q79<=3)<<4) | (unsigned(q220<=139)<<5));
  d3 += v5score<4>(3, (unsigned(q81<=1)<<0) | (unsigned(q75<=15)<<1) | (unsigned(q307<=44)<<2) | (unsigned(q1<=371)<<3) | (unsigned(q79<=2)<<4) | (unsigned(q93<=4)<<5));
  d0 += v5score<4>(4, (unsigned(q35<=2072)<<0) | (unsigned(q317<=146)<<1) | (unsigned(q6<=3)<<2) | (unsigned(q0<=6)<<3) | (unsigned(q72<=17)<<4) | (unsigned(q203<=1)<<5));
  d1 += v5score<4>(5, (unsigned(q68<=7)<<0) | (unsigned(q242<=0)<<1) | (unsigned(q287<=413)<<2) | (unsigned(q238<=4)<<3) | (unsigned(q258<=106)<<4) | (unsigned(q96<=80)<<5));
  d2 += v5score<4>(6, (unsigned(q203<=1)<<0) | (unsigned(q72<=15)<<1) | (unsigned(q222<=134)<<2) | (unsigned(q92<=18)<<3) | (unsigned(q60<=2)<<4) | (unsigned(q8<=2)<<5));
  d3 += v5score<4>(7, (unsigned(q1<=130)<<0) | (unsigned(q93<=2)<<1) | (unsigned(q212<=19)<<2) | (unsigned(q176<=283)<<3) | (unsigned(q183<=18)<<4) | (unsigned(q44<=1)<<5));
  d0 += v5score<4>(8, (unsigned(q234<=65)<<0) | (unsigned(q75<=17)<<1) | (unsigned(q11<=5)<<2) | (unsigned(q238<=4)<<3) | (unsigned(q6<=1)<<4) | (unsigned(q303<=12)<<5));
  d1 += v5score<4>(9, (unsigned(q213<=19)<<0) | (unsigned(q215<=28)<<1) | (unsigned(q311<=32)<<2) | (unsigned(q243<=2)<<3) | (unsigned(q203<=1)<<4) | (unsigned(q299<=507)<<5));
  d2 += v5score<4>(10, (unsigned(q101<=321)<<0) | (unsigned(q51<=5)<<1) | (unsigned(q7<=0)<<2) | (unsigned(q79<=2)<<3) | (unsigned(q15<=6)<<4) | (unsigned(q0<=7)<<5));
  d3 += v5score<4>(11, (unsigned(q1<=205)<<0) | (unsigned(q4<=1)<<1) | (unsigned(q204<=66)<<2) | (unsigned(q258<=104)<<3) | (unsigned(q238<=4)<<4) | (unsigned(q203<=1)<<5));
  d0 += v5score<4>(12, (unsigned(q11<=4)<<0) | (unsigned(q68<=8)<<1) | (unsigned(q0<=1)<<2) | (unsigned(q177<=137)<<3) | (unsigned(q204<=56)<<4) | (unsigned(q315<=136)<<5));
  d1 += v5score<4>(13, (unsigned(q91<=5)<<0) | (unsigned(q176<=542)<<1) | (unsigned(q177<=322)<<2) | (unsigned(q83<=16)<<3) | (unsigned(q74<=15)<<4) | (unsigned(q75<=14)<<5));
  d2 += v5score<2>(14, (unsigned(q235<=157)<<0) | (unsigned(q70<=34)<<1) | (unsigned(q33<=17)<<2) | (unsigned(q4<=2)<<3) | (unsigned(q81<=15)<<4) | (unsigned(q16<=46)<<5));
  d3 += v5score<4>(15, (unsigned(q79<=4)<<0) | (unsigned(q8<=2)<<1) | (unsigned(q0<=1)<<2) | (unsigned(q6<=1)<<3) | (unsigned(q302<=58)<<4) | (unsigned(q307<=22)<<5));
  d0 += v5score<4>(16, (unsigned(q188<=3)<<0) | (unsigned(q203<=1)<<1) | (unsigned(q213<=20)<<2) | (unsigned(q239<=3)<<3) | (unsigned(q314<=150)<<4) | (unsigned(q217<=32)<<5));
  d1 += v5score<4>(17, (unsigned(q285<=2)<<0) | (unsigned(q74<=16)<<1) | (unsigned(q82<=14)<<2) | (unsigned(q315<=129)<<3) | (unsigned(q84<=2)<<4) | (unsigned(q204<=63)<<5));
  d2 += v5score<4>(18, (unsigned(q213<=20)<<0) | (unsigned(q306<=174)<<1) | (unsigned(q319<=32)<<2) | (unsigned(q203<=1)<<3) | (unsigned(q234<=66)<<4) | (unsigned(q307<=44)<<5));
  d3 += v5score<2>(19, (unsigned(q16<=2601)<<0) | (unsigned(q315<=142)<<1) | (unsigned(q30<=0)<<2) | (unsigned(q285<=1)<<3) | (unsigned(q213<=17)<<4) | (unsigned(q252<=10)<<5));
  d0 += v5score<4>(20, (unsigned(q83<=4)<<0) | (unsigned(q79<=2)<<1) | (unsigned(q260<=1)<<2) | (unsigned(q235<=127)<<3) | (unsigned(q252<=10)<<4) | (unsigned(q47<=4)<<5));
  d1 += v5score<2>(21, (unsigned(q8<=4)<<0) | (unsigned(q0<=7)<<1) | (unsigned(q255<=35)<<2) | (unsigned(q220<=143)<<3) | (unsigned(q86<=11)<<4) | (unsigned(q68<=10)<<5));
  d2 += v5score<4>(22, (unsigned(q203<=1)<<0) | (unsigned(q290<=155)<<1) | (unsigned(q285<=1)<<2) | (unsigned(q239<=4)<<3) | (unsigned(q235<=146)<<4) | (unsigned(q319<=33)<<5));
  d3 += v5score<8>(23, (unsigned(q76<=32)<<0) | (unsigned(q249<=10)<<1) | (unsigned(q258<=109)<<2) | (unsigned(q16<=50)<<3) | (unsigned(q69<=17)<<4) | (unsigned(q6<=3)<<5));
  d0 += v5score<4>(24, (unsigned(q221<=141)<<0) | (unsigned(q214<=21)<<1) | (unsigned(q204<=63)<<2) | (unsigned(q234<=64)<<3) | (unsigned(q226<=217)<<4) | (unsigned(q93<=2)<<5));
  d1 += v5score<2>(25, (unsigned(q82<=6)<<0) | (unsigned(q243<=0)<<1) | (unsigned(q311<=32)<<2) | (unsigned(q8<=2)<<3) | (unsigned(q302<=58)<<4) | (unsigned(q1<=205)<<5));
  d2 += v5score<4>(26, (unsigned(q77<=32)<<0) | (unsigned(q24<=30)<<1) | (unsigned(q88<=1)<<2) | (unsigned(q73<=15)<<3) | (unsigned(q60<=7)<<4) | (unsigned(q69<=16)<<5));
  d3 += v5score<4>(27, (unsigned(q79<=5)<<0) | (unsigned(q204<=60)<<1) | (unsigned(q176<=283)<<2) | (unsigned(q33<=17)<<3) | (unsigned(q11<=4)<<4) | (unsigned(q252<=10)<<5));
  d0 += v5score<2>(28, (unsigned(q15<=6)<<0) | (unsigned(q93<=2)<<1) | (unsigned(q74<=15)<<2) | (unsigned(q82<=6)<<3) | (unsigned(q35<=2072)<<4) | (unsigned(q83<=16)<<5));
  d1 += v5score<4>(29, (unsigned(q81<=17)<<0) | (unsigned(q1<=130)<<1) | (unsigned(q242<=0)<<2) | (unsigned(q6<=1)<<3) | (unsigned(q258<=101)<<4) | (unsigned(q204<=66)<<5));
  const int sum = (d0+d1)+(d2+d3);
  return oddsRow(raw, std::clamp(sum + 194, 0, 384) >> 2);
 }
  {
  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=int(raw),w=a.lw,h=a.lh,lw=a.lw0,lh=a.lh0,aw=a.aw0,ah=a.ah0;
  const uint16_t q0=uint16_t((c));
  const uint16_t q1=uint16_t((raw));
  const uint16_t q3=uint16_t(a.channel);
  const uint16_t q4=uint16_t(a.qt);
  const uint16_t q6=uint16_t(a.split);
  const uint16_t q8=uint16_t(__builtin_popcount(a.legal));
  const uint16_t q11=uint16_t(a.lw0);
  const uint16_t q14=uint16_t(a.left+16*a.above);
  const uint16_t q15=uint16_t(a.split*4+a.part);
  const uint16_t q16=uint16_t(uint16_t(p.history>>0));
  const uint16_t q17=uint16_t(q16>>1);
  const uint16_t q20=uint16_t(uint16_t(p.history>>16));
  const uint16_t q21=uint16_t(q20>>1);
  const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
  const uint16_t q24=uint16_t(uint16_t(p.history>>32));
  const uint16_t q25=uint16_t(q24>>1);
  const uint16_t q26=uint16_t(uint16_t(p.history>>48));
  const uint16_t q31=uint16_t((q16?1+2*(q17==c+1)+(q16&1):0));
  const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
  const uint16_t q39=uint16_t(clip(2048+int(q21)-1-int(c)));
  const uint16_t q40=uint16_t(a.lw);
  const uint16_t q41=uint16_t(a.lh);
  const uint16_t q42=uint16_t(a.depth);
  const uint16_t q47=uint16_t(a.legal);
  const uint16_t q54=uint16_t(evidence.pieces[0]);
  const uint16_t q55=uint16_t(evidence.pieces[1]);
  const uint16_t q60=uint16_t(evidence.cover[0]);
  const uint16_t q61=uint16_t(evidence.cover[1]);
  const uint16_t q62=uint16_t(evidence.thin[0]);
  const uint16_t q63=uint16_t(evidence.thin[1]);
  const uint16_t q66=uint16_t(evidence.narrow[0]);
  const uint16_t q68=uint16_t(clip(w+h));
  const uint16_t q69=uint16_t(clip(16+w-h));
  const uint16_t q71=uint16_t(clip(16+lw-lh));
  const uint16_t q72=uint16_t(clip(lw?16+w-lw:0));
  const uint16_t q73=uint16_t(clip(lh?16+h-lh:0));
  const uint16_t q77=uint16_t(clip(aw?32+w+h-aw-ah:0));
  const uint16_t q78=uint16_t(clip(evidence.pieces[0]+evidence.pieces[1]));
  const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
  const uint16_t q80=uint16_t(a.lw0+a.lh0+a.aw0+a.ah0);
  const uint16_t q81=uint16_t(q62+q63);
  const uint16_t q83=uint16_t(q60+q61);
  const uint16_t q85=uint16_t(clip(16+aw-ah));
  const uint16_t q90=uint16_t(evidence.highest[0]);
  const uint16_t q91=uint16_t(evidence.highest[1]);
  const uint16_t q93=uint16_t(std::max(q90,q91));
  const uint16_t q96=uint16_t((m.getWinSizes()));
  const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
  const uint16_t q99=uint16_t((m.getAdaptRateOffset(true)));
  const uint16_t q100=uint16_t((m.getStateUsed().first)>>6);
  const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
  const uint16_t q103=uint16_t((m.getState().second)>>6);
  const uint16_t q185=uint16_t(texture9[9]);
  const uint16_t q187=uint16_t(texture9[11]);
  const uint16_t q200=uint16_t(texture9[24]);
  const uint16_t q203=uint16_t(texture9[27]);
  const uint16_t q204=uint16_t(texture9[28]);
  const uint16_t q207=uint16_t(texture9[31]);
  const uint16_t q213=uint16_t(texture9[37]);
  const uint16_t q219=uint16_t(texture9[43]);
  const uint16_t q221=uint16_t(texture9[45]);
  const uint16_t q234=uint16_t(texture9[58]);
  const uint16_t q235=uint16_t(texture9[59]);
  const uint16_t q239=uint16_t(texture9[63]);
  const uint16_t q242=uint16_t(texture9[66]);
  const uint16_t q255=uint16_t(texture9[79]);
  const uint16_t q256=uint16_t(texture9[80]);
  const uint16_t q258=uint16_t(texture9[82]);
  const uint16_t q262=uint16_t(texture9[86]);
  const uint16_t q263=uint16_t(texture9[87]);
  const uint16_t q282=uint16_t(texture9[106]);
  const uint16_t q285=uint16_t(texture9[109]);
  const uint16_t q296=uint16_t(texture9[120]);
  const uint16_t q297=uint16_t(texture9[121]);
  const uint16_t q302=uint16_t(texture9[126]);
  const uint16_t q306=uint16_t(texture9[130]);
  const uint16_t q307=uint16_t(texture9[131]);
  int d0 = -764, d1 = 0, d2 = 0, d3 = 0;
  d0 += v5score<8>(30, (unsigned(q258<=111)<<0) | (unsigned(q0<=15)<<1) | (unsigned(q79<=4)<<2) | (unsigned(q256<=34)<<3) | (unsigned(q103<=222)<<4) | (unsigned(q207<=1)<<5));
  d1 += v5score<4>(31, (unsigned(q187<=18)<<0) | (unsigned(q8<=5)<<1) | (unsigned(q256<=33)<<2) | (unsigned(q16<=32)<<3) | (unsigned(q41<=5)<<4) | (unsigned(q0<=15)<<5));
  d2 += v5score<4>(32, (unsigned(q306<=118)<<0) | (unsigned(q187<=28)<<1) | (unsigned(q16<=32)<<2) | (unsigned(q256<=35)<<3) | (unsigned(q0<=15)<<4) | (unsigned(q204<=63)<<5));
  d3 += v5score<4>(33, (unsigned(q263<=0)<<0) | (unsigned(q0<=15)<<1) | (unsigned(q83<=7)<<2) | (unsigned(q187<=38)<<3) | (unsigned(q103<=343)<<4) | (unsigned(q72<=17)<<5));
  d0 += v5score<4>(34, (unsigned(q69<=15)<<0) | (unsigned(q39<=2050)<<1) | (unsigned(q213<=19)<<2) | (unsigned(q187<=13)<<3) | (unsigned(q93<=3)<<4) | (unsigned(q4<=2)<<5));
  d1 += v5score<4>(35, (unsigned(q0<=15)<<0) | (unsigned(q41<=5)<<1) | (unsigned(q103<=131)<<2) | (unsigned(q235<=152)<<3) | (unsigned(q93<=4)<<4) | (unsigned(q80<=18)<<5));
  d2 += v5score<4>(36, (unsigned(q256<=36)<<0) | (unsigned(q0<=20)<<1) | (unsigned(q54<=1)<<2) | (unsigned(q103<=322)<<3) | (unsigned(q66<=4)<<4) | (unsigned(q79<=3)<<5));
  d3 += v5score<4>(37, (unsigned(q15<=8)<<0) | (unsigned(q0<=19)<<1) | (unsigned(q26<=38)<<2) | (unsigned(q262<=1)<<3) | (unsigned(q0<=22)<<4) | (unsigned(q69<=16)<<5));
  d0 += v5score<4>(38, (unsigned(q23<=3)<<0) | (unsigned(q0<=12)<<1) | (unsigned(q296<=159)<<2) | (unsigned(q234<=64)<<3) | (unsigned(q99<=233)<<4) | (unsigned(q307<=74)<<5));
  d1 += v5score<4>(39, (unsigned(q187<=41)<<0) | (unsigned(q41<=7)<<1) | (unsigned(q73<=15)<<2) | (unsigned(q98<=215)<<3) | (unsigned(q55<=2)<<4) | (unsigned(q0<=22)<<5));
  d2 += v5score<8>(40, (unsigned(q71<=18)<<0) | (unsigned(q282<=198)<<1) | (unsigned(q16<=38)<<2) | (unsigned(q203<=1)<<3) | (unsigned(q0<=20)<<4) | (unsigned(q6<=0)<<5));
  d3 += v5score<2>(41, (unsigned(q81<=17)<<0) | (unsigned(q1<=152)<<1) | (unsigned(q213<=20)<<2) | (unsigned(q0<=15)<<3) | (unsigned(q20<=14)<<4) | (unsigned(q77<=32)<<5));
  d0 += v5score<4>(42, (unsigned(q256<=37)<<0) | (unsigned(q204<=66)<<1) | (unsigned(q0<=14)<<2) | (unsigned(q1<=386)<<3) | (unsigned(q81<=1)<<4) | (unsigned(q78<=3)<<5));
  d1 += v5score<4>(43, (unsigned(q101<=129)<<0) | (unsigned(q239<=4)<<1) | (unsigned(q0<=15)<<2) | (unsigned(q204<=63)<<3) | (unsigned(q213<=22)<<4) | (unsigned(q302<=175)<<5));
  d2 += v5score<2>(44, (unsigned(q6<=1)<<0) | (unsigned(q221<=149)<<1) | (unsigned(q187<=14)<<2) | (unsigned(q0<=21)<<3) | (unsigned(q297<=32)<<4) | (unsigned(q40<=5)<<5));
  d3 += v5score<4>(45, (unsigned(q69<=16)<<0) | (unsigned(q35<=2037)<<1) | (unsigned(q14<=84)<<2) | (unsigned(q255<=23)<<3) | (unsigned(q103<=222)<<4) | (unsigned(q8<=3)<<5));
  d0 += v5score<2>(46, (unsigned(q187<=34)<<0) | (unsigned(q55<=1)<<1) | (unsigned(q99<=119)<<2) | (unsigned(q262<=0)<<3) | (unsigned(q79<=2)<<4) | (unsigned(q96<=64)<<5));
  d1 += v5score<2>(47, (unsigned(q16<=2540)<<0) | (unsigned(q85<=15)<<1) | (unsigned(q0<=14)<<2) | (unsigned(q242<=0)<<3) | (unsigned(q100<=296)<<4) | (unsigned(q11<=5)<<5));
  d2 += v5score<8>(48, (unsigned(q187<=30)<<0) | (unsigned(q25<=21)<<1) | (unsigned(q69<=17)<<2) | (unsigned(q0<=21)<<3) | (unsigned(q71<=17)<<4) | (unsigned(q31<=1)<<5));
  d3 += v5score<2>(49, (unsigned(q78<=9)<<0) | (unsigned(q98<=106)<<1) | (unsigned(q263<=0)<<2) | (unsigned(q103<=235)<<3) | (unsigned(q200<=0)<<4) | (unsigned(q16<=32)<<5));
  d0 += v5score<8>(50, (unsigned(q23<=3)<<0) | (unsigned(q101<=129)<<1) | (unsigned(q77<=34)<<2) | (unsigned(q213<=21)<<3) | (unsigned(q42<=2)<<4) | (unsigned(q80<=8)<<5));
  d1 += v5score<4>(51, (unsigned(q185<=426)<<0) | (unsigned(q98<=120)<<1) | (unsigned(q219<=26)<<2) | (unsigned(q40<=5)<<3) | (unsigned(q0<=15)<<4) | (unsigned(q187<=45)<<5));
  d2 += v5score<4>(52, (unsigned(q93<=6)<<0) | (unsigned(q1<=386)<<1) | (unsigned(q0<=20)<<2) | (unsigned(q69<=16)<<3) | (unsigned(q54<=1)<<4) | (unsigned(q66<=8)<<5));
  d3 += v5score<4>(53, (unsigned(q68<=8)<<0) | (unsigned(q47<=52)<<1) | (unsigned(q69<=16)<<2) | (unsigned(q3<=0)<<3) | (unsigned(q39<=2045)<<4) | (unsigned(q285<=3)<<5));
  d0 += v5score<4>(54, (unsigned(q235<=162)<<0) | (unsigned(q1<=152)<<1) | (unsigned(q258<=111)<<2) | (unsigned(q79<=4)<<3) | (unsigned(q0<=12)<<4) | (unsigned(q81<=17)<<5));
  d1 += v5score<2>(55, (unsigned(q0<=20)<<0) | (unsigned(q15<=8)<<1) | (unsigned(q31<=1)<<2) | (unsigned(q79<=2)<<3) | (unsigned(q255<=23)<<4) | (unsigned(q54<=1)<<5));
  const int sum = (d0+d1)+(d2+d3);
  return oddsRow(raw, std::clamp(sum + 194, 0, 384) >> 2);
 }
}
} // namespace e10
