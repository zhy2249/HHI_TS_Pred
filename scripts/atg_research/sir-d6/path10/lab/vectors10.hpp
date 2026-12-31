#pragma once
#include "integer9.hpp"
#include "flat9.hpp"
#include "view9.hpp"
#include "context10.hpp"
namespace mode10{
using namespace future9;
using namespace edge7;
using namespace context10;
struct Price10{uint16_t q[2];};
inline vector<Snap>readSnap(const string&file){
 ifstream in(file,ios::binary|ios::ate);assert(in);size_t bytes=size_t(in.tellg());assert(bytes%32==0);in.seekg(0);
 vector<Snap> s(bytes/32);in.read((char*)s.data(),bytes);assert(in);return s;
}
inline string snapfile(int id){
 ostringstream os;os<<"path10/work/snap/"<<setw(3)<<setfill('0')<<id<<"/mode.data";return os.str();
}
constexpr int K10=26;
constexpr const char*names[K10]={"task","pred","mode","index","flags","aux","motion","chroma","shape","lumaLast","otherLast","joint","cbf","transform","q","plane","family","direction","u-v","radius","band","threshold","cgroup","history","probability","step"};
struct Ax {
 int8_t z[K10];
 inline void read(const Event&e,const Side&s,const Snap&u,int q,int tag){
  bool coeff=which(e)>=0;
  int l=u.pred;
  int g=l<7?l:l==7?7:l==8?8:l<=11?9:l<=13?10:l<=16?11:l<=18?12:l==19?13:l==22?15:14;
  int k=u.plane>0?u.plane-1:0;auto a=s.val;
  int ax=coeff?a[2]:e.role==10?a[7]:0,ay=coeff?a[3]:e.role==11?a[8]:0;
  int last=coeff?a[4]+a[5]:0;
  int plane=coeff?u.plane:e.plane;
  int band=coeff?logbin(ax+ay):tag==10||tag==11?min(7,ax+ay):0;
  int x=0;
  z[x++]=0;z[x++]=l;z[x++]=g;z[x++]=min(15,int(u.idx));
  z[x++]=(u.aff<<3)+min(7,int(u.sub));z[x++]=(u.aux&3)+4*int(bool(u.extra))+8*int(bool(u.detail));
  z[x++]=pack(len(u.dh),len(u.dv));z[x++]=min(int(u.chroma),63);
  z[x++]=pack(e.lw,e.lh);
  z[x++]=min(15,len(u.end[0]));
  z[x++]=pack(logbin(u.end[1]),logbin(u.end[2]));
  z[x++]=min(7,int(u.joint))+8*!!u.sbt;z[x++]=u.mask;
  z[x++]=min(15,int(u.nst[k]))+16*!!u.skip;
  z[x++]=min(31,int(u.qp)/3);z[x++]=min(7,plane);z[x++]=(u.layer==0?0:u.layer<3?1:2)+3*min(4,int(u.dq));
  z[x++]=coeff?pack(quant(ax,ax+ay+1),band):pack(e.lw,e.lh);
  z[x++]=coeff?pack(quant(a[4],last+1),logbin(last)):int(u.step);
  z[x++]=band;z[x++]=coeff?pack(band,logbin(last)):pack(band,plane);
  z[x++]=coeff?pack(a[12],min(7,ax+ay)):min(31,int(e.phase));
  z[x++]=coeff?pack(a[15],logbin(max(0,a[14]-a[15]))):int(u.step);
  z[x++]=min(63,int(e.earlier));z[x++]=q==512?4:q>>6;z[x++]=u.step;
  assert(x==K10);
 }
};
inline double pval(int r){return r==512?.5:(r+.5)/512;}
template<class Fct>void scan(const Meta&m,Fct fun){
 Input x(m);Extra s(m);auto modes=readSnap(snapfile(m.id));
 auto cost=get7<Price10>("path10/work/"+to_string(m.id)+".q",x.n);
 size_t j=0;Snap u{};
 for(size_t k=0;k<x.n;k++){
  auto e=x[k];auto&b=s[k];int y=e.y;e.y=1-y;
  if(j<modes.size()&&modes[j].at==k)u=modes[j++];
  if(!u.step)continue;
  int tag=task7(e,b);assert(u.step<8&&u.pred<=22);
  if(which(e)>=0){assert(u.step==5&&u.plane>=1&&u.plane<=3);}
  fun(e,b,u,cost[k],tag,y);
 }
 assert(j==modes.size());
}
}

