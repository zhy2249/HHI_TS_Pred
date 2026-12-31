#include "boundfit.h"
using namespace fold;
int main(int argc,char**argv){
  verify(argc==3,"root,output");
  init();
  string root=argv[1],dir=root+"/"+argv[2];
  for(auto k:{"wide","cap","thin","edge"})fs::create_directories(dir+"/"+k);
  const int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
  #pragma omp parallel for schedule(dynamic)
  for(int i=0;i<20;i++){
    int g=order[i];
    Learner z;z.load(root,g);
    int n=g<=3||g==10?20:g==12||g==13||g==16?8:13;
    int lean=g<=3||g==10?9:g==12||g==13||g==16?3:6;
    z.generate(n);
    z.optimize(dir+"/wide",n,true,0.,2);
    z.optimize(dir+"/cap",n,false,.65,2);
    z.optimize(dir+"/thin",lean,true,0.,2);
    z.optimize(dir+"/edge",lean,false,.65,2);
    #pragma omp critical
    cout<<g<<" fitted"<<endl;
  }
}
