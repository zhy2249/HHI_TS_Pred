#pragma once
#include <cmath>
#include <array>
#include <fstream>
#include <limits>
#include <iostream>
#include <algorithm>
#include <cstring>
#include <string>
#include <vector>
#include <cstdint>
#include <stdexcept>

namespace e8 {
constexpr unsigned NCTX=1362, G=20, MAXF=188;
inline const char* GNAME[G]={"Split","SplitType","Skip","MergeFlag","MergeIdx","InterTools","IntraMode","Motion","RootCBF","CBF","Last","Group","Sig","Level","LFNST","MTS","Sign","TS","Filter","Other"};
inline unsigned family(unsigned c){
 if(c<10)return 0;
 if(c<25)return 1;
 if(c<28)return 2;
 if(c<31)return 3;
 if(c<41)return 4;
 if(c<70)return 5;
 if(c<107)return 6;
 if(c>=109&&c<167)return 7;
 if(c==167)return 8;
 if((c>=168&&c<175)||(c>=1296&&c<1299))return 9;
 if((c>=711&&c<833)||(c>=1125&&c<1203))return 10;
 if((c>=175&&c<179)||(c>=833&&c<837))return 11;
 if((c>=179&&c<269)||(c>=445&&c<535)||(c>=837&&c<927))return 12;
 if((c>=269&&c<445)||(c>=535&&c<711)||(c>=927&&c<1103))return 13;
 if(c>=1219&&c<1226)return 14;
 if(c>=1237&&c<1259)return 15;
 if(c>=1299&&c<1307)return 16;
 if((c>=1307&&c<1329)||(c>=1103&&c<1125))return 17;
 if((c>=1205&&c<1219)||(c>=1269&&c<1291)||c>=1350)return 18;
 return 19;
}
inline double prob(unsigned r){return (r+.5)/512.;}
inline int bound(int x){return std::clamp(x,-48,48);}
struct Core {
  int8_t map[NCTX][4][2726]{};
  uint16_t odds[97][512]{};
  double ll[512][2]{};
  Core(){
    for(int r=0;r<512;r++){
      double p=prob(r);
      for(int a=-48;a<=48;a++){
        double z=std::exp2(a/16.);
        odds[48+a][r]=std::clamp(int(512*(p*z/(1+p*(z-1)))),0,511);
      }
      ll[r][0]=-std::log2(1-p);ll[r][1]=-std::log2(p);
    }
  }
  void read(const std::string&path){
    std::ifstream s(path);if(!s)throw std::runtime_error("no E4 file");
    int n=0,c,j,t,x;
    while(s>>c>>j>>t>>x){
      if(c<0||c>=int(NCTX)||j<0||j>=4||t<0||t>2725||!x||std::abs(x)>48||map[c][j][t])throw std::runtime_error("invalid E4 row");
      map[c][j][t]=x;++n;
    }
    if(n!=4608)throw std::runtime_error("incomplete E4");
  }
  unsigned row(unsigned r,int d) const{return odds[48+bound(d)][r];}
};
inline Core core;
struct Path {
 unsigned tok[4]{},lastRow=0,prevNode=0,prevTU=0,prevPhase=0;
 unsigned epN=0,epWord=0,tick=0,ordinal=0,sinceGroup=0,external=0,preceding=0;
 unsigned last[NCTX]{},last0[G]{},last1[G]{};
 unsigned prevPlane=0,occupied=0,excess=0,visited=0,miss=0,activity=0,previous=0,prevShape=0,prevMask=0;
 unsigned run=0,sinceSig=0,sinceGt=0;
 void ep(unsigned y){++epN;epWord=(2*epWord+y)&255;}
 void push(unsigned c,unsigned p,const View&a,unsigned x){
    const unsigned f=family(c);
    if(!tok[0]||family((tok[0]>>1)-1)!=f){
      run=0;external=tok[0];preceding=lastRow;
    }
    if(a.node!=prevNode){ previous=activity;activity=0; }
    if(a.tu!=prevTU||a.plane!=prevPlane||a.node!=prevNode){
      occupied=excess=visited=miss=0;
    }
    if(f==12){ ++visited;occupied+=x;miss=x?0:miss+1; }
    if(f==13)excess+=x;
    if(f==12||f==13||f==8||f==9||f==11)activity+=x;
    prevPlane=a.plane;prevShape=a.lw+a.lh;prevMask=a.mask;
    ++run;
    if(!tok[0]||a.node!=prevNode)ordinal=0;
    if(!tok[0]||a.tu!=prevTU)sinceGroup=0;
    ++ordinal;++sinceGroup;
    last[c]=++tick;
    (x?last1:last0)[f]=tick;
    if(f==12&&x==0)sinceSig=tick;
    if(f==13&&x==1)sinceGt=tick;
    for(int i=3;i>0;--i)tok[i]=tok[i-1];
    tok[0]=2+2*c+x;lastRow=p;prevNode=a.node;prevTU=a.tu;prevPhase=a.phase;
    epN=epWord=0;
 }
 int adjust(unsigned c)const{
    int r=0;
    for(int i=0;i<4;i++)r+=core.map[c][i][tok[i]];
    return bound(r);
 }
};
// Prefix marks. Numeric features are clipped only to the stated storage domains.
struct Features {
 uint16_t f[MAXF];unsigned n=0;
 inline static const char* names[MAXF]{};
 inline static char kind[MAXF]{};
 inline void add(const char* name,unsigned x,char block){
    f[n]=uint16_t(x);names[n]=name;kind[n]=block;++n;
 }
 static unsigned bucket(unsigned n){return n?32-__builtin_clz(n):0;}
 static unsigned age(unsigned k,unsigned t){return t?bucket(k-t+1):0;}
 static unsigned id(unsigned t){return t?t/2:0;}
 static unsigned gr(unsigned t){return t?family(t/2-1)+1:0;}
 static unsigned clip(unsigned v,unsigned b=30){return std::min(b,v);}
 static unsigned delta(unsigned x,unsigned y){return x&&y?unsigned(8+int(x)-int(y)):0;}
 Features(const Path&p,unsigned c,unsigned q,const View&a,int d){
   unsigned g=family(c),h=p.tok[0],t=gr(h)==g+1;
   unsigned lx=a.lw,ly=a.lh;
   add("ctx",c,'B');add("row",q>>3,'B');add("inter",a.inter,'B');add("QP",a.qp,'B');
   add("e4shift",d+48,'D');add("e4row",core.row(q,d)>>3,'D');
   add("site",a.site,'S');add("phase",a.phase,'S');add("channel",a.channel,'S');
   add("area",lx+ly,'S');add("ratio",delta(lx,ly),'S');add("width",lx,'S');add("height",ly,'S');
   add("depth",a.depth,'S');add("qt",a.qt,'S');add("bt",a.bt,'S');
   add("parent",a.split,'S');add("child",a.part,'S');add("allowed",a.legal,'S');
   add("choices",__builtin_popcount(a.legal),'S');add("colQt",a.col,'S');
   add("leftH",delta(a.lh0,ly),'S');add("aboveW",delta(a.aw0,lx),'S');
   add("leftW",delta(a.lw0,lx),'S');add("aboveH",delta(a.ah0,ly),'S');
   add("left",a.left,'S');add("above",a.above,'S');
   add("nearCBF",int(a.left>=5)+int(a.above>=5),'S');
   add("nearSkip",int(a.left==2||a.left==6)+int(a.above==2||a.above==6),'S');
   add("nearSize",a.lh0+a.aw0,'S');
   add("implicit",a.sm,'S');add("mode",a.mode,'S');add("skip",a.skip,'S');
   add("merge",a.merge,'S');add("affine",a.affine,'S');add("tuDepth",a.td,'S');
   add("cbf",a.mask,'S');add("yLast",clip(a.ypos),'S');
   add("cLast",clip(std::max(a.bpos,a.rpos)),'S');
   add("yBand",bucket(a.ypos),'S');add("cBand",bucket(a.bpos+a.rpos),'S');
   add("plane",a.plane,'S');add("sub",clip(a.sub),'S');add("x",clip(a.x),'S');
   add("y",clip(a.y),'S');add("freq",clip(a.x+a.y,60),'S');
   add("scan",clip(a.ptr,48),'S');add("local",a.step,'S');
   add("nz",clip(a.nz),'S');add("gt",a.kind,'S');add("dq",a.state,'S');
   add("ns",a.ns,'S');add("lastGroup",a.group,'S');add("inferred",a.edge,'S');
   add("newNode",!h||a.node!=p.prevNode,'S');add("newTU",!h||a.tu!=p.prevTU,'S');
   add("nodeAge",bucket(a.node==p.prevNode?p.ordinal:0),'S');
   add("tuAge",a.tu?bucket(a.tu==p.prevTU?p.sinceGroup:0):0,'S');
   add("prevPhase",p.prevPhase,'S');
   add("src1",id(h),'P');add("src2",id(p.tok[1]),'P');
   add("src3",id(p.tok[2]),'P');add("src4",id(p.tok[3]),'P');
   add("type1",gr(h),'P');add("type2",gr(p.tok[1]),'P');
   add("type3",gr(p.tok[2]),'P');add("type4",gr(p.tok[3]),'P');
   add("bits4",(h&1)+2*(p.tok[1]&1)+4*(p.tok[2]&1)+8*(p.tok[3]&1),'P');
   add("val",h&1,'P');add("prev2",p.tok[1]&1,'P');
   add("bypassN",clip(p.epN),'T');add("bypassTail",p.epN?1+(p.epWord&7):0,'T');
   add("sameRun",t?clip(p.run,16):0,'T');add("exitType",gr(t?p.external:h),'T');
   add("exitBit",(t?p.external:h)&1,'T');add("prevP",p.lastRow>>4,'T');
   add("surprise",h&&((p.lastRow>>8)!=(h&1)),'T');
   add("exitP",(t?p.preceding:p.lastRow)>>4,'T');
   add("returnAge",age(p.tick,p.last[c]),'T');
   add("groupAge0",age(p.tick,p.last0[g]),'T');add("groupAge1",age(p.tick,p.last1[g]),'T');
   add("skipAge",age(p.tick,p.last1[3]),'T');add("resAge",age(p.tick,p.last1[8]),'T');
   add("splitAge",age(p.tick,p.last1[0]),'T');
   add("sigAge",age(p.tick,p.sinceSig),'T');add("levelAge",age(p.tick,p.sinceGt),'T');
   add("winning",p.sinceSig<p.sinceGt,'T');
   const bool same=a.tu==p.prevTU&&a.plane==p.prevPlane&&a.node==p.prevNode;
   const unsigned reach=a.plane==1?a.ypos:a.plane==2?a.bpos:a.plane==3?a.rpos:0;
   const unsigned visits=same?p.visited:0, occ=same?p.occupied:0, mass=same?p.excess:0;
   add("occupied",bucket(occ),'X');add("mass",bucket(mass),'X');
   add("density",(16*occ+4)/(1+visits),'X');
   add("excessRate",clip(8*mass/(1+occ)),'X');
   add("missRun",same?clip(p.miss):0,'X');
   add("scanned",bucket(reach>a.ptr?reach-a.ptr:0),'X');
   add("fraction",reach?clip(16*a.ptr/reach):0,'X');
   add("prevActivity",bucket(a.node!=p.prevNode?p.activity:p.previous),'X');
   add("currentActivity",bucket(a.node==p.prevNode?p.activity:0),'X');
   add("boundaryShape",a.node==p.prevNode?0:p.prevShape,'X');
   add("boundaryMask",a.node==p.prevNode?0:p.prevMask,'X');
   add("nearMin",std::min(delta(a.lw0,lx),delta(a.ah0,ly)),'X');
   add("nearMax",std::max(delta(a.lw0,lx),delta(a.ah0,ly)),'X');
   add("nearAgreement",unsigned(a.left==a.above),'X');
   add("aspect",lx>ly?lx-ly:ly-lx,'X');
   add("chromaPair",bucket(std::min(a.bpos,a.rpos)),'X');
   add("nearIntra",((a.above?(a.above-1):0)&2)+((a.left?(a.left-1):0)&2),'X');
   const int e0=core.map[c][0][h],e1=core.map[c][1][p.tok[1]],e2=core.map[c][2][p.tok[2]],e3=core.map[c][3][p.tok[3]];
   add("lagOne",48+e0,'J');add("lagTwo",48+e1,'J');add("lagTail",96+e2+e3,'J');
   add("conflict",std::abs(e0)+std::abs(e1)+std::abs(e2)+std::abs(e3)-std::abs(d),'J');
   add("arity",!!e0+!!e1+!!e2+!!e3,'J');
   if(n>MAXF)throw std::runtime_error("feature overflow");
 }
};
struct Rule { int feat=-1,val=0,lo=-1,hi=-1; };
struct Tree {
 std::vector<Rule> rows;
 int eval(const Features&v) const{
    int id=0;
    for(;;){
       const auto& z=rows[id];
       if(z.feat<0)return z.val;
       id=(v.f[z.feat]<=z.val)?z.lo:z.hi;
    }
 }
};
struct Policy {
 bool plus=false,silent=false;
 std::array<std::vector<Tree>,G> group;
 void read(const std::string&path){
    std::ifstream fp(path);int n;
    int header; if(!(fp>>header>>n)||n<0)throw std::runtime_error("bad policy");
    plus=header&1;silent=header&2;
    for(int i=0;i<n;i++){
      unsigned g,len;fp>>g>>len;
      if(g>=G||len>1024)throw std::runtime_error("bad family");
      auto& tr=group[g].emplace_back();
      tr.rows.resize(len);
      for(auto& z:tr.rows)fp>>z.feat>>z.val>>z.lo>>z.hi;
      if(!fp)throw std::runtime_error("short policy");
    }
 }
 void write(const std::string&path)const{
    std::ofstream fp(path);unsigned n=0;
    for(const auto& a:group)n+=a.size();
    fp<<(int(plus)+2*int(silent))<<" "<<n<<"\n";
    for(unsigned g=0;g<G;g++)for(const auto&tr:group[g]){
      fp<<g<<" "<<tr.rows.size()<<"\n";
      for(auto& z:tr.rows)fp<<z.feat<<" "<<z.val<<" "<<z.lo<<" "<<z.hi<<"\n";
    }
    if(!fp)throw std::runtime_error("policy write error");
 }
 unsigned eval(unsigned c,unsigned q,int d,const Features&v)const{
    if(silent&&c==1223&&v.f[36]==8)return 0;
    int a=plus?d:0;
    for(const auto&tree:group[family(c)])a+=tree.eval(v);
    return core.row(q,a);
 }
};
#ifdef E8_MODEL
inline Path livePath;
inline Policy live;
inline void live_reset(){
 static bool init=false;
 if(!init){
    if(!std::getenv("E8_BASE")||!std::getenv("E8_POLICY"))throw std::runtime_error("missing model");
    core.read(std::getenv("E8_BASE"));live.read(std::getenv("E8_POLICY"));init=true;
 }
 livePath={};
}
inline unsigned live_prior(unsigned c,unsigned q,const View&v){
 int d=live.plus?livePath.adjust(c):0;
 if(!live.silent&&live.group[family(c)].empty())return core.row(q,d);
 Features x(livePath,c,q,v,d);
 return live.eval(c,q,d,x);
}
inline void live_ep(unsigned b){livePath.ep(b);}
inline void live_done(unsigned c,unsigned q,const View&v,unsigned b){livePath.push(c,q,v,b);}
#endif
}
