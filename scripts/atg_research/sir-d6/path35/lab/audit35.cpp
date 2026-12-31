#define main writer_main35
#include "panel35.cpp"
#undef main
namespace ablation35 {
struct Rec{
 double cost[4]{};
 long long equal[3]{},events=0;
 inline void add(int*q,int y){
  for(int j=0;j<4;j++)cost[j]+=price[q[j]][y];
  equal[0]+=q[0]==q[1];equal[1]+=q[1]==q[2];equal[2]+=q[2]==q[3];events++;
 }
};
void replay(const Meta&m,const string&root,const string&dest){
 ::Input f(m);Extra z(m);Machine s(root);string id=studio17::pad(m.id);
 s.tape.load(root,m,f,root+"/path16/work/ctckeys/"+id);
 int modes[]={0xd752,0xd761,0xd762,0xd763};int frame=-1;
 uint64_t dig[4]{};Rec groups[2][7]{};int cold=0;
 for(int i=0;i<f.n;i++){
  Event e=f[i];auto&side=z[i];int y=e.y;e.y^=1;
  if(e.seq!=frame){frame=e.seq;s.reset(i,frame);}
  int q[4];
  for(int j=0;j<4;j++){
   s.enter(i,modes[j]);q[j]=s.next(modes[j],e,side);s.update(modes[j],y);
   dig[j]=dig[j]*11400714819323198485ULL+q[j];
  }
  if(e.role==37)continue;
  int group=0;
  if(which(e)>=0)group=side.val[12]==0?1:side.val[12]==1?2:side.val[12]==2?3:side.val[12]==3?4:5;
  else group=e.role<4?0:6;
  if(group<=1||group==6)assert(q[0]==q[1]);
  if(group!=2&&group!=3&&group!=4&&group!=5)assert(q[2]==q[3]);
  groups[e.extra.quality>>5][group].add(q,y);
 }
 ostringstream out;out<<setprecision(16);
 for(int l=0;l<2;l++)for(int g=0;g<7;g++){
  auto&v=groups[l][g];
  out<<m.id<<','<<l<<','<<g<<','<<v.events;
  for(auto u:v.equal)out<<','<<u;
  for(auto u:v.cost)out<<','<<u;
  for(auto u:dig)out<<','<<u;
  out<<'\n';
 }
 string text=out.str();
 p5::save5(dest+"/"+id+".row",text.data(),text.size());
}
}
int main(int argc,char**argv){
 assert(argc==3);setup();ifstream in("work/check.txt");Meta a;vector<Meta>jobs;
 while(a.next(in))jobs.push_back(a);assert(jobs.size()==44);
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int j=0;j<jobs.size();j++)ablation35::replay(jobs[j],argv[1],argv[2]);
}
