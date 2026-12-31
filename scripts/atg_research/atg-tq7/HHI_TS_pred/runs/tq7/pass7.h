namespace tq7 {
inline bool ok(const TransformUnit &tu) {
  const auto &b=tu.blocks[COMP_Y]; const auto &s=*tu.cs->slice;
  return b.valid() && b.width>=4 && b.height>=4 && b.width<=32 && b.height<=32 &&
    s.m_depQuantEnabledIdc==1 && !s.m_explicitScalingListUsed && !s.m_signDataHidingEnabledFlag &&
    s.m_sps->m_bitDepths[ChannelType::LUMA]==10 && tu.lastPos[COMP_Y]>=0 &&
    tu.mtsIdx[COMP_Y]!=MtsType::SKIP && TU::getDelayedSignCoding(tu,COMP_Y) && !CU::isIBC(*tu.cu);
}
inline int unit(int q) {
  static constexpr int table[6]={16,18,20,23,25,29};
  const int j=std::clamp(q,0,55);
  return std::min(48,std::max(1,((table[j%6]<<(j/6))+32)>>6));
}
inline int pulse(int x,int t) { return 2*std::clamp(x,-t,t)-std::clamp(x,-2*t,2*t); }
}
