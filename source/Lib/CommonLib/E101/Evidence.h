#pragma once
#include "Observation.h"
#include "Family.h"
#include <array>
#include <cmath>
namespace e101 {
constexpr unsigned Dim=240;
using Input=std::array<uint16_t,Dim>;
inline unsigned bits(unsigned x){return x?unsigned(32-__builtin_clz(x)):0u;}
struct Pulse{
  int f=0,m=0,s=0;
  void add(int x) {
    f+=x-f/8; m+=x-m/64; s+=x-s/512;
  }
};
struct Memory{
  Pulse global{},local[20]{},pole[20]{};
  uint64_t history=0;
  uint16_t last=0;
  uint32_t tick=0;
  void observe(unsigned c,unsigned r,unsigned y) {
    const int error=1024*int(y)-2*int(r)-1;
    auto g=families[c];
    global.add(error);local[g].add(error);pole[g].add(r>=256?error:-error);
    last=uint16_t(r);history=(history<<16)|(2+2*c+y);++tick;
  }
};
inline uint16_t clip(int x){return uint16_t(std::clamp(x,0,65535));}
inline void materialise(Input &z,const Point&a,const Region&n,const Memory&p){
 const unsigned g=families[a.c];
 const int r=a.r;
 z[0]=a.c;z[1]=a.r;z[2]=a.inter;
 z[3]=a.phase;z[4]=a.channel;z[5]=a.plane;z[6]=a.mode;z[7]=a.skip;z[8]=a.merge;z[9]=a.affine;
 z[10]=a.prediction;z[11]=a.qtdepth;z[12]=a.mask;z[13]=n.size[0];z[14]=n.geo[16];z[15]=n.geo[17];
 unsigned word=0;
 for(unsigned j=0;j<4;j++){
    int t=int(uint16_t(p.history>>(16*j)));
    unsigned c=t?unsigned((t>>1)-1):0;
    z[16+4*j]=uint16_t(t);z[17+4*j]=uint16_t(t>>1);z[18+4*j]=t?uint16_t(1+families[c]):0;
    z[19+4*j]=t?uint16_t(1+2*int(c==a.c)+(t&1)):0;
    word=2*word+(t&1);
 }
 z[32]=p.last;z[33]=uint16_t(word);z[34]=clip(int(p.last)-r+512);z[35]=clip(2048+(int(z[17])-1)-int(a.c));
 z[36]=uint16_t(z[18]==g+1);z[37]=uint16_t(z[22]==g+1);
 z[38]=uint16_t(z[18]+22*z[22]);z[39]=uint16_t(bits(p.tick));
 for(unsigned j=0;j<12;j++)z[40+j]=n.size[2+j];
 z[52]=n.size[16];z[53]=n.size[17];
 for(int j=0;j<14;j++)z[54+j]=n.geo[2+j];
 int w=n.size[2],h=n.size[3],lw=n.size[10],lh=n.size[11],aw=n.size[12],ah=n.size[13];
 z[68]=clip(w+h);z[69]=clip(16+w-h);z[70]=clip(lw+lh);z[71]=clip(aw+ah);
 z[72]=clip(lw?16+w-lw:0);z[73]=clip(lh?16+h-lh:0);z[74]=clip(aw?16+w-aw:0);z[75]=clip(ah?16+h-ah:0);
 z[76]=clip(lw?32+w+h-lw-lh:0);z[77]=clip(aw?32+w+h-aw-ah:0);
 z[78]=clip(n.geo[2]+n.geo[3]);z[79]=clip(std::max(n.geo[2],n.geo[3]));
 std::copy_n(n.spectrum,16,z.data()+80);
 z[96]=a.rate;z[97]=a.weight;z[98]=a.zero;z[99]=a.one;
 z[100]=a.fast>>6;z[101]=a.slow>>6;z[102]=a.first>>6;z[103]=a.second>>6;
 z[104]=clip((int(a.fast)-a.slow)/16+2048);z[105]=clip((int(a.first)-a.second)/16+2048);
 z[106]=clip((int(a.fast)-a.first)/8+4096);z[107]=clip((int(a.slow)-a.second)/8+4096);
 z[108]=clip(512+int(z[100])-r);z[109]=clip(512+int(z[101])-r);
 z[110]=clip(512+int(z[102])-r);z[111]=clip(512+int(z[103])-r);
 auto pulse=[&](int j,const Pulse&u,int d=1){
   z[j]=clip(8192+d*u.f);z[j+1]=clip(8192+d*u.m/8);z[j+2]=clip(8192+d*u.s/64);
 };
 pulse(112,p.global);pulse(115,p.local[g]);pulse(118,p.pole[g],r>=256?1:-1);
 z[121]=clip(16384+p.local[g].f-p.global.f);z[122]=clip(16384+(p.local[g].m-p.global.m)/8);
 z[123]=clip(16384+(p.local[g].s-p.global.s)/64);
 z[124]=clip(16384+int(z[115])-z[116]);z[125]=clip(16384+int(z[116])-z[117]);
 z[126]=clip(16384+int(z[112])-z[113]);z[127]=clip(16384+int(z[113])-z[114]);
 int x=a.x,y=a.y,u=a.xEnd,v=a.yEnd,s=a.position,N=a.span,k=a.kind;
 int mass=a.mass,occ=a.occupied;
 z[128]=a.plane;z[129]=a.mask;z[130]=a.kind;z[131]=a.state;z[132]=a.step;z[133]=a.nz;
 z[134]=a.group;z[135]=a.edge;z[136]=a.groupIndex;z[137]=a.position;z[138]=a.span;
 z[139]=a.x;z[140]=a.y;z[141]=a.xEnd;z[142]=a.yEnd;z[143]=a.mass;z[144]=a.occupied;
 z[145]=a.signs;z[146]=a.axis;z[147]=a.hx;z[148]=a.hy;z[149]=a.maxX;z[150]=a.maxY;
 z[151]=a.reverse;z[152]=clip(x+y);z[153]=clip(u+v);z[154]=clip(std::min(x,y));
 z[155]=clip(std::max(x,y));z[156]=clip(1024+u-x);z[157]=clip(1024+v-y);
 z[158]=clip(N-s);z[159]=clip((s*64)/(N+1));z[160]=clip(mass-occ);
 z[161]=clip(128+mass-2*occ);z[162]=clip(128+mass-3*occ);z[163]=clip(128+mass-occ*(k+1));
 z[164]=clip(128+mass-2*k);z[165]=clip(128+mass-4*k);z[166]=clip(64*occ/(mass+1));
 z[167]=clip(std::abs((x-1)*(v-1)-(y-1)*(u-1)));z[168]=clip(std::abs(x-u)+std::abs(y-v));
 z[169]=clip(int(bits(N)));z[170]=clip(int(bits(s)));z[171]=clip(int(bits(a.groupIndex)));
 z[172]=clip(64*(x*x+y*y)/(u*u+v*v+1));z[173]=clip(128+int(a.hx)-a.hy);
 z[174]=clip(a.axis==1?a.maxX-a.hx:a.maxY-a.hy);z[175]=clip(int(a.hx)+a.hy);
 // Causal contrasts and relative landmarks. No reference pictures.
 z[176]=clip(16+int(n.size[2])-int(n.size[4]));z[177]=clip(w+h+2*n.size[4]);
 z[178]=clip(10+int(n.spectrum[0])-int(n.spectrum[1]));
 z[179]=clip(std::max(n.spectrum[0],n.spectrum[1]));
 z[180]=clip(n.spectrum[4]+n.spectrum[5]);z[181]=clip(std::max(n.spectrum[4],n.spectrum[5]));
 z[182]=clip(n.spectrum[8]+n.spectrum[9]);
 z[183]=clip(32+w+h-int(n.spectrum[4])-int(n.spectrum[5]));
 z[184]=clip(n.size[0]+3*(w+h));z[185]=clip(160-int(n.size[0])+4*(w+h));
 z[186]=clip(160-int(n.size[0])+5*int(n.spectrum[0]));z[187]=clip(160-int(n.size[0])+5*int(n.spectrum[1]));
 z[188]=clip(n.geo[2]+n.geo[3]+2*int(n.size[4]));z[189]=clip(n.geo[10]+n.geo[11]);
 z[190]=clip(32+lw+lh-aw-ah);z[191]=clip(32+2*(w+h)-lw-lh-aw-ah);
 z[192]=clip(2048+int(z[17])-int(z[21]));z[193]=clip(2048+int(z[21])-1-int(a.c));
 z[194]=clip(2048+int(z[25])-1-int(a.c));z[195]=clip(2048+int(z[29])-1-int(a.c));
 z[196]=clip(1024+r-512*(z[16]&1));z[197]=clip(1024+int(p.last)-512*(z[16]&1));
 z[198]=clip(r<256?r:511-r);z[199]=clip(r>=256);
 z[200]=clip((z[16]&1)?511-int(p.last):p.last);z[201]=clip(bits(z[200]));
 z[202]=clip(((z[16]>>1)==(z[20]>>1))+2*((z[16]>>1)==(a.c+1)));
 z[203]=clip((a.c+1==z[21])+2*(a.c+1==z[25])+4*(a.c+1==z[29]));
 z[204]=clip(512+int(z[100])-z[101]);z[205]=clip(512+int(z[102])-z[103]);
 z[206]=clip(1024+int(z[102])+z[103]-2*r);z[207]=clip(1024+int(z[100])+z[101]-2*r);
 z[208]=clip(2*int(z[130])+int(z[131]));z[209]=clip(int(z[132])+4*int(z[130]));
 z[210]=clip(64+mass-4*occ);z[211]=clip(64+mass-5*occ);
 z[212]=clip(64+mass-2*occ-2*k);z[213]=clip(64+mass-occ*(k+2));
 z[214]=clip((x!=0&&y!=0)?bits(unsigned(x))+bits(unsigned(y)):0);
 z[215]=clip(bits(u)+bits(v));z[216]=clip(64+int(z[215])-int(z[214]));
 z[217]=clip(64+x-y);z[218]=clip(64+u-v);
 z[219]=clip(256+(x+y)*2-(u+v));z[220]=clip(128+int(bits(s))*2-int(bits(N)));
 z[221]=clip(32+int(a.hx)-int(a.hy)-(w-h));
 z[222]=clip(32+int(a.hx)+int(a.hy)-int(n.spectrum[0]));
 z[223]=clip(32+int(a.hx)+int(a.hy)-int(n.spectrum[1]));
 z[224]=clip(int(n.size[0])+3*(int(a.hx)+int(a.hy)));z[225]=clip(32+w+h-int(a.hx)-int(a.hy));
 z[226]=clip(64+int(n.spectrum[4])+int(n.spectrum[5])-2*int(bits(N)));
 z[227]=clip(64+int(n.spectrum[0])+int(n.spectrum[1])-2*int(bits(N)));
 z[228]=clip((r>=256?1:-1)*int(z[104])+4096);
 z[229]=clip(1024+(r>=256?1:-1)*(int(p.last)-r));
 z[230]=clip((z[19]-int(z[19]>0))+4*int(z[23]));
 z[231]=clip(16+w+h+int(a.qtdepth)-int(n.size[4]));
 z[232]=clip(64+int(n.geo[8])-int(n.geo[9]));z[233]=clip(32+int(n.geo[2])-int(n.geo[3]));
 z[234]=clip((z[16]&1)+2*(z[20]&1)+4*(z[24]&1));z[235]=clip((z[16]&1)+2*(z[20]&1));
 z[236]=clip(32+int(n.size[2])+int(n.size[3])-int(bits(N)));
 z[237]=clip(32+int(n.size[2])+int(n.size[3])-int(z[215]));
 z[238]=clip(int(a.mask)*4+int(a.plane));z[239]=clip(2048+int(a.c)-int(z[17])-(int(z[21])-int(z[17])));
}
}

