#include "sim.h"
#include <filesystem>
using namespace std;
struct Profile {
 int h,sub;
 Out coder;
 Predictor predict;
 long long ev[20]{},used[20]{},diff[20]{},reads[20]{},acts[20]{};
 double lift[20]{};
 bool matches(int g)const{return sub==-1||g==sub||(sub==20&&g<2);}
};
int main(int argc,char**argv){
 ensure(argc>=5,"price trace folder plan");
 Learn models[13];for(int i=1;i<=12;i++)models[i].read(i,argv[4]);
 string home=string(argv[2])+"/";ifstream plan(argv[3]);
 ensure(plan.good(),"no plan");
 vector<Profile> profiles;int id,sel;
 while(plan>>id>>sel){ensure(id>=0&&id<=12 && (sel==-1||(sel>=2&&sel<=20)),"target");profiles.push_back({id,sel,{},{}});}
 ensure(profiles.size()>0&&profiles[0].h==0,"reference");
 vector<string>paths;
 for(auto &p:profiles){
   paths.push_back(home+to_string(p.h)+"_"+to_string(p.sub)+"/");
   filesystem::create_directories(paths.back());
 }
 ofstream log(home+"family.csv");log<<"module,target,family,regular,applied,row_changes,changed_at_ref_width,table_reads,price_bits\n"<<setprecision(15);
 unsigned n=0;
 parse(argv[1],[&](const Ev&e){
  if(e.g==255){for(auto &u:profiles){u.coder=Out{};u.predict=Predictor{};}return;}
  if(e.g==254){
    for(unsigned i=0;i<profiles.size();i++){
     auto &v=profiles[i];v.coder.finish();
     store(paths[i]+to_string(n)+".rbsp",v.coder.buf);
    }
    ++n;return;
  }
  if(e.g>=64){for(int i=e.g-65;i>=0;i--){int b=(unsigned(e.r)>>i)&1;for(auto&v:profiles)v.coder.bypass(b);}return;}
  int g=e.g;
  auto &ref=profiles[0].coder;unsigned prev=ref.v;
  double cost=ref.regular(e.y,e.r,nullptr);
  unsigned q=0,nr=0;int last=-1;
  auto action=[&](unsigned r){return ((r>>8)<<10)+((prev*min(r,511-r))>>9);};
  for(size_t i=1;i<profiles.size();i++){
   auto&u=profiles[i];int r=e.r,nread=0;
   if(u.matches(g)){
    if(u.h!=12&&u.h==last){r=int(q);nread=int(nr);}
    else{
     r=u.predict.get(e,models[u.h],12,nread);
     last=u.h;q=r;nr=nread;
    }
    ensure(unsigned(r)<512,"row outside 9-bit scale");
    u.used[g]+=nread>0||(u.h==12&&slots[g][1-(e.m&1)]>=0);
    u.diff[g]+=r!=e.r;u.reads[g]+=nread;u.acts[g]+=action(e.r)!=action(r);
   }
   u.ev[g]++;
   u.lift[g]+=cost-u.coder.regular(e.y,r,nullptr);
  }
 });
 for(size_t i=1;i<profiles.size();i++){
  auto&u=profiles[i];for(int g=0;g<20;g++)
   log<<u.h<<','<<u.sub<<','<<g<<','<<u.ev[g]<<','<<u.used[g]<<','<<u.diff[g]<<','<<u.acts[g]<<','<<u.reads[g]<<','<<u.lift[g]<<'\n';
 }
 cout<<"frames "<<n<<" profiles "<<profiles.size()<<endl;
}
