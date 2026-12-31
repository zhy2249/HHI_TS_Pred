#include "fused.hpp"
int main(int argc,char**argv){
 startMath();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");
 ifstream src("work/"+part+".txt");Meta m;
 ofstream out(string(dir6)+"fused_"+part+".csv");out<<setprecision(16)<<"i,key,role,n,reached,altered,extra,early,late,updates\n";
 int n=0;
 while(m.next(src)){
  Timeline a(m);vector<int8_t>shifts(a.n);
  ifstream raw("path3/work/d_"+to_string(m.id)+".bin",ios::binary);
  raw.read((char*)shifts.data(),a.n);assert(raw&&raw.peek()==EOF);
  for(int i=0;i<int(a.n);i++)assert(correction(a[i].host,shifts[i])==a[i].flux);
  for(auto&v:configs){
   Local h[38]{};
   struct Cost{int n=0,seen=0,alter=0,roll=0;double early=0,late=0;};Cost c[38]{};
   for(int i=0;i<int(a.n);i++){
    auto&e=a[i];if(e.start&32)fill_n(h,38,Local{});
    auto&q=c[e.role];q.n++;
    if(!active(e))continue;
    auto&z=h[pool38(e.role,v.share)];Tag k=z.make(v,e.base,e.host,shifts[i]);
    q.seen++;q.alter+=k.row!=e.flux;
    (z.stat.h<3072?q.early:q.late)+=price[e.flux][e.y]-price[k.row][e.y];
    z.add(v,e.flux,e.y,k);q.roll+=z.count==0;
   }
   for(int k=0;k<38;k++){
    auto&r=c[k];out<<m.id<<','<<v.name<<','<<k<<','<<r.n<<','<<r.seen<<','<<r.alter<<','<<r.early+r.late<<','<<r.early<<','<<r.late<<','<<r.roll<<'\n';
   }
  }
  if(++n%10==0)cerr<<n<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
