#pragma once
#include "CommonLib/dtrace_next.h"
#include "CommonLib/Contexts.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/UnitTools.h"
#include <map>
#include <string>
#include <cstdio>
#include <fstream>
#include <stdexcept>
namespace patcher {
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
struct Arm {
 Out coded;
 Ctx ctx{(BinProbModel_Std*)nullptr},stash;
 CtxStore<BinProbModel_Std>&models;
 BinBuffer buffer;CABACDataStore data;
 map<int,BinStoreVector> vec;
 int num=-1;
 int64_t extra=0,bins=0;
 Arm():models(static_cast<CtxStore<BinProbModel_Std>&>(ctx)){
    buffer.init(CABAC_SPATIAL_MAX_BINS,Ctx::NumberOfContexts,CABAC_SPATIAL_MAX_BINS_PER_CTX);
 }
 void encodeBin(unsigned bit,unsigned id){
    auto&m=models[id];coded.regular(bit,m.state()>>6,nullptr);m.update(bit);buffer.addBin(bit,id);bins++;
 }
 void encodeBinEP(unsigned bit){coded.bypass(bit);bins++;}
 void endPoint(CoeffCodingContext &cctx,CompID compID,unsigned posX,unsigned posY){
      unsigned ctxLast;
  unsigned groupIdxX = g_groupIdx[posX];
  unsigned groupIdxY = g_groupIdx[posY];

  unsigned maxLastPosX = cctx.maxLastPosX();
  unsigned maxLastPosY = cctx.maxLastPosY();

  for (ctxLast = 0; ctxLast < groupIdxX; ctxLast++)
  {
    encodeBin(1, cctx.lastXCtxId(ctxLast));
  }
  if (groupIdxX < maxLastPosX)
  {
    encodeBin(0, cctx.lastXCtxId(ctxLast));
  }
  for (ctxLast = 0; ctxLast < groupIdxY; ctxLast++)
  {
    encodeBin(1, cctx.lastYCtxId(ctxLast));
  }
  if (groupIdxY < maxLastPosY)
  {
    encodeBin(0, cctx.lastYCtxId(ctxLast));
  }
  if (groupIdxX > 3)
  {
    const int  log2Width        = floorLog2(cctx.width());
    const bool maxValueSignaled = (log2Width >= LOG2_SECONDARY_PREFIX_START_SIZE && groupIdxX == maxLastPosX);
    bool       isMaximum        = false;
    if (maxValueSignaled)
    {
      int ctxId =
        (compID == CompID::COMP_Y ? log2Width - LOG2_SECONDARY_PREFIX_START_SIZE : 5 + to_underlying(compID) - 1);
      isMaximum = (posX == (g_minInGroup[groupIdxX + 1] - 1));
      encodeBin((unsigned)isMaximum, Ctx::lastXSecondaryPrefix(ctxId));
      DTRACE(g_trace_ctx, D_SYNTAX, "last_sig_coeff() isMaxX=%d\n", int(isMaximum));
    }
    if (!isMaximum)
    {
      posX -= g_minInGroup[groupIdxX];
      const int ctxId  = std::max<int>(0, log2Width - LOG2_ID_SUFFIX_CTX_START_SIZE);
      const int count  = (((int)groupIdxX - 2) >> 1) - 1;
      const int maxRem = ((1 << count) - 1) << 1;
      for (int i = count; i >= 1; i--)
      {
        if (i == count)
        {
          encodeBin((posX >> i) & 1, Ctx::lastXSuffix[compID](ctxId));
        }
        else
        {
          encodeBinEP((posX >> i) & 1);
        }
        DTRACE(g_trace_ctx, D_SYNTAX, "last_sig_coeff() lastXSuffixBin(%d)=%d\n", i, (posX >> i) & 1);
      }
      if (!maxValueSignaled || posX != maxRem)
      {
        encodeBinEP(posX & 1);
        DTRACE(g_trace_ctx, D_SYNTAX, "last_sig_coeff() lastXSuffixBin(%d)=%d\n", 0, posX & 1);
      }
    }
  }
  if (groupIdxY > 3)
  {
    const int  log2Height       = floorLog2(cctx.height());
    const bool maxValueSignaled = (log2Height >= LOG2_SECONDARY_PREFIX_START_SIZE && groupIdxY == maxLastPosY);
    bool       isMaximum        = false;
    if (maxValueSignaled)
    {
      int ctxId =
        (compID == CompID::COMP_Y ? log2Height - LOG2_SECONDARY_PREFIX_START_SIZE : 5 + to_underlying(compID) - 1);
      isMaximum = (posY == (g_minInGroup[groupIdxY + 1] - 1));
      encodeBin((unsigned)isMaximum, Ctx::lastYSecondaryPrefix(ctxId));
      DTRACE(g_trace_ctx, D_SYNTAX, "last_sig_coeff() isMaxY=%d\n", int(isMaximum));
    }
    if (!isMaximum)
    {
      posY -= g_minInGroup[groupIdxY];
      const int ctxId  = std::max<int>(0, log2Height - LOG2_ID_SUFFIX_CTX_START_SIZE);
      const int count  = (((int)groupIdxY - 2) >> 1) - 1;
      const int maxRem = ((1 << count) - 1) << 1;
      for (int i = count; i >= 1; i--)
      {
        if (i == count)
        {
          encodeBin((posY >> i) & 1, Ctx::lastYSuffix[compID](ctxId));
        }
        else
        {
          encodeBinEP((posY >> i) & 1);
        }
        DTRACE(g_trace_ctx, D_SYNTAX, "last_sig_coeff() lastYSuffixBin(%d)=%d\n", i, (posY >> i) & 1);
      }
      if (!maxValueSignaled || posY != maxRem)
      {
        encodeBinEP(posY & 1);
        DTRACE(g_trace_ctx, D_SYNTAX, "last_sig_coeff() lastYSuffixBin(%d)=%d\n", 0, posY & 1);
      }
    }
  }
 }
};
struct Session{
 int num=0,n=0,pos=0;bool mute=false;
 vector<unsigned short> labels;
 FILE*hdr=nullptr;
 Out ref;
 vector<unique_ptr<Arm>> alt;
 Session(){
    hdr=fopen("terms.bin","wb");if(!hdr)abort();
    FILE*src=fopen("maps.bin","rb");
    if(src){
        if(fread(&n,4,1,src)!=1||n<1||n>32)abort();
        fseek(src,0,SEEK_END);long L=ftell(src)-4;labels.resize(L/2);fseek(src,4,SEEK_SET);
        if(fread(labels.data(),2,labels.size(),src)!=labels.size())abort();
        fclose(src);
    }
    for(int i=0;i<=n;i++)alt.emplace_back(new Arm);
 }
 ~Session(){if(pos!=int(labels.size()))abort();fclose(hdr);}
 void begin(const Slice&s,int qp,int id){
    ref=Out{};
    for(auto&a:alt){
       a->coded=Out{};a->ctx.init(qp,id);a->vec.clear();
       if(s.m_sps->m_tempCabacInitMode)a->data.loadCtxStates(&s,a->ctx);
    }
 }
 void end(){
    ref.finish();store(to_string(num)+".rbsp",ref.buf);
    int j=0;
    for(auto&a:alt){
       a->coded.finish();
       if(j==0){if(ref.buf!=a->coded.buf)throw runtime_error("baseline mismatch");}
       else store("alt"+to_string(j)+"/"+to_string(num)+".rbsp",a->coded.buf);
       j++;
    }
    ++num;
 }
 void regular(unsigned x,unsigned id,unsigned q){
    ref.regular(x,q,nullptr);if(!mute)for(auto&a:alt)a->encodeBin(x,id);
 }
 void ep(unsigned val,int len){
    for(int i=len-1;i>=0;i--){
      int bit=(val>>i)&1;ref.bypass(bit);if(!mute)for(auto&a:alt)a->encodeBinEP(bit);
    }
 }
 void finishPoint(CoeffCodingContext &cctx,const TransformUnit&tu,CompID comp,unsigned x,unsigned y){
    mute=false;
    const auto&cu=*tu.cu;const auto&s=*cu.slice;
    int h[]={num,s.m_poc,int(cctx.width()),int(cctx.height()),int(comp),int(x),int(y),int(CU::isIntra(cu)),int(CU::isIBC(cu)),int(cu.mergeFlag),int(cu.qp),int(s.m_iSliceQp),int(s.m_eSliceType),int(s.m_reverseLastSigCoeffFlag),int(cu.sbtInfo),int(cu.skip),int(cu.affine),int(cu.interDir),int(cu.mipFlag),int(cu.dimdFlag),int(cu.timdFlag),int(cu.intraDir[ChannelType::LUMA]),int(tu.blocks[comp].x),int(tu.blocks[comp].y)};
    fwrite(h,4,sizeof(h)/4,hdr);
    for(int i=0;i<=n;i++){
        if(i>0&&pos>=int(labels.size()))abort();
        unsigned code=i==0?(x+256*y):labels[pos++];
        auto&a=alt[i];
        auto start=a->bins;
        a->endPoint(cctx,comp,code&255,code>>8);
        a->extra+=a->bins-start;
    }
 }
};
inline Session&s(){static Session i;return i;}
}
