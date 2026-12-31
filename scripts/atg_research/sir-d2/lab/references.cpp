#include "project.hpp"
struct Selector {
 int n=0;
 int rows[256],res[256];
 Selector(){fill(rows,rows+256,-1);fill(res,res+256,0);}
};
struct Program {
 int r,K,C[256][4];Selector gate[20][32];Model0 m;
 void read(string name){
  m.load(name);
  ifstream f("models/"+name+".atlas");f>>r>>K;int D=1<<r;
  for(int i=0;i<K;i++)for(int j=0;j<D;j++)f>>C[i][j];
  for(int g=0;g<20;g++)for(int j=0;j<width[g];j++){
   int h,a,mask,off,sc,fl,ord[6],ref[64];f>>h>>a>>mask>>off>>sc>>fl;assert(g==h&&j==a);
   int d=__builtin_popcount(mask);
   for(int k=0;k<d;k++)f>>ord[k];
   if(mask&&sc)for(int k=0;k<((1<<d)+D-1)/D;k++)f>>ref[k];
   assert(f);
   for(int k=0;k<64;k++){
    int z=squeeze(k,mask),x=fl,y=off;
    if(mask&&sc){
     for(int t=0;t<d;t++)x^=((z>>ord[t])&1)<<t;
     gate[g][j].rows[k]=ref[x/D];y+=sc*C[ref[x/D]][x%D];
    }else if(mask)for(int t=0;t<d;t++)if(z>>t&1)y+=ord[t];
    assert(y==m.a[g][j].val[z]);gate[g][j].res[k]=y;
   }
  }
 }
};
int main(int argc,char**argv){
 base0();ofstream freq("tables/reference_traffic.csv"),jobs("tables/collisions.csv");
 freq<<"plan,group,case_id,code,reads\n";jobs<<"plan,group,case_id,n,queries,distinct,depth_sum,max_distinct\n";
 for(int m=1;m<argc;m++){
  auto p=make_unique<Program>();p->read(argv[m]);
  for(int g=0;g<20;g++)if(g!=12){
   auto views=parts('v',g);File f("work/v"+to_string(g)+".data");int w=width[g];
   for(auto&v:views){
    auto*b=f.next(v.n*(w+4));int hist[256]{},seen[256]{},reads=0,uniq=0,peak=0,depth=0;
    for(int i=0;i<v.n;i++){
     Cost o(b+i*(w+4));int count=0;
     for(int j=0;j<w;j++){
      int code=p->gate[g][j].rows[o.a[j]];
      if(code<0)continue;
      if(seen[code]!=i+1){seen[code]=i+1;count++;}
      reads++;hist[code]++;
     }
     peak=max(count,peak);uniq+=count;depth+=(count+3)/4;
    }
    jobs<<argv[m]<<','<<g<<','<<v.id<<','<<v.n<<','<<reads<<','<<uniq<<','<<depth<<','<<peak<<'\n';
    for(int k=0;k<p->K;k++)if(hist[k])freq<<argv[m]<<','<<g<<','<<v.id<<','<<k<<','<<hist[k]<<'\n';
   }
   assert(f.end());
  }
 }
}
