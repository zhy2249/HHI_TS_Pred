#include "front.h"
int main(int argc,char**argv){
 verify(argc==3,"root output");init();string root=argv[1],dir=root+"/"+argv[2];
 int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
   int g=order[i];for(int mode:{7,8,10}){
     string path=dir+"/f"+to_string(mode);
     if(fs::exists(path+"/32/"+to_string(g)+".value"))continue;
     Learner x;x.load(root,g);x.trim(mode);x.generate(32);
     for(int n:{2,4,6,9,12,16,20,25,32})x.fit(path+"/"+to_string(n),4,n,3,2);
   }
   #pragma omp critical
   cout<<g<<" assembled"<<endl;
 }
}
