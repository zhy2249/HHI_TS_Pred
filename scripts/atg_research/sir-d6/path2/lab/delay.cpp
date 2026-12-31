#include "simd.hpp"
int main(){
 setup();Meta m;Instance<false>net;net.init();
 ifstream list("work/select.txt");ofstream out("path2/tables/delay.csv");
 out<<setprecision(16)<<"i,n,main_count,change,change8,tail_count,money,loss567,loss8,sign567,sign8,unmodified567,unmodified8\n";
 while(m.next(list)){
  ostringstream p;p<<"path2/work/sign/"<<setfill('0')<<setw(3)<<m.id<<"/";
  ifstream stream(p.str()+"regular.alt",ios::binary);assert(stream);
  Input f(m);Extra e(m);State st[2];int main0=0,diff=0,diff8=0,tail=0;
  double loss0=0,loss8=0,sign=0,sign8=0,b=0,a=0;
  for(unsigned j=0;j<f.n;j++){
   auto&u=f[j];auto&v=e[j];Event copy=u;
   if(!j||u.seq!=f[j-1].seq){st[0].reset();st[1].reset();}
   if(u.role!=37){
    uint16_t z[3];stream.read((char*)z,sizeof z);assert(stream&&z[0]==u.c+2048*u.y&&z[1]==u.u&&z[2]<512);
    copy.r=z[2];
   }
   int y=u.y;Atom h{},k{};h.set(u,v);
   int orig=net.read(st[0],h);net.update(st[0],h,y);
   b+=price[h.r][y];a+=price[orig][y];
   if(u.role==33){tail++;sign+=price[h.r][y];sign8+=price[orig][y];continue;}
   k.set(copy,v);int alt=net.read(st[1],k);net.update(st[1],k,y);
   diff+=h.r!=k.r;diff8+=orig!=alt;
   loss0+=price[k.r][y]-price[h.r][y];loss8+=price[alt][y]-price[orig][y];main0++;
  }
  assert(stream.peek()==EOF&&main0+tail==int(f.n));
  out<<m.id<<','<<f.n<<','<<main0<<','<<diff<<','<<diff8<<','<<tail<<','<<m.bits<<','<<loss0<<','<<loss8<<','<<sign<<','<<sign8<<','<<b<<','<<a<<'\n';
 }
}
