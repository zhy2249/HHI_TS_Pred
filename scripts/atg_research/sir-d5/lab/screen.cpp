#include "bypass.hpp"
struct Bins{vector<Hist> cells[EPW];Bins(){for(int i=0;i<EPW;i++)cells[i].resize(numval[i]);}};
struct Experiment{
 Bins H[5];Prefix p;
 int phase=-1,id=0;
 long n=0;array<double,EPW>gain{};
 void reset(int){p=Prefix{};} void finish(){}
 void reg(const Regular&r){p.inc(r);}
 void ep(int v,int len,int k){
  int x[EPW];feats(x,p,len,k);
  for(int i=0;i<EPW;i++){
   int ix=x[i];assert(ix>=0&&ix<numval[i]);
   Hist &h=H[id].cells[i][ix];
   if(phase<0){
    Hist&g=H[4].cells[i][ix];if(v){++h.b;++g.b;}else{++h.a;++g.a;}
   }else{
    auto&g=H[4].cells[i][ix];int row=ep_row(g.a-h.a,g.b-h.b,32);
    gain[i]+=1-paid(v,row);
   }
  }
  ++n;p.bit(v);
 }
};
int main(){
 start5();Experiment e;
 for(auto&s:panel)if(s.title<4){e.id=s.title;process(s,e);}
 ofstream out("tables/ep_initial.csv");out<<setprecision(16)<<"cid,kind,scope,bins,saving,rate\n";
 e.phase=1;
 for(auto&s:panel)if(s.title<4){e.id=s.title;e.gain.fill(0);e.n=0;process(s,e);
 for(int j=0;j<EPW;j++)out<<s.id<<','<<unit[j]<<','<<(j<16?"prefix":"call")<<','<<e.n<<','<<e.gain[j]<<','<<100*e.gain[j]/s.bits<<'\n';}
}

