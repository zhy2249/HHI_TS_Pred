#include "samples.hpp"
#include "Compact.hpp"
int main(){
 init();ifstream files("meta/panel.txt");int i,n,title,ra,bits;string name;
 ofstream out("tables/small_check.csv");out<<"cid,role,n,old,cost,different,commands,registers,peak_writes\n"<<setprecision(16);
 while(files>>name>>i>>title>>ra>>n>>bits){
  shared4::Circuit c("pkg/P4_"+to_string(title<4?title:9)+".p4");shared4::Registers a(c);
  double orig[37]{},cost[37]{};int moved[37]{},sum[37]{};
  File f("work/"+name+".obs");int last=-1;
  while(!f.end()){
   Record e;memcpy(&e,f.next(sizeof(e)),sizeof(e));
   if(e.fr!=last){last=e.fr;a.reset();}
   int t=e.task,u=e.r,q=e.b;
   int d=a.delta(c,t,u,q);
   int r=odds(q,d);
   int y=e.t>>11;orig[t]+=paid(y,q);cost[t]+=paid(y,r);sum[t]++;moved[t]+=r!=q;
   a.commit(c,t,u,q,y);
  }
  int peak=0;for(auto&w:c.update)peak=max(peak,int(w.size()));
  for(int t=0;t<37;t++)out<<i<<','<<t<<','<<sum[t]<<','<<orig[t]<<','<<cost[t]<<','<<moved[t]<<','<<c.update[t].size()<<','<<c.source.size()<<','<<peak<<'\n';
 }
}
