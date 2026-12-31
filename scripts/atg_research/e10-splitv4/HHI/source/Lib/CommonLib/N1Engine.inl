#include "N1API.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace n1 {
inline unsigned bits(unsigned x){return x ? unsigned(32-__builtin_clz(x)):0u;}
#include "N1Refs.inl"
inline int lg(unsigned x){return int(bits(x))-1;}
inline int clamp8(int x){return std::clamp(x,0,255);}
inline int quant(unsigned x){
  int k=std::max(0,lg(x)-3);
  return std::min(255,int(x>>k)+8*k);
}
void stamp(const CodingUnit &cu){
  if(!cu.Y().valid()||!isLuma(cu.chType))return;
  auto &p=*cu.cs->picture;
  const auto &v=cu.Y();
  const unsigned lines=(p.getPicHeightInLumaSamples()+3)/4;
  const unsigned stride=(p.getPicWidthInLumaSamples()+3)/4;
  if(p.n1Poc!=p.m_poc || p.n1Grid.size()!=size_t(lines)*stride || (v.x==0&&v.y==0)){
    p.n1Grid.assign(size_t(lines)*stride,0);
    p.n1Stride=stride;p.n1Poc=p.m_poc;
  }
  const unsigned a=unsigned(v.x)>>2,b=std::min(stride,(unsigned(v.x)+v.width+3)>>2);
  const uint8_t code=uint8_t(lg(v.width)*16+lg(v.height));
  for(unsigned j=unsigned(v.y)>>2;j<std::min(lines,(unsigned(v.y)+v.height+3)>>2);++j)
    if(a<b)std::fill_n(&p.n1Grid[size_t(j)*stride+a],b-a,code);
}
// Sample two end contacts and two interior positions on each causal edge.
// The geometry is compared with the current candidate, never with its children.
static void spatial(uint8_t *x,const CodingStructure &cs,const Partitioner& part,const CodingUnit* l,const CodingUnit* a){
  auto ch=part.chType;const auto &r=part.currArea().block(ch);
  const unsigned slice=cs.slice->m_independentSliceIdx,tile=cs.pps->getTileIdx(part.currArea().lumaPos());
  for(int e=0;e<2;e++){
    auto u=e?a:l;if(!u)continue;
    auto *t=x+2+10*e;
    const int length=e?r.width:r.height,perp=e?r.height:r.width;
    const auto &s=u->block(ch);const int len=e?s.width:s.height,across=e?s.height:s.width;
    const int rel=e?s.x-r.x:s.y-r.y;
    t[0]=16+lg(length)-lg(len);t[1]=16+lg(perp)-lg(across);
    t[2]=lg(len)+lg(across);t[3]=16+lg(s.width)-lg(s.height);
    t[4]=1+8*std::min(len+rel,length)/length;
    t[5]=unsigned(rel<0)+2*unsigned(rel+len>length)+4*unsigned((rel+len)*2==length);
    int end=rel+len,pieces=1,below=0,narrow=0,extent=0;
    for(int j=0;j<4;j++){
      int off=length*j/4;
      if(off>=end){
        Position q=e?r.pos().offset(off,-1):r.pos().offset(-1,off);
        u=cs.getCURestricted(q,r.pos(),slice,tile,ch);if(!u)break;
        const auto &v=u->block(ch);
        end=e?int(v.x-r.x)+int(v.width):int(v.y-r.y)+int(v.height);++pieces;
      }
      const auto &v=u->block(ch);
      extent+=lg(v.width)+lg(v.height);
      below+=v.width*v.height<r.width*r.height;narrow+=int(e?v.height:v.width)<perp;
    }
    t[6]=pieces;t[7]=below;t[8]=narrow;t[9]=extent;
  }
  x[22]=x[8]+x[18];x[23]=x[9]+x[19];x[24]=x[11]+x[21];
  x[25]=32+int(x[2])+x[3]-int(x[12])-x[13];
}
static void path(uint8_t*x,const CodingStructure&cs,const Partitioner&part,const bool*can){
  const auto &r=part.currArea().block(part.chType);
  const auto &lv=part.getPartStack();const int last=int(lv.size())-1;
  int w=lg(r.width),h=lg(r.height);unsigned legal=0;
  for(unsigned j=0;j<6;j++)legal|=unsigned(can[j])<<j;
  x[26]=w;x[27]=h;x[28]=w+h;x[29]=16+w-h;x[30]=part.currDepth;x[31]=part.currQtDepth;
  x[32]=part.currBtDepth;x[33]=part.currMtDepth;x[34]=legal;x[35]=__builtin_popcount(legal);
  x[36]=unsigned(lv[last].split);x[37]=part.currPartIdx();
  x[38]=x[37]?unsigned(lv[last].firstSubPartSplit)+1:0;
  x[39]=last>0?unsigned(lv[last-1].split):0;
  x[40]=last>0?unsigned(lv[last-1].idx):0;
  x[41]=x[36]*4+x[37];x[42]=x[39]*8+x[36];x[43]=to_underlying(part.chType);
  x[44]=unsigned(cs.slice->isIntra());x[45]=clamp8(64+cs.slice->m_iSliceQp);
  x[46]=part.currImplicitBtDepth;x[47]=part.currDepth*8+x[36];
}
static bool shape(uint8_t *x,const CompArea &r,const Picture&pic){
  if(pic.n1Grid.empty()||pic.n1Poc!=pic.m_poc)return false;
  int w=lg(r.width),h=lg(r.height),lo=31,hi=0,small=0,wide=0,thin=0,lt=0,gt=0,sum=0,quadrant[4]{};
  const auto &grid=pic.n1Grid;unsigned valid=0;
  for(int j=0;j<5;j++){
    int u=r.x+((r.width*(j==4?2:2*(j&1)+1))>>2),v=r.y+((r.height*(j==4?2:(j&2)+1))>>2);
    if(u<0||v<0||u/4>=pic.n1Stride)continue;
    size_t k=size_t(v/4)*pic.n1Stride+u/4;if(k>=grid.size()||!grid[k])continue;
    int a=grid[k]>>4,b=grid[k]&15;
    int ar=a+b;sum+=ar;lo=std::min(lo,ar);hi=std::max(hi,ar);
    small+=ar<w+h;wide+=a>b;thin+=b>a;lt+=a<w;gt+=b<h;++valid;
    if(j!=4)quadrant[j]=ar;
    else{x[48]=a;x[49]=b;x[50]=ar;x[51]=16+a-b;x[52]=32+w+h-ar;x[53]=16+w-a;x[54]=16+h-b;}
  }
  if(valid!=5){std::fill_n(x+48,20,uint8_t(0));return false;}
  x[55]=lo;x[56]=hi;x[57]=hi-lo;x[58]=sum;x[59]=96+5*(w+h)-sum;
  x[60]=small;x[61]=wide;x[62]=thin;x[63]=lt;x[64]=gt;
  x[65]=std::abs(quadrant[0]+quadrant[1]-quadrant[2]-quadrant[3]);
  x[66]=std::abs(quadrant[0]+quadrant[2]-quadrant[1]-quadrant[3]);x[67]=x[65]>x[66];
  return true;
}
static void texture(uint8_t*x,const CompArea&r,const TemporalPair&pr,const Slice&sl){
  const auto &pic=*pr.primary;const Picture *p2=pr.secondary;
  const auto a=pic.getRecoBuf(COMP_Y),b=p2?p2->getRecoBuf(COMP_Y):a;
  int w=r.width,h=r.height,area=lg(w)+lg(h),qp=sl.m_iSliceQp;
  int dx=0,dy=0,maxg=0,minv=65535,maxv=0,sad=0,peak=0,warp=0,curve=0,sum=0;
  int local[4]{},flow[4]{},valid=0,bi=0,mvpeak=0,sx=0,sy=0;
  int coord[4][2]{},drift=0;
  for(int k=0;k<4;k++){
    int cx=r.x+((w*(2*(k&1)+1))>>2),cy=r.y+((h*((k&2)+1))>>2);
    const auto &mi=pic.m_cs->getMotionInfo(Position(cx,cy));
    int tx=0,ty=0;
    if(!mi.isIBCmot&&mi.isInter){
      auto list=mi.refIdx[RPL0]>=0?RPL0:RPL1;int base=motionBaseline(pic,p2,mi,list);
      if(base){
        int u=mi.mv[list].getHor(),v=mi.mv[list].getVer();
        coord[k][0]=u;coord[k][1]=v;valid++;bi+=mi.interDir==3;
        mvpeak=std::max(mvpeak,std::abs(u)+std::abs(v));
        if(p2){
          auto scale=[&](int y){
            int64_t q=int64_t(y)*(int64_t(pic.m_poc)-p2->m_poc),d=int64_t(base)*16;
            if(d<0){d=-d;q=-q;}
            return int(std::clamp<int64_t>((q+(q<0?-d/2:d/2))/d,-256,256));
          };
          tx=scale(u);ty=scale(v);drift+=int(tx!=0||ty!=0);
        }
      }
    }
    for(int j=0;j<4;j++){
      const int u=r.x+((w*(4*(k&1)+2*(j&1)+1))>>3),v=r.y+((h*(2*(k&2)+(j&2)+1))>>3);
      auto q=&a.buf[v*a.stride+u];
      int z=*q,ax=std::abs(z-q[-1]),ay=std::abs(z-q[-a.stride]);
      int diff=std::abs(z-int(b.buf[v*b.stride+u]));
      int est=std::abs(z-int(b.buf[std::clamp(v+ty,0,int(b.height)-1)*b.stride+std::clamp(u+tx,0,int(b.width)-1)]));
      dx+=ax;dy+=ay;maxg=std::max(maxg,ax+ay);local[k]+=ax+ay;
      sum+=z;minv=std::min(minv,z);maxv=std::max(maxv,z);
      peak=std::max(peak,diff);sad+=diff;warp+=est;flow[k]+=est;
      curve+=std::abs(z-q[-1]-q[-a.stride]+q[-a.stride-1]);
    }
  }
  for(int k=0;k<4;k++){
    sx+=std::abs(coord[k][0]-coord[k^1][0]);sy+=std::abs(coord[k][1]-coord[k^2][1]);
  }
  int variation=0;
  for(int j=1;j<4;j++)variation+=std::abs(coord[j][0]-coord[0][0])+std::abs(coord[j][1]-coord[0][1]);
  const auto cost=[&](int z){return clamp8(64+6*int(bits(z))-qp);};
  x[68]=pr.distance;x[69]=pr.span;x[70]=pr.arrangement;x[71]=pr.qualityGap;x[72]=pr.intra;
  x[73]=quant(maxv-minv);x[74]=quant(dx);x[75]=quant(dy);x[76]=quant(dx+dy);x[77]=quant(maxg);
  x[78]=quant(curve);x[79]=quant(sad);x[80]=quant(peak);x[81]=quant(warp);
  x[82]=64*dx/(dx+dy+1);x[83]=64*warp/(warp+sad+1);x[84]=quant(sum/16);
  x[85]=cost(maxv-minv);x[86]=cost(dx+dy);x[87]=cost(sad);x[88]=cost(warp);
  x[89]=valid;x[90]=bi;x[91]=drift;x[92]=quant(mvpeak);x[93]=quant(variation);
  x[94]=quant(sx);x[95]=quant(sy);x[96]=clamp8(x[76]+2*area);x[97]=clamp8(x[81]+2*area);
  auto spatialVar=[](uint8_t*t,int*a0){
    t[0]=quant(*std::max_element(a0,a0+4));t[1]=quant(*std::min_element(a0,a0+4));
    t[2]=quant(std::abs(a0[0]+a0[1]-a0[2]-a0[3]));t[3]=quant(std::abs(a0[0]+a0[2]-a0[1]-a0[3]));
    t[4]=t[2]>t[3];
  };
  spatialVar(x+98,local);spatialVar(x+103,flow);
}
// J only observes comparisons, residuals and agreement statistics.
static void consistency(uint8_t*x){
  int count=(x[2]!=0)+(x[12]!=0);
  int s=(x[11]+x[21]+2*count)/(4*count),t=(x[58]+2)/5;
  int vert=int(x[3])+x[12]-x[2]-x[13],shapeT=int(x[51])-16;
  int pressure=5*x[23]-4*count*x[60];
  int activity=int(x[86])+x[88]-180;
  x[108]=32+s-t;x[109]=32+s-x[50];x[110]=std::abs(s-t);
  x[111]=48+pressure;x[112]=std::abs(pressure);x[113]=(x[23]>2*count)+2*(x[60]>=3);
  x[114]=x[23]*x[60];x[115]=x[22]*x[57];x[116]=64+vert-2*shapeT;
  x[117]=unsigned(vert>0)+2*unsigned(shapeT>0)+4*unsigned(x[82]>32);
  x[118]=clamp8(70+int(x[82])+3*vert);
  x[119]=clamp8(96+activity+3*s);x[120]=clamp8(96+activity+3*t);
  x[121]=clamp8(x[81]+4*t);x[122]=clamp8(x[81]+4*s);
  x[123]=clamp8(x[93]+4*std::abs(s-t));x[124]=clamp8(96+int(x[86])-5*int(x[22]));
  x[125]=clamp8(32+int(x[87])+pressure);x[126]=clamp8(96+int(x[83])+pressure);
  x[127]=(x[8]>1)+2*(x[18]>1)+4*x[67]+8*x[102]+16*x[107];
}
void gather(Input&v,const CodingStructure&cs,const Partitioner&part,const bool*can,const CodingUnit*l,const CodingUnit*u){
  auto x=v.x; std::memset(x,0,D);v.active=0;
  if(v.mode&17){spatial(x,cs,part,l,u);if(l||u)v.active|=1;}
  if(v.mode&2){path(x,cs,part,can);v.active|=2;}
  if(!(v.mode&28)||!isLuma(part.chType))return;
  const auto &q=part.currArea().Y();
  auto refs=selectReferences(*cs.slice);
  if(!refs.primary||q.x<0||q.y<0||q.width<8||q.height<8)return;
  const auto &pic=*refs.primary;
  if(q.x+int(q.width)>int(pic.getPicWidthInLumaSamples())||q.y+int(q.height)>int(pic.getPicHeightInLumaSamples()))return;
  if(refs.secondary&&(refs.secondary->getPicWidthInLumaSamples()!=pic.getPicWidthInLumaSamples()||
     refs.secondary->getPicHeightInLumaSamples()!=pic.getPicHeightInLumaSamples()))refs.secondary=nullptr;
  if((v.mode&20)&&shape(x,q,pic))v.active|=4;
  if(v.mode&24){texture(x,q,refs,*cs.slice);v.active|=8;}
  if((v.mode&16)&&(v.active&13)==13){consistency(x);v.active|=16;}
}
#include "SplitInputs.inl"
#ifdef N1_CAPTURE
unsigned predict(const Input&,unsigned,unsigned raw){return raw;}
void record(const Input&v,unsigned c,unsigned raw,unsigned bin){
  static FILE* stream=std::fopen("n1.dat","wb");
  v.x[0]=uint8_t(c);v.x[1]=uint8_t(raw>>1);
  uint8_t head[]={uint8_t(v.active),uint8_t(bin),uint8_t(raw),uint8_t(raw>>8)};
  if(!stream || std::fwrite(head,4,1,stream)!=1 || std::fwrite(v.x,D,1,stream)!=1)std::abort();
}
#else
#include "N1Tables.inl"
#endif
}
