#include "sign.hpp"
using namespace sign6;
struct Record{
 uint16_t u,r,d0,d1; U y,n,j,q,g,type,pc,comp,qp,area,x,y0;
 uint32_t a,b,low0,low1,norm,mx,deq,units;
};
static_assert(sizeof(Record)==52);
int main(int argc,char**argv){
 assert(argc>=2);string set=argv[1];assert(set=="train"||set=="select"||set=="check");
 ifstream f("work/"+set+".txt");Meta m;
 ofstream summary("path2/tables/keycheck_"+set+".csv");
 summary<<"i,n,groups,substreams,order_changes,swapped,cas1,cas2,cas3,cas4,prior,host,first,last\n";
 setup();
 while(m.next(f)){
  Input z(m);Path p(m.id);
  ofstream w("path2/work/sign/"+(static_cast<ostringstream&&>(ostringstream()<<setfill('0')<<setw(3)<<m.id)).str()+"/path.dat",ios::binary);
  int count=0,pos=0,maskn[9]{},swap=0;double raw=0,host=0;int first=0,last=0;
  for(unsigned j=0;j<p.keys.size();j++){
   Detail d;p.get(j,d);auto&g=d.g;maskn[g.n]++;
   int base=0;
   for(unsigned u=0;u<g.n;u++){
    while(pos<int(z.n)&&z[pos].role!=33)pos++;
    if(pos==int(z.n)){cerr<<m.id<<" pop "<<count<<" "<<p.n<<endl;return 1;}
    auto&e=z[pos++];
    int mask=1<<(g.n-u-1),actual=(g.flags&mask)!=0;
    if(e.y!=actual||int(e.plane)!=int(g.comp)+1){
     cerr<<"order "<<m.id<<" "<<j<<" "<<u<<" "<<e.c<<" "<<int(e.y)<<" "<<actual<<" "<<g.comp<<" "<<int(e.plane)<<endl;return 2;
    }
    assert((g.gt>u)==(d.a[u].idx>1));
    int k=best(d.costs,base,2*mask);int pred=(k&mask)!=0;int trueBit=actual^pred;
    int lo=best(d.costs,base,mask),hi=best(d.costs,base+mask,mask);assert(k==(d.costs[lo]<=d.costs[hi]?lo:hi));
    int alt=pred?lo:hi;swap+=pred;
    auto&a=d.a[u];int yh=d.costs[k],yl=d.costs[alt];assert(yh<=yl);
    Record rec{};
    rec.u=e.u;rec.r=e.r;rec.d0=e.c;rec.d1=min(65535u,g.nz);
    rec.y=e.y;rec.n=g.n;rec.j=u;rec.q=g.gt;rec.g=g.mode;rec.type=d.tr;rec.comp=g.comp;rec.qp=g.qp;rec.pc=min(255u,a.idx);
    rec.area=uint8_t((len(g.w)-1)*16+len(g.h)-1);rec.x=a.x;rec.y0=a.y;
    rec.a=yh;rec.b=yl;rec.low0=base;rec.low1=k;
    rec.norm=a.t;rec.mx=a.mx;rec.deq=a.deq;rec.units=d.edge;
    w.write((char*)&rec,sizeof rec);count++;raw+=price[e.u][e.y];host+=price[e.r][e.y];first+=e.seq==0;last+=u+1==g.n;
    base+=trueBit*mask;
   }
  }
  while(pos<int(z.n)){assert(z[pos].role!=33);pos++;}
  assert(w&&count==p.n);
  summary<<setprecision(15)<<m.id<<','<<count<<','<<p.keys.size()<<','<<p.pictures<<','<<p.mismatch<<','<<swap<<','<<maskn[1]<<','<<maskn[2]<<','<<maskn[3]<<','<<maskn[4]<<','<<raw<<','<<host<<','<<first<<','<<last<<'\n';
  cerr<<m.id<<" "<<p.n<<" "<<p.mismatch<<endl;
 }
}
