#include "trace.h"
int main(int argc,char**argv){
 verify(argc==2,"root");
 for(auto&job:pick(argv[1],"new")){
    for(int i=0;i<job.n;i++){
        Trace tr(argv[1],job,i);Out ref;
        for(auto&a:tr.events){
           if(a.c==65534)ep(a,[&](unsigned x){ref.bypass(x);});
           else ref.regular(a.truth,a.r,nullptr);
        }
        ref.finish();store(job.input+"/"+to_string(i)+".rbsp",ref.buf);
    }
 }
}

