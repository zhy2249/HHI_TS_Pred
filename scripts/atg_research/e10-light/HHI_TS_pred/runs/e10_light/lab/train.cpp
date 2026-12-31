#include "boundfit.h"
using namespace fold;
int main(){
 init();
 for(auto k:{"wide","mid","small"})fs::create_directories(string("vrm/")+k);
 const int order[20]={0,1,10,2,3,6,7,9,12,13,16,4,5,15,14,19,17,18,11,8};
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
  int g=order[i];
  if (fs::exists("vrm/small/"+to_string(g)+".bound") && fs::file_size("vrm/small/"+to_string(g)+".bound")>0) continue;Learner z;z.load("inter",g);
  int wide=g<=3||g==10?20:(g==12||g==13||g==16?6:12);
  int mid=g<=3||g==10?12:(g==12||g==13||g==16?3:7);
  int small=g<=3||g==10?6:(g==12||g==13||g==16?1:3);
  z.generate(wide);
  z.optimize("vrm/wide",wide,true,0.,2);
  z.optimize("vrm/mid",mid,true,0.,2);
  z.optimize("vrm/small",small,true,0.,2);
  #pragma omp critical
  cout<<g<<" done"<<endl;
 }
}
