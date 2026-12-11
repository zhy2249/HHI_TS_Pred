#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "CommonLib/TsR13DecodeObservation.h"
#include "CommonLib/UnitTools.h"
#include <array>
#include <cstdio>
#include <fstream>
#include <map>
namespace TsR57
{
struct Pixel { int16_t pred=0,res=0,pre=0;uint8_t kind=0;
#ifdef TS_R60_COPY
  int16_t refPoc=-1,refValue=0;uint8_t strict=0;
#endif
};
struct Trace
{
  bool candidate=false,ready=false,differentRange=false;
  int poc=-1,width=0,height=0,lo=0,hi=0,bd=0;
  std::string dir;
  std::vector<int16_t> lut;
  std::vector<Pixel> pixels;
#ifdef TS_R60_COPY
  std::array<std::vector<int16_t>,32> originalHistory,filteredHistory;
  std::ifstream filteredFile;
#endif
  std::map<std::array<int,3>,std::array<uint64_t,3>> motion;
  Trace()
  {
    const char *path=std::getenv("HHI_R57_FRAMES");CHECK(!path,"missing private reference data directory");dir=path;
    const char *m=std::getenv("HHI_R57_CANDIDATE");candidate=m && m[0]=='1';
#ifdef TS_R60_COPY
    if(candidate){const char *f=std::getenv("HHI_R60_SOURCE");CHECK(!f,"missing actual MCTF inputs");filteredFile.open(f,std::ios::binary);CHECK(!filteredFile,"invalid MCTF inputs");}
#endif
  }
  void begin(const Picture &pic)
  {
    if(poc==pic.m_poc)return;
    const auto plane=pic.getRecoBuf().Y();poc=pic.m_poc;width=plane.width;height=plane.height;ready=false;differentRange=false;
    pixels.assign(width*height,Pixel{});lut.clear();
  }
  template<class Lut> void record(const CodingUnit &cu,const CompArea &a,const CPelBuf &pred,const CPelBuf &res,
                                  const ClpRng &range,const Lut &inverse,unsigned kind)
  {
    if(a.compID!=COMP_Y)return;
    begin(*cu.cs->picture);
    const bool remap=cu.slice->m_lmcsEnabledFlag;
    if(!ready){
      ready=true;lo=range.min;hi=range.max;bd=range.bd;lut.resize(1u<<bd);
      for(unsigned i=0;i<lut.size();++i)lut[i]=remap?inverse[i]:int(i);
    }else if(lo!=range.min || hi!=range.max || bd!=range.bd)differentRange=true;
    for(unsigned y=0;y<a.height;++y)for(unsigned x=0;x<a.width;++x){
      if(int(a.x+x)>=width || int(a.y+y)>=height)continue;
      auto &v=pixels[(a.y+y)*width+a.x+x];CHECK(v.kind,"two luma reconstruction owners");
      v.pred=pred.at(x,y);v.res=res.at(x,y);v.kind=kind;
      int q=std::clamp(int(v.pred)+int(v.res),range.min,range.max);v.pre=remap?inverse[q]:q;
    }
  }
  void collectMotion(const CodingUnit &cu)
  {
    const auto &area=cu.Y();if(!area.valid() || CU::isIntra(cu) || !CU::isInter(cu))return;
    begin(*cu.cs->picture);
    auto m=cu.getMotionBuf();if(!m.width || !m.height)return;
    const int pitchX=area.width/m.width,pitchY=area.height/m.height;
    auto image=cu.cs->picture->getRecoBuf().Y();
    for(unsigned y=0;y<m.height;++y)for(unsigned x=0;x<m.width;++x){
      int ww=std::clamp(int(image.width)-area.x-int(x)*pitchX,0,pitchX),hh=std::clamp(int(image.height)-area.y-int(y)*pitchY,0,pitchY);
      const auto &mi=m.at(x,y);if(!mi.isInter || mi.isIBCmot || !ww || !hh)continue;
      int used[2]={-1,-1};bool still[2]={false,false};
      for(unsigned l=0;l<2;++l)if((mi.interDir&(1<<l)) && mi.refIdx[l]>=0 && mi.refIdx[l]<cu.slice->m_numRefIdx[l]){
        used[l]=cu.slice->getRefPic(RefPicList(l),mi.refIdx[l])->m_poc;
        still[l]=mi.mv[l].getHor()==0 && mi.mv[l].getVer()==0;
      }
#ifdef TS_R60_COPY
      const int l0=used[0]>=0?0:1,other=1-l0;
      if(used[l0]>=0 && used[l0]<poc && still[l0] && (used[other]<0 || (used[other]==used[l0] && still[other])))
      {
        const auto ref=cu.slice->getRefPic(RefPicList(l0),mi.refIdx[l0])->getRecoBuf().Y();
        const bool strict=used[other]<0 && !cu.affine && !cu.geoFlag && !cu.ciipFlag && !cu.gpmIntraFlag &&
          !cu.obmcFlag && !cu.licFlag && !cu.cs->pps->m_useWP && !cu.cs->pps->m_useBiWP;
        if(int(ref.width)==width && int(ref.height)==height){
          int ox=area.x+x*pitchX,oy=area.y+y*pitchY;
          for(int yy=oy;yy<oy+hh;++yy)for(int xx=ox;xx<ox+ww;++xx){
            auto &point=pixels[yy*width+xx];point.refPoc=int16_t(used[l0]);point.refValue=ref.at(xx,yy);point.strict=uint8_t(strict);
          }
        }
      }
#endif
      for(unsigned l=0;l<2;++l){
        if(used[l]<0 || (l && used[0]==used[1]))continue;
        bool bi=used[1-l]>=0 && used[1-l]!=used[l];auto &v=motion[{cu.slice->m_poc,used[l],int(bi)}];
        v[0]+=ww*hh;v[1]+=still[l]?ww*hh:0;++v[2];
      }
    }
  }
  template<class T> static void transfer(std::fstream &s,T *data,size_t n,bool write)
  {
    if(write)s.write(reinterpret_cast<const char*>(data),n*sizeof(T));else s.read(reinterpret_cast<char*>(data),n*sizeof(T));
    CHECK(!s,"incomplete reference buffer");
  }
  void before(Picture &p)
  {
    begin(p);auto buf=p.getRecoBuf().Y();
    const auto *org=TsR13DecodeObservation::originalFrame(p);CHECK(!org,"missing measured source");
    int unmatched=0;
    for(int y=0;y<height;++y)for(int x=0;x<width;++x){
      auto &v=pixels[y*width+x];const int actual=buf.at(x,y);
      if(!v.kind || v.pre!=actual){v.kind=0;++unmatched;}
      v.pre=actual;
    }
    std::string path=dir+"/p"+std::to_string(poc)+".bin";
    std::fstream s(path,candidate?(std::ios::in|std::ios::binary):(std::ios::out|std::ios::binary|std::ios::trunc));
    CHECK(!s,"cannot open temporary reconstruction pair");
    std::array<int,7> head={poc,width,height,lo,hi,bd,int(differentRange)};
    if(!candidate){
      transfer(s,head.data(),head.size(),true);transfer(s,lut.data(),lut.size(),true);transfer(s,pixels.data(),pixels.size(),true);
      std::fprintf(stderr,"R57_CHECK %d %d %zu\n",poc,unmatched,pixels.size());return;
    }
    std::array<int,7> base{};transfer(s,base.data(),base.size(),false);
    CHECK(base[0]!=poc || base[1]!=width || base[2]!=height || base[5]!=bd,"different picture coordinates");
    std::vector<int16_t> oldLut(lut.size());transfer(s,oldLut.data(),lut.size(),false);
    std::vector<Pixel> old(pixels.size());transfer(s,old.data(),old.size(),false);
#ifdef TS_R60_COPY
    CHECK(poc<0 || poc>=32,"unregistered temporal transport horizon");
    originalHistory[poc].assign(org->plane[0].begin(),org->plane[0].end());
    auto &ff=filteredHistory[poc];ff.resize(pixels.size());std::vector<unsigned char> raw(2*ff.size());
    filteredFile.seekg(std::streamoff(2*ff.size()*poc));filteredFile.read(reinterpret_cast<char*>(raw.data()),raw.size());
    CHECK(!filteredFile,"truncated earlier filtered source");
    for(size_t j=0;j<ff.size();++j)ff[j]=int16_t(unsigned(raw[2*j])+(unsigned(raw[2*j+1])<<8));
    std::map<std::array<int,3>,std::array<int64_t,10>> transport;
    auto sign=[](int64_t v){return (v>0)-(v<0);};
    for(size_t j=0;j<old.size();++j){
      const auto &a=old[j],&b=pixels[j];
      if(!a.kind || !b.kind || a.res || b.res || a.refPoc<0 || a.refPoc!=b.refPoc || a.pre!=a.refValue || b.pre!=b.refValue)continue;
      const int r=a.refPoc;CHECK(originalHistory[r].size()!=old.size(),"source of a true reference is unavailable");
      const int64_t o=org->plane[0][j],prior=originalHistory[r][j],f=filteredHistory[r][j],dl=int(b.pre)-int(a.pre);
      auto &v=transport[{r,int(a.strict&&b.strict),int(prior!=f)}];++v[0];if(!dl)continue;++v[1];
      const int64_t prev=dl*(2*(int(a.pre)-prior)+dl),filtered=dl*(2*(int(a.pre)-f)+dl),now=dl*(2*(int(a.pre)-o)+dl);
      CHECK(now-prev!=2*dl*(prior-o) || now-filtered!=2*dl*(f-o),"measured reference error cross term");
      v[2]+=now;v[3]+=prev;v[4]+=filtered;v[5]+=dl*dl;v[6]+=std::abs(now-prev);v[7]+=std::abs(now-filtered);
      v[8]+=sign(now)==sign(prev);v[9]+=sign(now)==sign(filtered);
    }
    for(const auto &it:transport){
      std::fprintf(stderr,"R60_E %d %d %d %d",poc,it.first[0],it.first[1],it.first[2]);
      for(auto v:it.second){std::fprintf(stderr," %lld",(long long)v);}std::fputc('\n',stderr);
    }
#endif
    const bool comparable=base[3]==lo && base[4]==hi && !differentRange && !base[6] && lut==oldLut;
    std::map<std::array<int,4>,std::array<int64_t,7>> sum;
    for(size_t i=0;i<old.size();++i){
      const auto &a=old[i],&b=pixels[i];int o=org->plane[0][i];
      const int64_t ea=int(a.pre)-o,eb=int(b.pre)-o;bool valid=comparable && a.kind && b.kind;
      int pattern=valid?(int(a.pred!=b.pred)+2*int(a.res!=b.res)):0;
      auto &v=sum[{int(a.kind),int(b.kind),int(valid),pattern}];
      ++v[0];v[1]+=a.pre!=b.pre;v[2]+=ea*ea;v[3]+=eb*eb;
      if(valid){
        const int64_t ep=lut[std::clamp(int(b.pred)+int(a.res),lo,hi)]-o;
        const int64_t er=lut[std::clamp(int(a.pred)+int(b.res),lo,hi)]-o;
        const int64_t dp=ep*ep-ea*ea,dr=er*er-ea*ea;
        v[4]+=dp;v[5]+=dr;v[6]+=eb*eb-ea*ea-dp-dr;
      }
    }
    for(const auto &kv:sum){std::fprintf(stderr,"R57_PAIR %d",poc);for(int z:kv.first)std::fprintf(stderr," %d",z);
      for(auto v:kv.second){std::fprintf(stderr," %lld",(long long)v);}std::fputc('\n',stderr);}
  }
  ~Trace(){for(const auto &it:motion){const auto &k=it.first;const auto &v=it.second;
      std::fprintf(stderr,"R57_MOTION %d %d %d %llu %llu %llu\n",k[0],k[1],k[2],(unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2]);}}
};
inline thread_local Trace observed;
}
