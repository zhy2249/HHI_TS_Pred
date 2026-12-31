#include <unistd.h>
#include <fcntl.h>
#include "energy11.h"
int main(int argc,char**argv){
 verify(argc==3,"root output");init();string root=argv[1],dir=root+"/"+argv[2];
 int order[20]={0,1,2,4,5,6,7,10,13,12,9,3,14,17,16,8,11,15,18,19};
 struct Job{string m;int mode,loss;int n[20],h[20];};
 vector<Job> plans;ifstream file(dir+"/assign");Job v;
 while(file>>v.m>>v.mode>>v.loss){
    for(int i=0;i<20;i++){file>>v.n[i]>>v.h[i];}verify(file.good(),"plans");plans.push_back(v);
 }
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
   int g=order[i];
   if(!((g>=10&&g<=13)||g==16))continue;
   int wait=0;while(!fs::exists(root+"/cues/model/"+to_string(g)+".seal")&&wait<1600){sleep(2);++wait;}
   verify(wait<1600,"fit model unavailable");
   for(auto&plan:plans){
     string out=dir+"/"+plan.m;
     {string check=out+"/"+to_string(g);ifstream f(check+".valid");int i;string v;
       if((f>>i>>v)&&v=="OK"&&i==g&&fs::file_size(check+".code")>10)continue;}
     if(!plan.n[g]){ofstream(out+"/"+to_string(g)+".code")<<"4 0 5 3\n";continue;}
     Learner x;x.load(root,g);x.trim(plan.mode);x.mass(plan.n[g],plan.h[g],plan.loss);x.generate(plan.n[g]);x.fit(out,4,plan.n[g],3,3);{string base=out+"/"+to_string(g);std::filesystem::path path=base+".code";
       int fd=::open(path.c_str(),O_RDONLY);verify(fd>=0&&fsync(fd)==0,"sync");close(fd);
       ofstream(base+".valid")<<g<<" OK\n";}
   }
   #pragma omp critical
   cout<<g<<" assembled"<<endl;
 }
}








