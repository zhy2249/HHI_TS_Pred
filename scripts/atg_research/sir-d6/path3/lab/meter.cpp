#include "meter.hpp"
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");setup();
 ifstream src("work/"+part+".txt");Meta m;
 ofstream out(string(dir6)+"meter_"+part+".csv");out<<setprecision(16)<<"i,key,role,n,reached,altered,extra,early,late\n";
 int n=0;
 while(m.next(src)){
  Timeline a(m);
  for(auto&p:menu){
   struct Cost{long n=0,used=0,changed=0;double early=0,late=0;};Cost cost[38]{};
   Meter h;int k=0;
   for(int i=0;i<int(a.n);i++){
    auto&e=a[i];if(e.start&32){h=Meter{};k=0;}
    auto&v=cost[e.role];v.n++;
    if(k>=p.delay&&p.delay&&active(a[i-p.delay]))h.update(p,a[i-p.delay]);
    k++;if(!active(e))continue;
    int r=correction(e.flux,h.load(p,e));v.used++;v.changed+=r!=e.flux;
    (k<=256?v.early:v.late)+=price[e.flux][e.y]-price[r][e.y];
    if(!p.delay)h.update(p,e);
   }
   for(int c=0;c<38;c++){auto&s=cost[c];out<<m.id<<','<<p.label<<','<<c<<','<<s.n<<','<<s.used<<','<<s.changed<<','<<s.late+s.early<<','<<s.early<<','<<s.late<<'\n';}
  }
  if(++n%10==0)cerr<<n<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
