#include "fused.hpp"
#include "fixed.hpp"
template<int K>void run(ostream&out,const Meta&m,Timeline&a,const vector<int8_t>&ticks){
 fix3::Bank<K> bank;
 const string label=K==10?"merged":"simple";
 auto cfg=*find_if(begin(configs),end(configs),[&](auto&x){return x.name==label;});
 Local check[38]{};
 struct Summary{int n=0,reached=0,updated=0,altered=0;double orig=0,frozen=0,old=0,fee=0;};Summary rows[38]{};
 long high[4]{};uint64_t digest=0;
 for(int i=0;i<int(a.n);i++){
  auto&e=a[i];int t=ticks[i];
  if(e.start&32){bank.reset();fill_n(check,38,Local{});}
  assert(correction(e.host,t)==e.flux);
  auto&v=rows[e.role];v.n++;int q=e.flux;
  if(active(e)){
   auto&b=bank.target(e.role);auto&ref=check[pool38(e.role,cfg.share)];
   auto r=fix3::project(b,e.base,e.host,t);
   auto probe=ref.make(cfg,e.base,e.host,t);
   q=code_f(e.host,r.step);
   if(r.x!=probe.x||q!=probe.row){cerr<<m.id<<" "<<i<<" role="<<int(e.role)<<" base="<<e.base<<" host="<<e.host<<" t="<<t<<" x="<<r.x<<" vs "<<probe.x<<" q="<<q<<" vs "<<probe.row<<" group="<<fix3::sections[e.role]<<" vs "<<pool38(e.role,1)<<"\n";exit(3);}
   ref.add(cfg,e.flux,e.y,probe);
   fix3::observe(b,r,q,e.y);
   assert(b.sum==ref.stat.g&&b.h==ref.stat.h&&b.cross==ref.stat.d&&b.hx==ref.stat.j&&b.count==ref.count);
   assert(b.active.ac==ref.used.scale&&b.active.dc==ref.used.offset&&b.pending.ac==ref.queue.scale&&b.pending.dc==ref.queue.offset);
   high[0]=max(high[0],labs(b.sum));high[1]=max(high[1],labs(b.cross));high[2]=max(high[2],labs(b.h));high[3]=max(high[3],labs(b.hx));
   v.reached++;v.altered+=q!=e.flux;v.updated+=b.count==0;
  }
  digest=digest*11400714819323198485ULL+q;
  v.orig+=price[e.base][e.y];v.old+=price[e.host][e.y];v.frozen+=price[e.flux][e.y];v.fee+=price[q][e.y];
 }
 for(int k=0;k<38;k++){
  auto&r=rows[k];out<<m.id<<','<<label<<','<<k<<','<<r.n<<','<<r.reached<<','<<r.updated<<','<<r.altered<<','<<r.orig<<','<<r.old<<','<<r.frozen<<','<<r.fee<<','<<digest;
  for(long v:high)out<<','<<v;
  out<<'\n';
 }
}
int main(int argc,char**argv){
 startMath();string part=argv[1];ifstream src("work/"+part+".txt");Meta m;
 for(int j=0;j<=512;j++)assert(fix3::scaleof(j)==axis8[j]);
 for(int n=-48;n<=48;n++)assert(fix3::scaleadd(n)==fromTick[64+n]);
 for(int j=0;j<8;j++)assert(inverse[j]==recips[2+4*j]);
 cerr<<"sizes "<<sizeof(fix3::Bank<10>)<<" "<<sizeof(fix3::Bank<38>)<<endl;
 ofstream out(string(dir6)+"exact_"+part+".csv");out<<setprecision(16)<<"i,mode,role,n,use,refresh,alter,current,base,flux,test,digest,G,X,H,T\n";
 while(m.next(src)){
  Timeline a(m);vector<int8_t>d(a.n);
  ifstream s("path3/work/d_"+to_string(m.id)+".bin",ios::binary);s.read((char*)d.data(),d.size());assert(s&&s.peek()==EOF);
  run<10>(out,m,a,d);run<38>(out,m,a,d);
 }
}
