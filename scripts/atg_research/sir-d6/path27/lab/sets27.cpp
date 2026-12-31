#include "CommonLib/Contexts.h"
#include <iostream>
int main(){
 static_assert(GTN==7);
 std::cout<<"type,scheme,sub,offset,rows,first,last\n";
 int phase=0;
 for(auto t:{ContextSetCfg::SigFlag,ContextSetCfg::SigFlagNST,ContextSetCfg::SigFlagCtxSetSwitch}){
  for(int i=0;i<6;i++)std::cout<<"sig,"<<phase<<','<<i<<','<<t[i].Offset<<','<<t[i].Size<<",0,0\n";
  phase++;
 }
 phase=0;
 for(auto t:{ContextSetCfg::GtxFlag,ContextSetCfg::GtxFlagNST,ContextSetCfg::GtxFlagCtxSetSwitch}){
  const int lv[4]={3,1,2,4};
  for(int i=0;i<8;i++)std::cout<<"gt,"<<phase<<','<<i<<','<<t[i].Offset<<','<<t[i].Size<<','<<lv[i/2]<<','<<(i<6?lv[i/2]:7)<<"\n";
  phase++;
 }
}
