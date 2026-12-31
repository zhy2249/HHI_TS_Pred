from data import *
base=R.parent/'atg_tq2_dq'
def make():
    key=(R/'synthesis.h').read_text().split('// Codes:')[0]
    key=key.replace('#include "shape.h"','#include "CommonLib/TrQuant.h"\n#include "CommonLib/UnitTools.h"\n#include "CommonLib/CodingStructure.h"')
    key=key.replace('namespace lift {','namespace tq2z {').replace('auto W=dct(w);auto H=dct(h);','auto W=lift::dct(w);auto H=lift::dct(h);')
    key+="""
// Integer support-conditioned synthesis lift. Only the decoded zero AC slots
// are filled. No changes to the quantization labels or the sign predictor.
inline void reconstruct(const TransformUnit &tu,CompID id,CoeffBuf buf,const QpParam&qp){
  if(id!=COMP_Y||!tu.cs->sps->m_tq2Z1||tu.lastPos[id]<=0||
     tu.mtsIdx[id]!=MtsType::DCT2_DCT2||tu.cs->slice->m_depQuantEnabledIdc!=1||
     tu.cs->slice->m_explicitScalingListUsed||tu.cs->slice->m_signDataHidingEnabledFlag||
     TU::getNstIdx(tu,id)||tu.cs->sps->m_bitDepths[ChannelType::LUMA]!=10||
     tu.cs->sps->getMaxLog2TrDynamicRange(ChannelType::LUMA)!=15)return;
  const auto&b=tu.blocks[id];const int w=b.width,h=b.height,n=w*h;
  auto ok=[](int x){return x==4||x==8||x==16||x==32;};
  if(!ok(w)||!ok(h))return;
  int q=qp.Qp(false)+1;if(q<0)return;
  int alt=TU::needsSqrt2Scale(tu,id),sh=7-q/6-getTransformShift(10,b.size(),15)+alt;
  if(sh< -8||sh>12)return;
  int scale=g_invQuantScales[alt][q%6];
  int t=divide(107019LL*scale*(1<<std::max(0,-sh)),1024LL<<std::max(0,sh));
  Plane a,b2{};int mask=0;
  for(int j=0;j<n;j++){
     a[j]=j?128*buf.at(j%w,j/w):0;
     if(a[j])mask|=1<<cls(j,w);
  }
  int reach=closure(mask);if(!reach)return;
  transform(a,w,h,true);
  bool any=false;
  for(int i=0;i<n;i++){
     auto edge=[&](int j){
       int u=clipped(a[i]-a[j],t);
       b2[i]+=u;b2[j]-=u;any|=u!=0;
     };
     if(i%w)edge(i-1);
     if(i>=w)edge(i-w);
  }
  if(!any)return;
  transform(b2,w,h,false);
  const auto X=lift::eigen(w);const auto Y=lift::eigen(h);
  const auto qbuf=tu.getCoeffs(id);
  auto scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(w)][gp_sizeIdxInfo->idxFrom(h)];
  int state=0;
  for(int j=n-1;j>=0;--j){
    int p=scan[j].idx,x=p%w,y=p/w;
    int m=std::abs(qbuf.at(x,y));
    if(p&&!m&&(reach>>cls(p,w)&1)){
      int64_t denom=int64_t(X[x]+Y[y])+(state&1?96:24)*Q;
      int z=divide(int64_t(b2[p])*Q,128*denom);
      buf.at(x,y)=std::clamp(z,-32768,32767);
    }
    state=((state&1)<<1)^((state>>1)^(m&1));
  }
}
} // namespace tq2z
"""
    (R/'SparseLift.h').write_text(key)
    def subst(s):
        return s.replace('D1','Z1').replace('d1','z1').replace('0xD2A1','0xD2B1').replace('D2A1','D2B1').replace('DQBalance','SparseLift').replace('tq2d::','tq2z::')
    s=subst((base/'package.py').read_text()).replace("if __name__=='__main__':main()", "    shutil.copy2(R/'basis_table.h',dst.parent/'basis_table.h')\nif __name__=='__main__':main()")
    (R/'package.py').write_text(s)
    s=subst((base/'native_d1.py').read_text()).replace('QP37 one local improvement and one regression; historical positions previously observed','two QP37 checks matched to D1 after local observation; no independent selection claim').replace("['method']=='Z1'","['method']=='Z1'")
    (R/'native_z1.py').write_text(s)
    s=subst((base/'release.py').read_text()).replace('len(changed)==7','len(changed)==8')
    (R/'release.py').write_text(s)
if __name__=='__main__':make()
