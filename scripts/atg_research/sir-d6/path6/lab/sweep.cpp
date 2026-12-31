#include "one.hpp"
using namespace d6;
struct Amt{double gain=0;int n=0,touch=0,high=0,clip=0;};
template<bool small>void sweep(const vector<Meta>&list,int k,string label,ostream&out){
 Path<small> init;fetch(init,k);vector<string>rows(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t j=0;j<list.size();j++){
  auto&m=list[j];Input a(m);Extra z(m);auto v=readnode(nnfile(m.id));auto ref=stream(m);
  auto model=init;size_t at=0;vector<uint16_t>r(a.n);
  for(size_t i=0;i<a.n;i++){
   auto t=a[i];auto&w=z[i];
   if(w.flag&32)model.reset();if(at<v.size()&&v[at].at==i)model.begin(v[at++]);
   r[i]=model.next(t,w);model.commit(t.y);if(k==-1)assert(r[i]==ref[i].q);
  }
  ostringstream s;s<<setprecision(16);
  for(auto&v:stage){
   if(k!=-1&&string(v.id)!="single"&&string(v.id)!="direct"&&string(v.id)!="limited"&&string(v.id)!="soft"&&string(v.id)!="pass")continue;
   Amt samples[38]{};int16_t hist[1362]{};int who[2]={-1,-1},add[2]={};
   uint64_t digest=0;
   for(size_t i=0;i<ref.size();i++){
    auto&t=ref[i];int c=t.c;auto&b=samples[t.task];b.n++;
    int q=r[i];
    if(t.flags&32){fill_n(hist,1362,0);who[0]=who[1]=-1;}
    int h=0,delta=0;
    if(t.task<37){
     int old=hist[c];
     q=mapStep(old,q,t.u,v);h=raise(old,q,t.u,v);delta=h-old;
     b.high=max(b.high,abs(h));b.clip+=abs(h)==v.limit;
    }
    if(v.keep){
     int p=i%v.keep;if(who[p]>=0)hist[who[p]]=clamp(int(hist[who[p]])+add[p],-v.limit,v.limit);
     who[p]=t.task<37?c:-1;add[p]=delta;
    }else if(t.task<37)hist[c]=h;
    b.touch+=q!=r[i];b.gain+=price[t.q][t.y]-price[q][t.y];
    digest=digest*11400714819323198485ULL+q;
   }
   for(int r0=0;r0<38;r0++){
    auto&g=samples[r0];s<<m.id<<','<<label<<"_"<<v.id<<','<<r0<<','<<g.n<<','<<g.gain<<",0,0,"<<g.touch<<','<<g.high<<','<<g.clip<<','<<digest<<'\n';
   }
  }
  rows[j]=s.str();
 }
 for(auto&r:rows)out<<r;
 out.flush();cerr<<label<<' '<<omp_get_wtime()<<'\n';
}
int main(int argc,char**argv){
 setup();assert(argc==2);string p=argv[1];assert(p=="train"||p=="select");
 auto f=files(p);ofstream out("path6/tables/sweep_"+p+".csv");
 out<<"i,variant,task,n,bits,early,cost,changed,peak,clip,hash\n";
 sweep<false>(f,-1,"C8",out);
 sweep<false>(f,3,"J3",out);sweep<false>(f,4,"J4",out);
 if(p=="select"){
  sweep<false>(f,2,"J2",out);sweep<false>(f,1,"J1",out);sweep<true>(f,3,"J34",out);
 }
}
