#include "innovation16.hpp"
using namespace Inno16;
int main(int argc,char **argv){
 string root=argv[1],target=root+"/smooth16data";
 int parent=stoi(argv[3]);auto jobs=split(root,argv[2]);bool fit=string(argv[4])=="learn";
 fs::create_directories(target);
 vector<double>models;
 if(!fit)models=take<double>(target+"/lin"+to_string(parent)+".f64");
 int M=int(models.size())/(partitions*features);
 if(!fit)verify(M>0&&M<=20,"weights");
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<int(jobs.size());j++){
    auto&v=jobs[j];
    Fit out{};
    ofstream log;
    if(!fit){
      log.open(target+"/"+v.key+"-"+to_string(parent)+".csv");
      log<<"case,frame,g,n,nominal";
      for(int k=0;k<M;k++)log<<",a"<<k;
      log<<'\n'<<setprecision(15);
    }
    for(int i=0;i<v.count;i++){
      auto samples=take<Fact16>(root+"/states16/"+v.key+"/"+to_string(i)+".u32");
      Device device{};
      int n[20]{};double prior[20]{},gain[20][20]{};
      for(auto &x:samples){
        if(x.ctx>=65534)continue;
        int g=Atg82::families[x.ctx],r=x.state.estimate(),q=pRow(x,parent),y=x.truth;
        int h=g+(x.inter?20:0);
        Vector u;
        device.expose(x,g,r,q,u);
        double p=(q+.5)/512;
        if(fit)out.row[h].add(u,y-p,p*(1.-p));
        else{
           prior[g]+=-log2(y?p:1-p);
           n[g]++;
           for(int k=0;k<M;k++){
              const double *coeff=&models[(k*partitions+h)*features];
              double s=inner_product(u.begin(),u.end(),coeff,0.);
              int d=clamp(int(round(s*(16./std::log(2.)))),-24,24);
              if(!d)continue;
              auto z=row(q,d);
              gain[g][k]+=log2((y?z+.5:511.5-z)/(y?q+.5:511.5-q));
           }
        }
        device.update(x,g,r,q);
      }
      if(!fit)for(int g=0;g<20;g++){
         log<<v.key<<','<<i<<','<<g<<','<<n[g]<<','<<prior[g];
         for(int k=0;k<M;k++)log<<','<<gain[g][k];
         log<<'\n';
      }
    }
    if(fit){
      ofstream file(target+"/"+v.key+"-"+to_string(parent)+".mom",ios::binary);
      file.write((const char*)&out,sizeof(out));verify(file.good(),"sufficient statistics");
    }
    cout<<v.key<<endl;
 }
}
