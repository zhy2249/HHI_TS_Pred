#include "innovation16.hpp"
#include "bank16.hpp"
using namespace Score16;
constexpr int features=D,partitions=40;
struct Data {
   double h[D][D]{},g[D]{},n=0;
   void add(const vec&v,double e,double w){
     double a[D];
     for(int i=0;i<D;i++)a[i]=double(v[i])/double(1024<<(3+3*(i%3)));
     for(int i=0;i<D;i++){
       double u=w*a[i];g[i]+=e*a[i];
       for(int j=0;j<=i;j++)h[i][j]+=u*a[j];
     }
     ++n;
   }
};
struct Fit{Data row[40];};
using Inno16::pRow;
int main(int argc,char **argv){
 string root=argv[1],target=root+"/forecast16";
 int parent=stoi(argv[3]);auto jobs=split(root,argv[2]);bool fit=string(argv[4])=="learn";
 fs::create_directories(target);
 vector<int16_t>models;
 if(!fit)models=take<int16_t>(target+"/lin"+to_string(parent)+".i16");
 int M=int(models.size())/(partitions*features);
 if(!fit)verify(M>0&&M<=20,"weights");
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<int(jobs.size());j++){
    auto&v=jobs[j];
    Fit out{};
    struct Term {int j,w;};
    vector<Term> sparse[20][40];
    if(!fit)for(int k=0;k<M;k++)for(int h=0;h<40;h++)for(int j=0;j<D;j++){
       int w=models[(k*40+h)*D+j];if(w)sparse[k][h].push_back({j,w});
    }
    ofstream log;
    if(!fit){
      log.open(target+"/"+v.key+"-"+to_string(parent)+".csv");
      log<<"case,frame,g,n,nominal";
      for(int k=0;k<M;k++)log<<",a"<<k;
      log<<'\n'<<setprecision(15);
    }
    for(int i=0;i<v.count;i++){
      auto samples=take<Fact16>(root+"/states16/"+v.key+"/"+to_string(i)+".u32");
      Model device{};
      string paths[20]; Out stream[20],base;
      if(!fit)for(int k=0;k<M;k++){
         paths[k]=target+"/p"+to_string(parent)+"v"+to_string(k)+"/"+v.key+"/";
         if(i==0)fs::create_directories(paths[k]);
      }
      int n[20]{};double prior[20]{},gain[20][20]{};
      for(auto &x:samples){
        if(x.ctx>=65534){
           if(!fit){base.bypass(x.truth);for(int k=0;k<M;k++)stream[k].bypass(x.truth);}
           continue;
        }
        int g=Atg82::families[x.ctx],r=x.state.estimate(),q=pRow(x,parent),y=x.truth;
        int h=g+(x.inter?20:0);
        vec u;
        device.vector(u,g,x.ctx,r,q);
        double p=(q+.5)/512;
        if(fit)out.row[h].add(u,y-p,p*(1.-p));
        else{
           double before=base.regular(y,q,nullptr);prior[g]+=before;
           n[g]++;
           for(int k=0;k<M;k++){
              int64_t total=0;
              for(auto &coef:sparse[k][h])total+=int64_t(u[coef.j])*coef.w;
              int d=displacement(total);
              gain[g][k]+=before-stream[k].regular(y,d?row(q,d):q,nullptr);
           }
        }
        device.update(g,x.ctx,r,q,y);
      }
      if(!fit){
         string ctrl=parent==28?"s14_plain":parent==26?"s14_merge":"s14_peak";
         base.finish();
         verify(base.buf==take<uint8_t>(root+"/"+ctrl+"/"+v.key+"/"+to_string(i)+".rbsp"),"parent mismatch "+v.key);
         for(int k=0;k<M;k++){
            stream[k].finish();
            store(paths[k]+to_string(i)+".rbsp",stream[k].buf);
         }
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
