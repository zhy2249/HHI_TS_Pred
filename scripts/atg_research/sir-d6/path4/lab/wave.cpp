#include "wave.hpp"
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];auto rec=files(part);vector<string>out(rec.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(size_t k=0;k<rec.size();k++){
  auto&m=rec[k];Data4 d(m);vector<Tone> v;
  int resets=0,pos=0,empty=0,ends=0;
  for(size_t i=0;i<d.raw.n;i++){
   auto&e=d.raw[i];auto&s=d.side[i];auto*a=s.val;
   int j=phase4(e,s);if(j<0)continue;
   bool fresh=v.empty()||v.back().reset!=e.seq;
   if(fresh)resets++;
   assert(a[0]>=1&&a[1]>=1&&a[0]<=128&&a[1]<=128&&a[2]<a[0]&&a[3]<a[1]&&e.plane>=1&&e.plane<=3);
   Tone r{e.u,e.r,d.pr[i],a[2],a[3],a[0],a[1],U(j),e.y,e.plane,e.seq,U(a[13]!=0&&j==1),a[7]};
   if(r.first()){
    pos++;empty+=r.act;assert(v.empty()||v.back().last());
   }else{
    auto&q=v.back();assert(!fresh&&!q.last()&&q.j+1==j&&q.x==r.x&&q.y==r.y&&q.w==r.w&&q.h==r.h&&q.c==r.c);
   }
   ends+=r.last();
   v.push_back(r);
  }
  assert(pos==ends);
  ofstream f(pathwave(m),ios::binary);f.write((char*)v.data(),v.size()*16);f.close();assert(f);
  ostringstream w;w<<m.id<<','<<v.size()<<','<<pos<<','<<empty<<','<<resets<<','<<ends<<'\n';out[k]=w.str();
 }
 writeLines("wave_"+part,"i,n,sites,implicit,frames,ends",out);
}
