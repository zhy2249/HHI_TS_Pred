#include "chart25.hpp"
namespace chart25{
struct Chain:Full{
 const run16::Tape*tab=nullptr;
 Split21 polarity;
 U first[8]{};int t0=0,t1=0,mask=0,method=0;
 int query(const Event&e,const Side&v){
  secondary=ptr[j];int k=v.val[12];
  if(which(e)==1){
   const auto*x=addr(*tab,j);
   if(k==1){memcpy(first,x,8);t0=amount;t1=secondary;}
   else if(method==1){
    amount=t0;secondary=t1;
   }else if(method==2){
    amount=secondary=0;
   }else if(method==3){
    U temp[8];
    for(int i=0;i<8;i++)temp[i]=(mask>>i&1)?x[i]:first[i];
    auto u=pairScore(*tab,polarity,temp,k);amount=u.x;secondary=u.y;
   }else if(method==4){
    amount=clamp((t0*mask+4)>>3,-192,192);secondary=0;
   }else if(method==5){
    secondary=0;
   }
  }
  j++;return Teacher::query(e,v);
 }
};
void run(string part){
 auto ls=files(part);int L=ls.size();vector<string>events(L),codes(L),decomp(L);
 vector<pair<int,int>>plans{{0,0}};
 if(part=="select"){
  for(int k:{1,2,5})plans.emplace_back(k,0);
  for(int t:{0,1,2,4,8,16,32,64,128,255,253,239,237,37,45,109})plans.emplace_back(3,t);
  for(int t:{2,4,6,8})plans.emplace_back(4,t);
 }
 double st=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int i=0;i<L;i++){
  auto&m=ls[i];Source d(m,part);run16::Tape table;table.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
  ostringstream o,p,g;o<<setprecision(17);p<<setprecision(17);g<<setprecision(17);
  Audit a{};
  for(auto mode:plans){
   Chain v;v.init(d);v.tab=&table;v.polarity.init();v.method=mode.first;v.mask=mode.second;
   int f=0;Measure cost;double by[8]{};
   auto h=d.visit(v,[&](auto&u,const Event&e,const Side&s,int frame,int q,int y){
    if(f!=frame){if(f)cost.flush();f=frame;}
    cost.post(q,y,f==1,e.role==37);
    if(which(e)==1){
     int k=s.val[12];
     if(mode.first==0){
      auto*x=addr(table,u.j-1);auto z=pairScore(table,u.polarity,x,k);
      assert(z.x==v.amount&&z.y==v.secondary);
      a.check(x,e,s,z.x,z.y,y);
     }
     by[k]+=price[q][y];
    }
   });
   cost.flush();assert(h==cost.digest);
   o<<m.id<<','<<mode.first<<','<<mode.second<<','<<h<<','<<cost.total<<','<<cost.cost<<','<<cost.first;
   for(int k=1;k<=7;k++)o<<','<<by[k];o<<'\n';
  }
  for(int j=1;j<8;j++){
   const auto&z=a.cell[j];p<<m.id<<','<<j<<','<<z.count<<','<<z.change<<','<<z.changed<<','<<z.delay<<','<<z.step<<','<<z.level<<','<<z.lastId<<','<<z.lastRaw<<','<<z.current<<','<<z.bit0;
   for(auto c:z.flip)p<<','<<c;
   for(auto c:z.used)p<<','<<c;
   p<<'\n';
   for(int t=0;t<256;t++)if(z.countByWord[t])g<<m.id<<','<<j<<','<<t<<','<<z.countByWord[t]<<'\n';
  }
  events[i]=o.str();codes[i]=p.str();decomp[i]=g.str();
  if(i%4==0)cerr<<part<<" "<<m.id<<' '<<omp_get_wtime()-st<<endl;
 }
 string x="i,mode,mask,digest,payload,cost,first,k1,k2,k3,k4,k5,k6,k7\n";
 string z="i,k,n,sum,contrast,any,mae,mad,id,previous,raw,first,d0,d1,d2,d3,d4,d5,d6,d7,q0,q1,q2,q3,q4,q5,q6,q7\n",b="i,k,t,n\n";
 for(auto&q:events)x+=q;for(auto&q:codes)z+=q;for(auto&q:decomp)b+=q;
 store25("phase_address_"+part,x);store25("entry_"+part,z);store25("changes_"+part,b);
}
}
int main(int argc,char**argv){setup();for(int i=1;i<argc;i++)chart25::run(argv[i]);}
