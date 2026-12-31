#include "sequence.hpp"
int main(){
 start5();ofstream log("tables/coverage.csv");log<<setprecision(16)<<"id,events,ep,blocks,packets,reference,parent,b8\n";
 for(const auto&s:panel){
  sird4::Model model("models/B8_"+to_string(s.title>=4?9:s.title)+".sd4");sird4::DecoderState state(model);
  string output="work/"+s.key+".stream";ofstream a(output,ios::binary);
  File h(s.events),prior("work/"+s.key+".obs");int frames=0,n=0,k=0,ep=0;
  double rates[3]{};
  while(!h.end()){
   int kind=h.byte();
   if(kind>=1&&kind<=3){h.next(kind==1?48:kind==2?42:32);continue;}
   a.put(char(kind));
   if(kind==255){state.reset();frames++;continue;}
   if(kind==254)continue;
   if(kind>=64&&kind<=96){
    int c=kind-64,b=(c+7)/8;auto*z=h.next(b);if(b)a.write((char*)z,b);ep+=c;k+=c>0;continue;
   }
   assert(kind==0);auto*z=h.next(4);Record r;memcpy(&r,prior.next(sizeof r),sizeof r);
   assert(word(z)==r.t&&word(z+2)==r.r&&r.fr==frames-1);
   sird4::Input input{r.t&2047,r.r,r.b,r.task,r.phase,r.plane,r.lw,r.lh,r.depth,r.mode,r.skip};
   auto v=state.predict(model,input,[](int p,int t){return int(e10::oddsRow(p,t+48));});
   int y=r.t>>11;
   Regular q{r,uint16_t(v.row),int16_t(v.tick)};a.write((char*)&q,sizeof q);
   rates[0]+=paid(y,r.r);rates[1]+=paid(y,r.b);rates[2]+=paid(y,v.row);
   state.commit(model,input,y);n++;
  }
  assert(prior.end()&&s.n==n&&a);
  log<<s.id<<','<<n<<','<<ep<<','<<frames<<','<<k<<','<<rates[0]<<','<<rates[1]<<','<<rates[2]<<'\n';
  if(s.id%8==7)cerr<<s.id<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
 }
}
