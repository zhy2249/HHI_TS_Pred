#include "fit103.h"
int main(int argc,char**argv){
 verify(argc==3,"root output");init();string root=argv[1],dir=root+"/"+argv[2];
 int order[20]={12,13,10,0,1,2,6,7,9,16,4,5,15,14,19,3,17,18,11,8};
 int plan[5][20]{};
 ifstream f(dir+"/widths");for(auto &row:plan)for(auto &x:row)f>>x;
 verify(f.good(),"schedule");
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
    int g=order[i];Learner x;x.load(root,g);x.restrictShape(0);x.clocks();
    int n=0;for(int b=2;b<=4;b++)n=max(n,plan[b][g]);
    verify(n>0&&n<=MAX,"cap");x.generate(n);
    for(int b=2;b<=4;b++)if(plan[b][g])x.fit(dir+"/bits"+to_string(b),4,plan[b][g],b,2);
    #pragma omp critical
    cout<<W<<" "<<g<<endl;
 }
}
