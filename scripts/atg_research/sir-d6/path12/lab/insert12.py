from port12 import sub
def insert12(txt):
 t=sub(txt,('  origin6::fence|=8;', '''  origin6::fence|=8;
  stage2::sign12.begin(!CU::isIntra(*tu.cu),false);'''),('  unsigned       signPattern = (signPred ?', '''  if(!signPred){
    const int width12=cctx.width();
    for(unsigned id12=0;id12<numSigns;id12++){
      int k12=sigBlkPos[id12];
      stage2::sign12.push(k12%width12,k12/width12,std::abs(int(coeff[k12])));
    }
  }
  unsigned       signPattern = (signPred ?'''),('  for (int k = numPredSigns; k < numSignsPredArea; k++)\n  {','''  if(numSignsPredArea<=numPredSigns)return;
  static Quant selectPosition12(nullptr);
  std::vector<Position> order12;
  selectPosition12.getSignPosPredArea(tu,compID,order12);
  CHECK(order12.size()!=size_t(numSignsPredArea),"inconsistent sign order");
  stage2::sign12.begin(!CU::isIntra(*tu.cu),true);
  auto known12=tu.getCoeffs(compID);
  for (int k = numPredSigns; k < numSignsPredArea; k++)
  {
    auto loc12=order12[k];
    stage2::sign12.push(loc12.x,loc12.y,std::abs(int(known12.at(loc12))));'''))
 return '#include "visible12.hpp"\n#include "CommonLib/Quant.h"\n'+t
