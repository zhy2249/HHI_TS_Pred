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

// N1-V5. Tables are constant. Comparisons are independent of score order.
namespace e10 {
const unsigned n1Identity=0x9c26u;
const char *const revision="V5-38-CoverageY";
namespace {
alignas(64) constexpr uint8_t v5table[][32] = {
  {231,83,234,70,181,113,166,34,234,70,220,104,247,115,233,199,248,98,249,85,213,112,213,82,232,117,251,167,247,115,201,244},
  {217,165,216,115,136,99,135,82,255,234,252,183,203,152,202,132,181,131,183,48,102,16,115,0,233,215,219,115,168,131,136,48},
  {159,173,159,54,236,206,255,106,89,104,21,1,138,86,86,2,159,189,191,139,77,143,255,191,121,105,102,53,204,140,155,87},
  {41,136,5,120,185,186,116,118,72,136,137,136,133,218,128,184,42,137,71,120,172,175,216,123,8,137,92,137,105,255,71,223},
  {247,223,201,151,202,117,180,82,254,254,246,185,246,181,220,163,183,152,147,66,121,67,97,16,233,219,183,133,252,185,217,116},
  {136,199,185,235,182,120,166,184,134,183,169,251,102,203,134,249,69,84,102,134,2,98,0,117,69,86,119,136,0,149,35,181},
  {112,32,145,112,165,101,198,101,85,50,114,64,134,102,198,133,136,54,184,116,167,247,245,199,235,69,201,83,167,150,199,198},
  {106,170,169,150,154,152,155,134,149,34,136,49,118,1,169,65,103,117,119,101,136,38,169,117,118,133,87,131,166,249,135,215},
  {37,220,138,238,103,103,103,23,120,154,191,255,119,119,120,40,1,39,23,106,86,6,118,24,103,120,94,191,103,103,85,68},
  {69,72,37,22,123,104,41,37,182,215,135,218,72,184,152,200,239,137,135,86,137,121,87,69,100,85,23,36,97,48,0,97},
  {119,180,217,214,134,166,202,197,152,229,168,229,136,214,137,246,86,149,220,234,85,120,205,234,37,50,103,68,4,70,169,103},
  {234,150,190,171,217,187,186,203,186,153,188,170,183,147,184,185,170,102,239,187,139,18,207,237,182,87,221,186,135,0,203,182},
  {118,125,132,168,59,91,139,122,36,3,68,35,139,88,157,136,216,103,247,184,155,120,219,185,100,68,148,164,168,134,250,167},
  {120,69,99,86,65,20,84,53,85,50,85,34,69,4,85,36,253,101,215,118,85,5,120,117,133,34,105,83,111,86,108,86},
  {69,51,182,67,35,53,68,54,133,85,151,84,65,5,129,53,159,122,255,169,167,122,170,106,233,106,204,22,118,89,169,27},
  {123,71,54,2,202,122,85,68,191,104,121,69,152,121,163,88,23,69,85,32,118,74,149,52,94,70,88,54,123,106,244,85},
  {86,75,121,77,119,140,103,68,180,251,132,137,162,162,85,107,87,75,139,90,119,98,153,102,224,232,153,216,208,32,101,122},
  {150,166,186,35,211,184,166,99,151,128,154,133,175,150,155,136,251,201,159,187,199,170,142,120,145,128,175,96,171,131,175,112},
  {121,233,103,220,72,217,35,61,120,169,118,171,103,168,132,119,140,185,107,245,95,121,10,8,154,120,137,102,138,136,124,73},
  {183,168,148,171,253,204,149,169,105,137,116,169,121,170,102,136,153,215,44,111,59,111,32,69,53,152,37,137,8,47,168,152},
  {52,32,21,32,50,99,119,116,220,223,169,154,237,172,188,171,152,245,108,141,161,179,237,191,233,254,191,191,203,253,154,175},
  {153,45,183,52,142,15,118,102,124,50,200,71,118,21,119,52,91,22,150,19,47,15,117,119,135,2,183,8,101,23,101,87},
  {191,55,151,102,115,151,32,165,204,57,167,103,86,38,116,137,188,69,101,67,99,120,34,67,216,70,85,67,53,68,68,83},
  {128,128,34,53,96,241,97,53,144,179,168,204,80,192,132,70,68,48,70,67,36,65,21,37,134,114,86,118,85,50,36,69},
  {192,49,118,65,104,56,5,220,115,65,5,4,124,186,132,126,183,133,117,170,120,88,96,108,183,170,112,171,190,156,96,207},
  {207,159,155,171,75,14,170,123,255,205,172,191,171,155,203,205,191,107,170,170,153,73,183,181,187,139,152,233,134,88,166,168},
  {137,101,233,135,136,117,154,169,153,130,236,199,135,51,202,217,133,163,131,112,134,163,148,247,155,213,153,152,153,182,172,252},
  {219,239,220,234,165,169,112,81,39,105,91,155,88,139,133,101,136,137,135,152,130,21,80,179,104,136,120,152,8,168,88,249},
  {152,233,119,151,152,198,136,85,150,132,33,117,254,185,153,102,135,135,119,117,136,120,136,135,65,121,0,119,90,137,150,135},
  {102,153,49,65,0,118,18,67,9,101,67,68,22,86,2,53,116,131,32,83,107,159,67,137,163,68,68,67,16,83,4,37},
  {67,51,200,136,69,68,146,65,85,54,102,121,85,85,84,1,65,51,250,200,83,84,244,133,85,52,118,153,85,85,101,51},
  {185,136,225,176,12,6,102,133,186,148,246,144,138,247,167,213,143,156,145,133,206,90,135,58,120,101,171,133,73,88,139,72},
  {120,72,104,73,121,217,86,70,137,154,153,139,169,201,69,133,253,245,252,245,252,247,251,249,231,112,149,96,198,147,133,129},
  {223,38,95,3,213,207,4,188,254,120,255,106,70,220,0,103,170,136,153,136,254,253,251,251,169,136,153,136,233,167,118,165},
  {119,154,188,171,169,170,187,170,169,170,170,170,160,169,167,170,89,74,238,191,142,159,249,199,138,158,187,206,104,157,134,169},
  {123,102,191,134,101,101,120,137,52,98,84,48,17,114,87,134,86,84,172,68,102,136,136,153,57,119,109,119,87,151,135,136},
  {135,135,204,136,137,137,239,118,150,179,222,152,152,152,250,151,88,102,9,58,72,104,68,172,139,173,39,77,91,141,36,142},
  {57,175,102,99,185,233,48,66,69,155,87,52,136,173,69,91,121,87,230,183,169,247,116,69,118,69,182,102,187,187,117,86},
  {35,35,85,37,5,4,101,85,66,87,83,35,84,82,149,148,68,116,149,69,85,102,165,149,85,86,52,68,102,102,151,246},
  {130,82,1,83,255,196,255,249,112,128,19,115,251,161,155,179,245,245,246,149,48,16,255,166,117,22,138,135,0,0,250,81},
  {207,120,148,249,136,137,175,255,139,159,0,160,168,122,16,252,122,238,55,220,154,236,6,207,168,154,96,145,184,187,1,188},
  {21,119,170,160,57,167,15,121,223,183,124,149,247,236,183,217,217,73,254,251,11,207,127,126,94,46,245,110,0,173,159,175},
  {136,135,120,102,34,189,72,111,151,166,135,134,0,167,37,135,153,183,169,168,86,175,89,110,167,149,152,152,20,88,88,137},
  {86,102,83,85,96,33,134,99,120,102,89,85,19,0,146,98,51,84,86,85,151,101,183,118,71,85,100,85,151,67,183,84},
  {151,168,252,170,135,121,39,188,169,152,169,168,252,168,153,154,167,137,217,153,153,155,0,137,153,138,153,106,186,151,118,168},
  {125,255,96,89,121,223,71,10,32,150,111,121,137,207,175,159,159,239,122,139,159,225,109,104,99,167,128,64,143,150,159,127},
  {88,136,91,5,132,128,53,48,102,152,223,255,180,100,168,68,99,8,55,14,98,97,121,81,242,118,255,63,96,66,203,99},
  {120,104,70,111,143,136,93,120,143,100,56,32,60,120,233,5,167,151,217,115,137,160,172,176,88,6,156,82,154,54,223,81},
  {215,120,232,153,52,57,6,67,121,154,140,141,69,87,123,121,135,103,51,104,102,154,136,185,168,170,173,167,150,169,172,183},
  {218,67,49,83,65,134,163,165,102,69,147,101,251,84,87,150,254,71,252,6,167,68,102,17,254,152,119,86,248,57,159,4},
  {85,3,113,71,101,102,129,102,149,52,130,104,118,119,130,101,134,247,85,38,118,134,166,102,182,166,102,102,150,199,102,86},
  {112,16,6,38,5,156,23,118,246,198,54,56,215,249,86,53,248,140,86,70,135,173,54,88,135,119,117,85,119,153,103,122},
  {73,117,56,78,105,72,152,74,120,120,137,87,248,184,200,186,213,240,101,87,122,136,150,88,136,104,153,151,247,119,167,184},
  {191,167,69,124,202,89,1,36,201,188,72,60,215,141,8,59,126,215,168,152,171,165,134,167,149,154,136,121,169,169,152,120},
  {185,250,170,199,170,154,170,150,186,185,186,216,140,169,152,136,187,203,189,170,140,218,187,169,222,154,220,204,203,170,144,154},
  {251,169,254,253,207,238,191,207,203,255,170,188,186,201,171,186,156,0,188,119,235,202,154,172,254,223,189,142,187,188,187,188},
};
template<int step> inline int v5score(unsigned t, unsigned a){
  return step * int((v5table[t][a&31]>>((a>>5)*4))&15u);
}
}
#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))
#endif
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m) const
{
 if (g == 0) {
  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=int(raw),w=a.lw,h=a.lh,lw=a.lw0,lh=a.lh0,aw=a.aw0,ah=a.ah0;
  const uint16_t q0=uint16_t((c));
  const uint16_t q1=uint16_t((raw));
  const uint16_t q4=uint16_t(a.qt);
  const uint16_t q6=uint16_t(a.split);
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
  const uint16_t q41=uint16_t(a.lh);
  const uint16_t q42=uint16_t(a.depth);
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
  const uint16_t q71=uint16_t(clip(16+lw-lh));
  const uint16_t q72=uint16_t(clip(lw?16+w-lw:0));
  const uint16_t q73=uint16_t(clip(lh?16+h-lh:0));
  const uint16_t q74=uint16_t(clip(aw?16+w-aw:0));
  const uint16_t q75=uint16_t(clip(ah?16+h-ah:0));
  const uint16_t q76=uint16_t(clip(lw?32+w+h-lw-lh:0));
  const uint16_t q77=uint16_t(clip(aw?32+w+h-aw-ah:0));
  const uint16_t q79=uint16_t(clip(std::max(evidence.pieces[0],evidence.pieces[1])));
  const uint16_t q80=uint16_t(a.lw0+a.lh0+a.aw0+a.ah0);
  const uint16_t q81=uint16_t(q62+q63);
  const uint16_t q82=uint16_t(q66+q67);
  const uint16_t q83=uint16_t(q60+q61);
  const uint16_t q84=uint16_t(evidence.support[0]+evidence.support[1]);
  const uint16_t q85=uint16_t(clip(16+aw-ah));
  const uint16_t q86=uint16_t(evidence.mean[0]);
  const uint16_t q87=uint16_t(evidence.mean[1]);
  const uint16_t q88=uint16_t(evidence.strong[0]);
  const uint16_t q89=uint16_t(evidence.strong[1]);
  const uint16_t q90=uint16_t(evidence.highest[0]);
  const uint16_t q91=uint16_t(evidence.highest[1]);
  const uint16_t q92=uint16_t(q86+q87);
  const uint16_t q93=uint16_t(std::max(q90,q91));
  const uint16_t q94=uint16_t(q88+q89);
  const uint16_t q96=uint16_t((m.getWinSizes()));
  const uint16_t q98=uint16_t((m.getAdaptRateOffset(false)));
  const uint16_t q101=uint16_t((m.getStateUsed().second)>>6);
  const uint16_t q103=uint16_t((m.getState().second)>>6);
  const uint16_t q176=uint16_t(texture9[0]);
  const uint16_t q177=uint16_t(texture9[1]);
  const uint16_t q183=uint16_t(texture9[7]);
  const uint16_t q188=uint16_t(texture9[12]);
  const uint16_t q203=uint16_t(texture9[27]);
  const uint16_t q204=uint16_t(texture9[28]);
  const uint16_t q212=uint16_t(texture9[36]);
  const uint16_t q213=uint16_t(texture9[37]);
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
  const uint16_t q258=uint16_t(texture9[82]);
  const uint16_t q260=uint16_t(texture9[84]);
  const uint16_t q270=uint16_t(texture9[94]);
  const uint16_t q285=uint16_t(texture9[109]);
  const uint16_t q287=uint16_t(texture9[111]);
  const uint16_t q290=uint16_t(texture9[114]);
  const uint16_t q297=uint16_t(texture9[121]);
  const uint16_t q299=uint16_t(texture9[123]);
  const uint16_t q306=uint16_t(texture9[130]);
  const uint16_t q307=uint16_t(texture9[131]);
  const uint16_t q311=uint16_t(texture9[135]);
  const uint16_t q312=uint16_t(texture9[136]);
  const uint16_t q314=uint16_t(texture9[138]);
  const uint16_t q315=uint16_t(texture9[139]);
  const uint16_t q317=uint16_t(texture9[141]);
  const uint16_t q319=uint16_t(texture9[143]);
  int d0 = -806, d1 = 0, d2 = 0, d3 = 0;
  d0 += (8*int((v5table[0][(unsigned(q258<=101)<<0) | (unsigned(q270<=4)<<1) | (unsigned(q306<=42)<<2) | (unsigned(q204<=63)<<3) | (unsigned(q82<=6)<<4)] >> (unsigned(q47<=4)<<2))&15));
  d1 += (4*int((v5table[1][(unsigned(q235<=140)<<0) | (unsigned(q93<=3)<<1) | (unsigned(q70<=36)<<2) | (unsigned(q239<=4)<<3) | (unsigned(q177<=252)<<4)] >> (unsigned(q81<=13)<<2))&15));
  d2 += (4*int((v5table[2][(unsigned(q82<=10)<<0) | (unsigned(q258<=96)<<1) | (unsigned(q96<=72)<<2) | (unsigned(q79<=3)<<3) | (unsigned(q0<=6)<<4)] >> (unsigned(q35<=2072)<<2))&15));
  d3 += (4*int((v5table[3][(unsigned(q81<=1)<<0) | (unsigned(q222<=134)<<1) | (unsigned(q92<=18)<<2) | (unsigned(q306<=108)<<3) | (unsigned(q203<=1)<<4)] >> (unsigned(q8<=2)<<2))&15));
  d0 += (4*int((v5table[4][(unsigned(q242<=0)<<0) | (unsigned(q72<=17)<<1) | (unsigned(q93<=2)<<2) | (unsigned(q101<=321)<<3) | (unsigned(q79<=2)<<4)] >> (unsigned(q6<=3)<<2))&15));
  d1 += (4*int((v5table[5][(unsigned(q226<=217)<<0) | (unsigned(q1<=205)<<1) | (unsigned(q307<=22)<<2) | (unsigned(q44<=1)<<3) | (unsigned(q213<=19)<<4)] >> (unsigned(q204<=63)<<2))&15));
  d2 += (4*int((v5table[6][(unsigned(q258<=106)<<0) | (unsigned(q96<=88)<<1) | (unsigned(q83<=4)<<2) | (unsigned(q75<=15)<<3) | (unsigned(q204<=66)<<4)] >> (unsigned(q81<=17)<<2))&15));
  d3 += (4*int((v5table[7][(unsigned(q183<=18)<<0) | (unsigned(q93<=4)<<1) | (unsigned(q11<=5)<<2) | (unsigned(q220<=139)<<3) | (unsigned(q285<=1)<<4)] >> (unsigned(q4<=1)<<2))&15));
  d0 += (2*int((v5table[8][(unsigned(q176<=283)<<0) | (unsigned(q1<=375)<<1) | (unsigned(q68<=7)<<2) | (unsigned(q0<=0)<<3) | (unsigned(q75<=17)<<4)] >> (unsigned(q177<=137)<<2))&15));
  d1 += (4*int((v5table[9][(unsigned(q213<=20)<<0) | (unsigned(q311<=32)<<1) | (unsigned(q239<=4)<<2) | (unsigned(q215<=28)<<3) | (unsigned(q203<=1)<<4)] >> (unsigned(q317<=146)<<2))&15));
  d2 += (4*int((v5table[10][(unsigned(q68<=8)<<0) | (unsigned(q204<=58)<<1) | (unsigned(q11<=4)<<2) | (unsigned(q177<=137)<<3) | (unsigned(q315<=140)<<4)] >> (unsigned(q6<=1)<<2))&15));
  d3 += (4*int((v5table[11][(unsigned(q306<=174)<<0) | (unsigned(q0<=7)<<1) | (unsigned(q249<=10)<<2) | (unsigned(q79<=2)<<3) | (unsigned(q6<=1)<<4)] >> (unsigned(q51<=5)<<2))&15));
  d0 += (4*int((v5table[12][(unsigned(q297<=32)<<0) | (unsigned(q1<=130)<<1) | (unsigned(q243<=2)<<2) | (unsigned(q203<=1)<<3) | (unsigned(q270<=3)<<4)] >> (unsigned(q260<=1)<<2))&15));
  d1 += (4*int((v5table[13][(unsigned(q79<=5)<<0) | (unsigned(q1<=238)<<1) | (unsigned(q74<=15)<<2) | (unsigned(q75<=14)<<3) | (unsigned(q83<=13)<<4)] >> (unsigned(q76<=31)<<2))&15));
  d2 += (4*int((v5table[14][(unsigned(q299<=507)<<0) | (unsigned(q84<=2)<<1) | (unsigned(q204<=63)<<2) | (unsigned(q183<=28)<<3) | (unsigned(q306<=42)<<4)] >> (unsigned(q307<=44)<<2))&15));
  d3 += (4*int((v5table[15][(unsigned(q33<=17)<<0) | (unsigned(q70<=34)<<1) | (unsigned(q176<=283)<<2) | (unsigned(q1<=371)<<3) | (unsigned(q93<=4)<<4)] >> (unsigned(q235<=157)<<2))&15));
  d0 += (4*int((v5table[16][(unsigned(q315<=142)<<0) | (unsigned(q212<=19)<<1) | (unsigned(q234<=65)<<2) | (unsigned(q238<=4)<<3) | (unsigned(q16<=46)<<4)] >> (unsigned(q188<=3)<<2))&15));
  d1 += (4*int((v5table[17][(unsigned(q79<=4)<<0) | (unsigned(q221<=141)<<1) | (unsigned(q82<=14)<<2) | (unsigned(q47<=4)<<3) | (unsigned(q235<=140)<<4)] >> (unsigned(q98<=114)<<2))&15));
  d2 += (4*int((v5table[18][(unsigned(q80<=9)<<0) | (unsigned(q72<=15)<<1) | (unsigned(q30<=0)<<2) | (unsigned(q68<=10)<<3) | (unsigned(q82<=6)<<4)] >> (unsigned(q85<=16)<<2))&15));
  d3 += (4*int((v5table[19][(unsigned(q16<=2601)<<0) | (unsigned(q290<=155)<<1) | (unsigned(q252<=10)<<2) | (unsigned(q285<=2)<<3) | (unsigned(q315<=129)<<4)] >> (unsigned(q204<=63)<<2))&15));
  d0 += (2*int((v5table[20][(unsigned(q11<=4)<<0) | (unsigned(q204<=66)<<1) | (unsigned(q103<=230)<<2) | (unsigned(q258<=101)<<3) | (unsigned(q15<=6)<<4)] >> (unsigned(q41<=5)<<2))&15));
  d1 += (4*int((v5table[21][(unsigned(q93<=1)<<0) | (unsigned(q44<=2)<<1) | (unsigned(q204<=68)<<2) | (unsigned(q287<=413)<<3) | (unsigned(q82<=2)<<4)] >> (unsigned(q16<=46)<<2))&15));
  d2 += (4*int((v5table[22][(unsigned(q217<=32)<<0) | (unsigned(q270<=4)<<1) | (unsigned(q204<=63)<<2) | (unsigned(q235<=132)<<3) | (unsigned(q81<=13)<<4)] >> (unsigned(q242<=0)<<2))&15));
  d3 += (4*int((v5table[23][(unsigned(q314<=150)<<0) | (unsigned(q312<=31)<<1) | (unsigned(q177<=322)<<2) | (unsigned(q234<=64)<<3) | (unsigned(q319<=33)<<4)] >> (unsigned(q203<=1)<<2))&15));
  d0 += (2*int((v5table[24][(unsigned(q86<=11)<<0) | (unsigned(q42<=2)<<1) | (unsigned(q238<=4)<<2) | (unsigned(q1<=375)<<3) | (unsigned(q204<=68)<<4)] >> (unsigned(q79<=2)<<2))&15));
  d1 += (4*int((v5table[25][(unsigned(q77<=30)<<0) | (unsigned(q69<=17)<<1) | (unsigned(q76<=32)<<2) | (unsigned(q71<=15)<<3) | (unsigned(q73<=15)<<4)] >> (unsigned(q88<=1)<<2))&15));
  d2 += (2*int((v5table[26][(unsigned(q93<=5)<<0) | (unsigned(q83<=16)<<1) | (unsigned(q35<=2072)<<2) | (unsigned(q82<=6)<<3) | (unsigned(q70<=31)<<4)] >> (unsigned(q94<=1)<<2))&15));
  d3 += (2*int((v5table[27][(unsigned(q1<=238)<<0) | (unsigned(q74<=15)<<1) | (unsigned(q86<=11)<<2) | (unsigned(q44<=2)<<3) | (unsigned(q93<=2)<<4)] >> (unsigned(q8<=2)<<2))&15));
  d0 += (4*int((v5table[28][(unsigned(q258<=106)<<0) | (unsigned(q226<=217)<<1) | (unsigned(q252<=10)<<2) | (unsigned(q260<=1)<<3) | (unsigned(q270<=3)<<4)] >> (unsigned(q234<=65)<<2))&15));
  d1 += (4*int((v5table[29][(unsigned(q243<=2)<<0) | (unsigned(q33<=17)<<1) | (unsigned(q42<=2)<<2) | (unsigned(q82<=6)<<3) | (unsigned(q1<=130)<<4)] >> (unsigned(q51<=5)<<2))&15));
  const int sum = (d0+d1)+(d2+d3);
  return oddsRow(raw, std::clamp(sum + 194, 0, 384) >> 2);
 }
  {
  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=int(raw),w=a.lw,h=a.lh,lw=a.lw0,lh=a.lh0,aw=a.aw0,ah=a.ah0;
  const uint16_t q0=uint16_t((c));
  const uint16_t q1=uint16_t((raw));
  const uint16_t q4=uint16_t(a.qt);
  const uint16_t q7=uint16_t(a.part);
  const uint16_t q8=uint16_t(__builtin_popcount(a.legal));
  const uint16_t q9=uint16_t(a.left);
  const uint16_t q14=uint16_t(a.left+16*a.above);
  const uint16_t q16=uint16_t(uint16_t(p.history>>0));
  const uint16_t q17=uint16_t(q16>>1);
  const uint16_t q20=uint16_t(uint16_t(p.history>>16));
  const uint16_t q21=uint16_t(q20>>1);
  const uint16_t q23=uint16_t(q20?1+2*(q21==(c)+1)+(q20&1):0);
  const uint16_t q24=uint16_t(uint16_t(p.history>>32));
  const uint16_t q31=uint16_t((q16?1+2*(q17==c+1)+(q16&1):0));
  const uint16_t q35=uint16_t(clip(2048+(int(q17)-1)-int((c))));
  const uint16_t q39=uint16_t(clip(2048+int(q21)-1-int(c)));
  const uint16_t q40=uint16_t(a.lw);
  const uint16_t q41=uint16_t(a.lh);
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
  const uint16_t q74=uint16_t(clip(aw?16+w-aw:0));
  const uint16_t q76=uint16_t(clip(lw?32+w+h-lw-lh:0));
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
  const uint16_t q277=uint16_t(texture9[101]);
  const uint16_t q278=uint16_t(texture9[102]);
  const uint16_t q282=uint16_t(texture9[106]);
  const uint16_t q296=uint16_t(texture9[120]);
  const uint16_t q297=uint16_t(texture9[121]);
  const uint16_t q302=uint16_t(texture9[126]);
  const uint16_t q306=uint16_t(texture9[130]);
  const uint16_t q307=uint16_t(texture9[131]);
  int d0 = -754, d1 = 0, d2 = 0, d3 = 0;
  d0 += (8*int((v5table[30][(unsigned(q258<=111)<<0) | (unsigned(q0<=15)<<1) | (unsigned(q79<=4)<<2) | (unsigned(q256<=34)<<3) | (unsigned(q103<=222)<<4)] >> (unsigned(q207<=1)<<2))&15));
  d1 += (4*int((v5table[31][(unsigned(q187<=18)<<0) | (unsigned(q8<=5)<<1) | (unsigned(q256<=33)<<2) | (unsigned(q16<=32)<<3) | (unsigned(q41<=5)<<4)] >> (unsigned(q0<=15)<<2))&15));
  d2 += (4*int((v5table[32][(unsigned(q306<=118)<<0) | (unsigned(q187<=28)<<1) | (unsigned(q16<=32)<<2) | (unsigned(q256<=35)<<3) | (unsigned(q0<=15)<<4)] >> (unsigned(q204<=63)<<2))&15));
  d3 += (2*int((v5table[33][(unsigned(q263<=0)<<0) | (unsigned(q277<=0)<<1) | (unsigned(q0<=22)<<2) | (unsigned(q72<=17)<<3) | (unsigned(q0<=15)<<4)] >> (unsigned(q83<=7)<<2))&15));
  d0 += (4*int((v5table[34][(unsigned(q1<=152)<<0) | (unsigned(q54<=1)<<1) | (unsigned(q0<=15)<<2) | (unsigned(q79<=3)<<3) | (unsigned(q103<=343)<<4)] >> (unsigned(q66<=4)<<2))&15));
  d1 += (4*int((v5table[35][(unsigned(q40<=5)<<0) | (unsigned(q24<=38)<<1) | (unsigned(q39<=2047)<<2) | (unsigned(q187<=13)<<3) | (unsigned(q221<=149)<<4)] >> (unsigned(q93<=3)<<2))&15));
  d2 += (4*int((v5table[36][(unsigned(q187<=38)<<0) | (unsigned(q96<=64)<<1) | (unsigned(q204<=63)<<2) | (unsigned(q101<=148)<<3) | (unsigned(q0<=15)<<4)] >> (unsigned(q235<=152)<<2))&15));
  d3 += (4*int((v5table[37][(unsigned(q187<=14)<<0) | (unsigned(q0<=23)<<1) | (unsigned(q69<=15)<<2) | (unsigned(q9<=4)<<3) | (unsigned(q213<=19)<<4)] >> (unsigned(q20<=14)<<2))&15));
  d0 += (8*int((v5table[38][(unsigned(q302<=175)<<0) | (unsigned(q23<=3)<<1) | (unsigned(q203<=1)<<2) | (unsigned(q4<=0)<<3) | (unsigned(q81<=1)<<4)] >> (unsigned(q0<=15)<<2))&15));
  d1 += (2*int((v5table[39][(unsigned(q256<=36)<<0) | (unsigned(q204<=67)<<1) | (unsigned(q0<=15)<<2) | (unsigned(q185<=426)<<3) | (unsigned(q77<=34)<<4)] >> (unsigned(q103<=131)<<2))&15));
  d2 += (2*int((v5table[40][(unsigned(q278<=0)<<0) | (unsigned(q35<=2037)<<1) | (unsigned(q90<=4)<<2) | (unsigned(q187<=41)<<3) | (unsigned(q99<=148)<<4)] >> (unsigned(q41<=5)<<2))&15));
  d3 += (2*int((v5table[41][(unsigned(q71<=18)<<0) | (unsigned(q7<=0)<<1) | (unsigned(q1<=386)<<2) | (unsigned(q68<=12)<<3) | (unsigned(q0<=21)<<4)] >> (unsigned(q55<=2)<<2))&15));
  d0 += (4*int((v5table[42][(unsigned(q234<=64)<<0) | (unsigned(q80<=20)<<1) | (unsigned(q0<=15)<<2) | (unsigned(q213<=21)<<3) | (unsigned(q103<=235)<<4)] >> (unsigned(q296<=159)<<2))&15));
  d1 += (8*int((v5table[43][(unsigned(q256<=37)<<0) | (unsigned(q81<=17)<<1) | (unsigned(q0<=15)<<2) | (unsigned(q242<=0)<<3) | (unsigned(q204<=66)<<4)] >> (unsigned(q239<=4)<<2))&15));
  d2 += (4*int((v5table[44][(unsigned(q69<=16)<<0) | (unsigned(q103<=222)<<1) | (unsigned(q39<=2045)<<2) | (unsigned(q31<=1)<<3) | (unsigned(q55<=1)<<4)] >> (unsigned(q54<=1)<<2))&15));
  d3 += (2*int((v5table[45][(unsigned(q96<=64)<<0) | (unsigned(q262<=1)<<1) | (unsigned(q187<=27)<<2) | (unsigned(q98<=120)<<3) | (unsigned(q297<=32)<<4)] >> (unsigned(q41<=7)<<2))&15));
  d0 += (2*int((v5table[46][(unsigned(q200<=0)<<0) | (unsigned(q8<=5)<<1) | (unsigned(q76<=35)<<2) | (unsigned(q103<=322)<<3) | (unsigned(q221<=149)<<4)] >> (unsigned(q99<=121)<<2))&15));
  d1 += (2*int((v5table[47][(unsigned(q74<=15)<<0) | (unsigned(q100<=296)<<1) | (unsigned(q73<=16)<<2) | (unsigned(q96<=55)<<3) | (unsigned(q98<=215)<<4)] >> (unsigned(q79<=2)<<2))&15));
  d2 += (2*int((v5table[48][(unsigned(q40<=5)<<0) | (unsigned(q282<=198)<<1) | (unsigned(q39<=2031)<<2) | (unsigned(q99<=100)<<3) | (unsigned(q66<=8)<<4)] >> (unsigned(q81<=7)<<2))&15));
  d3 += (2*int((v5table[49][(unsigned(q16<=2540)<<0) | (unsigned(q85<=15)<<1) | (unsigned(q77<=32)<<2) | (unsigned(q14<=80)<<3) | (unsigned(q103<=131)<<4)] >> (unsigned(q213<=20)<<2))&15));
  d0 += (4*int((v5table[50][(unsigned(q187<=40)<<0) | (unsigned(q78<=9)<<1) | (unsigned(q54<=1)<<2) | (unsigned(q1<=386)<<3) | (unsigned(q0<=16)<<4)] >> (unsigned(q0<=23)<<2))&15));
  d1 += (4*int((v5table[51][(unsigned(q73<=15)<<0) | (unsigned(q41<=7)<<1) | (unsigned(q61<=7)<<2) | (unsigned(q255<=23)<<3) | (unsigned(q16<=32)<<4)] >> (unsigned(q8<=3)<<2))&15));
  d2 += (4*int((v5table[52][(unsigned(q204<=63)<<0) | (unsigned(q4<=2)<<1) | (unsigned(q16<=20)<<2) | (unsigned(q39<=2050)<<3) | (unsigned(q307<=74)<<4)] >> (unsigned(q69<=15)<<2))&15));
  d3 += (4*int((v5table[53][(unsigned(q35<=2041)<<0) | (unsigned(q258<=113)<<1) | (unsigned(q93<=5)<<2) | (unsigned(q99<=148)<<3) | (unsigned(q79<=4)<<4)] >> (unsigned(q0<=13)<<2))&15));
  d0 += (8*int((v5table[54][(unsigned(q23<=3)<<0) | (unsigned(q101<=129)<<1) | (unsigned(q213<=22)<<2) | (unsigned(q98<=215)<<3) | (unsigned(q258<=111)<<4)] >> (unsigned(q81<=1)<<2))&15));
  d1 += (4*int((v5table[55][(unsigned(q77<=33)<<0) | (unsigned(q7<=0)<<1) | (unsigned(q71<=18)<<2) | (unsigned(q69<=16)<<3) | (unsigned(q14<=80)<<4)] >> (unsigned(q39<=2050)<<2))&15));
  const int sum = (d0+d1)+(d2+d3);
  return oddsRow(raw, std::clamp(sum + 194, 0, 384) >> 2);
 }
}
} // namespace e10
