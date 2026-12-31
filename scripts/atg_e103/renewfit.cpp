#include "newfit.h"
int main(int argc,char**argv){
 verify(argc==3,"root output");init();string root=argv[1],dir=root+"/"+argv[2];
 int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
 int plan[20];ifstream f(dir+"/widths");for(auto &x:plan)f>>x;
 verify(f.good(),"schedule");
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
   int g=order[i];
   for(int m=0;m<=7;m++){
       string output=dir+"/r"+to_string(m);
       if(fs::exists(output+"/"+to_string(g)+".value"))continue;
       Learner x;x.load(root,g);x.trim(m);x.generate(plan[g]);x.fit(output,4,plan[g],3,2);
   }
   #pragma omp critical
   cout<<g<<" fitted"<<endl;
 }
}
