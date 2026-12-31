#include "pulse.hpp"
using namespace pulse;
constexpr Config profiles[]={
 {"cell4",4},{"cell8",8},{"shared2",2},{"split4",4,0,1},{"split8",8,0,1},{"color4",4,0,2},{"edge8",8,0,3},
 {"base4",4,0,0,14,48},{"base8",8,0,0,14,48},{"low4",4,0,0,19,12},{"low8",8,0,0,19,12},
 {"time4",4,0,0,18,24,15},{"time8",8,0,0,18,24,15},{"time8c",8,0,1,18,24,15},
 {"expo4",4,1},{"expo8",8,1},{"closed",8,4},{"diff4",4,2,0,10,10},{"diff8",8,2,0,10,10},
 {"dim4",4,2,0,11,10},{"dim8",8,2,0,11,10},{"dimuv",8,2,1,11,10},{"walk4",4,2,0,12,10},{"walk8",8,2,0,12,10},
 {"diff9",8,2,0,9,10},{"diff10",4,2,0,10,7},{"unbias",8,3,0,11,8},{"dense",8,3,0,12,8}
};
Rstats go(const vector<Tone>&v,const Config&c){
 pulse::Gate a[256]{};Rstats q;
 int g=0,h=0,delta=0,idx=0,last=-1;
 for(auto&t:v){
  if(t.reset!=last){fill_n(a,256,pulse::Gate{});last=t.reset;}
  if(t.first()){
   idx=addr(c,t);delta=weight(a[idx],c);g=h=0;
  }
  int r=table0[t.p][48+delta];
  q.add(t,t.p,r);add(t.bin,r,delta,g,h,c);
  if(t.last())evolve(a[idx],g,h,c);
 }
 return q;
}
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");setup();
 auto records=files(part);vector<string>out(records.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t i=0;i<records.size();i++){
  auto&m=records[i];auto data=readwave(m);ostringstream w;w<<setprecision(15);
  for(auto&c:profiles)go(data,c).put(w,m.id,c.name);
  out[i]=w.str();
 }
 writeLines("pulse_"+part,fields4,out);
}
