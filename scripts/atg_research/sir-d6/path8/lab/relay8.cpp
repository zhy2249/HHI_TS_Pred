#include "relay8.hpp"
using namespace relief;
int main(int argc,char**argv){
 assert(argc==2);bool fit=string(argv[1])=="train";
 setup();Tables tables;auto list=files(fit?"train":"select");auto gram=make_unique<Diagonal[]>(2);vector<string>lines(list.size());
 vector<Fit>w;if(!fit)w=get7<Fit>("path8/work/relay8.f",Options);
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int c=0;c<2;c++){
  for(int j=c;j<int(list.size());j+=2){
   auto&m=list[j];Input x(m);Extra s(m);auto q=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);
   Addresses a(m);auto z=make_unique<Cache[]>(N);Lane l;Phase block;double bill[Options][N]{};int changed[Options][N]{},calls[Options][N]{},n[N]{};
   for(size_t i=0;i<x.n;i++){
    auto&e=x[i];auto&b=s[i];int r=q[i].q,t=task7(e,b);
    if(b.flag&32){assert(!block.live);fill_n(z.get(),N,Cache{});}
    block.begin(e,b);a.read(tables,e);l.set(a,e,b,block.start);
    n[t]++;float v[M]{};
    z[t].extract(l,v);double p=prob4(r);
    if(fit)gram[c].a[t].add(l,v,e.y-p,p*(1-p));
    else for(int k=0;k<Options;k++){
     float f=0;
     for(int h=0;h<l.n;h++){int s0=l.cell[h];f+=v[s0]*w[k].w[t][s0];calls[k][t]+=w[k].w[t][s0]!=0;}
     int row=rmap(r,clamp(int(lround(f*16/log(2.))),-36,36));changed[k][t]+=r!=row;
     bill[k][t]+=price[r][e.y]-price[row][e.y];
    }
    z[t].push(l,e.y-p,p*(1-p));block.end(e,b);
   }
   assert(!block.live);
   ostringstream f;f<<setprecision(15);
   if(!fit)for(int k=0;k<Options;k++)for(int t=0;t<N;t++)f<<m.id<<','<<k<<','<<t<<','<<n[t]<<','<<calls[k][t]<<','<<changed[k][t]<<','<<bill[k][t]<<'\n';
   lines[j]=f.str();if(j%8==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
  }
 }
 if(fit)p5::save5("path8/work/relay8.g",gram.get(),2*sizeof(Diagonal));
 else{
  ofstream f("path8/tables/relay8.csv");f<<"i,k,task,n,calls,changed,bits\n";for(auto&q:lines)f<<q;
 }
}
