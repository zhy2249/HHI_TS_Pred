#include "catalog.h"
int main(int argc,char**argv){
 verify(argc==3,"root output");init();string root=argv[1],dir=root+"/"+argv[2];
 int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
 int plan[20];ifstream f(dir+"/widths");for(auto &x:plan)f>>x;
 verify(f.good(),"schedule");
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
    int g=order[i];
    for(int m:{1,2,3,4,6,7,8}){
       string folder=dir+"/m"+to_string(m);
       if(fs::exists(folder+"/"+to_string(g)+".value"))continue;
       Learner x;x.load(root,g);x.budget(m);x.generate(plan[g]);x.fit(folder,4,plan[g],3,2);
    }
    #pragma omp critical
    cout<<g<<" fitted"<<endl;
 }
}
