#include "trace.h"
#include "AtgE4.h"
#include "E10/Family.h"
#include "read.inc"
int main(int argc,char **argv){
  verify(argc==3,"root and cohorts");string root=argv[1];
  auto todo=pick(root,argv[2]);
  #pragma omp parallel for schedule(dynamic)
  for(unsigned h=0;h<todo.size();h++){
    const Job&job=todo[h];string dest=root+"/hist/"+job.key+"/";fs::create_directories(dest);
    ofstream out(dest+"errors.csv");out<<"case,frame,n,ep,nodes,baseline,hist,net_price\n"<<setprecision(15);
    for(int i=0;i<job.n;i++){
        Trace tr(root,job,i);
        Out ref,trial;uint64_t hist=0;
        unsigned reg=0,bp=0;
        double gain=0;
        for(auto &z:tr.events){
           if(z.c==65534){ep(z,[&](unsigned x){ref.bypass(x);trial.bypass(x);bp++;});continue;}
           verify(z.c<1362&&z.r<512&&z.truth<=1,"states");
           unsigned q=AtgE4::row(z.r,z.c,hist,4);reg++;
           gain+=ref.regular(z.truth,z.r,nullptr)-trial.regular(z.truth,q,nullptr);
           hist=AtgE4::advance(hist,z.c,z.truth);
        }
        ref.finish();trial.finish();
        verify(ref.buf==readall<uint8_t>(job.input+"/"+to_string(i)+".rbsp"),"Current mismatch "+job.key+' '+to_string(i));
        pricecheck::Read reader(trial.buf);
        hist=0;
        for(auto&z:tr.events){
           if(z.c==65534){ep(z,[&](unsigned x){verify(reader.bypass()==x,"EP inverse");});continue;}
           unsigned q=AtgE4::row(z.r,z.c,hist,4);
           auto b=reader.regular(q);verify(b==z.truth,"decision mismatch");
           hist=AtgE4::advance(hist,z.c,b);
        }
        reader.end();store(dest+to_string(i)+".rbsp",trial.buf);
        out<<job.key<<','<<i<<','<<reg<<','<<bp<<','<<tr.nodes.size()<<','<<8*ref.buf.size()<<','<<8*trial.buf.size()<<','<<gain<<'\n';
    }
    cout<<job.key<<" exact"<<endl;
  }
}
