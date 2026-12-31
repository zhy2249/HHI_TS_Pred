#include "block.hpp"
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");setup3();
 ifstream f("work/"+part+".txt");Meta m;
 ofstream out(string(dir6)+"block_"+part+".csv");
 out<<setprecision(16)<<"i,key,role,n,reached,altered,extra,early,late,fit\n";
 int n=0;
 while(m.next(f)){
  Timeline a(m);
  for(auto&v:versions){
   Channel s[38]{};
   struct Result{int n=0,seen=0,changed=0,refit=0;double early=0,late=0;};Result b[38]{};
   for(int j=0;j<int(a.n);j++){
    auto&e=a[j];int k=e.role;
    if(e.start&32)fill_n(s,38,Channel{});
    auto&z=b[k];z.n++;if(!active(e))continue;
    Channel&t=s[k];int x=projectX(e.base,e.flux);
    int r=correction(e.flux,readcode(t.old,x));
    double gain=price[e.flux][e.y]-price[r][e.y];z.seen++;z.changed+=r!=e.flux;(t.stats.h<3072?z.early:z.late)+=gain;
    z.refit+=t.step(v,round4(1024*e.y-pmass(e.flux)),h8[e.flux],x);
   }
   for(int k=0;k<38;k++){
    auto&z=b[k];out<<m.id<<','<<v.tag<<','<<k<<','<<z.n<<','<<z.seen<<','<<z.changed<<','<<z.early+z.late<<','<<z.early<<','<<z.late<<','<<z.refit<<'\n';
   }
  }
  if(++n%10==0)cerr<<n<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
