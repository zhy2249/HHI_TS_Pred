#include "path.hpp"
using namespace p5;
string unit(const Meta&m){
 Input x(m);Extra s(m);auto code=marks::load(m);
 vector<uint16_t>raw(x.n);vector<Entry>tape; a4x::Walker<false> p;p.load("path3/work");
 int signs=0,ends=0,tu=0,r0=0,r1=0,use=0,co=0,outer=0,prev=-1;
 bool fence=true,live=false;uint64_t digest=0;
 double total=0,orig=0;
 for(int i=0;i<int(x.n);i++){
  auto&e=x[i];auto&a=s[i];
  if(a.flag&32){assert(!live);p.reset();r0++;}
  if(a.flag&40){fence=true;outer=0;}
  int q=p.query(e,a);p.commit(e.y);raw[i]=q;digest=digest*11400714819323198485ULL+q;
  total+=price[q][e.y];orig+=price[e.role==37?512:e.u][e.y];
  int j=phase4(e,a);auto*b=a.val;
  if(j>=0){
   bool first=j==0||(j==1&&b[13]);bool last=!e.y||j==7;
   assert(first==!live);live=!last;
   assert(e.plane>=1&&e.plane<=3);
   tape.push_back(Entry{b[2],b[3],b[0],b[1],U(e.plane-1),U(j),e.y,U(fence+2*first+4*last+8*bool(e.mode!=2)),uint16_t(q),0,i});
   tu+=fence;fence=false;co++;ends+=last;use+=outer>0;
  }else if(e.role==37&&(a.line==4160||a.line==4648)){
   assert(!live);auto&u=code.at(signs++);
   assert(e.y==u.sign()&&q==512&&u.inside()==(a.line==4160));bool inner=u.inside(),first=u.first(),last=u.position()+1==u.count();
   if(inner)fence=prev!=int(u.tu);
   if(!inner){
    assert(first==(b[1]==0)&&u.count()==b[0]);
    assert((prev==int(u.tu))==(outer>0));
    outer++;r1++;
   }
   prev=u.tu;
   tape.push_back(Entry{U(u.x()),U(u.y()),U(u.w()),U(u.h()),U(u.plane()),U(8+inner),e.y,U(fence+2*first+4*last+8*u.inter()),512,uint16_t(u.a()),i});
   tu+=fence;fence=false;
  }else assert(!live);
 }
 assert(!live&&int(code.size())==signs&&r0==m.frames);
 save5(path5(m.id),raw.data(),2*x.n);save5(path5(m.id,"j"),tape.data(),sizeof(Entry)*tape.size());
 ostringstream z;z<<setprecision(16)<<m.id<<','<<x.n<<','<<r0<<','<<signs<<','<<r1<<','<<tu<<','<<co<<','<<use<<','<<ends<<','<<orig<<','<<total<<','<<digest<<'\n';return z.str();
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];auto a=files(part);vector<string>w(a.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t i=0;i<a.size();i++){w[i]=unit(a[i]);if(i%10==0)cerr<<part<<" "<<i<<endl;}
 store5("track_"+part,"i,total,frames,signs,outside,groups,bins,afterSigns,locations,current,P128,digest",w);
}
