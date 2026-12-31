#include "observations.hpp"
constexpr int which[20]={0,0,2,1,1,1,6,6,8,5,3,8,9,4,7,7,8,8,7,6};
struct Lane{
 int g=4096,h=16384;
 int pick()const{int a=g*8;return a<=h?0:a<=h*3?1:a<=h*6?2:4;}
 void add(int u,int v){
  g+=u;h+=v;
  if(max(abs(g),h)>=(1<<22)){g/=2;h/=2;}
  assert(h>0&&h<(1<<22)&&abs(g)<(1<<22));
 }
};
struct Change {int g,h,task;};
struct Tracker {
 int arity=1,delay=0;array<Lane,37> lane{};array<Change,8>queue{};
 void start(){
  lane={};queue={};
  if(arity==37)lane[31].g=16384;
  if(arity==2)lane[1].g=16384;
 }
 int index(const Event&e)const{
  return arity==37?e.part:arity==9?min(8,which[e.g]):arity==2?(e.g==12):0;
 }
 void commit(Change c){lane[c.task].add(c.g,c.h);}
 int choose(const Event&e, Change inc){
  if(!e.position)start();
  if(delay)commit(queue[e.position&7]);
  inc.task=index(e);int v=lane[inc.task].pick();
  if(delay)queue[e.position&7]=inc;else commit(inc);
  return v;
 }
};
struct Use{
 long long on=0,nz=0,active=0;array<long long,5>counts{};
 double inc=0,lo=0,hi=0;
};
struct Head{
 int id;bool early;int8_t(*w)[4][2726]=nullptr;
 int dir(const Event&e)const{
  if(!id)return e.delta;
  int z=0;
  for(int j=0;j<4;j++)z+=w[e.c][j][e.h[j]];
  return clamp(z,-96,96);
 }
};
static int lo[512][512],hi[512][512];
int main(){
 init();for(int x=0;x<512;x++)for(int j=48;j>=-48;j--)lo[x][odds(x,j)]=j;
 for(int x=0;x<512;x++)for(int j=-48;j<=48;j++)hi[x][odds(x,j)]=j;
 static int8_t pre[1362][4][2726]{};
 ifstream f("work/list.txt"),stage("meta/replacement.txt");int n,early;
 for(string nm;stage>>nm>>n>>early;){
  for(int j=0;j<n;j++){int c,a,h,w;stage>>c>>a>>h>>w;if(nm=="D4")pre[c][a][h]=w;}
 }
 ofstream out("tables/adapt.csv");out<<setprecision(14)<<"case,mode,rule,active,updated,queried,gain,lo,hi,zero,quarter,half,all\n";
 const string tag[10]={"static","global","pair","nine","per","delay","prior","upper","slow","late"};
 Case k;int count=0;
 while(k.read(f)){
  for(int test=0;test<2;test++){
   array<Tracker,10>models{};array<Use,10>score{};File sc("work/"+k.name+".sc");Head hd{test,test!=0,pre};
   for(int j=0;j<10;j++){models[j].arity=j==1?1:j==2?2:j==3?9:37;models[j].delay=(j>=5?8:0);}
   visit(k,[&](const Event&e){
    int s=((const int8_t*)sc.next(2))[1];bool replace=test&&(e.g==18||e.part==9);
    int ref=e.row[1],r=replace?e.raw:ref;if(replace)s=0;
    int x=2*r+1,d=hd.dir(e),amp=(test?2:1),df=d*d;
    int dh=int((11LL*x*(1024-x)*df+(131072LL*amp*amp))/(262144LL*amp*amp));
    int upper=(11*df+amp*amp/2)/(amp*amp);
    int di=(1024*e.y-x)*d/amp;
    int prior=e.g==12||replace?4:1;
    int l=s==127?lo[e.raw][ref]:s,h=s==127?hi[e.raw][ref]:s;
    int dd[5]={0,cut(d,4*amp),cut(d,2*amp),0,cut(d,amp)};
    double gain[5]{},ll[5]{},hh[5]{};
    if(d||replace)for(int k:{0,1,2,4}){
      double a=paid(e.y,ref);
      gain[k]=a-paid(e.y,odds(r,dd[k]));
      double y=a-paid(e.y,odds(e.raw,l+dd[k])),z=a-paid(e.y,odds(e.raw,h+dd[k]));
      ll[k]=min(y,z);hh[k]=max(y,z);
    }
    for(int j=0;j<10;j++){
     int chosen=prior;
     if(j){
      auto&u=models[j];int phase=int((e.position&7)==0);
      (void)phase;
      // Rules 6, 8 and 9 vary the prior precision, subsampling, or updating for N09.5.
      Change delta{di,j==7?upper:dh,0};
      if(j==6){delta.g/=4;delta.h/=4;}
      if(j==8&&(e.position&3))delta={};
      if(j==9&&e.g==12)delta={};
      chosen=u.choose(e,delta);
     }
     Use &z=score[j];
     z.active+=d!=0;z.nz+=d!=0&&dd[chosen]!=0;z.on+=d!=0&&chosen!=0;
     if(d||replace){z.inc+=gain[chosen];z.lo+=ll[chosen];z.hi+=hh[chosen];}
     if(d)z.counts[chosen]++;
    }
   });
   for(int j=0;j<10;j++){
    auto&r=score[j];out<<k.name<<','<<(test?"D4":"all")<<','<<tag[j]<<','<<r.active<<','<<r.nz<<','<<r.on<<','<<r.inc<<','<<r.lo<<','<<r.hi<<','<<r.counts[0]<<','<<r.counts[1]<<','<<r.counts[2]<<','<<r.counts[4]<<'\n';
   }
  }
  if(++count%16==0)cerr<<count<<endl;
 }
 assert(count==64);
}
