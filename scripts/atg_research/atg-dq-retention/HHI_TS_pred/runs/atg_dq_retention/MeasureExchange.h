#pragma once
#include "Exchange.h"
#include "EncoderLib/CABACWriter.h"
#include "EncoderLib/BinEncoder.h"
namespace ret{
struct Lab{
 BitEstimator_Std bins;
 CABACWriter writer{bins,nullptr};
};
struct Row{
 Score extra[5]{};int hits[2]{};
 int last=-1,K=0,dnz=0,ham=0,lo=-1,hi=-1,sg=0;
 Score raw=0,D=0,bits=0;
 uint64_t hash=0;
};
template<class Eval>
void measure(TrQuant&tr,TransformUnit&tu,const QpParam&qp,Distortion D0,double lambda,bool bif,const std::vector<Pel>*lut,Eval eval){
  FILE*aux=twins::report();require(aux,55);
  auto&t=tap();auto &v=t.snap;Unit&u=*v.u;
  require(v.lambda==lambda,20);
  const CompID c=COMP_Y;const auto&b=tu.blocks[c];
  const int n=u.n(),L=tu.lastPos[c];auto*q=tu.getCoeffs(c).buf;
  Word base(q,q+n);
  int srcDiff=0;
  for(int i=0;i<n;i++)srcDiff+=v.x[i]!=u.data[7*i+5];
  unsigned old=tu.numPredAreaSigns[c];auto signs=tu.getSignsPredArea(c);
  std::vector<uint8_t> saved(signs,signs+(old&65535));
  auto restore=[&](){
    tu.lastPos[c]=L;std::copy(base.begin(),base.end(),q);tu.numPredAreaSigns[c]=old;
    std::copy(saved.begin(),saved.end(),signs);
  };
  Trace g;replay(tu,qp,v,g);
  static Lab lab;
  auto&writer=lab.writer;
  auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(b.width)][gp_sizeIdxInfo->idxFrom(b.height)];
  std::map<Word,Row> cost;
  int seq=++t.serial,valid=0,invalid=0;
  std::stable_sort(g.paths.begin(),g.paths.end(),[](const Cand&x,const Cand&y){return x.mode<y.mode;});
  for(auto&a:g.paths){
    auto [it,fresh]=cost.try_emplace(a.q);auto&w=it->second;
    if(fresh){
      restore();std::copy(a.q.begin(),a.q.end(),q);
      int last=-1,st=0;
      w.hash=1469598103934665603ULL;
      for(int j=n-1;j>=0;j--){
         int p=scan[j].idx;int x=q[p],orig=base[p];
         if(x){w.K++;if(last<0)last=j;}
         w.hash=(w.hash^uint32_t(x))*1099511628211ULL;
         w.dnz+=(x!=0)!=(orig!=0);
         if(x!=orig){w.ham++;w.lo=j;w.hi=std::max(w.hi,j);}
         st=((st&1)<<1)^((st>>1)^(std::abs(x)&1));
      }
      if(a.end>=0)require(st==a.end,21);
      if(last<0){invalid++;continue;}
      tu.lastPos[c]=last;
      tr.prdCoeffSigns(tu,c,lut);
      if(!a.mode)require(tu.numPredAreaSigns[c]==old && std::equal(saved.begin(),saved.end(),signs),22);
      writer.getCtx()=v.ctx;writer.resetBits();CUCtx cc;
      cc.isDQPCoded=true;cc.isChromaQpAdjCoded=true;
      writer.residual_coding_last(tu,c,&cc);writer.residual_coding_coef(tu,c,&cc);
      writer.residual_coding_sign(tu,c);
      const MtsType tt=tu.mtsIdx[c];
      if(isMTS(tt)){
        int cls=cc.mtsCoeffAbsSum>32?2:(cc.mtsCoeffAbsSum>6);
        if(!cc.mtsLastScanPos||cc.violatesMtsCoeffConstraint||
          (CU::isIntra(*tu.cu)&&int(tt)-int(MtsType::MTS_1)>=int(MTS_NCANDS[cls]))){invalid++;continue;}
      }
      if(isNST(tt)&&(!cc.lfnstLastScanPos||cc.violatesLfnstConstrained[ChannelType::LUMA])){invalid++;continue;}
      writer.nst_idx(tu,cc);writer.mts_idx(tu,cc);
      w.bits=writer.getEstFracBits();
      alignas(64) Pel tmp[1024];PelBuf rec(tmp,b);
      tr.invTransformNxN(tu,c,rec,qp,false);
      for(int i=0;i<n;i++){
          if(!a.mode)require(tmp[i]==u.data[i*7+2],23);
          int e=u.data[7*i]-std::clamp(u.data[7*i+1]+int(tmp[i]),0,1023);w.raw+=e*e;
          w.sg+=(q[i]*base[i]<0);
      }
      w.D=eval(rec);
      if(!a.mode)require(w.D==Score(D0),24);
      if(a.mode<=3){
        for(int k=1;k<=5;k++){
           twins::mode=k;
           tr.invTransformNxN(tu,c,rec,qp,false);
           twins::mode=0;
           w.extra[k-1]=eval(rec);
           w.hits[0]=twins::hits[0];w.hits[1]=twins::hits[1];
        }
      }
      w.last=last;
      valid++;
    }
    if(w.last<0)continue;
    if(a.mode<=3)fprintf(aux,"%d,%d,%d,%lld,%lld,%lld,%lld,%lld\n",seq,w.hits[0],w.hits[1],(long long)w.extra[0],(long long)w.extra[1],(long long)w.extra[2],(long long)w.extra[3],(long long)w.extra[4]);
    fprintf(t.f,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%lld,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%lld,%lld,%llu\n",
      seq,u.id,a.mode,a.end,a.j,a.state,a.kind,a.prev,a.mag,a.from,a.rank,(long long)a.gap,(long long)a.surplus,
      a.rem,a.rice,w.last,w.K,w.dnz,w.ham,w.lo,w.hi,w.sg,(long long)w.raw,(long long)w.D,(long long)w.bits,(unsigned long long)w.hash);
  }
  fprintf(t.logs,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.17g,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
     seq,u.id,u.h[0],b.x,b.y,int(b.width),int(b.height),u.h[15],u.h[8],u.h[5],L,u.h[7],lambda,int(bif),g.first,g.nEdges,g.losers,g.splices,g.forces,valid,invalid,srcDiff,g.orig);
  if(seq%100==0){fflush(t.f);fflush(t.logs);}
  restore();v.u=nullptr;
}
}
