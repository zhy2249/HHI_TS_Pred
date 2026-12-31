#include "rank1.hpp"
using namespace node5;
int main(int argc,char**argv){
 assert(argc==4);float reg=stof(argv[1]);int nf=stoi(argv[2]),n=stoi(argv[3]);string plan="rank"+to_string(int(reg))+"f"+to_string(nf);
 Array5 a,b;a.load("train");b.load("select");
 ofstream f("path5/tables/"+plan+".csv");f<<"task,name,i,n,g,h,saved\n"<<setprecision(16);
 ofstream t("path5/tables/"+plan+"_heads.csv");t<<"rank,task,weight\n";
 vector<float>pred(b.items.size());
 for(int k=1;k<=n;k++){
  Layer v=fit5(a,reg,nf);a.subtract(v);
  p5::save5("path5/work/"+plan+"_"+to_string(k)+".w",&v,sizeof v);
  for(int i=0;i<U5;i++)t<<k<<','<<i<<','<<v.head[i]<<'\n';
  Metrics sum[140][U5]{};
  for(size_t i=0;i<b.blocks.size();i++){
   auto&r=b.blocks[i];float p=v.pred(r);
   for(int j=b.nd[i];j<b.nd[i]+r.n;j++){
    auto&t=b.items[j];auto&u=sum[r.id][t.task];pred[j]+=p*v.head[t.task];
    float val=clamp(pred[j],-.8f,.8f);
    u.g+=val*t.g;u.h+=val*val*t.h;u.n++;
   }
  }
  for(int q=0;q<140;q++)for(int j=0;j<U5;j++)if(sum[q][j].n){
   auto&v=sum[q][j];f<<j<<','<<plan<<"x"<<k<<','<<q<<','<<v.n<<','<<v.g<<','<<v.h<<','<<(v.g-.5*v.h)/log(2.)<<'\n';
  }
  f.flush();cerr<<plan<<" step "<<k<<" "<<clock()/double(CLOCKS_PER_SEC)<<"\n";
 }
}
