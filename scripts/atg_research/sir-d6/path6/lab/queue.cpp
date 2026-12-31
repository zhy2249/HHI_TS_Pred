#include "one.hpp"
using namespace d6;
// Each pending increment is formed from the snapshot available at query time.
// Apply it to the latest stored value after the specified number of events.
int main(int argc,char**argv){
 assert(argc==2);string p=argv[1];assert(p=="select"||p=="train");setup();
 auto a=files(p);vector<string>out(a.size());
 for(size_t k=0;k<a.size();k++){
  auto&m=a[k];auto v=stream(m);
  ostringstream z;z<<setprecision(16);
  for(int lag:{0,1,2,4,8,16}){
   int slot[17],delta[17]={},pending[1362]={},s[1362]={};
   int unsafe=0,regular=0,spills=0,shifts=0,checkpoint=0;
   uint64_t dig=0;double bits=0;
   int pc=0;
   for(size_t j=0;j<v.size();j++){
    const auto&e=v[j];int x=j%(lag+1);
    if(e.flags&32){
     fill_n(s,1362,0);fill_n(pending,1362,0);
     fill_n(slot,17,-1);checkpoint++;pc=0;
    }
    int q=e.q;
    if(e.task<37){
     int c=e.c;assert(c<1362);int old=s[c];if(pending[c])unsafe++;
     q=mapStep(old,e.q,e.u,stage[0]);
     int d=fix3::roundi(1024*(q-e.u)-old,10);
     slot[x]=c;delta[x]=d;pending[c]++;pc++;regular++;
    }else slot[x]=-1;
    int y=(x+1)%(lag+1);
    if(slot[y]>=0){
     int c=slot[y];int t=s[c]+delta[y];
     s[c]=clamp(t,-32767,32767);spills+=(t!=s[c]);pending[c]--;pc--;
    }
    assert(pc<=lag);shifts+=(e.q!=q);
    bits+=price[e.q][e.y]-price[q][e.y];
    dig=dig*11400714819323198485ULL+q;
   }
   assert(checkpoint==m.frames);
   z<<m.id<<','<<lag<<','<<regular<<','<<unsafe<<','<<shifts<<','<<spills<<','<<dig<<','<<bits<<'\n';
  }
  out[k]=z.str();
 }
 report6("queue_"+p,"i,delay,regular,collision,shifts,spill,hash,bits",out);
}
